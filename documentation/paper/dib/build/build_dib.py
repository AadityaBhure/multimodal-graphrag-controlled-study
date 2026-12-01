"""Build the Data in Brief data article from dib.md on the official Elsevier template (data article template v.19).

The template (assets/data-in-brief-article-template.docx, unchanged copy of the file supplied by the journal) keeps its
page, header logo, styles, line numbering, headings and specifications table. The builder deletes the instruction page,
every instruction paragraph in blue italics, every comment box and the editing permissions, and fills each section from
dib.md. Display equations use the paragraph style "IEEE Equation" and inline math the delimiters of ../../ieee/build, so
../../ieee/build/finalize_ieee.py --docx <out> turns them into Word equations and exports the PDF.

Markup of dib.md:
  %title %author Name | affil-letter [| corresponding] %affil letter | address %email %keywords a; b; c
  # Section            one of the template's sections (Abstract and Specifications table included)
  ## Subheading        bold run-in heading inside a section
  - item               bullet (Value of the data)
  Row label | value    specifications table rows; '\\n' starts a new paragraph inside the cell
  @table label | caption | rel-widths   followed by a pipe table (a ':' at the right of a separator cell right-aligns)
  @fig label | file | caption | width-in
  @eq label | UnicodeMath
  key | text           reference entries (# References), numbered in order of first citation
Inline: [@key;key] citations, [[fig:x]] [[tab:x]] [[eq:x]] cross references, $...$ math, **bold**, *italic*, `code`,
        [[TODO: ...]] text the authors must still supply (highlighted yellow).

The submission rules of the template (word and character limits, keyword and abstract wording, at most 20 references)
and the numbers stated in the text (corpus statistics, cohorts, run records and stored requests) are checked against the
template rules and the repository before anything is written; any violation stops the build.

Run: python build_dib.py   then   python ../../ieee/build/finalize_ieee.py --docx ../Multi-Modal_GraphRAG_DataInBrief.docx
"""
import copy
import glob
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
ROOT = HERE.parents[3]
sys.path.insert(0, str(PAPER / 'ieee' / 'build'))
import build_ieee as W                                   # noqa: E402  table/cell helpers, typographic quotes, inline math

TEMPLATE = HERE / 'assets' / 'data-in-brief-article-template.docx'
SRC = HERE / 'dib.md'
OUT = HERE.parent / 'Multi-Modal_GraphRAG_DataInBrief.docx'
FIG_DIRS = [HERE.parent / 'figures', PAPER / 'scirep' / 'figures', PAPER / 'ieee' / 'figures']
TEXTW = 6.27                                             # A4 with 1-inch margins
BODY, SMALL, CAP = 11, 9, 10
CODE = 'Consolas'
MATH_L, MATH_R = W.MATH_L, W.MATH_R
LABELS = ['Article title', 'Authors', 'Affiliations', 'Corresponding author’s email address and Twitter handle',
          'Keywords', 'Abstract']
STOP = set('a an and the of for to in on over with by from as at or its their is are be this that these those'.split())


# =============================================================================== source
def parse(text):
    meta, sections, cur = {'author': [], 'affil': []}, {}, None
    for line in text.splitlines():
        if line.startswith('%'):
            key, val = line[1:].split(' ', 1)
            if key in ('author', 'affil'):
                meta[key].append(val.strip())
            else:
                meta[key] = val.strip()
        elif line.startswith('# '):
            cur = line[2:].strip().lower()
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line.rstrip())
    return meta, sections


def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith('## '):
            out.append(('sub', ln[3:].strip()))
        elif ln.startswith('- '):
            out.append(('bullet', ln[2:].strip()))
        elif ln.startswith('@table '):
            label, caption, widths = [x.strip() for x in ln[7:].split('|')]
            rows = []
            while i + 1 < len(lines) and lines[i + 1].startswith('|'):
                i += 1
                rows.append(W.split_row(lines[i].strip()[1:-1]))
            align = ['r' if c.endswith(':') else 'l' for c in rows[1]]
            out.append(('table', label, caption, [float(x) for x in widths.split(',')], rows[0], rows[2:], align))
        elif ln.startswith('@fig '):
            label, file, caption, width = [x.strip() for x in ln[5:].split('|')]
            out.append(('fig', label, file, caption, float(width)))
        elif ln.startswith('@eq '):
            label, umath = ln[4:].split('|', 1)
            out.append(('eq', label.strip(), umath.strip()))
        else:
            out.append(('para', ln.strip()))
        i += 1
    return out


