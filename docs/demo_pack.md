# NVIDIA Marketplace Sales Demo Pack

## Objective

Help Sales and applications engineers shortlist documented products, compare specifications and identify missing information.

[Interactive advisor](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project) · [Excel catalog](../catalog/catalog.xlsx) · [Run guide](../README.md)

<!-- pagebreak -->

## 1. Lookup

What is the AIB-MN33-S1 operating temperature?

The device range is -25 to +80 °C. It depends on power mode. Source: Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.

## 2. Compare

Compare AGX Orin 64GB vs T4000.

AGX Orin 64GB lists 275 INT8 TOPS (sparse), 64 GB LPDDR5 and 204.8 GB/s. T4000 lists 600 TOPS with basis not stated, 1,200 FP4 TFLOPS and 64 GB memory. These TOPS figures cannot be ranked directly. Sources: NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1; NVIDIA_Jetson_T4000_datasheet.pdf, p. 1.

<!-- pagebreak -->

## 3. Filter

Which products have PoE, CAN and work at -20 °C or lower?

Five documented candidates meet the minimum-temperature threshold. Optional PoE is included and identified.

- Blox MX1010-1 — -25 °C, PoE and CAN. Lifecycle not stated. AI_Blox_Blox_MX1010_1_datasheet.pdf, p. 1.
- AIB-MN33-S1 — -25 °C, PoE and CAN, Active. Temperature depends on power mode. Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.
- NRU-120S — -25 °C, PoE and CAN, EOL. Temperature depends on power mode and peripherals. Neousys_NRU_120S_datasheet.pdf, pp. 1–2.
- reComputer Industrial J2012 — -20 °C, optional PoE and CAN, EOL. Requires airflow. Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, pp. 1–2.
- EAC-2100 — -20 °C, PoE and CAN, Active. Temperature depends on power mode. Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

## 4. Recommend

Recommend a fanless system for railway cameras.

Vecow EAC-2100 lists fanless cooling, four GMSL inputs, two PoE ports and a railway application. Confirm camera compatibility, power budget and installation conditions. Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

<!-- pagebreak -->

## 5. Handle missing data

What are the EAC-2100 price and lead time?

Both are not stated in the catalog. Request a current quote and lead time from Sales. Product reference: Vecow_EAC_2100_datasheet.pdf, pp. 1–2.

## Assumptions

The supplied PDFs define the scope. Blank means not stated. EOL products remain visible and are flagged. Optional features require configuration confirmation. Specifications and lifecycle commitments do not establish current stock. Performance depends on precision, sparsity and mode. Check the original pages before engineering sign-off.

## Questions for Sales

- Which requirements are mandatory for railway camera deployments?
- Should EOL products be excluded from default shortlists?
- Who owns current pricing, lead times and supplier updates?
- Which camera configurations and qualification checks should be validated?

## Reviewer access

Open the [advisor project](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project). The owner must grant reviewer access before submission. The workbook and instructions can also be used to create a separate project.
