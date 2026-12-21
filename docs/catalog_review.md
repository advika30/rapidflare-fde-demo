# Catalog review

The one-run build reads 20 supplied PDFs and validates that each populated Catalog cell has a unique source PDF and a page within that document. Provenance records the source attribute and transformation. A second build is compared sheet by sheet in the test suite.

## Reviewed normalizations

- IGX Orin 700 has no stated Active/EOL status. Its 10-year lifecycle until 2033 is stored in Available until. Its dual 100 Gb/s ConnectX-7 description is normalized to 2x 100GbE.
- Jetson AGX Thor T5000 lists PCIe Gen5. Blox lists an M.2 slot without a count. IGX Thor Developer Kit Mini lists Wi-Fi 6E, with Bluetooth unspecified.
- reComputer Industrial J2012 lists PoE Yes in the table and PoE opt in the overview. Catalog records Optional. Facts retains both statements.
- Overview retains the supplied text for every product. Listed prices are document prices. The source PDF for EAC-2100 was present in the input folder.
- TOPS bases remain blank when the PDF does not state them. AGX Orin 64GB lists 275 INT8 TOPS sparse; T4000 lists 600 TOPS with basis not stated. Its 1,200 FP4 TFLOPS is a separate metric.

## Limits

The extractor is tailored to the supplied layout. Classification and manufacturer inference are marked in Provenance. Page validation confirms the reference exists, not that every semantic inference is correct. Review new layouts and contradictory source text before relying on the output. No current price, inventory, measured performance or independent hardware validation is included.

## What I would change at scale

Replace named-product exceptions with versioned, field-level extraction rules that match explicit evidence and record the matching text and page. Add regression fixtures for each layout and a review queue for conflicts or missing evidence. Track source hashes and compare revisions before publishing changes.

Store performance as a separate table with product, metric, value, unit, precision, sparsity, mode and source page. Keep unstated bases unknown. Only rank records with compatible definitions. This also handles multiple performance modes without adding a new column for each one.

At larger volume, route unfamiliar layouts to a human-reviewed adapter queue. Measure field accuracy against a labeled sample, review exceptions, and publish only after provenance and regression checks pass. The current pipeline stays deterministic and uses no LLM calls.