# =============================================================================== numbering
class Numbers:
    def __init__(self):
        self.n = {'fig': {}, 'tab': {}, 'eq': {}}
        self.cites = []

    def see(self, text):
        for m in re.finditer(r'\[@([^\]]+)\]', text):
            for k in m.group(1).split(';'):
                if k.strip() not in self.cites:
                    self.cites.append(k.strip())

    def label(self, kind, name):
        self.n[kind].setdefault(name, len(self.n[kind]) + 1)

    def cite(self, keys):
        nums = sorted(self.cites.index(k.strip()) + 1 for k in keys.split(';'))
        parts, run = [], [nums[0]]
        for x in nums[1:] + [None]:
            if x is not None and x == run[-1] + 1:
                run.append(x)
                continue
            parts.append('%d–%d' % (run[0], run[-1]) if len(run) >= 3 else ','.join(map(str, run)))
            if x is not None:
                run = [x]
        return '[%s]' % ','.join(parts)

    def expand(self, text):
        text = re.sub(r'\[@([^\]]+)\]', lambda m: self.cite(m.group(1)), text)
        names = {'fig': 'Fig. %d', 'tab': 'Table %d', 'eq': 'Eq. (%d)'}
        return re.sub(r'\[\[(fig|tab|eq):([^\]]+)\]\]', lambda m: names[m.group(1)] % self.n[m.group(1)][m.group(2)], text)


def prescan(meta, sections, order):
    N = Numbers()
    for name in order:
        for ln in sections.get(name, []):
            N.see(ln)
            for kind, tag in (('fig', '@fig '), ('tab', '@table '), ('eq', '@eq ')):
                if ln.startswith(tag):
                    N.label(kind, ln[len(tag):].split('|')[0].strip())
    return N


# =============================================================================== runs and paragraphs
TOKENS = re.compile(r'(\[\[TODO:.*?\]\]|%s[^%s]*%s|\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))'
                    % (MATH_L, MATH_R, MATH_R))


def run_fmt(r, size=None, bold=None, italic=None, face=None, sup=False, highlight=False):
    if face:
        r.font.name = face
        rf = r._r.get_or_add_rPr().get_or_add_rFonts()
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rf.set(qn(a), face)
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.bold = bold
    if italic is not None:
        r.italic = italic
    if sup:
        r.font.superscript = True
    if highlight:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW


def add(p, text, size=BODY, bold=False, italic=False, N=None, highlight=False):
    if N is not None:
        text = W.smart(W.math_inline(N.expand(text)))
    for tok in TOKENS.split(text):
        if not tok:
            continue
        if tok.startswith('[[TODO:'):
            add(p, '[' + tok[7:-2].strip() + ']', size, bold, italic, None, True)
        elif tok[0] == MATH_L:
            run_fmt(p.add_run(tok), size, highlight=highlight)
        elif tok.startswith('**') and tok.endswith('**') and len(tok) > 4:
            add(p, tok[2:-2], size, True, italic, None, highlight)
        elif tok.startswith('`') and tok.endswith('`') and len(tok) > 2:
            run_fmt(p.add_run(tok[1:-1]), size - 1, bold, False, CODE, highlight=highlight)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) > 2:
            add(p, tok[1:-1], size, bold, True, None, highlight)
        else:
            run_fmt(p.add_run(tok), size, bold, italic, highlight=highlight)
    return p


def pfmt(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=None, after=None, keep=False, left=None, first=None, single=False):
    f = p.paragraph_format
    p.alignment = align
    if before is not None:
        f.space_before = Pt(before)
    if after is not None:
        f.space_after = Pt(after)
    if keep:
        f.keep_with_next = True
    if left is not None:
        f.left_indent = Inches(left)
    if first is not None:
        f.first_line_indent = Inches(first)
    if single:
        f.line_spacing_rule = WD_LINE_SPACING.SINGLE


