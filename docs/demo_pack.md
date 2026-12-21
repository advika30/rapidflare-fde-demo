# NVIDIA Marketplace
## Sales demo brief

Turn technical requirements into a defensible shortlist. This briefing shows how a sales engineer can find specifications, compare options and surface the questions that still need a human answer.

## Download the Excel catalog

[Download Excel catalog (.xlsx)](https://github.com/advika30/rapidflare-fde-demo/raw/refs/heads/main/catalog/catalog.xlsx)

The repository is private. Sign in to GitHub with an account that has repository access to download the workbook. The [README](https://github.com/advika30/rapidflare-fde-demo/blob/main/README.md) explains its three sheets.

### How the workflow works

1. **Collect the evidence** Supplier PDFs contain the specifications and operating conditions.
2. **Build the catalog** Python extracts and checks the values, then saves the catalog, original facts and source-page references in Excel.
3. **Answer the question** The GPT advisor uses the workbook to find or compare products, cite the source pages and flag missing information.

[Open the interactive advisor](https://chatgpt.com/g/g-p-6b28b829da208191a97e9182e0425c7f/project)

### Use cases

- **Lookup** — Confirm a device specification and its operating conditions during a customer call.
- **Comparison** — Compare compute options while keeping performance definitions visible.
- **Filtering** — Narrow a fleet shortlist by interfaces and environmental limits.
- **Recommendation** — Find a candidate for a deployment and identify integration checks.
- **Missing information** — Recognize gaps and route commercial questions to Sales.

<!-- pagebreak -->

# Demo 01 / Find a temperature range

**What is the AIB-MN33-S1 operating temperature?**

Use this lookup when a customer needs to know whether a device can operate in a hot or cold environment.

### Answer

The documented device range is -25 to +80 °C. It depends on the power mode, the setting that controls power use. The full range may not apply in every mode.

### Ask the customer

What ambient temperature and power setting will the installation use? Confirm the applicable conditions before committing to a design.

### Source page

Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.

<!-- pagebreak -->

# Demo 02 / Compare compute options

**Compare AGX Orin 64GB vs T4000.**

Discuss memory and power needs while keeping performance claims in context.

### Answer

AGX Orin 64GB lists 275 INT8 TOPS with sparse processing, 64 GB LPDDR5 memory and 204.8 GB/s memory bandwidth. Jetson T4000 lists 600 TOPS with basis not stated, 64 GB memory and a separate 1,200 FP4 TFLOPS figure.

TOPS means trillions of operations per second. INT8 is an 8-bit integer format. The two TOPS values cannot be ranked directly because T4000 does not state its basis. FP4 TFLOPS is a separate metric.

### Ask the customer

Which model, memory needs and power limits matter? Benchmark the workload with matching precision and settings before choosing.

### Source pages

- NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1.
- NVIDIA_Jetson_T4000_datasheet.pdf, p. 1.

<!-- pagebreak -->

# Demo 03 / Build a cold-weather shortlist

**Which products have PoE, CAN and work at -20 °C or lower?**

PoE supplies power over Ethernet. CAN is a communication bus used in industrial and vehicle systems.

### Answer

Five candidates meet the minimum-temperature threshold. Optional PoE is included and marked.

| Product | Minimum | PoE | CAN | Lifecycle |
|---|---|---|---|---|
| Blox MX1010-1 | -25 °C | Yes | Yes | Not stated |
| AIB-MN33-S1 | -25 °C | Yes | Yes | Active |
| NRU-120S | -25 °C | Yes | Yes | EOL |
| reComputer Industrial J2012 | -20 °C | Optional | Yes | EOL |
| EAC-2100 | -20 °C | Yes | Yes | Active |

EOL means end of life. J2012 needs optional PoE and airflow. AIB, NRU and EAC temperature limits depend on power mode. NRU also depends on peripherals. Confirm the installation conditions and lifecycle requirements before selecting a product.

### Source pages

- AI_Blox_Blox_MX1010_1_datasheet.pdf, p. 1.
- Aetina_AIB_MN33_S1_datasheet.pdf, p. 1.
- Neousys_NRU_120S_datasheet.pdf, pp. 1-2.
- Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, pp. 1-2.
- Vecow_EAC_2100_datasheet.pdf, pp. 1-2.

<!-- pagebreak -->

# Demo 04 / Recommend for railway cameras

**Recommend a fanless system for railway cameras.**

### Suggested candidate / Vecow EAC-2100

The datasheet lists fanless cooling, a railway application, four GMSL camera inputs and two PoE ports. Fanless cooling operates without a cooling fan. GMSL is a camera connection interface. PoE can supply power over an Ethernet connection.

### Confirm before a commitment

Check the camera interface, power budget and installation conditions with the customer. Confirm the required temperature and qualification tests for the railway deployment.

### Source pages

Vecow_EAC_2100_datasheet.pdf, pp. 1-2.

<!-- pagebreak -->

# Demo 05 / Handle missing information

**What are the EAC-2100 price and lead time?**

### Catalog finding

Price is not stated. Lead time is not stated. The catalog provides product specifications for EAC-2100.

### What to say

The supplied catalog does not provide a price or delivery schedule. We can request a current quotation and confirmed lead time from Sales.

### Next step

Ask for the required quantity, destination and target delivery date so Sales can obtain a current quote and schedule.

### Source pages

Vecow_EAC_2100_datasheet.pdf, pp. 1-2.

<!-- pagebreak -->

# Questions for Sales

1. **Which requirements are mandatory for the first deployment?** Separate must-haves from preferences for temperature, camera inputs, PoE and CAN. This determines which candidates qualify.
2. **What installation and power conditions will the customer use?** Confirm ambient range, airflow, power mode and camera load. These can change whether a documented range or optional feature applies.
3. **Should new designs exclude EOL products?** Agree whether to hide EOL items by default and how to handle products with unstated lifecycle status.
4. **What workload and acceptance test should define performance?** Capture the model, precision, latency and power limits. This gives engineering a fair basis for comparison.
5. **Who owns quotes, lead times and supplier updates?** Identify the contact and expected turnaround for pricing, availability and revised datasheets. Agree how to refresh the catalog.
6. **What must be verified before a railway deployment?** Confirm camera interfaces and required qualification tests with the customer. Assign an owner for each open integration check.

<!-- pagebreak -->

# Assumptions behind the build

These assumptions define what the demo can support. Confirm them before expanding the catalog.

- **Source and layout** — The supplied PDFs are the evidence scope. Extraction assumes text-based specification tables with the supplied headings and layout.
- **Normalization** — Named-product rules handle known exceptions. New revisions need review. Provenance points to a page but cannot prove every interpretation.
- **Missing values** — A blank means not stated. GPT is instructed to use the workbook and cite pages, but its behavior is not a hard source restriction.
- **Temperature and options** — The cold filter uses stated device limits and includes optional PoE. Power mode, airflow and configuration can change the usable range.
- **Lifecycle** — EOL products remain visible for comparison. An unstated status does not mean Active. Sales decides whether EOL items qualify for new designs.
- **Performance** — Compare TOPS only when precision, sparsity and mode align. An unstated basis stays unknown. FP4 TFLOPS remains a separate metric.
- **Deployment fit** — EAC-2100 is a candidate for railway cameras. Camera compatibility, power budget and site qualification still need confirmation.
- **Commercial terms** — Listed prices are document values. Current price, stock and lead time require a supplier quote.
