# NVIDIA Marketplace
## Sales demo brief

Turn technical requirements into a defensible shortlist. This briefing shows how a sales engineer can find specifications, compare options and surface the questions that still need a human answer.

[Interactive advisor](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project) · [Excel catalog](https://github.com/advika30/rapidflare-fde-demo/blob/main/catalog/catalog.xlsx) · [Run guide](https://github.com/advika30/rapidflare-fde-demo/blob/main/README.md)

### Use cases

- **Lookup** — Confirm a device specification and its operating conditions during a customer call.
- **Comparison** — Compare compute options while keeping performance definitions visible.
- **Filtering** — Narrow a fleet shortlist by interfaces and environmental limits.
- **Recommendation** — Find a candidate for a deployment and identify integration checks.
- **Missing information** — Recognize gaps and route commercial questions to Sales.

<!-- pagebreak -->

# 01 / Find and compare
### Lookup
**What is the AIB-MN33-S1 operating temperature?**

> -25 to +80 °C, depending on power mode. Source: Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.

### Comparison
**Compare AGX Orin 64GB vs T4000.**

> AGX Orin 64GB lists 275 INT8 TOPS (sparse), 64 GB LPDDR5 and 204.8 GB/s. T4000 lists 600 TOPS with basis not stated, 1,200 FP4 TFLOPS and 64 GB memory. The TOPS values cannot be ranked directly. Sources: NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1; NVIDIA_Jetson_T4000_datasheet.pdf, p. 1.

<!-- pagebreak -->

# 02 / Shortlist and recommend
### Filtering
**Which products have PoE, CAN and work at -20 °C or lower?**

> Five candidates meet the minimum-temperature threshold. Optional PoE is included and marked.

- Blox MX1010-1 — -25 °C, PoE and CAN. Lifecycle not stated. AI_Blox_Blox_MX1010_1_datasheet.pdf, p. 1.
- AIB-MN33-S1 — -25 °C, PoE and CAN, Active. Temperature depends on power mode. Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.
- NRU-120S — -25 °C, PoE and CAN, EOL. Temperature depends on power mode and peripherals. Neousys_NRU_120S_datasheet.pdf, pp. 1–2.
- reComputer Industrial J2012 — -20 °C, optional PoE and CAN, EOL. Requires airflow. Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, pp. 1–2.
- EAC-2100 — -20 °C, PoE and CAN, Active. Temperature depends on power mode. Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

<!-- pagebreak -->

# 03 / Recommend and qualify
### Recommendation
**Recommend a fanless system for railway cameras.**

> Vecow EAC-2100 lists fanless cooling, four GMSL inputs, two PoE ports and a railway application. Confirm camera compatibility, power budget and installation conditions. Source: Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

### Missing information
**What are the EAC-2100 price and lead time?**

> Both are not stated in the catalog. Request a current quote and lead time from Sales. Product reference: Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

<!-- pagebreak -->

# 04 / Prepare for the call
### Assumptions
The supplied PDFs define the scope. Blank means not stated. EOL products remain visible and are flagged. Optional features require configuration confirmation. Specifications and lifecycle commitments do not establish current stock. Performance depends on precision, sparsity and mode. Check original pages before engineering sign-off.

### Questions for Sales
- Which requirements are mandatory for railway camera deployments?
- Should EOL products be excluded from default shortlists?
- Who owns current pricing, lead times and supplier updates?
- Which camera configurations and qualification checks should be validated?

### Explore the catalog
[Open the interactive advisor](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project) · [Download the Excel catalog](https://github.com/advika30/rapidflare-fde-demo/blob/main/catalog/catalog.xlsx) · [Read the run guide](https://github.com/advika30/rapidflare-fde-demo/blob/main/README.md)