def find_fig(name):
    for d in FIG_DIRS:
        if (d / name).exists():
            return d / name
    raise FileNotFoundError(name)


class Writer:
    """Creates content at the end of the body and moves it in front of an anchor element."""

    def __init__(self, doc, N, bullet_ppr):
        self.doc, self.N, self.bullet_ppr = doc, N, bullet_ppr
        self.anchor = None

    def _place(self, el):
        self.anchor.addprevious(el)

    def p(self, style=None):
        p = self.doc.add_paragraph(style=style)
        self._place(p._p)
        return p

    def para(self, text, **kw):
        p = self.p()
        pfmt(p, **kw)
        return add(p, text, N=self.N)

    def sub(self, text):
        p = self.p()
        pfmt(p, WD_ALIGN_PARAGRAPH.LEFT, before=6, after=4, keep=True)
        return add(p, text, bold=True, N=self.N)

    def bullet(self, text):
        p = self.p()
        p._p.insert(0, copy.deepcopy(self.bullet_ppr))
        pfmt(p, after=4)
        return add(p, text, N=self.N)

    def blank(self):
        return self.p()

    def eq(self, label, umath):
        p = self.p('IEEE Equation')
        p.add_run(umath + '#(%d)' % self.N.n['eq'][label])
        return p

    def fig(self, label, file, caption, width):
        p = self.p()
        pfmt(p, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=4, keep=True, single=True)
        p.add_run().add_picture(str(find_fig(file)), width=Inches(min(width, TEXTW)))
        c = self.p()
        pfmt(c, WD_ALIGN_PARAGRAPH.JUSTIFY, after=10)
        run_fmt(c.add_run('Fig. %d. ' % self.N.n['fig'][label]), CAP, True)
        add(c, caption, CAP, N=self.N)

    def table(self, label, caption, widths, header, rows, align):
        c = self.p()
        pfmt(c, WD_ALIGN_PARAGRAPH.JUSTIFY, before=6, after=4, keep=True)
        run_fmt(c.add_run('Table %d. ' % self.N.n['tab'][label]), CAP, True)
        add(c, caption, CAP, N=self.N)
        widths = [TEXTW * x / sum(widths) for x in widths]
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        self._place(t._tbl)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        W.table_fixed(t, widths)
        AL = {'l': WD_ALIGN_PARAGRAPH.LEFT, 'r': WD_ALIGN_PARAGRAPH.RIGHT}
        for ri, row in enumerate([header] + rows):
            tr = t.rows[ri]
            W.row_props(tr, header=ri == 0)
            for ci, val in enumerate(row):
                cell = tr.cells[ci]
                W.cell_margins(cell, t=30, b=30, l=70, r=70)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                W.cell_borders(cell, top=4, bottom=4, left=4, right=4)
                if ri == 0:
                    shd = OxmlElement('w:shd')
                    for k, v in (('val', 'clear'), ('color', 'auto'), ('fill', 'F2F2F2')):
                        shd.set(qn('w:' + k), v)
                    cell._tc.get_or_add_tcPr().append(shd)
                p = cell.paragraphs[0]
                pfmt(p, AL[align[ci]] if ri else WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0, single=True,
                     keep=ri == 0 or len(rows) <= 6)
                add(p, val, SMALL, bold=ri == 0, N=self.N)
        sp = self.p()
        pfmt(sp, after=4)

    def body(self, bl):
        for b in bl:
            kind = b[0]
            if kind == 'para':
                self.para(b[1])
            elif kind == 'sub':
                self.sub(b[1])
            elif kind == 'bullet':
                self.bullet(b[1])
            elif kind == 'table':
                self.table(*b[1:])
            elif kind == 'fig':
                self.fig(*b[1:])
            elif kind == 'eq':
                self.eq(*b[1:])


# =============================================================================== template surgery
def text_of(el):
    return ''.join(t.text or '' for t in el.iter(qn('w:t')))


def style_of(el):
    ps = el.find(qn('w:pPr') + '/' + qn('w:pStyle'))
    return ps.get(qn('w:val')) if ps is not None else ''


