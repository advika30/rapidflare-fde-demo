# Rapidflare Product Advisor

Sales engineers often need to answer questions across many electronics datasheets. This demo turns the supplied PDFs into a searchable Excel catalog and uses a ChatGPT Project to answer questions with PDF and page references.

The Python ingestion step runs without an LLM or network calls. The interactive advisor uses the generated workbook. A small command-line reference tool is also included for repeatable local checks.

**[Download the Excel catalog (.xlsx)](https://github.com/advika30/rapidflare-fde-demo/raw/refs/heads/main/catalog/catalog.xlsx)** · Private GitHub repository access required.

For a portable, offline Sales brief, download [docs/demo_pack.html](docs/demo_pack.html) and open it in a browser. Its Excel download and run guide work locally. The [PDF](docs/demo_pack.pdf) also contains the workbook and README in its attachments panel. GitHub links require access to this private repository.

## 1. Follow the workflow

The flow starts with supplier documents. Python extracts and checks the data before it enters the catalog. A sales question then guides the advisor toward a cited answer or an explicit information gap.

```mermaid
flowchart TD
    A["Supplier datasheets<br/>PDF files"] --> B["Python ingestion<br/>Extract and normalize"]
    B --> C{"Check source references<br/>PDF and page"}
    C -->|Valid| D["Excel catalog<br/>Catalog · Facts · Provenance"]
    C -->|Invalid| E["Build stops<br/>Review source or extraction rule"]
    E -.->|Correct and rerun| B
    D --> F["GPT product advisor<br/>Reason over the catalog"]
    G["Sales or customer question"] --> F
    F --> H{"Choose response type"}
    H --> I["Lookup"]
    H --> J["Compare"]
    H --> K["Filter or recommend"]
    H --> L["Identify missing information"]
    I --> M["Answer with PDF and page references<br/>Flag gaps and qualifications"]
    J --> M
    K --> M
    L --> M

    classDef source fill:#e8f0fe,stroke:#4285db,color:#17365d
    classDef process fill:#e0f2ef,stroke:#087e78,color:#174a45
    classDef data fill:#fff2d6,stroke:#c28b24,color:#614400
    classDef warning fill:#fce8e6,stroke:#d76a60,color:#812b27
    classDef output fill:#e8e5fa,stroke:#7864bd,color:#34266b
    class A,G source
    class B,C,F,H process
    class D data
    class E warning
    class I,J,K,L,M output
```

The workbook is the handoff between ingestion and the advisor. The reference CLI uses the same workbook and a limited deterministic question parser.

## 2. Run it

### Explore the included catalog

Install Python 3.10 or later. From the repository root, create an environment and install the dependencies. These commands use macOS or Linux shell syntax.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/agent.py "What is the AIB-MN33-S1 operating temperature?"
python src/agent.py "Which products have PoE, CAN and work at -20 °C or lower?"
```

The included [Download Excel catalog (.xlsx)](https://github.com/advika30/rapidflare-fde-demo/raw/refs/heads/main/catalog/catalog.xlsx) can be queried immediately. The CLI handles a limited set of demo questions and runs locally without an API key.

### Rebuild from the source PDFs

Place the original 20 PDFs in one directory. They are not bundled in this repository. Replace the example path with that directory.

```bash
python src/ingest.py --input /path/to/datasheets --output catalog/catalog.xlsx
DATASHEETS=/path/to/datasheets python -m unittest discover -s tests -v
```

The build writes the workbook in one run. It stops if extraction or provenance validation fails. The tests compare a fresh rebuild with the included workbook when `DATASHEETS` is set.

### Try the interactive advisor

Open the [ChatGPT Project](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project) if your account has access. Ask a question from [the Sales Demo Pack](docs/demo_pack.pdf). ChatGPT access and usage limits apply.

To reproduce it in another account, create a project, upload `catalog/catalog.xlsx` and paste [the advisor instructions](docs/chatgpt_project_instructions.md) into Project instructions. Use project-only memory where available. Check the answer's PDF and page references against the Provenance sheet. See [setup notes](docs/chatgpt_project_setup.md) for details.

## 3. Understand the catalog

The workbook has three sheets with different jobs.

| Sheet | What it contains | Why it helps |
|---|---|---|
| **Catalog** | One row per product, with named fields and numeric values where possible | Sales can filter and compare products consistently. |
| **Facts** | Original extracted attributes and overview text, with their source pages | Reviewers can inspect wording and qualifiers behind a value. |
| **Provenance** | The source document, page, attribute and transformation for each populated Catalog cell | An answer can point back to the evidence and disclose an inference. |

Power and voltage bounds are numeric so a filter can use a threshold. Lifecycle status and availability commitments are separate. PoE can be optional, and slot presence is separate from slot count. A blank means the PDF did not state the value. It does not mean zero or no.

TOPS can describe different precisions and sparsity settings. The catalog preserves the stated basis, and the advisor is instructed to avoid direct rankings across incompatible or unstated bases. FP4 TFLOPS remains a separate metric.

## 4. Where extraction falls short

The extractor uses text positions and headings from the supplied PDFs. It expects a first-page title and overview, a `Specifications` section and a three-column table headed `Spec type`, `Attribute` and `Value`.

Scanned PDFs may have no extractable text. Multi-column pages, merged cells, changed headings and different wrapping can move values into the wrong field or stop the build. A valid page reference alone cannot prove that a value was interpreted correctly.

An LLM could help propose field mappings for unfamiliar layouts or interpret ambiguous overview text. A reviewer could check each proposal against its source page before adding a deterministic extraction rule. The current ingestion pipeline makes no LLM calls.

## 5. What the catalog review revealed

- **Optional features** reComputer Industrial J2012 says PoE Yes in its table and PoE opt in its overview. Catalog records Optional and Facts retains both statements.
- **Lifecycle wording** IGX Orin 700 states a lifecycle until 2033 without an Active/EOL status. The commitment is stored in Available until.
- **Performance context** AGX Orin 64GB states 275 INT8 TOPS sparse. T4000 lists 600 TOPS with its basis unstated. Those figures cannot be ranked directly.
- **Product-specific rules** The extractor has targeted rules for IGX Orin 700, Jetson AGX Thor T5000, IGX Thor Developer Kit Mini, reComputer Industrial J2012 and NRU-120S. Revised datasheets can make these rules stale.

At scale, I would replace named-product exceptions with versioned rules backed by explicit source text, add layout-specific tests and route conflicts for review. I would store performance in a separate table with metric, value, unit, precision, sparsity, mode and source page. This would support multiple modes and comparisons with compatible definitions.

See the [full catalog review](docs/catalog_review.md) for the findings and scaling plan. The [GPT validation notes](docs/chatgpt_test_results.md) record a test where the interface showed web searches despite the catalog-only instruction. Check citations and source use during demos.

## 6. Explore the deliverables

- [Sales Demo Pack](docs/demo_pack.pdf) with five use cases, questions and answers
- [Local reference answers](docs/demo_answers.md)
- [Project instructions](docs/chatgpt_project_instructions.md)
- [Ingestion code](src/ingest.py) and [reference advisor](src/agent.py)

Regenerate the Demo Pack PDF and reference answers with `python src/make_pack.py`.
