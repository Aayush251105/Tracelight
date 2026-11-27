# Library System – SRS ↔ Code Traceability Test Dataset

This dataset is a small codebase plus an SRS that describes it, with a gold-standard mapping between them. It is used to evaluate the traceability pipeline's retrieval, requirement→code mapping and verification.

## Contents
| Path | What it is |
|---|---|
| `codebase/library_system/` | A Python package with no docstrings on any class or function. Run it with `cd codebase && python -m library_system.main`. |
| `srs/SRS_Library_Management_System.{md,docx,pdf}` | The requirements spec, **v1.1**: 36 functional and 3 non-functional requirements. It describes behaviour only and never names files, classes or functions. The `.md` is the source; the `.docx` mirrors it and the `.pdf` is exported from the `.docx`. |
| `gold_standard/gold_standard_mapping.json` | **Gold standard, format v2.** The single source of truth. |
| `gold_standard/gold_standard_mapping.csv` | A flat view, generated from the JSON by `verify_mapping.py --export-csv`. Don't edit it by hand. |
| `gold_standard/verify_mapping.py` | Checks the gold against the code and the SRS. |
| `gold_standard/GOLD_FORMAT_v2.md` | The format specification. |
| `gold_standard/archive_v1/` | The original v1 gold (path + symbol + line entries) and its verifier, kept for reference. |

## Code layout
```
library_system/
├── main.py
├── models/            book.py, member.py, loan.py
└── services/          catalog.py, lending.py, fines.py
    └── reports/       inventory_report.py, member_report.py
```
When DocAgent is run with repo root `codebase/`, it finds **41 components**: 5 classes, 27 methods and 9 functions. It also finds 58 typed relationships. Component IDs start with `library_system.`.

## What the gold covers
| Requirement status | Count | Requirements |
|---|---|---|
| `implemented` | 30 | FR-001 – FR-030 |
| `partial` | 3 | FR-034 (renewal ignores unpaid fines), FR-035 (no payment history), FR-036 (search ignores ISBN) |
| `not_implemented` | 3 | FR-031 (email reminders), FR-032 (search by year), FR-033 (member deactivation) |
| `cross_cutting` | 3 | NFR-001 – NFR-003 |

- **Links:** 67 requirement→component links, 38 `primary` and 29 `supporting`. Each carries 20 block and 10 constant evidence ranges between them, wherever the behaviour sits in specific lines.
- **Claims:** 92 atomic claims with verdicts: 85 `supported`, 2 `not_supported`, 5 `not_implemented`.
- **Distractors:** some requirements list components that look relevant but aren't, to be counted as hard negatives.
- **How partial requirements were built:** FR-031 to FR-036 were added in SRS v1.1 **without changing the code**. Each partial requirement is an SRS statement that the existing code only half satisfies.

## Verifying
```
python gold_standard/verify_mapping.py                         # all checks
python gold_standard/verify_mapping.py --docagent ../DocAgent  # also compare with DocAgent's parser (use DocAgent's venv)
python gold_standard/verify_mapping.py --export-csv            # regenerate the CSV
```
The verifier checks:
- every component ID, type and line range against the code (and DocAgent, if given);
- anchor texts;
- that blocks lie inside their component, and that each constant is used by its component;
- consistency between status, links and claims;
- that each requirement's text matches the SRS verbatim;
- that every component is linked to at least one requirement;
- that the codebase is still docstring-free.

## Notes for evaluation
- Line numbers refer to the original, docstring-free code. DocAgent inserts docstrings, which shifts lines, so score against the original code or re-anchor using `component_id` + `anchor_text`.
- The mapping is many-to-many. For example, `LendingService.return_book` is primary for FR-019 and FR-023 and supporting for FR-008.
- NFR-003 is mostly met. The gold notes one gap: an unknown member or loan ID raises a bare `KeyError`.