def clean_markup(doc):
    """Remove comment anchors, editing permissions and document protection; drop the comment parts."""
    body = doc.element.body
    for tag in ('w:permStart', 'w:permEnd', 'w:commentRangeStart', 'w:commentRangeEnd'):
        for el in list(body.iter(qn(tag))):
            el.getparent().remove(el)
    for ref in list(body.iter(qn('w:commentReference'))):
        r = ref.getparent()
        r.getparent().remove(r)
    prot = doc.settings.element.find(qn('w:documentProtection'))
    if prot is not None:
        doc.settings.element.remove(prot)
    used = set(re.findall(r'r:(?:id|embed)="([^"]+)"', doc.element.xml))
    for rid, rel in list(doc.part.rels.items()):
        kind = rel.reltype.rsplit('/', 1)[-1]
        if kind in ('comments', 'commentsExtended', 'commentsIds', 'commentsExtensible', 'people') or \
                (kind == 'hyperlink' and rid not in used):
            doc.part.drop_rel(rid)


def zone(start, stops):
    """Siblings after `start` up to (not including) the first element for which stops(el) is true."""
    out, el = [], start.getnext()
    while el is not None and not stops(el):
        out.append(el)
        el = el.getnext()
    return out


def fill_spec_table(tbl, rows, N):
    want = dict(rows)
    for tr in tbl.iter(qn('w:tr')):
        tcs = list(tr.iter(qn('w:tc')))
        key = text_of(tcs[0]).strip()
        assert key in want, 'unknown specifications row %r' % key
        cell = tcs[1]
        sdt = tr.find(qn('w:sdt'))
        if sdt is not None:                               # Subject: a drop-down content control around the cell
            pr = sdt.find(qn('w:sdtPr'))
            for tag in ('w:showingPlcHdr', 'w:rPr'):
                el = pr.find(qn(tag))
                if el is not None:
                    pr.remove(el)
            items = [li.get(qn('w:value')) for li in pr.iter(qn('w:listItem'))]
            assert want[key] in items, 'Subject must be one of %s' % items
        paras = cell.findall(qn('w:p'))
        for p in paras[1:]:
            cell.remove(p)
        p0 = paras[0]
        for ch in list(p0):
            if ch.tag != qn('w:pPr'):
                p0.remove(ch)
        ppr = p0.find(qn('w:pPr'))
        if ppr is not None:
            for ch in list(ppr):
                if ch.tag == qn('w:rPr'):
                    ppr.remove(ch)
        from docx.text.paragraph import Paragraph
        parts = want[key].split('\\n')
        prev = p0
        for i, part in enumerate(parts):
            if i:
                new = copy.deepcopy(p0)
                for ch in list(new):
                    if ch.tag != qn('w:pPr'):
                        new.remove(ch)
                prev.addnext(new)
                prev = new
            para = Paragraph(prev, None)
            pfmt(para, WD_ALIGN_PARAGRAPH.LEFT, before=0, after=3 if i < len(parts) - 1 else 0)
            label, sep, rest = part.partition(': ')
            if sep and label in ('Repository name', 'Data identification number', 'Direct URL to data',
                                 'Instructions for accessing these data', 'Institution', 'City/Town/Region', 'Country',
                                 'Latitude and longitude',
                                 'Primary data source', 'Formats'):
                run_fmt(para.add_run(label + ': '), None, True)
                part = rest
            add(para, part, BODY, N=N)


