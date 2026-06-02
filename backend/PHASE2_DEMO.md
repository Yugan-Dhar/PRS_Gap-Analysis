# Phase 2 Demo: PRS Ingestion and Repository Generation

This note is a supervisor-ready walkthrough of the Phase 2 work completed so far, with actual outputs captured from the current codebase.

## 1. Validation Run

Command used:

```powershell
python -m pytest backend/tests/extraction/test_cleaner.py backend/tests/parsing/test_prs_parser.py backend/tests/parsing/test_prs_pipeline.py -q
```

Actual result:

```text
......................                                                   [100%]
22 passed in 1.64s
```

What this proves:

- Extraction cleaning behavior is working.
- PRS parsing behavior is working.
- End-to-end markdown -> cleaning -> parsing -> JSON serialization is working.

## 2. Repository Build Run

Command used:

```powershell
python backend\scripts\build_prs_repository.py backend\tests\fixtures\prs_sample.md --output-dir backend\data\documents\prs_demo --document-name "Sample PRS Document" --document-id PRS-DEMO
```

Actual result:

```json
{
  "output_dir": "backend\\data\\documents\\prs_demo",
  "statistics": {
    "document_name": "Sample PRS Document",
    "document_id": "PRS-DEMO",
    "section_count": 4,
    "clause_count": 6,
    "total_items": 10
  }
}
```

What this proves:

- The pipeline can build repository artifacts from markdown input.
- The builder validates IDs, section references, empty clauses, and page consistency before writing output.
- The sample PRS produced 4 sections and 6 clauses.

## 3. Generated Artifacts

Fresh demo artifacts are available here:

- [statistics.json](/C:/Users/yugan.dhar/OneDrive%20-%20Incedo%20Technology%20Solutions%20Ltd/Documents/PRS%20Frontend/backend/data/documents/prs_demo/statistics.json)
- [sections.json](/C:/Users/yugan.dhar/OneDrive%20-%20Incedo%20Technology%20Solutions%20Ltd/Documents/PRS%20Frontend/backend/data/documents/prs_demo/sections.json)
- [clauses.json](/C:/Users/yugan.dhar/OneDrive%20-%20Incedo%20Technology%20Solutions%20Ltd/Documents/PRS%20Frontend/backend/data/documents/prs_demo/clauses.json)

Example section output:

```json
{
  "id": "PRS-DEMO-section-2",
  "title": "Chapter 1: Access Control",
  "heading_level": 1,
  "page_start": null,
  "page_end": null,
  "order": 1
}
```

Example clause output:

```json
{
  "id": "PRS-DEMO-clause-2-1",
  "section_id": "PRS-DEMO-section-2",
  "title": "Section 1.1: Authentication",
  "body": "Users shall be authenticated using multi-factor authentication. At least two factors must be used. Sessions shall timeout after 30 minutes of inactivity.",
  "page_start": null,
  "page_end": null,
  "order": 0
}
```

What this demonstrates:

- Headings are converted into structured sections and clauses.
- Clause content is preserved as a context block rather than being split sentence-by-sentence.
- The repository output is immediately machine-readable JSON.

## 4. Suggested Demo Script

You can present Phase 2 in this order:

1. "We built the ingestion path from extracted PRS markdown into structured repository JSON."
2. "The cleaner removes extraction noise while preserving requirement text and paragraph structure."
3. "The PRS parser converts section headings into hierarchy and keeps multi-sentence requirement blocks intact."
4. "The repository builder validates the parsed output and persists sections, clauses, and statistics."
5. "On the sample PRS, the system generated 4 sections and 6 clauses, and the Phase 2 tests passed end to end."

## 5. Transition to Phase 3

Clean repository outputs from Phase 2 now give us the right foundation for:

- embedding generation for sections and clauses
- retrieval and reranking
- explainable evidence mapping in later phases
