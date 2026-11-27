# Gold-standard mapping format v2

This is the format the traceability pipeline will score itself against. It extends v1 (`gold_standard_mapping.json`) and keeps v1's strong points: many-to-many links, 1-based inclusive line ranges, `anchor_text` for detecting drift, and a verifier script.

## Why v1 needs changing

| Problem in v1 | Effect on evaluation |
|---|---|
| Entries identify code by `path` + `symbol` (`Catalog.add_book`). The pipeline identifies code by DocAgent `component_id`, a dotted module path relative to the DocAgent repo root. That ID changes with the root: `library_system.services.catalog.Catalog.add_book` vs `services.catalog.Catalog.add_book`. | Gold entries cannot be joined to pipeline output without guessing the root. |
| 12 of 53 entries are `constant` (7) or `block` (5). DocAgent produces only classes, functions and methods, so retrieval can never return these. FR-003, FR-017, FR-018 and FR-023 have **no** class, function or method entry at all. | Recall is unfairly penalised, and those four requirements look unmappable. |
| All links are flat. For FR-016, `LendingService.checkout` (does the work) and `LendingService.__init__` / class `LendingService` (context) are equally "correct". | Recall@k and MRR can't tell the right answer from merely related code. |
| Only positive links, and every requirement is fully implemented. | The verifier's `partially_supported`, `not_supported_by_candidate` and `not_found` verdicts can't be tested. |
| No requirement text. | If the SRS Agent assigns a different ID, there is nothing to match the requirement on. |
| CSV and JSON duplicate each other. | They can drift apart. |

## The v2 schema

**JSON is the single source of truth.** The CSV is a flat view generated with `verify_mapping.py --export-csv`.

```jsonc
{
  "schema_version": "2.0",
  "dataset": "library_system",
  "code_root": "codebase",                 // DocAgent repo root; every component_id and path is relative to it
  "srs_file": "srs/SRS_Library_Management_System.docx",
  "srs_version": "1.1",
  "line_numbering": "1-based, inclusive, original code before any docstring insertion",

  "requirements": [
    {
      "requirement_id": "FR-018",          // exactly as printed in the SRS
      "title": "One copy per title per member",
      "text": "The system shall refuse a checkout when the member already has an active loan for the same ISBN.",
      "type": "functional",                // functional | non-functional
      "status": "implemented",             // implemented | partial | not_implemented | cross_cutting

      "links": [                           // one entry per DocAgent component (class / function / method)
        {
          "component_id": "library_system.services.lending.LendingService.checkout",
          "component_type": "method",      // class | function | method   (never constant / block)
          "path": "library_system/services/lending.py",
          "start_line": 21,
          "end_line": 32,
          "anchor_text": "def checkout(self, member_id, isbn, start_date=None):",
          "relevance": "primary",          // primary | supporting   (definitions below)
          "evidence": [                    // the exact lines inside or used by this component that implement the requirement
            {
              "kind": "block",             // block | constant
              "path": "library_system/services/lending.py",
              "start_line": 26,
              "end_line": 27,
              "anchor_text": "if any(loan.book.isbn == isbn for loan in member.active_loans):"
            }
          ]
        }
      ],

      "claims": [                          // OPTIONAL but very valuable: atomic, checkable statements
        {
          "claim_id": "FR-018.1",
          "text": "Checkout is refused if the member already has an active loan for the same ISBN.",
          "verdict": "supported",          // supported | not_supported | not_implemented
          "evidence": [ { "path": "library_system/services/lending.py", "start_line": 26, "end_line": 27 } ]
        }
      ]
    }
  ]
}
```

### Field rules

**Links point only at DocAgent components.**
- A v1 `block` becomes an evidence entry under the method that contains it. FR-003 → `Catalog.add_book` with block 9–13.
- A v1 `constant` becomes an evidence entry under every component that **uses** it. `LOAN_PERIOD_DAYS` goes under `Loan.__init__` (line 13 uses it) and under `Loan.renew` (line 32 uses it) wherever the requirement concerns renewal.
- A constant with no user goes nowhere; record that in `notes`.
- Constant evidence also carries `"symbol"`, the constant's name, so the verifier can check that the component uses it.

**Optional requirement fields:**
- `"distractors": [component_id, ...]`: components that look relevant but don't implement the requirement. They must not also be linked.
- `"notes": "..."`: a free-text explanation, e.g. why a requirement is partial or what is missing.

**`verdict`** on a claim takes one of three values:
- **`supported`**: the cited lines do it.
- **`not_supported`**: code for this behaviour exists but doesn't satisfy the claim. Cite the lines that fall short, e.g. FR-036.2: `search` compares only title and author.
- **`not_implemented`**: no code anywhere attempts it. There is nothing to cite.

**`component_id`** is the module path relative to `code_root` (with `/` → `.` and `.py` removed), followed by `Class.method` or `function`. For example: `library_system.models.loan.Loan.__init__`. To check every ID, run DocAgent's parser on `code_root` and compare against its output (see verifier checks below).

**`relevance`** takes one of two values:
- **`primary`**: reading this component's own source is enough to confirm the requirement, or a stated part of it. Every requirement with `status` `implemented` or `partial` must have at least one primary link.
- **`supporting`**: needed context, but not where the behaviour lives. Examples: the class that contains the primary method, a constructor that sets up the state the primary method uses, or a callee the primary method relies on.

  Map a **class** only as `supporting`, unless the requirement is about the entity as a whole. FR-001 ("maintain a catalog") may make `Catalog` primary.

