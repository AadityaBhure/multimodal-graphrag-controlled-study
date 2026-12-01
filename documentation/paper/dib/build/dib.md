%title Dataset of verified multi-source questions and replayable language-model run records for graph-based retrieval-augmented generation over a scholarly corpus
%author Aaditya Bhure | a | corresponding
%author Srushti Kale | a
%author Gauri Gulhane | a
%author Bhupesh Kumar Dewangan | a
%affil a | Symbiosis Institute of Technology, Nagpur Campus, Symbiosis International (Deemed University), Mouje Wathoda, Nagpur 440008, Maharashtra, India
%email aaditya.bhure.btech2023@sitnagpur.siu.edu.in
%keywords GraphRAG; Knowledge graphs; Heterogeneous data fusion; Context management; Query routing; Reproducibility; Paired statistical testing; STaRK-MAG

# Abstract
Retrieval-augmented generation over heterogeneous knowledge is usually evaluated inside complete pipelines, so the contribution of a single component is hard to isolate. This article describes a dataset that supports component-level evaluation of graph-based retrieval-augmented generation over three representations of one scholarly corpus. The source is the official STaRK-MAG release (700,244 papers, 1,872,968 entities and 19,919,698 directed relations), downloaded at a pinned revision and audited record by record. Deterministic build scripts convert it into three isolated views that share only the official node identifier: a text view of titles and abstracts embedded with all-MiniLM-L6-v2 and indexed exactly with FAISS, a graph view of the four official relation types stored as memory-mapped compressed sparse rows, and a DuckDB table of nullable paper attributes. In addition to the 13,404 official questions retained from the release, 167 questions were generated whose gold answer sets were computed on the frozen views before any wording; for every multi-source question, removing any required source was verified to enlarge the answer set. Each base question has noisy, conflicting and unanswerable variants, and the variants of one question form a family. Sixteen strategies (five each for context management, cross-modal fusion and retrieval control, and one integrated pipeline) were executed on fixed cohorts of these questions with fixed retrievers and one locally served language model (gpt-oss:20b, temperature 0). Every model request was stored under the SHA-256 hash of its full payload, every run was frozen by an execution plan of file hashes, and every run was replayed from the stored responses, giving 448 per-question run records without errors. The dataset contains all 13,571 questions with their gold sets, construction records and audits; the build, audit and benchmark scripts with their SHA-256 manifests; the frozen execution plans and configurations; 701 stored model requests and responses; the per-question run records with answers, gold sets, exact contexts, token counts, model and retrieval calls, latency components and failure labels; analysis files with metrics, family-clustered bootstrap intervals, exact sign-flip tests with Holm correction and Pareto sets; and a checksummed bundle read by an interactive replay application. The data can be reused to benchmark new retrieval, fusion and context-management strategies on identical inputs, to re-analyse the recorded runs with other metrics or statistics without calling a language model, and as a worked reference for reproducible experiments with language models.