def build():
    meta, sections = parse(SRC.read_text(encoding='utf-8'))
    order = ['abstract', 'specifications table', 'value of the data', 'background', 'data description',
             'experimental design, materials and methods', 'limitations', 'ethics statement', 'credit author statement',
             'acknowledgements', 'declaration of competing interests']
    for name in order + ['references']:
        assert name in sections, 'missing section %s' % name
    N = prescan(meta, sections, order)
    refs = {}
    for ln in sections['references']:
        if ln.strip():
            k, t = ln.split('|', 1)
            refs[k.strip()] = t.strip()
    check(meta, sections, refs, N)

    doc = Document(str(TEMPLATE))
    body = doc.element.body
    clean_markup(doc)
    eq = doc.styles.add_style('IEEE Equation', WD_STYLE_TYPE.PARAGRAPH)     # name expected by finalize_ieee.py
    eq.base_style = doc.styles['Normal']
    eq.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    eq.paragraph_format.space_before = Pt(4)
    eq.paragraph_format.space_after = Pt(6)

    heads = {text_of(el).split('[')[0].strip(): el for el in body if el.tag == qn('w:p') and style_of(el) == 'Heading1'}
    bullet_src = next(el for el in body if el.tag == qn('w:p') and style_of(el) == 'ListParagraph')
    bullet_ppr = copy.deepcopy(bullet_src.find(qn('w:pPr')))
    wr = Writer(doc, N, bullet_ppr)

    # 1. instruction page: everything before ARTICLE INFORMATION
    info = heads['ARTICLE INFORMATION']
    for el in list(body):
        if el is info:
            break
        body.remove(el)

    def is_head(el):
        return el.tag == qn('w:sectPr') or (el.tag == qn('w:p') and style_of(el) == 'Heading1')

    def is_label(el):
        return el.tag == qn('w:p') and text_of(el).strip() in LABELS

    # 2. article information: replace the instruction under each label
    labels = {text_of(el).strip(): el for el in body if is_label(el)}
    for name in LABELS:
        lab = labels[name]
        old = zone(lab, lambda e: is_label(e) or is_head(e))
        nxt = lab.getnext()
        wr.anchor = nxt
        if name == 'Article title':
            p = wr.p()
            pfmt(p, WD_ALIGN_PARAGRAPH.LEFT)
            add(p, meta['title'], 14, bold=True, N=N)
        elif name == 'Authors':
            p = wr.p()
            pfmt(p, WD_ALIGN_PARAGRAPH.LEFT)
            for i, a in enumerate(meta['author']):
                parts = [x.strip() for x in a.split('|')]
                if i:
                    add(p, ', ')
                add(p, parts[0])
                run_fmt(p.add_run(parts[1] + (',*' if len(parts) > 2 and parts[2] == 'corresponding' else '')),
                        BODY, sup=True)
        elif name == 'Affiliations':
            for a in meta['affil']:
                letter, addr = [x.strip() for x in a.split('|', 1)]
                p = wr.p()
                pfmt(p, WD_ALIGN_PARAGRAPH.LEFT)
                run_fmt(p.add_run(letter), BODY, sup=True)
                add(p, ' ' + addr, N=N)
        elif name.startswith('Corresponding'):
            p = wr.p()
            pfmt(p, WD_ALIGN_PARAGRAPH.LEFT)
            add(p, '*Corresponding author: ' + meta['email'], N=N)
        elif name == 'Keywords':
            p = wr.p()
            pfmt(p, WD_ALIGN_PARAGRAPH.LEFT)
            add(p, meta['keywords'], N=N)
        elif name == 'Abstract':
            wr.body(blocks(sections['abstract']))
            wr.blank()
        for el in old:
            body.remove(el)

    # 3. specifications table
    spec = heads['SPECIFICATIONS TABLE']
    for r in list(spec.iter(qn('w:r'))):                 # the heading carries an italic instruction after a line break
        if r.find(qn('w:br')) is not None or r.find(qn('w:rPr') + '/' + qn('w:i')) is not None:
            r.getparent().remove(r)
    mark = spec.find(qn('w:pPr') + '/' + qn('w:rPr'))   # blue italic paragraph mark left by the instruction
    if mark is not None:
        mark.getparent().remove(mark)
    assert text_of(spec).strip() == 'SPECIFICATIONS TABLE', text_of(spec)
    tbl = spec.getnext()
    assert tbl.tag == qn('w:tbl')
    rows = [tuple(x.strip() for x in ln.split('|', 1)) for ln in sections['specifications table'] if ln.strip()]
    fill_spec_table(tbl, rows, N)
    for el in zone(tbl, is_head):
        body.remove(el)
    wr.anchor = heads['VALUE OF THE DATA']
    wr.blank()

    # 4. the remaining sections
    names = {'VALUE OF THE DATA': 'value of the data', 'BACKGROUND': 'background', 'DATA DESCRIPTION': 'data description',
             'EXPERIMENTAL DESIGN, MATERIALS AND METHODS': 'experimental design, materials and methods',
             'LIMITATIONS': 'limitations', 'ETHICS STATEMENT': 'ethics statement',
             'CRediT AUTHOR STATEMENT': 'credit author statement', 'ACKNOWLEDGEMENTS': 'acknowledgements',
             'DECLARATION OF COMPETING INTERESTS': 'declaration of competing interests', 'REFERENCES': 'references'}
    assert set(names) <= set(heads), set(names) - set(heads)
    for head, key in names.items():
        h = heads[head]
        old = zone(h, is_head)
        wr.anchor = old[0] if old else h.getnext()
        if key == 'references':
            for i, k in enumerate(N.cites, 1):
                p = wr.p()
                pfmt(p, WD_ALIGN_PARAGRAPH.LEFT, after=3, left=0.4, first=-0.4)
                run_fmt(p.add_run('[%d]\t' % i), BODY)
                add(p, refs[k], N=N)
        else:
            wr.body(blocks(sections[key]))
        wr.blank()
        for el in old:
            body.remove(el)

    left = [text_of(el) for el in body if el.tag == qn('w:p') and 'Please' in text_of(el)]
    assert not left, 'instruction text left: %s' % left[:3]
    doc.core_properties.author = 'Aaditya Bhure'
    doc.core_properties.last_modified_by = 'Aaditya Bhure'
    doc.core_properties.title = meta['title']
    doc.core_properties.comments = ''
    doc.save(str(OUT))
    print('wrote', OUT)
    print('figures', len(N.n['fig']), '| tables', len(N.n['tab']) + 1, '| equations', len(N.n['eq']),
          '| references', len(N.cites))


