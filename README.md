# LaDe-P | Pickup Reliability & Investigation Prioritization

**Last-mile pickup operations | Power BI report and web case study**  
**Scope:** Jilin, China · May–October (actual calendar year not supplied)

> **Business question:** Where should logistics operations investigate pickup delays, and which performance gaps are recurring rather than isolated?

## Project overview

Using Cainiao's LaDe-P pickup records, this project examines **how often pickups are late, where delays are disproportionately concentrated, and whether regional gaps persist over time or stem from short incident clusters**. The intended audience is a **Last-Mile Operations Manager** deciding where to begin an investigation.

The analysis moves from the Jilin-wide baseline to regional comparisons, daily patterns, and specific AOI and courier–day records.

**Project materials:** [Web case study source](dashboard/index.html) · [Power BI report](dashboard/LaDe_Pickup_Investigation.pbix) · [Methodology](docs/methodology.md) · [DAX measures](powerbi/measures.dax) · [Reproduction guide](docs/reproduction.md).

The website presents the findings and provides a section for the interactive Power BI report. The public embed URL has not yet been configured. See [publishing instructions](docs/publishing.md).

| Dataset snapshot | Result |
|---|---:|
| Observed pickups | 261,801 |
| Regions | 15 |
| Late pickups | 514 |
| Late pickup rate | **0.1963%** |
| Median delay among late pickups | **63 min** |
| Total minutes beyond pickup deadlines | **71,025** |

## Key findings

### 1. Late pickups are concentrated beyond what regional volume would suggest

**Regions 74, 131, and 122 contributed 59.14% of all late pickups but handled only 18.14% of observed pickups.** Region 74 alone accounted for **25.29% of late pickups** against **4.49% of pickup volume**, with a late rate of **1.1062%** versus **0.1963%** across Jilin.

These are the three largest positive regional share gaps in the full-period sample. All 15 regions remain in the Power BI comparison; Region 91 also has a positive full-period gap but is not one of these three featured cases.

**Implication:** Compare late-event share with workload share and regional late rates, rather than prioritizing investigations by raw late counts alone.

### 2. Regional concentration can reflect different time patterns

| | **Region 131: recurring relative gap** | **Region 122: incident cluster** |
|---|---|---|
| Late pickups | 99 | 75 |
| Time pattern | Above the Jilin monthly benchmark in **6/6 months**; late pickups on **67/169** observed days | **71/75** late pickups (**94.67%**) occurred on **4–6 July** |
| Investigation focus | Repeated patterns across months, AOIs, and courier–day groups | A defined three-day incident period |

**Implication:** A high full-period regional result does not tell Operations whether to investigate a recurring performance gap or a concentrated episode. That distinction emerges only after examining the timeline.

### 3. Drill-down narrows the incident to records worth checking

On **5 July**, Region 122 recorded **45 late pickups out of 101 pickups**. Within that day, **Courier 13636** recorded **31 late pickups out of 62 pickups**. Of those 31 late pickups, **8 occurred at AOI 22630** (8/14 pickups there) and **23 occurred across other AOIs** (23/48).

**Implication:** The courier–day group is a practical starting point for examining assignment and pickup timing across several AOIs—not evidence of individual fault or a verified root cause.

## Where investigations could begin

These are **evidence-based starting points, not a ranked intervention plan**.

| Candidate | Recommended first check |
|---|---|
| **Region 74** | Separate repeated AOI/courier–day patterns from its highest-count daily spikes. |
| **Region 131** | Identify AOIs and courier–day groups appearing repeatedly across months. |
| **Region 122 · 4–6 July** | Review scheduled pickup windows, assignments, and event timing in the three-day cluster. |
| **Region 122 · 5 July · Courier 13636** | Inspect the 62 pickup records and their sequence across AOIs, alongside other courier–day groups active that day. |

Investigation order would require additional information about service impact, operational cost, and available resources.

## Power BI dashboard

The report includes a **Navigation** page and four analytical pages:

1. **SQ1 — Overall Performance:** delay frequency and severity.
2. **SQ2 — Regional Concentration:** late-event share versus pickup-volume share.
3. **SQ3 — Delay Persistence:** recurring monthly gaps versus daily incident clusters.
4. **SQ4 — Operational Drill-Down:** AOI and courier–day records for targeted review.

