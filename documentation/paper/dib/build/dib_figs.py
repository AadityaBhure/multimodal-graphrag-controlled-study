"""Figure for the Data in Brief article that the other papers do not have: the layout of the dataset in the repository.

The other figures of the article are reused unchanged from ../../scirep/figures (600 dpi, Times).
Run: python dib_figs.py   (writes dib_layout.png to ../figures)
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                          # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

SERIF = ['Times New Roman', 'DejaVu Serif']
MONO = ['Consolas', 'DejaVu Sans Mono']
INK, GREY, LINE = '#1f2933', '#52606d', '#9aa5b1'
TINT = {'study': '#eef2ff', 'data': '#fff7ed', 'bundle': '#ecfdf5'}

# (depth, path, description, tint); depth 0 is the repository root
TREE = [
    (0, 'multimodal-graphrag-controlled-study/', '', None),
    (1, 'data/MMG_STARK_MAG/', 'built text, graph and structured views (rebuilt by the scripts)', 'data'),
    (2, 'benchmark/', 'all questions with gold sets; construction records; audits; manifest', 'study'),
    (1, 'scripts/', 'command-line scripts: stage, audit, build, run, report, freeze, export', None),
    (1, 'research/', 'Python package: views, benchmark, retrievers, strategies, protocol, analyses', None),
    (1, 'configs/', 'frozen configurations of the baselines and of RQ1 to RQ4', None),
    (1, 'documentation/', 'manifests, specifications, decision records and study folders', None),
    (2, 'rq1_repair/', 'RQ1, context management: CM-B0, CM-B1, CM-01, CM-02, CM-03', 'study'),
    (2, 'rq2_repair/', 'RQ2, cross-modal fusion: CF-B0, CF-B1, CF-01, CF-02, CF-03', 'study'),
    (2, 'phase9/', 'RQ3, retrieval control: AR-B0, AR-B1, AR-01, AR-02, AR-03', 'study'),
    (2, 'rq4/', 'RQ4, integrated pipeline: INT-1', 'study'),
    (2, '<each study folder>/', 'common layout of the four study folders above', 'study'),
    (3, 'execution_plan_local.json', 'SHA-256 of code, configurations, prompts, inputs and cohort', 'study'),
    (3, 'runs_local/<method>/', 'records.jsonl, records/, events/, aggregate.json, manifest.json', 'study'),
    (3, 'dispatch_local/stages/', 'stored model requests and responses by SHA-256 key (RQ3, RQ4: llm_stages_local/)', 'study'),
    (3, 'analysis_local.json', 'metrics, bootstrap intervals, sign-flip tests, Pareto sets', 'study'),
    (2, 'results/', 'RESULTS.md, rq1_methods.csv to rq4_methods.csv, overall_ranking.json', None),
    (1, 'showcase/bundle/', 'checksummed export: manifest.json, results.json, queries.json, explorer_rq1-4', 'bundle'),
]


def main():
    plt.rcParams['font.family'] = SERIF
    step, indent, x0, xdesc, width = 0.27, 0.30, 0.10, 2.62, 6.6
    n = len(TREE)
    fig_h = n * step + 0.25
    fig = plt.figure(figsize=(width, fig_h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(fig_h, 0)
    ax.axis('off')
    ys = [0.22 + i * step for i in range(n)]
    for i, (depth, path, desc, tint) in enumerate(TREE):
        y = ys[i]
        x = x0 + depth * indent
        if tint:
            ax.add_patch(plt.Rectangle((x - 0.06, y - step / 2 + 0.03), width - 0.08 - x, step - 0.06, color=TINT[tint], lw=0,
                                       zorder=0))
        if depth:
            parent = max(j for j in range(i) if TREE[j][0] == depth - 1)
            px = x0 + (depth - 1) * indent + 0.09
            ax.plot([px, px], [ys[parent] + 0.11, y], color=LINE, lw=0.8, zorder=1)
            ax.plot([px, x - 0.03], [y, y], color=LINE, lw=0.8, zorder=1)
        ax.text(x, y, path, family=MONO, fontsize=7.2, color=INK, va='center', ha='left',
                weight='bold' if depth < 2 or path.endswith('/') and depth == 2 else 'normal', zorder=2)
        if desc:
            ax.text(xdesc, y, desc, fontsize=7.4, color=GREY, va='center', ha='left', zorder=2)
    path = OUT / 'dib_layout.png'
    fig.savefig(path, dpi=600, bbox_inches='tight', pad_inches=0.04, metadata={'Software': None})
    plt.close(fig)
    print(path)


if __name__ == '__main__':
    main()