**`status`** takes one of four values:
- **`implemented`**: every part of the requirement is in the code.
- **`partial`**: some stated parts are missing or wrong. List the claims, and mark the failing ones `not_supported` or `not_implemented`.
- **`not_implemented`**: no code implements the requirement. Leave `links` empty.
- **`cross_cutting`**: real, but not attributable to specific components (NFR-001..003). Leave `links` empty.

**`claims`** split compound requirements into atomic checks:
- FR-002 has three rejection rules plus "all copies available".
- FR-012 has three tier limits.
- FR-030 has five demo steps.

Give each claim its own evidence lines. Claims are optional, but they are what Phase 4 (verification) is scored on. Aim to cover at least the compound requirements.

**`text`** is the requirement wording, copied verbatim from the SRS.

## Add negative and partial cases

Right now every functional requirement is fully implemented, so the pipeline can't be tested on misses. Add to the SRS (and gold) roughly:

| Kind | How | Example | Gold |
|---|---|---|---|
| Not implemented (2–3) | Add requirements with no code | "FR-031 The system shall email a reminder 2 days before a loan is due." | `status: not_implemented`, `links: []` |
| Partially implemented (2–3) | The SRS states something the code does differently | SRS says renewals are refused when the member has outstanding fines, but `Loan.renew` doesn't check fines | `status: partial`, the relevant link, and a claim with `verdict: not_supported` |
| Distractors (optional) | Note code that looks relevant but isn't | For FR-024 (total fines): `fines_summary` report vs `total_outstanding` | `"distractors": ["library_system.services.reports.member_report.fines_summary"]` on the requirement |

Partial cases must come from an SRS statement the code violates, not from breaking existing code. Otherwise the codebase stops matching the rest of the gold.

## Worked examples converted from v1

```json
{
  "requirement_id": "FR-017",
  "title": "Fixed 14-day loan period",
  "text": "The due date of a new loan shall be 14 days after its start date.",
  "type": "functional",
  "status": "implemented",
  "links": [
    {
      "component_id": "library_system.models.loan.Loan.__init__",
      "component_type": "method",
      "path": "library_system/models/loan.py", "start_line": 8, "end_line": 15,
      "anchor_text": "def __init__(self, loan_id, book, member, start_date=None):",
      "relevance": "primary",
      "evidence": [
        { "kind": "block", "path": "library_system/models/loan.py", "start_line": 13, "end_line": 13,
          "anchor_text": "self.due_date = self.start_date + timedelta(days=LOAN_PERIOD_DAYS)" },
        { "kind": "constant", "path": "library_system/models/loan.py", "start_line": 3, "end_line": 3,
          "anchor_text": "LOAN_PERIOD_DAYS = 14" }
      ]
    }
  ],
  "claims": [
    { "claim_id": "FR-017.1", "text": "Due date = start date + 14 days.", "verdict": "supported",
      "evidence": [ { "path": "library_system/models/loan.py", "start_line": 13, "end_line": 13 },
                    { "path": "library_system/models/loan.py", "start_line": 3, "end_line": 3 } ] }
  ]
}
```

```json
{
  "requirement_id": "FR-016",
  "title": "Check out a book to a member",
  "status": "implemented",
  "links": [
    { "component_id": "library_system.services.lending.LendingService.checkout", "relevance": "primary",   "...": "..." },
    { "component_id": "library_system.models.loan.Loan.__init__",               "relevance": "supporting", "...": "..." },
    { "component_id": "library_system.services.lending.LendingService.__init__", "relevance": "supporting", "...": "..." },
    { "component_id": "library_system.services.lending.LendingService",          "relevance": "supporting", "...": "..." },
    { "component_id": "library_system.models.loan.Loan",                         "relevance": "supporting", "...": "..." }
  ]
}
```

```json
{ "requirement_id": "NFR-002", "title": "In-memory storage, no persistence",
  "text": "The system shall keep all data in memory and shall not require a database or files.",
  "type": "non-functional", "status": "cross_cutting", "links": [] }
```

## Extra checks for `verify_mapping.py`

Keep the existing checks: file exists, line range valid, anchor matches, a statement spans exactly the range, and coverage. Add these:

1. **Every `component_id` exists.** Run DocAgent's `DependencyParser(code_root)` and confirm each ID is in its components, with the same `component_type`, `start_line` and `end_line`.
2. **Evidence is inside or used by its component.** A `block`'s line range lies inside the link's range. A `constant` is referenced (as an `ast.Name`) inside the link's range.
3. **Status agrees with links.** `implemented`/`partial` ⇒ at least one `primary` link. `not_implemented`/`cross_cutting` ⇒ no links.
4. **Claims are consistent.** Claim evidence lies inside some linked component's range, or is a constant evidence entry. `partial` ⇒ at least one claim not `supported`.
5. **Requirement text matches the SRS.** Each `text` appears in the SRS markdown, so the gold and SRS can't drift apart.
6. **Coverage moves to component level.** Every DocAgent component is linked to at least one requirement. Empty `__init__.py` files are already excluded.

## What the pipeline will measure with this

- **Retrieval (Phase 2):** Recall@k and MRR over `primary` links. Graded nDCG, with primary = 2 and supporting = 1.
- **Mapping (Phase 3):** precision and recall of proposed requirement→component links against all gold links, with distractors counted as hard negatives.
- **Verification (Phase 4):** agreement with each requirement's `status` and with claim verdicts. Every evidence reference the verifier cites must fall inside gold evidence ranges or linked component ranges.