# Specifications table
Subject | Computer Sciences
Specific subject area | Retrieval-augmented generation with large language models over text, knowledge-graph and structured views of one scholarly corpus.
Type of data | Table, Figure, Graph, Code (source code and configuration files)\nRaw (stored language-model requests and responses), Processed (isolated text, graph and structured views; generated and verified questions), Analyzed (per-question run records, metrics and paired statistics)\nFormats: JSON, JSON Lines, gzip-compressed JSON, CSV, YAML, Markdown, DuckDB, Python source code
Data collection | The official STaRK-MAG release (Hugging Face snap-stanford/stark, revision 88269e23e90587f99476c5dd74e235a0877e69be) was downloaded, audited and converted by Python scripts into text (all-MiniLM-L6-v2 in ONNX, exact FAISS index), graph (memory-mapped CSR) and structured (DuckDB) views. 167 questions were generated with gold sets computed before wording. Sixteen strategies were run with gpt-oss:20b served by Ollama 0.40.5 (temperature 0) on one workstation with an NVIDIA GeForce RTX 4060 Laptop GPU; every request was stored by SHA-256 and replayed.
Data source location | Institution: Symbiosis Institute of Technology, Nagpur Campus, Symbiosis International (Deemed University)\nCity/Town/Region: Nagpur, Maharashtra\nCountry: India\nLatitude and longitude: 21°12′59″N, 79°16′23″E\nPrimary data source: STaRK-MAG [@wu2024stark], derived from the Microsoft Academic Graph [@wang2020mag]; official release at https://huggingface.co/datasets/snap-stanford/stark (revision 88269e23e90587f99476c5dd74e235a0877e69be; CC-BY-4.0)
Data accessibility | Repository name: Zenodo (archived release of the GitHub repository multimodal-graphrag-controlled-study)\nData identification number: [[TODO: DOI of the Zenodo record, e.g. 10.5281/zenodo.XXXXXXX]]\nDirect URL to data: [[TODO: https://doi.org/10.5281/zenodo.XXXXXXX]]; development repository: https://github.com/AadityaBhure/multimodal-graphrag-controlled-study [@dataset]\nInstructions for accessing these data: The data are public and need no registration. Download the archive from Zenodo or clone the GitHub repository. The questions in data/MMG_STARK_MAG/benchmark/, the study folders under documentation/ and the bundle in showcase/bundle/ are plain JSON, JSON Lines, CSV and Markdown files; python scripts/build_showcase_bundle.py --check verifies the bundle against its SHA-256 manifest. The built views are regenerated from the pinned STaRK-MAG release with the scripts listed in Table 1 and checked against documentation/Dataset_Manifest.md. Code is licensed under MIT and data under CC BY 4.0.
Related research article | None.

# Value of the data
- The dataset provides 167 multi-source questions over STaRK-MAG [@wu2024stark;wang2020mag] whose gold answer sets were computed on the frozen data before any wording and whose strict source necessity was verified: removing any required source enlarges the answer set. Each base question carries noisy, conflicting and unanswerable variants grouped into families. Researchers can reuse the questions to evaluate retrieval over text, graph and structured knowledge with exact, set-based scoring.
- Three isolated, identity-joined views of the same 700,244 papers are specified by deterministic build scripts and SHA-256 manifests. Other researchers can rebuild byte-identical text, graph and structured indexes and measure the contribution of each knowledge source separately or in combination.
- The 448 per-question run records of sixteen strategies, including adaptations of published graph-based context construction, fusion and adaptive-retrieval methods [@he2024gretriever;zhu2025kg2rag;zhou2026qafd;liang2024kag;wu2026sag;hsiao2025megarag;jeong2024adaptive;yan2024crag;agentg2025], contain the exact context each model call received, the parsed answer, the gold set, token counts, model and retrieval calls, latency components and failure labels. They can be re-analysed with other metrics, cost models or statistical procedures without calling a language model again.
- Because every model request is stored under the hash of its full payload and every run is frozen by an execution plan, new strategies can be evaluated against the recorded ones on identical inputs, and the store-and-replay procedure can serve as a reference implementation for reproducible language-model experiments.
- The family structure of the records (8 to 14 families of correlated variants per cohort) supports methodological work on paired, clustered evaluation of retrieval-augmented generation, and the checksummed bundle with its interactive application supports teaching and error analysis.

# Background
Retrieval-augmented generation [@lewis2020] increasingly draws on heterogeneous knowledge. Published methods for graph-based context construction [@he2024gretriever;zhu2025kg2rag;zhou2026qafd], knowledge-aligned or late fusion [@liang2024kag;wu2026sag;hsiao2025megarag] and adaptive, corrective or agentic retrieval control [@jeong2024adaptive;yan2024crag;agentg2025] are usually proposed inside their own pipelines and evaluated on their own corpora, retrievers, models, prompts and budgets, and integrated systems change several of these decisions at once. The dataset was compiled to provide a controlled setting in which one component varies at a time while the corpus, the retrievers, the language model, the prompt and the context budget are frozen. The STaRK-MAG semi-structured knowledge base [@wu2024stark] was chosen because each paper has a textual description, graph relations derived from the Microsoft Academic Graph [@wang2020mag] and structured attributes, so that one question can require all three representations. To make every recorded outcome auditable, model responses were produced once, stored by request hash and replayed, and all analysis files were computed from the stored records.

# Data description
The dataset is hosted in one public repository [@dataset]. [[tab:folders]] describes its top-level folders and files, and [[fig:layout]] shows where the data files of each part are located. The benchmark (`data/MMG_STARK_MAG/benchmark/`, 321 files, about 50 MB) is included. The built text, graph and structured views in `data/MMG_STARK_MAG/` (about 9 GB), the two largest files of the human-review package (each over 100 MB) and the trained classifier and cross-encoder of the strategies AR-01 and AR-02 exceed the size limits of the repository host and are not included; they are rebuilt deterministically by the scripts in [[tab:folders]] and verified against the SHA-256 manifests in `documentation/Dataset_Manifest.md` and `benchmark_manifest.json`. Code is licensed under MIT (`LICENSE`) and data under CC BY 4.0 (`LICENSE-DATA.md`).

@table folders | Top-level folders and files of the repository. | 2.0,4.27
| Folder or file | Content |
|---|---|
| `data/MMG_STARK_MAG/benchmark/` | The benchmark: all official and generated questions with gold sets, construction records and audits ([[tab:benchfiles]]). |
| `data/MMG_STARK_MAG/` (other folders) | Location of the three built views (`text/`, `graph/`, `structured/`), the identity registry (`canonical/`), the downloaded release (`raw/`) and the view manifest (`manifest.json`); created locally by the build scripts. |
| `research/` | Python package: data build, benchmark construction, retrievers, the sixteen strategies, the execution protocol and the analyses. |
| `scripts/` | Command-line scripts to stage, audit and build the views (`stage_stark_mag.py`, `audit_stark_mag.py`, `build_mmg_stark_mag.py`), to build and audit the benchmark (`build_benchmark.py`, `audit_benchmark.py`, `check_benchmark_regeneration.py`), to run and report the four studies (`run_rq1_repair.py`, `run_rq2_canonical.py`, `run_phase9.py`, `run_rq4.py` and the matching `report_*.py`) and to export and check the results bundle (`build_showcase_bundle.py`). |
| `configs/` | Frozen configurations of the retrieval baselines (`baselines/`), of the strategies (`rq1/`, `rq2/`, `rq3/`, `rq4/`) and of the view and benchmark builds (`phase3.yaml`, `phase4.yaml`). |
| `documentation/rq1_repair/`, `rq2_repair/`, `phase9/`, `rq4/` | One folder per study (RQ1 to RQ4) with execution plans, inputs, stored model requests, run records and analysis files ([[tab:studyfiles]]). |
| `documentation/results/` | `RESULTS.md`, per-strategy summaries `rq1_methods.csv` to `rq4_methods.csv` and `overall_ranking.json`. |
| `documentation/` (top level) | `Dataset_Manifest.md` (source and view hashes), `LOCAL_BACKEND.md` (model server and hardware), `Phase9_Frozen_Settings_Addendum.md`, `Research_Decision_Log.md`, `RQ1_RQ2_Compliance_Matrix.md`, `SCOPE_REVISION_2026-10-15.json`, the records of the build phases (`phase1/` to `phase8/` and related folders), the method specifications (`specifications/`) and documents derived from the data (`paper/`, `report/`, `project_documentation/`). |
| `showcase/bundle/` | Checksummed export of the frozen outputs ([[tab:bundle]]). |
| `showcase/` (other files) | Interactive application that reads only the bundle (`app.py`, `launch.py`, `lib/`, `pages/`, `content/content.yaml`, `Dockerfile`, `requirements.txt`). |
| `tests/`, `requirements*.txt`, `README.md`, `LICENSE`, `LICENSE-DATA.md` | Automated tests, software requirements of each phase, a description of the repository and the code and data licences. |
| `src/`, `app.py`, `research_app.py`, `context_review_app.py`, `fusion_review_app.py`, `artifacts/` | An earlier demonstration application and review tools with their sample outputs; they are not needed to use the data. |

@fig layout | dib_layout.png | Layout of the dataset in the repository. Shaded rows are data folders: built views (orange; rebuilt by the scripts), benchmark and study folders (blue) and the checksummed bundle (green). | 6.27

## Source corpus, views and questions
[[tab:corpus]] summarises the corpus, the views and the questions. The text view holds one document per paper (title and abstract), the graph view the four official relation types between papers, authors, institutions and fields of study, and the structured view one row per paper with publication year and date, citation count, paper rank, venue and document type. Each question record holds a question identifier, the question text, the gold set of paper identifiers, the sources it requires (T, G, S or their combinations TG, TS, GS and TGS, written for text, graph and structured), its reasoning depth, its family, its variant (normal, noisy, conflict or unanswerable) and, for stress variants, the overlay that was added. [[fig:benchgen]] shows how the generated questions are distributed, and [[tab:benchfiles]] lists the files of the benchmark. The questions of the four study cohorts, with their gold sets, are also included in `showcase/bundle/queries.json` and in every run record.

@table corpus | Corpus, view and question statistics. | 4.0,2.27
| Item | Value |
|---|---:|
| Papers / authors | 700,244 / 1,104,554 |
| Institutions / fields of study | 8,701 / 59,469 |
| Official directed relations | 19,919,698 |
| writes / affiliated-with / cites / has-topic | 6.77 M / 1.03 M / 4.88 M / 7.24 M |
| Graph traversal rows (with tagged inverses) | 39,839,396 |
| Structured rows / rows with missing attributes | 700,244 / 22,049 |
| View files / size | 358 / 4.12 GB |
| Benchmark questions (official and generated) | 13,571 |
| train / validation / test / human test | 8,049 / 2,721 / 2,720 / 81 |
| Official questions retained (synthetic / human-written) | 13,404 (13,323 / 81) |
| Generated, verified questions (train / validation / test) | 167 (56 / 56 / 55) |
| Validation families used in the cohorts | 14 (7 source combinations × 2) |

@fig benchgen | c_benchmark_generated.png | Generated questions by required sources and variant (left) and by reasoning depth (right). | 6.27

@table benchfiles | Files of the benchmark (`data/MMG_STARK_MAG/benchmark/`). | 2.25,4.02
| File or folder | Content |
|---|---|
| `train.jsonl`, `validation.jsonl`, `test.jsonl`, `human_test.jsonl` | Questions of each split, one JSON object per line: `query_id`, `question`, `gold_answer_ids`, `answerable`, `modalities` and `modality_class` (required sources), `reasoning` (depth), `stress` (variant), `gold_evidence` (pointers to candidate sets and witness paths), `provenance` and `split`. |
| `official_synthetic_original.jsonl`, `official_human_original.jsonl`, `source_preservation/` | The 13,323 synthetic and 84 human-written official questions and the official split indexes exactly as released. |
| `construction_records/` | One record per generated question (conditions, candidate sets, necessity counter-examples, graph witness paths, template family) and the sorted candidate sets in `candidate_sets/`. |
| `stress_cases/` | Overlays of the noisy and conflict variants (distractors and altered facts), each confirming that the canonical data were not modified. |
| `audit_results.json`, `leakage_audit.json`, `eligibility.json`, `human_exclusions.json` | Results of the independent audit, of the cross-split leakage scan and of the eligibility review, and the 3 human-written questions excluded from the release. |
| `benchmark_stats.json` | Counts by split, source, required sources, reasoning depth, variant and answer-set size. |
| `human_review/` | `review_items.jsonl` (3,390 review items, no decisions recorded) and `review_summary.json`; `paper_evidence.jsonl` and `review.html` are regenerated by `scripts/build_benchmark.py`. |
| `benchmark_manifest.json` | SHA-256 and size of every benchmark file, and the configuration and implementation hashes of the build. |

## Study folders and run records
The run records are organised by study ([[tab:studies]]). Each study folder has the same structure ([[tab:studyfiles]]): a frozen execution plan, the configurations, the inputs of every question, the stored model requests and responses, one run folder per strategy and an analysis file. In total the four studies produced 448 run records without errors and 701 stored model requests and responses. Files and folders without the `_local` suffix in `rq1_repair/` and `phase9/` (for example `runs/` and `dispatch/`) hold an earlier run with a hosted model provider, and those marked `aborted_shortcaps` or `v1_shortcaps` hold a run stopped before completion with shorter completion caps; both are preserved for provenance and are not part of the 448 records.

@table studies | Cohorts, folders and records of the four studies. | 1.05,2.1,1.6,0.7,0.82
| Study | Cohort | Folder and strategies | Run records | Stored requests |
|---|---|---|---:|---:|
| RQ1, context management | 32 questions: 8 families (2 each for G, TG, GS, TGS) × 4 variants (normal, noisy, conflict, unanswerable) | `rq1_repair/`; CM-B0, CM-B1, CM-01, CM-02, CM-03 | 160 | 192 |
| RQ2, cross-modal fusion | 24 frozen evidence bundles: 8 families (2 each for TG, TS, GS, TGS) × 3 variants (normal, noisy, conflict) | `rq2_repair/`; CF-B0, CF-B1, CF-01, CF-02, CF-03 | 120 | 210 |
| RQ3, retrieval control | 28 questions: 14 families (2 for each of the 7 source combinations) × 2 variants (normal, noisy) | `phase9/`; AR-B0, AR-B1, AR-01, AR-02, AR-03 | 140 | 271 |
| RQ4, integration | the 28 questions of RQ3 | `rq4/`; INT-1 | 28 | 28 |

@table studyfiles | Files of a study folder (paths relative to `documentation/<study folder>/`). | 2.05,4.22
| File or folder | Content |
|---|---|
| `execution_plan_local.json` | Frozen plan: model and request settings, prompts, the cohort (question identifiers) and the SHA-256 of every code file, configuration, input and model artefact the study uses. |
| `configs_local/` | Configuration of each strategy as run (RQ1, RQ2 and RQ4; the RQ3 configurations are in `configs/rq3/`). |
| `inputs/` (RQ1), `../phase8/bundles/` (RQ2), `runs_local/prefetch/` (RQ3), `prefetch_local/` | Per-question inputs: the bounded graph candidate pools of RQ1 with their precomputed scores, the 24 byte-identical evidence bundles of RQ2 with `bundle_manifest.json`, and the per-question status of the call phase. |
| `dispatch_local/` (RQ1, RQ2), `llm_stages_local/` (RQ3, RQ4) | Stored model requests: `stages/<sha256>.json` holds the request payload, the raw response, the token usage, the timing and the finish reason under the SHA-256 of the payload; `attempts/` holds the sequence of calls. |
| `runs_local/<method>/` | One folder per strategy: `records.jsonl` and `records/` (one run record per question), `events.jsonl` and `events/` (start and end event per question), `aggregate.json` and `aggregate.csv` (means), `manifest.json` and `status.json`. |
| `analysis_local.json` | Output of the frozen analysis script: per-strategy metrics, paired comparisons with family-bootstrap intervals and Holm-adjusted p-values, Pareto sets and strata. |
| `ar01/`, `calibration/`, `partition/` (RQ3) | Route labels and training report of the AR-01 classifier, the Platt calibration of AR-02 and the training and development partitions. |
| `selection_local.json` (RQ4) | The components of INT-1 chosen by the frozen selection rule. |

Each run record ([[tab:record]]) corresponds to one question and one strategy. The analysis files and the bundle are computed only from these records.

@table record | Fields of a run record (`records.jsonl`; one JSON object per line). | 1.75,4.52
| Field | Content |
|---|---|
| `query_id`, `split`, `source_type`, `stress`, `labels` | Question identifier, split, origin (generated), variant, required sources (`labels.modality`) and reasoning depth (`labels.hop`). |
| `system_id`, `config_id`, `config_hash` | Strategy and the SHA-256 of its configuration. |
| `answer`, `answer_ids`, `gold_ids` | Raw model answer (JSON), parsed paper identifiers and gold set. |
| `output.context`, `output.evidence`, `evidence_ids` | Exact context passed to the model and the evidence items it was built from. |
| `observation` | Input and output tokens over all model calls, model, retrieval and tool calls, retrieval and generation time. |
| `metrics` | Precision, recall, answer F1, exact match, MRR, nDCG, gold coverage, context tokens and characters, and the source-selection and stopping metrics of RQ3. |
| `retrieval_parameters`, `query_seed`, `seed` | Context budget, completion cap, temperature, reasoning effort, prompt hashes and seeds. |
| `provenance` | Git commit, SHA-256 of every source file, benchmark and view manifest hashes, package versions and the question's construction record. |
| `errors`, `timestamp`, `total_latency_ms` | Recorded errors (none in the 448 records), time of the record and intrinsic latency. |

## Results bundle
[[tab:bundle]] lists the files of the results bundle and [[fig:bundle]] shows how they are produced and verified. Every file is listed with its SHA-256 hash in `manifest.json` together with a bundle checksum over the name:hash lines; the application verifies every checksum at start-up and withholds any content whose file does not match.

@table bundle | Files of the results bundle (`showcase/bundle/`). | 2.0,4.27
| File | Content |
|---|---|
| `results.json` | Per-study metrics per strategy, paired comparisons with bootstrap intervals and Holm-adjusted p-values, Pareto sets and rankings. |
| `queries.json` | The 46 questions of the four cohorts with their gold sets, required sources, variants, overlays and families. |
| `papers.json` | Titles of the papers that appear in questions, answers and contexts. |
| `foundation.json` | Corpus, view and question statistics and one worked example question. |
| `stats_demo.json` | Per-question differences of one recorded comparison for recomputing the exact sign-flip test. |
| `explorer_rq1.json.gz` to `explorer_rq4.json.gz` | Per-question run records of each study with returned papers, exact contexts, cost tiles and step-by-step traces. |
| `manifest.json` | SHA-256 of every bundle file and the bundle checksum. |

@fig bundle | a_bundle.png | The results bundle: the builder exports the frozen outputs into nine checksummed files; the application verifies every checksum at start-up and reads only the bundle. | 5.0

# Experimental design, materials and methods
## Source data and audit
The official STaRK-MAG release [@wu2024stark] was downloaded at revision 88269e23e90587f99476c5dd74e235a0877e69be (licence CC-BY-4.0 as recorded on the dataset card) with the official download primitive, giving 15 files whose SHA-256 hashes were recorded (`scripts/stage_stark_mag.py`). A streaming audit (`scripts/audit_stark_mag.py`) read every node record and stored edge, verified every endpoint type and count and recorded every source quirk instead of repairing it; 22,049 papers lack date, year, citation count and rank, and they remain missing (NULL) rather than being filled in. A canonical registry assigns one identity per entity (`stark:<global node ID>`) and 1,714,702 exact aliases (NFKC normalisation, casefolding); ambiguous aliases are kept ambiguous.

## Isolated views
The views were built stage by stage with `scripts/build_mmg_stark_mag.py` (`--stage nodes, structured, edges, csr, embeddings, faiss, manifest`) and the configuration `configs/phase3.yaml` ([[fig:databuild]]). The text view $V_T$ holds one document per paper, the exact title followed by the abstract, embedded with a frozen all-MiniLM-L6-v2 encoder [@wang2020minilm] (384 dimensions, 256-token input, mean pooling, L2 normalisation) exported to ONNX and indexed exactly with FAISS IndexFlatIP [@johnson2021faiss]; parity between the exported and the reference encoder was verified to a maximum absolute difference of 1.9 × 10⁻⁷. The graph view $V_G$ holds the four official relation types (writes, affiliated-with, cites, has-topic), where a paper's label is its title only; each of the 19,919,698 directed edges also receives a tagged inverse row for traversal, and the rows are stored as memory-mapped compressed sparse rows. The structured view $V_S$ is a DuckDB table [@raasveldt2019duckdb] of nullable paper attributes. The views share nothing except the identifier: the text view contains no authors, years or venues, the graph view contains no abstracts or attributes, and the structured view contains no text or relations. A manifest of 358 files (4.12 GB) records the SHA-256 of every view file, and exhaustive isolation and equality audits were run on it.

@fig databuild | d_data_build.png | Construction of the three isolated views: acquisition and audit of the pinned release, the canonical identity registry, the text, graph and structured views and their manifest. | 6.0

## Generated questions
The official questions were preserved byte for byte, and the generated questions were built by `scripts/build_benchmark.py` with `configs/phase4.yaml` ([[fig:benchmark]]). Each generated question $q$ requires a set of sources $M(q)⊆{T,G,S}$. For each required source $m$, a condition is evaluated on the frozen view, giving a candidate set $C_m (q)$: an exact abstract phrase for text, an authorship, affiliation or citation path for the graph, and parameterised predicates for structured data. The gold set is the intersection

@eq gold | G(q)=⋂_(m∈M(q))▒C_m (q)

and every multi-source question satisfies strict source necessity:

@eq necessity | ∀m∈M(q):  G_(−m) (q)=⋂_(m'∈M(q)∖{m})▒C_(m') (q)⊋G(q)

Questions are worded from templates and never contain an answer identifier or title. Each base question has up to four variants: normal; noisy, which adds hard distractors that fail one condition; conflict, which adds one altered fact about a correct paper while the canonical record stays authoritative; and unanswerable, which adds a provably disjoint condition so that $G(q)=∅$. Construction instances and graph anchors are exclusive to one split (seed 42); 42 base constructions (2 per source combination and split) with four variants each, minus one infeasible noisy variant, give the 167 generated questions. An independent audit (`scripts/audit_benchmark.py`) recomputed every gold set, all 665,671 candidate identifiers and all 2,336 witness paths and scanned for leakage across splits, and a full regeneration (`scripts/check_benchmark_regeneration.py`) reproduced all 323 benchmark files byte for byte. A browser-based human-review package of 3,390 items was prepared (`scripts/prepare_benchmark_review.py`).

@fig benchmark | d_benchmark.png | Construction of a verified multi-source question: conditions are chosen and evaluated on the frozen data, intersected into the gold set, checked for strict source necessity, worded from a template, given stress overlays, audited and frozen. | 4.6

## Retrievers and answer generation
Three fixed retrievers return their top five results. B1 embeds the question and returns the five most similar papers from the exact FAISS index (inner product of normalised embeddings). B2 finds up to three seed entities named in the question through a bounded lexical scan of graph labels ranked by embedding similarity, traverses breadth-first to depth 2 in both directions under fixed caps (2,000 nodes, 20,000 scanned edges, 128 edges per expanded node) and returns the five best-ranked papers with the paths that reach them. B3 parses supported conditions (year and date, citation count, rank, venue and document type, with comparisons, ranges and explicit NULL tests) into a typed conjunctive plan compiled into parameterised, read-only SQL; no language model writes SQL. B4 runs all three and writes their evidence in fixed sections of 8,000 characters each. The serialised context is limited to 24,000 characters.

Answers were generated by gpt-oss:20b [@openai2025gptoss] (Ollama model ID f38aa0c53da5; 20.9 billion parameters; MXFP4 quantisation) served by Ollama 0.40.5 with a 16,384-token context window on one workstation with an NVIDIA GeForce RTX 4060 Laptop GPU (8 GB). Every request used temperature 0, a per-question seed identical for every strategy, low reasoning effort, JSON output and a 1,024-token completion cap (`documentation/LOCAL_BACKEND.md`). A single grounding prompt is used for every answer call, and a strict parser accepts only integer paper identifiers present in the context; anything else is recorded as a failure, and an empty set is recorded as an abstention.

## Strategies
Context-management strategies (RQ1) operate on the same bounded graph candidate pool per question (at most 256 base nodes and 1,024 base edges): CM-B0 (raw order), CM-B1 (fixed top-5 papers with their parent paths), CM-01 (adapted from KG²RAG [@zhu2025kg2rag]; graph-native provenance units, one-hop expansion and maximum spanning trees, reranked with a BGE cross-encoder), CM-02 (adapted from G-Retriever [@he2024gretriever]; a prize-collecting Steiner tree solved with pcst_fast 1.0.10) and CM-03 (adapted from QAFD-RAG [@zhou2026qafd]; query-aware local flow diffusion from model-extracted keywords). Fusion strategies (RQ2) receive the byte-identical cached evidence bundle of each question: CF-B0 (raw concatenation), CF-B1 (labelled TEXT, GRAPH and STRUCTURED sections of 8,000 characters), CF-01 (adapted from KAG [@liang2024kag]; deterministic entity alignment), CF-02 (adapted from SAG [@wu2026sag]; a model-based selector over structural candidates) and CF-03 (adapted from MegaRAG [@hsiao2025megarag]; per-source reasoning followed by a grounded fusion call). Retrieval-control policies (RQ3) share the unchanged retrievers: AR-B0 (query all three sources), AR-B1 (frozen keyword cue table), AR-01 (adapted from Adaptive-RAG [@jeong2024adaptive]; a t5-base route classifier trained on 7,302 training questions and selected on 747 development questions), AR-02 (adapted from CRAG [@yan2024crag]; a MiniLM cross-encoder with Platt scaling fitted on 7,498 labelled development items and thresholds chosen on 2,235 development states) and AR-03 (adapted from AGENT-G [@agentg2025]; an agent with validator and commentor). The integrated pipeline INT-1 (RQ4) chains AR-B1, CM-B1 and CF-B1, selected by rules fixed before the RQ2 and RQ3 records were analysed. [[tab:settings]] lists the frozen settings.

@table settings | Frozen settings of the shared components and of each strategy. | 1.25,5.02
| Component | Setting |
|---|---|
| Language model | gpt-oss:20b via Ollama 0.40.5; temperature 0; per-question seed; low reasoning effort; JSON output; 1,024-token cap per call; 16,384-token window |
| Embeddings | all-MiniLM-L6-v2 exported to ONNX; 384 dimensions; 256 tokens; mean pooling; L2 normalisation |
| Retrieval | top 5 per source; B2: 3 seeds, depth 2, caps 2,000 nodes / 20,000 edges / 128 per node; DuckDB read-only |
| Context | 24,000 characters; 8,000 per section |
| CM-01 | 10 seeds; 1 hop; Kruskal maximum spanning trees; bge-reranker-large |
| CM-02 | node prizes 3-2-1; edge prizes 5 to 1; $c_e=0.5$; pcst_fast 1.0.10 |
| CM-03 | 20 seeds; mass 10; sink 1; $ε=0.05$; at most $10^6$ pushes; $τ=0.01$ |
| CF-02 | at most 5 structural items; 10 items in total; one schema repair |
| AR-01 | t5-base; AdamW, learning rate $3×10^(−5)$; best epoch 7 of at most 10 |
| AR-02 | ms-marco-MiniLM-L-6-v2; Platt $a=0.376$, $b=0.102$; thresholds $L=0.40$, $U=0.75$; at most 2 rounds |
| AR-03 | at most 4 iterations; agent, answer, validator and commentor calls |
| Statistics | 10,000 family-bootstrap resamples (seed 42); exact sign-flip test; Holm correction |

## Execution protocol
Before a study ran, its execution plan recorded the SHA-256 of every code file the study imports, every configuration, prompt and input file, every model artefact and the exact list of questions and methods; the runner refuses to start or resume if any hash differs ([[fig:execution]]). Every model call goes through a client that identifies it by the SHA-256 of its full request payload; the first time, the request is sent and the response, token usage and timing are stored durably, and an identical payload is answered from the store byte for byte. Calls were made question by question for all methods (question-major order), after which the unchanged evaluation runner replayed each method with a store-only client that stops on any request that differs from the stored one. The runner writes one record per question and method atomically; failures are recorded and never silently retried, and a cooling guard pauses requests while the graphics processor is at or above 80 °C until it falls below 70 °C, without counting the pause as latency. At every checkpoint a preservation audit re-hashed the 695 frozen payload files (7.17 GB). The studies were run in the order RQ1, RQ3, RQ2, RQ4 with `scripts/run_rq1_repair.py`, `run_phase9.py`, `run_rq2_canonical.py` and `run_rq4.py`, and the analysis files were written by the frozen report scripts.

@fig execution | d_execution.png | The execution protocol: freeze, check, call once per request in question-major order, store every response, replay with the unchanged runner, then analyse with a frozen script. | 4.6

## Metrics and statistics
For a returned set $A$ and a gold set $G$,

@eq prf | P=|A∩G|/|A|,  R=|A∩G|/|G|,  F_1=2PR/(P+R)

with an empty prediction for an empty gold set scoring 1 and an empty prediction for a non-empty gold set scoring 0; exact match is $𝟙[A=G]$. Gold coverage is the share of correct papers present in the context $c(q)$, and for retrieval control, with $S$ the queried and $R$ the required sources,

@eq coverage | "GC"(q)=|G(q)∩"IDs"(c(q))|/|G(q)|,  "SF"_1=(2|S∩R|)/(|S|+|R|)

The records also hold the mean reciprocal rank of the first correct paper in the context order, stopping accuracy, tokens, model and retrieval calls and the intrinsic latency $L=t_"ret"+t_"LLM"+t_"loc"$. For a pair of methods, the per-question differences are summed per family; 95% intervals come from a family bootstrap [@cameron2008] with 10,000 resamples (seed 42), and two-sided p-values from an exact sign-flip test over all $2^F$ sign patterns of the $F$ family sums $S_f$ [@good2005],

@eq signflip | p=〖1/2^F〗 ∑_(σ∈{±1}^F)▒𝟙[T(σ)≥T(𝟏)],  T(σ)=|〖∑_(f=1)^F▒〖σ_f S_f〗〗|

and the pre-specified pairs of each metric are adjusted with Holm's method [@holm1979]. Pareto sets and rank-based orderings over the frozen axes of each study are computed by the frozen analysis scripts and exported to the bundle by `scripts/build_showcase_bundle.py`.

# Limitations
The cohorts are small (24 to 32 questions per study, 8 to 14 independent families), and the questions are validation questions worded from templates; the official test and human-test splits were not used. The human-review package of 3,390 items was prepared, but no review decisions have been recorded. The source corpus lacks attributes for 22,049 papers, which are kept as NULL. All model responses come from one language model at one configuration, and the strategies are adaptations of published methods to a common interface, not reproductions. The RQ3 run records carry the label `openai/gpt-oss-120b` in the field `model_ids` because of a hard-coded default in the run script; the responses were produced by gpt-oss:20b, as recorded in the execution plan and in every stored request, and the field is not used by any analysis. The RQ1 execution plan no longer matches the current hash of one dispatch module, which later gained a uniform completion cap that RQ1 already used. The built views (about 9 GB) and the trained AR-01 and AR-02 models must be rebuilt with the provided scripts. A recorded timing asymmetry slightly favours CM-02 and CM-03 in latency, because their query-specific scores were staged offline.

# Ethics statement
The authors have read and follow the ethical requirements for publication in Data in Brief and confirm that the current work does not involve human subjects, animal experiments, or any data collected from social media platforms. The source corpus (STaRK-MAG) is publicly available under the CC-BY-4.0 licence recorded on its dataset card.

# CRediT author statement
**Aaditya Bhure:** Conceptualization, Methodology, Software, Data curation, Investigation, Formal analysis, Validation, Visualization, Writing – original draft. **Srushti Kale:** Investigation, Methodology, Validation, Writing – review & editing. **Gauri Gulhane:** Investigation, Methodology, Formal analysis, Visualization, Writing – review & editing. **Bhupesh Kumar Dewangan:** Conceptualization, Methodology, Supervision, Writing – review & editing.

# Acknowledgements
Open access funding was provided by Symbiosis International (Deemed University), Pune, India.

# Declaration of competing interests
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# References
dataset | A. Bhure, S. Kale, G. Gulhane, B.K. Dewangan, Code, verified questions and replay-verified run records for a controlled multi-modal GraphRAG evaluation, Zenodo, 2026. [[TODO: https://doi.org/10.5281/zenodo.XXXXXXX]]
wu2024stark | S. Wu et al., STaRK: benchmarking LLM retrieval on textual and relational knowledge bases, in: Advances in Neural Information Processing Systems 37, Datasets and Benchmarks Track, 2024.
wang2020mag | K. Wang et al., Microsoft Academic Graph: when experts are not enough, Quant. Sci. Stud. 1 (2020) 396–413.
he2024gretriever | X. He et al., G-Retriever: retrieval-augmented generation for textual graph understanding and question answering, in: Advances in Neural Information Processing Systems 37, 2024.
zhu2025kg2rag | X. Zhu, Y. Xie, Y. Liu, Y. Li, W. Hu, Knowledge graph-guided retrieval augmented generation, preprint (2025). https://arxiv.org/abs/2502.06864
zhou2026qafd | Z. Zhou et al., Query-aware flow diffusion for graph-based RAG with retrieval guarantees, in: Proc. International Conference on Learning Representations, 2026.
liang2024kag | L. Liang et al., KAG: boosting LLMs in professional domains via knowledge augmented generation, preprint (2024). https://arxiv.org/abs/2409.13731
wu2026sag | Y. Wu et al., SAG: SQL-retrieval augmented generation with query-time dynamic hyperedges, preprint (2026). https://arxiv.org/abs/2606.15971
hsiao2025megarag | C.-H. Hsiao, Y.-C. Wang, T.-S. Lin, Y.-R. Yeh, C.-S. Chen, MegaRAG: multimodal knowledge graph-based retrieval augmented generation, preprint (2025). https://arxiv.org/abs/2512.20626
jeong2024adaptive | S. Jeong, J. Baek, S. Cho, S.J. Hwang, J.C. Park, Adaptive-RAG: learning to adapt retrieval-augmented large language models through question complexity, in: Proc. 2024 Conference of the North American Chapter of the Association for Computational Linguistics, 2024.
yan2024crag | S.-Q. Yan, J.-C. Gu, Y. Zhu, Z.-H. Ling, Corrective retrieval augmented generation, preprint (2024). https://arxiv.org/abs/2401.15884
agentg2025 | Anonymous, AGENT-G: an agentic framework for graph retrieval augmented generation, submitted to International Conference on Learning Representations, 2024. https://openreview.net/forum?id=g2C947jjjQ
lewis2020 | P. Lewis et al., Retrieval-augmented generation for knowledge-intensive NLP tasks, in: Advances in Neural Information Processing Systems 33, 2020, pp. 9459–9474.
wang2020minilm | W. Wang et al., MiniLM: deep self-attention distillation for task-agnostic compression of pre-trained transformers, in: Advances in Neural Information Processing Systems 33, 2020.
johnson2021faiss | J. Johnson, M. Douze, H. Jégou, Billion-scale similarity search with GPUs, IEEE Trans. Big Data 7 (2021) 535–547.
raasveldt2019duckdb | M. Raasveldt, H. Mühleisen, DuckDB: an embeddable analytical database, in: Proc. 2019 International Conference on Management of Data, 2019, pp. 1981–1984.
openai2025gptoss | OpenAI, gpt-oss-120b & gpt-oss-20b model card, preprint (2025). https://arxiv.org/abs/2508.10925
cameron2008 | A.C. Cameron, J.B. Gelbach, D.L. Miller, Bootstrap-based improvements for inference with clustered errors, Rev. Econ. Stat. 90 (2008) 414–427.
good2005 | P. Good, Permutation, Parametric, and Bootstrap Tests of Hypotheses, 3rd ed., Springer, New York, 2005.
holm1979 | S. Holm, A simple sequentially rejective multiple test procedure, Scand. J. Stat. 6 (1979) 65–70.
