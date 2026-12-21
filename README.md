# Rapidflare product advisor

A PDF-to-Excel catalog and a ChatGPT Project advisor for sales engineers. The Python ingestion pipeline is deterministic and makes no LLM or network calls. The advisor uses the generated workbook as its evidence.

## Run

Use Python 3.10 or later. From this repository root

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/ingest.py --input /path/to/datasheets --output catalog/catalog.xlsx
DATASHEETS=/path/to/datasheets python -m unittest discover -s tests -v
```

The supplied PDFs are not included in this package. Use the original 20 PDFs for the full rebuild check. The included Excel can be queried immediately

```bash
python src/agent.py "What is the AIB-MN33-S1 operating temperature?"
python src/agent.py "Which products have PoE, CAN and work at -20 °C or lower?"
```

The CLI is a limited, deterministic reference planner. The interactive LLM advisor runs in the [PDF-only ChatGPT Project](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project). ChatGPT access and usage limits apply. For a fresh project, upload catalog/catalog.xlsx and paste docs/chatgpt_project_instructions.md into Project instructions. Use project-only memory where available. Project access depends on the sharing settings of the ChatGPT workspace.

## Workflow

```text
Supplied PDFs
    |
    v
Python layout extraction and normalization
    |
    v
PDF page validation -> Excel Catalog / Facts / Provenance
    |
    v
ChatGPT Project instructions + workbook
    |
    v
Customer question -> filtered, cited answer
```

## Catalog design

Catalog has one row per product and typed numeric fields with units. Facts keeps original table wording and overviews. Provenance records the PDF, page, source attribute and transformation for every populated Catalog cell. The build fails on missing, duplicate or invalid page references. Values are extracted in one run without workbook edits.

Lifecycle is an Active/EOL status. Available until stores the stated lifecycle commitment separately. M.2 presence and count are separate. PoE can be Yes or Optional, and a blank count means not stated. Power and voltage bounds enable numeric filters. Overview preserves qualifiers and listed prices. Manufacturer and product class inferences are labeled in Provenance. No external performance supplement is included.

## Review and limits

See [catalog review](docs/catalog_review.md) and [Sales Demo Pack](docs/demo_pack.md). The supplied PDFs sometimes omit performance basis, lifecycle status or optional configuration details. The source table and overview can differ, as with reComputer J2012 PoE. The catalog preserves both in Facts and marks the option in Catalog.

The parser expects the supplied text-based three-column layout and a first-page overview. It rejects malformed table rows. Scans, multi-column pages, merged cells and new layouts need adapters or human review. An LLM could propose mappings for unfamiliar layouts or summarize ambiguous prose, with source-page review before acceptance. No LLM is used in ingestion.

The workbook provides document specifications, not current prices, stock, measured benchmarks or guaranteed installation performance. GPT instructions guide behavior and cannot enforce a hard browsing or image restriction. Check citations during the demo.

## Deliverables

- [Excel catalog](catalog/catalog.xlsx)
- [Sales Demo Pack](docs/demo_pack.md) and [PDF](docs/demo_pack.pdf)
- [Five reference answers](docs/demo_answers.md)
- [GPT test notes](docs/chatgpt_test_results.md)
- [Project instructions](docs/chatgpt_project_instructions.md)

Regenerate the pack and reference answers with `python src/make_pack.py`.

## Product-specific rules and scaling

The extractor includes targeted normalizations for IGX Orin 700, Jetson AGX Thor T5000, IGX Thor Developer Kit Mini, reComputer Industrial J2012 and NRU-120S. These address the supplied PDFs and can fail silently or become stale on revised datasheets. They are visible in `src/ingest.py` and should be reviewed when sources change. See the catalog review for a migration plan.