# =============================================================================== checks
def words(text):
    text = re.sub(r'\[@[^\]]+\]|\[\[[^\]]+\]\]|[`*$]', ' ', text)
    return re.findall(r"[A-Za-z0-9][\w'’.,:%/-]*", text)


def check(meta, sections, refs, N):
    errs = []

    def need(ok, msg):
        if not ok:
            errs.append(msg)

    title = meta['title']
    need(re.search(r'\bdata(set)?\b', title, re.I), 'title must contain "data" or "dataset"')
    kws = [k.strip() for k in meta['keywords'].split(';')]
    need(4 <= len(kws) <= 8, 'keywords: %d (4-8 required)' % len(kws))
    tw = {w.lower() for w in re.findall(r'[\w-]+', title)} - STOP
    for k in kws:
        rep = {w.lower() for w in re.findall(r'[\w-]+', k)} & tw
        need(not rep, 'keyword %r repeats title word(s) %s' % (k, rep))
    abstract = ' '.join(sections['abstract'])
    n = len(words(abstract))
    need(100 <= n <= 500, 'abstract: %d words (100-500)' % n)
    for bad in ('study', 'studies', 'results', 'conclusion', 'conclusions'):
        need(not re.search(r'\b%s\b' % bad, abstract, re.I), 'abstract uses the word %r' % bad)
    spec = dict(tuple(x.strip() for x in ln.split('|', 1)) for ln in sections['specifications table'] if ln.strip())
    for row, cap in (('Specific subject area', 150), ('Data collection', 600)):
        c = len(re.sub(r'\s', '', spec[row]))
        need(c <= cap, '%s: %d characters without spaces (max %d)' % (row, c, cap))
    bullets = [ln[2:] for ln in sections['value of the data'] if ln.startswith('- ')]
    need(3 <= len(bullets) <= 6, 'value of the data: %d bullets (3-6)' % len(bullets))
    for i, b in enumerate(bullets, 1):
        need(len(words(b)) <= 150, 'value bullet %d: %d words (max 150)' % (i, len(words(b))))
    for sec in ('background', 'limitations'):
        n = len(words(' '.join(sections[sec])))
        need(n <= 200, '%s: %d words (max 200)' % (sec, n))
    need(len(refs) <= 20, '%d references (max 20)' % len(refs))
    need(set(N.cites) == set(refs), 'uncited references %s / missing entries %s'
         % (set(refs) - set(N.cites), set(N.cites) - set(refs)))
    facts(sections, need)
    if errs:
        print('\n'.join('CHECK FAILED: ' + e for e in errs), file=sys.stderr)
        sys.exit(2)
    print('checks passed: abstract %d words, background %d, limitations %d, %d references'
          % (len(words(abstract)), len(words(' '.join(sections['background']))),
             len(words(' '.join(sections['limitations']))), len(refs)))


