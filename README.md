# LaDe-P | Pickup Reliability & Investigation Prioritization

**Last-mile pickup operations | Power BI report and web case study**  
**Scope:** Observed pickup records from 15 regions in Jilin, China · May–October. Source timestamps omit the calendar year.

> **Business question:** Where should logistics operations investigate pickup delays, and which performance gaps are recurring rather than isolated?

## Project Overview

Using Cainiao's LaDe-P pickup records, this project examines **how often pickups are late, where delays are disproportionately concentrated, and whether regional gaps persist over time or stem from short incident clusters**. The intended audience is a **Last-Mile Operations Manager** deciding where to begin an investigation.

The analysis moves from the baseline across the observed Jilin sample to regional comparisons, daily patterns, and specific area-of-interest (AOI) and courier–day records. An AOI is a location grouping in the dataset.

**Explore the project:** [Live Case Study](https://chithienchungiscoming.github.io/LaDe_Pickup_Investigation/dashboard/) · [Power BI Report](dashboard/LaDe_Pickup_Investigation.pbix) · [Methodology](docs/methodology.md) · [DAX Measures](powerbi/measures.dax) · [Reproduction Guide](docs/reproduction.md)

The web case study presents the findings in a browser. A public interactive Power BI embed has not been configured; the PBIX report is available for download.

### Dataset Snapshot

| Metric | Result |
|---|---:|
| Observed pickups | 261,801 |
| Regions | 15 |
| Late pickups | 514 |
| Late pickup rate | **0.1963%** |
| Median delay among late pickups | **63 min** |
| Total minutes beyond pickup deadlines | **71,025** |

## Power BI Report Preview

### Regional concentration — full period

![Power BI regional comparison with all months selected: 261,801 observed pickups, 514 late pickups and a 0.1963% sample baseline.](assets/powerbi/sq2-regional.png)

Regions 74, 131 and 122 have the largest positive gaps between late-event share and pickup-volume share in the observed Jilin sample. All months are selected; the comparison retains all 15 regions.

<details>
<summary>View temporal patterns and operational drill-down</summary>

### Delay persistence — Region 131

![Power BI Region 131 monthly rates above the Jilin sample benchmark in all six months, with 99 late pickups across 67 of 169 observed days.](assets/powerbi/sq3-region131.png)

Region 131 exceeds the corresponding Jilin sample benchmark in all six months. The daily chart displays **2000 as a technical date anchor**, not the historical operating year. These patterns describe recurrence, not a verified root cause.

### Operational drill-down — Region 122 / July

![Power BI Region 122 in July: courier 13636 on July 5 has 31 late pickups out of 62 observed pickups; retained courier-day groups total 72 late out of 200 pickups.](assets/powerbi/sq4-region122-july.png)

With Region 122 and July selected, Courier 13636 records **31 late pickups out of 62** on July 5. The table retains courier–day groups with at least one late pickup: its **72 / 200 total (36%)** is conditional on those groups, not the late rate across all Region 122 pickups in July. The AOI chart and duration chart provide surrounding regional context; they are not restricted to that single courier–day.

</details>

## Key Findings

### 1. Late pickups are concentrated beyond what regional volume would suggest

**Regions 74, 131, and 122 contributed 59.14% of all late pickups but handled only 18.14% of observed pickups.**

Region 74 alone accounted for **25.29% of late pickups** against **4.49% of pickup volume**, with a late rate of **1.1062%** versus **0.1963%** across the observed Jilin sample.

These are the three largest positive regional share gaps in the full-period sample. All 15 regions remain in the Power BI comparison; Region 91 also has a positive full-period gap but is not one of these three featured cases.

**Implication:** Compare late-event share with workload share and regional late rates, rather than prioritizing investigations by raw late counts alone.

### 2. Regional concentration can reflect different time patterns

| | **Region 131: Recurring relative gap** | **Region 122: Incident cluster** |
|---|---|---|
| Late pickups | 99 | 75 |
| Time pattern | Above the Jilin monthly benchmark in **6/6 months**; late pickups on **67/169** observed days | **71/75** late pickups (**94.67%**) occurred on **4–6 July** |
| Investigation focus | Repeated patterns across months, AOIs, and courier–day groups | A defined three-day incident period |

**Implication:** A high full-period regional result does not tell Operations whether to investigate a recurring performance gap or a concentrated episode. That distinction emerges only after examining the timeline.

### 3. Drill-down narrows the incident to records worth checking

On **5 July**, Region 122 recorded **45 late pickups out of 101 pickups**. Within that day, **Courier 13636** recorded **31 late pickups out of 62 pickups**.

Of those 31 late pickups, **8 occurred at AOI 22630** (8/14 pickups there) and **23 occurred across other AOIs** (23/48).

**Implication:** The courier–day group is a practical starting point for examining assignment and pickup timing across several AOIs—not evidence of individual fault or a verified root cause.

## Where Investigations Could Begin

These are **evidence-based starting points, not a ranked intervention plan**.

| Candidate | Recommended first check |
|---|---|
| **Region 74** | Separate repeated AOI/courier–day patterns from its highest-count daily spikes. |
| **Region 131** | Identify AOIs and courier–day groups appearing repeatedly across months. |
| **Region 122 · 4–6 July** | Review scheduled pickup windows, assignments, and event timing in the three-day cluster. |
| **Region 122 · 5 July · Courier 13636** | Inspect the 62 pickup records and their sequence across AOIs, alongside other courier–day groups active that day. |

Investigation order would require additional information about service impact, operational cost, and available resources.

## Power BI Dashboard

The report includes a **Navigation** page and four analytical pages:

1. **SQ1 — Overall Performance:** Delay frequency and severity.
2. **SQ2 — Regional Concentration:** Late-event share versus pickup-volume share.
3. **SQ3 — Delay Persistence:** Recurring monthly gaps versus daily incident clusters.
4. **SQ4 — Operational Drill-Down:** AOI and courier–day records for targeted review.

**[Download the Power BI Report](dashboard/LaDe_Pickup_Investigation.pbix)** and open it in **Power BI Desktop**. Refreshing the report may require updating the source file path in Power Query.

## Analytical Method

- **Late pickup:** `pickup_time > time_window_end`. Non-late includes pickups before window start and does not mean full appointment-window compliance.
- **Late rate:** Late pickups ÷ observed pickups in the selected filter context.
- **Regional share gap:** Regional share of all late pickups − regional share of all observed pickups, expressed in percentage points.
- **Delay severity:** Minutes after the pickup deadline; median delay includes **late pickups only**.
- **Jilin benchmark:** Total late pickups divided by total observed pickups across the Jilin sample for the selected period. This is a volume-weighted descriptive comparison, not a contractual SLA.

SQ4 retains courier–day groups with at least one late pickup. Across the full dataset, these groups contain **514 late pickups out of 6,827 observed pickups (7.5289%)**, rather than the baseline across the full observed Jilin sample of 514/261,801 (0.1963%). Further Region, Month, or AOI selections change the relevant filter context.

The Power BI model uses a pickup-level **FactPickup** table and **Date, Region, AOI, and Courier** dimensions, with a Region–AOI key for unambiguous grouping.

Core counts and selected regional, temporal, and courier–day findings were independently checked against the source data. The [Methodology](docs/methodology.md) documents the analytical decisions, metric definitions, filter scopes, and validation approach.

## Scope and Limitations

- Source timestamps contain month, day and time but no calendar year. The preparation script and saved Power BI model use **2000 solely as a technical date anchor**. This project does not assign a historical year or interpret weekdays, holidays or year-over-year trends.
- The findings apply to the observed Jilin sample; they do not establish performance across all pickup operations in Jilin or Cainiao.
- The results are **observational**. Regional or courier–day associations do not establish causes, responsibility, or preventable delay.
- The Jilin benchmark is descriptive, not an operator-defined SLA; cumulative delay minutes do not represent verified financial or labor costs.
- No intervention was tested, so **improvements or savings are not claimed**.
- The findings above describe the **full May–October period**; interactive slicers can show different subsets.

## Data Source and Credits

- **Dataset overview:** [Cainiao-AI / LaDe-P](https://huggingface.co/datasets/Cainiao-AI/LaDe-P).
- **Original CSV used for reproduction:** [pickup_jl.csv](https://huggingface.co/datasets/Cainiao-AI/LaDe/blob/main/pickup/pickup_jl.csv).
- **Research:** Wu, L., et al. [*LaDe: The First Comprehensive Last-mile Delivery Dataset from Industry*](https://arxiv.org/abs/2306.10675).
- **Original project:** [wenhaomin/LaDe](https://github.com/wenhaomin/LaDe).

This is an independent analysis of the published dataset, **not an official Cainiao operations report**. Data attribution and project-file reuse are documented in [NOTICE.md](NOTICE.md).

## Reproduce the Source and Evidence

Python 3.9+; the commands below use only the standard library.

1. Download the original [pickup_jl.csv](https://huggingface.co/datasets/Cainiao-AI/LaDe/blob/main/pickup/pickup_jl.csv) using the file page's Download button.
2. Create `data/raw/` and save the file as `data/raw/pickup_jl.csv`.
3. Use the original CSV, not a CSV converted from the LaDe-P Parquet distribution. Validation checks the exact source-file SHA-256; re-exporting the data can change that checksum.
4. From the repository root, run:

```bash
python validation/verify_pickup_jl.py data/raw/pickup_jl.csv
python scripts/prepare_pickup_jl.py data/raw/pickup_jl.csv
```

Expected source: **261,801 records and 19 columns**.

The preparation script produces `data/processed/pickup_jl_powerbi_ready.csv` with **29 columns**, retaining all source rows and adding ten analytical fields.

To refresh the report, open a working copy of the PBIX and update the FactPickup source path. See the [Reproduction and Refresh Guide](docs/reproduction.md).

The exported DAX/M files document the saved model. The Python script prepares its data input; it does not rebuild the complete Power BI report.

Source-data reconciliation, saved-model checks, and release validation are documented in the [Validation Report](validation/validation_report.md).