**[Download the Power BI report](dashboard/LaDe_Pickup_Investigation.pbix)** and open it in **Power BI Desktop**. Refreshing the report may require updating the source file path in Power Query.

## Analytical method

- **Late pickup:** `pickup_time > time_window_end`. Non-late includes pickups before window start and does not mean full appointment-window compliance.
- **Late rate:** late pickups ÷ observed pickups in the selected filter context.
- **Regional share gap:** regional share of all late pickups − regional share of all observed pickups, expressed in percentage points.
- **Delay severity:** minutes after the pickup deadline; median delay includes **late pickups only**.
- **Jilin benchmark:** the volume-weighted late rate for the selected period, used for relative comparison—not a contractual SLA.

SQ4 retains courier–day groups with at least one late pickup. The source-derived subtotal of these groups is 514 / 6,827 (7.5289%), not the Jilin baseline; AOI selection further restricts each row. The displayed Power BI grand total needs runtime confirmation. The methodology distinguishes the regional-share and overall-benchmark filter scopes.

The Power BI model uses a pickup-level **FactPickup** table and **Date, Region, AOI, and Courier** dimensions, with a Region–AOI key for unambiguous grouping. Core counts and selected region/day findings were independently checked against the original CSV. The [methodology](docs/methodology.md) explains the assumptions and includes a [source-level validation script](validation/verify_pickup_jl.py).

## Scope and limitations

- The actual operating year is unavailable. **2000 is a technical date anchor**, not the historical year of these records.
- The results are **observational**. Regional or courier–day associations do not establish causes, responsibility, or preventable delay.
- The Jilin benchmark is descriptive, not an operator-defined SLA; cumulative delay minutes do not represent verified financial or labor costs.
- No intervention was tested, so **improvements or savings are not claimed**. The findings above describe the **full May–October period**; interactive slicers can show different subsets.

## Data source and credits

- **Dataset:** [Cainiao-AI / LaDe-P — pickup_jl](https://huggingface.co/datasets/Cainiao-AI/LaDe-P).
- **Research:** Wu, L., et al. [*LaDe: The First Comprehensive Last-mile Delivery Dataset from Industry*](https://arxiv.org/abs/2306.10675).
- **Original project:** [wenhaomin/LaDe](https://github.com/wenhaomin/LaDe).

This is an independent analysis of the published dataset, **not an official Cainiao operations report**.

## Reproduce the source and evidence

Python 3.9+; no third-party packages required for these two commands. Obtain the original `pickup_jl.csv` from the linked dataset first.

```bash
python scripts/prepare_pickup_jl.py data/raw/pickup_jl.csv
python validation/verify_pickup_jl.py data/raw/pickup_jl.csv
```

Then connect `FactPickup` in Power Query to `data/processed/pickup_jl_powerbi_ready.csv`. See [reproduction and refresh](docs/reproduction.md). The exported DAX/M files document the saved model; the Python script prepares its input, not the entire PBIX report.

## Verification status

On 2026-11-27, the original CSV was downloaded again, its SHA-256 matched the supplied manifest, and source checks passed. All ten regenerated analytical columns matched the saved PBIX fact table across 261,801 orders. The distributed PBIX is byte-for-byte unchanged from the latest ZIP selected by the owner; its inherited PBIX checksum was stale and has been corrected; a separate original acceptance file was not supplied. Browser checks passed at widths 320, 390, 768 and 1440 px. Power BI Desktop refresh, DAX runtime, hosted GitHub Actions and the future public embed remain untested. See [validation report](validation/validation_report.md).

## Files

| Path | Purpose |
|---|---|
| `dashboard/` | Web case study and unchanged Power BI report |
| `scripts/` | Rebuild the prepared source from the original CSV |
| `powerbi/` | Extracted DAX and source-path-adjustable M reference |
| `docs/` | Definitions, interpretation, reproduction and publishing |
| `validation/` | Source checks, release identity and verification results |
| `data/README.md` | Data acquisition and handling |

Data attribution and project-file reuse are documented in [NOTICE.md](NOTICE.md). The [review findings](docs/review-findings.md) list resolved issues by impact and the remaining runtime checks.