def facts(sections, need):
    """Numbers stated in the article, recomputed from the repository."""
    text = '\n'.join('\n'.join(v) for v in sections.values())
    F = json.loads((ROOT / 'showcase/bundle/foundation.json').read_text(encoding='utf-8'))
    c, b = F['corpus'], F['benchmark']
    doc = ROOT / 'documentation'
    recs, stored = {}, {}
    for study, folder, store in (('RQ1', 'rq1_repair', 'dispatch_local'), ('RQ2', 'rq2_repair', 'dispatch_local'),
                                 ('RQ3', 'phase9', 'llm_stages_local'), ('RQ4', 'rq4', 'llm_stages_local')):
        rows = []
        for f in sorted(glob.glob(str(doc / folder / 'runs_local' / '*' / 'records.jsonl'))):
            rows += [json.loads(x) for x in open(f, encoding='utf-8') if x.strip()]
        need(not any(r.get('errors') for r in rows), '%s records with errors' % study)
        recs[study] = len(rows)
        sdir = doc / folder / store / 'stages'
        stored[study] = len(list(sdir.glob('*.json'))) if sdir.exists() else None
    expect = {
        '700,244': c['papers'], '1,104,554': c['entities']['author'], '8,701': c['entities']['institution'],
        '59,469': c['entities']['field_of_study'], '1,872,968': c['nodes'], '19,919,698': c['official_relations'],
        '39,839,396': 2 * c['official_relations'], '13,571': sum(b['splits'].values()),
        '8,049': b['splits']['train'], '2,721': b['splits']['validation'], '2,720': b['splits']['test'],
        '448': sum(recs.values()), '160': recs['RQ1'], '120': recs['RQ2'], '140': recs['RQ3'],
        '192': stored['RQ1'], '210': stored['RQ2'], '271': stored['RQ3'], '701': sum(v or 0 for v in stored.values()),
        '384': c['embedding_dimension'],
    }
    for s, v in expect.items():
        need(s in text, 'number %s not found in the text' % s)
        need(v is not None and int(s.replace(',', '')) == v, 'number %s does not match the repository (%s)' % (s, v))
    need(recs['RQ4'] == 28 and b['cohorts']['RQ3']['queries'] == 28 and b['cohorts']['RQ2']['queries'] == 24
         and b['cohorts']['RQ1']['queries'] == 32 and b['splits']['human_test'] == 81, 'cohort sizes differ')
    bench = ROOT / 'data/MMG_STARK_MAG/benchmark'
    bs = json.loads((bench / 'benchmark_stats.json').read_text(encoding='utf-8'))['by_split']
    gen = [bs[s]['source'].get('generated', 0) for s in ('train', 'validation', 'test')]
    need(gen == [56, 56, 55] and '167 (56 / 56 / 55)' in text, 'generated questions per split: %s' % gen)
    official = sum(bs[s]['source'].get(k, 0) for s in bs for k in ('official_synthetic', 'official_human'))
    synth = sum(bs[s]['source'].get('official_synthetic', 0) for s in bs)
    orig = [sum(1 for _ in open(bench / f, encoding='utf-8')) for f in ('official_synthetic_original.jsonl',
                                                                       'official_human_original.jsonl')]
    review = json.loads((bench / 'human_review/review_summary.json').read_text(encoding='utf-8'))
    shipped = [f for f in bench.rglob('*') if f.is_file() and f.name not in ('paper_evidence.jsonl', 'review.html')]
    for s, v in (('13,404', official), ('13,323', synth), ('13,323 synthetic and 84', orig[0] * 1000 + orig[1]),
                 ('3,390', review['total_review_items']), ('321 files', len(shipped))):
        need(s in text, 'number %s not found in the text' % s)
        want = 13323084 if s.startswith('13,323 synthetic') else int(s.split()[0].replace(',', ''))
        need(v == want, 'number %s does not match the repository (%s)' % (s, v))
    need(review['decisions_recorded'] == 0, 'human-review decisions are now recorded; update the text')
    q = json.loads((ROOT / 'showcase/bundle/queries.json').read_text(encoding='utf-8'))
    need(len(q) == 46 and 'The 46 questions' in text, 'bundle questions: %d' % len(q))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    build()
