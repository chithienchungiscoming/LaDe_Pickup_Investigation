# Methodology & Validation

> **LaDe-P | Pickup Reliability & Investigation Prioritization**  
> Companion technical documentation for the [case study](../README.md). Findings are descriptive and are not presented as causal or operational-impact estimates.

## 1. Analytical objective and scope

**Decision question.** Where should a Last-Mile Operations Manager begin investigating pickup delays, and how can recurring *relative performance gaps* be distinguished from isolated incident clusters?

**Source.** [Cainiao-AI LaDe-P](https://huggingface.co/datasets/Cainiao-AI/LaDe-P), Jilin (`pickup_jl`) subset. The analysis covers **261,801 pickup records**, **15 regions**, and the month/day period **May–October**. The dataset does not establish the actual operating year. The year **2000 is a processing anchor**, not an observed calendar year; weekday, holiday, and actual-year claims are intentionally excluded.

**Unit of analysis.** One recorded pickup task/order (`order_id`), with an observed pickup time and a scheduled pickup-window deadline. These are observational records, not a randomized or comprehensive census of all Cainiao activities.

## 2. Source audit and transformations

The original `pickup_jl.csv` contains **19 source fields**. The prepared `pickup_jl_powerbi_ready.csv` retains **all 261,801 source rows** and adds ten analytical fields. No source rows were removed; missing GPS values were **not** imputed; anomalous observations were **not** winsorized or automatically excluded.

| Audit check | Observed result | Treatment |
|---|---:|---|
| Unique `order_id` | 261,801 / 261,801 | No duplicate task IDs found |
| Missing or unparseable core event timestamps | 0 | All rows included in deadline metrics |
| Pickup exactly at deadline | 38 | Classified as **not late** (strict `>` rule) |
| Pickup before window start | 75,841 | Retained; classified as **not late** |
| Acceptance after window deadline | 2 | Retained; not automatically rejected |
| Missing acceptance GPS triplet | 81,832 (31.26%) | Spatial distance not used as a core KPI |
| Missing pickup GPS triplet | 42,053 (16.06%) | No GPS imputation |
| `aoi_id` values reused across regions | 16 | Combined `RegionAOIKey` used for grouping |

For date/time operations, source timestamps in `MM-DD HH:MM:SS` format are parsed with the technical year 2000. `PickupDate_Analysis` and `PickupMonthNumber` are based on the *pickup* timestamp. This avoids incorrectly grouping a pickup by acceptance day when the events cross a calendar date.

**Prepared analytical fields:** `AcceptDateTime_Analysis`, `WindowStartDateTime_Analysis`, `WindowEndDateTime_Analysis`, `PickupDateTime_Analysis`, `PickupDate_Analysis`, `PickupMonthNumber`, `LatePickupFlag`, `LateDelayMinutes`, `WindowDurationMinutes`, and `RegionAOIKey`.

`LateDelayMinutes` is **blank for non-late pickups**. This matters because median late delay must exclude the much larger population of on-time or early pickups.

## 3. Metric specifications

| Metric | Analytical definition | Important qualification |
|---|---|---|
| Observed Pickup Count | Count of pickup records within filter context | All eligible recorded tasks |
| Late Pickup Flag | `1` if `pickup_time > time_window_end`, else `0` | Equality at the deadline is not late |
| Late Pickup Count | Sum of `LatePickupFlag` | Event frequency |
| Late Pickup Rate | Late Pickup Count ÷ Observed Pickup Count | Use the corresponding denominator |
| Late Delay Minutes | `pickup_time − time_window_end`, in minutes, **for late pickups only** | Not an estimate of labor hours or monetary cost |
| Median Delay Minutes | Median of `LateDelayMinutes` over late pickups | Excludes blanks from non-late records |
| Total Delay Minutes | Sum of positive late delay minutes | Combines event count and duration |
| Regional Late Share | Region late pickups ÷ Jilin-wide late pickups in selected period | Regional contrast |
| Regional Volume Share | Region observed pickups ÷ Jilin-wide observed pickups in selected period | Exposure/workload contrast |
| Share Gap | Regional Late Share − Regional Volume Share | Expressed in **percentage points (pp)** |
| Jilin Benchmark | Jilin-wide late pickups ÷ Jilin-wide observed pickups under selected period | Observed comparison, **not** SLA |
| Days with Late Pickups | Distinct pickup dates with at least one late event | Count with period/region filters |
| Days with Observed Pickups | Distinct pickup dates with any pickup record | **Observed days**, not theoretical operating days |

**Filter behavior (read from the saved DAX).** Time/month selections affect both numerator and denominator of period-based rates. `Overall Late Rate` and the two `... Overall Jilin` share measures remove filters from **DimRegion, DimAOI and DimCourier**, retaining date context. `Regional Late Pickup Share` and `Regional Pickup Volume Share`, which feed `Share Gap (pp)`, remove **DimRegion only**: AOI/courier restrictions are not explicitly cleared. Their full-city interpretation applies to the SQ2 regional comparison without those extra restrictions. The two `... Within Region` measures require exactly one region, remove AOI/courier restrictions in the denominator, and use `ALLSELECTED(DimDate[Date])`. Direct fact-column filters are not universally removed by these expressions. `Late Pickup Share by Delay Group` removes only the delay-group and sort-column filters. These expressions are documented without modification; visual interactions still need runtime acceptance. The baseline full-period results cited in README/HTML are fixed snapshots; they do **not** dynamically change when a Power BI slicer is adjusted.

**Severity groups.** Duration bins in SQ1 describe the distribution of *late* events only. The groups are <1 h, 1–<2 h, 2–<5 h, 5–<12 h, 12–<24 h and ≥24 h. These analyst-selected duration boundaries are descriptive, not contractual targets.

## 4. Power BI implementation

**Report artifact:** `dashboard/LaDe_Pickup_Investigation.pbix` (five pages including Navigation). The pickup-level fact table **`FactPickup`** is analyzed using **`DimDate`**, **`DimRegion`**, **`DimAOI`**, and **`DimCourier`**. The prepared `RegionAOIKey` combines `region_id` and `aoi_id` to prevent accidentally treating reused AOI identifiers as a single location. Courier IDs can occur across regions, so courier-level metrics are interpreted alongside region and date filters.

| Page | Analytical role | Evidence surface |
|---|---|---|
| SQ1 — Overall | Establish frequency and severity | KPIs and late-delay duration distribution |
| SQ2 — Regional Concentration | Identify disproportionate regional contribution | Late share vs. pickup share, regional rate and benchmark |
| SQ3 — Delay Persistence | Distinguish repeated relative gaps from incident concentration | Monthly regional/Jilin comparison, late days and daily spike patterns |
| SQ4 — Operational Drill-Down | Narrow candidate records | Region–AOI comparisons, courier–day table and severity details |

**Analytical decisions.** The comparison uses *shares and rates* rather than raw late count alone because workload varies. Monthly comparison and distinct late days prevent a high six-month regional rate from being mistaken automatically for a persistent issue. The investigation drill-down retains the observed pickup count at courier–day and AOI scope, rather than making individual-fault inferences from late-event counts.

**Task mix.** Appointment-window sensitivity or standardized regional rates are not established by the supplied evidence. The earlier package mentioned a separate investigation but supplied neither its code nor results. No such result is used to substantiate this release. Raw shares and rates remain descriptive and unadjusted.

## 5. Independently checked values

The [source validation script](../validation/verify_pickup_jl.py) reads the original `pickup_jl.csv`, **not** the exported Power BI measure values. It reproduces the core late flag, duration metrics, regional shares, monthly gaps and July courier–day counts. Python's standard library is sufficient; no extra packages are required.

| Reconciliation check | Expected result |
|---|---:|
| Unique pickup records | 261,801 |
| Late pickups | 514 |
| Overall Late Pickup Rate | 0.1963323% |
| Median delay among late pickups | 63 min |
| Total Delay Minutes | 71,025 min |
| Region 74 | 130 late / 11,752 observed; 1.1062% |
| Region 131 | 99 late / 18,939 observed; 67 late days / 169 observed days |
| Region 122 | 75 late / 16,804 observed; 7 late days / 168 observed days |
| Region 122, 4–6 July | 71 late pickups / 284 observed pickups |
| Region 122, 5 July | 45 late pickups / 101 observed pickups |
| Region 122, 5 July, Courier 13636 | 31 late / 62 observed |
| AOI 22630 within that courier–day | 8 late / 14 observed |
| Other AOIs within that courier–day | 23 late / 48 observed |

**Example independent verification** (from the repository root, after separately obtaining the original Jilin CSV):

```bash
python validation/verify_pickup_jl.py /path/to/pickup_jl.csv
```

The script exits with a failure if any of the specified known totals or grouping results differ. It also checks the six monthly Region 131 rates against the corresponding Jilin monthly rates and prints evidence supporting the three HTML charts.

## 6. Reproduction boundaries

1. **Where to obtain data:** The [official LaDe-P dataset](https://huggingface.co/datasets/Cainiao-AI/LaDe-P) is the authoritative source; the original [`pickup_jl.csv` is also distributed in the LaDe dataset's pickup directory](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/pickup). Raw pickup records are not bundled in this repository.
2. **What the validation reproduces:** The source CSV checks and website evidence, not an end-to-end rebuild of the PBIX semantic model. The production Power Query and DAX configuration remains inside the PBIX.
3. **PBIX refresh:** `scripts/prepare_pickup_jl.py` rebuilds the 29-column source, including the ten analytical fields. Opening and refreshing are separate operations. Repoint the query as described in `reproduction.md`. Desktop refresh has not been executed in this release environment.
4. **Static HTML:** The standalone case study contains fixed, source-validated figures. Its charts do not react to Power BI slicer selections and must be revalidated if the underlying dataset changes.

## 7. Interpretive limits

- **No actual year in the file:** calendar year, weekday and holiday analysis would be unsupported.
- **No SLA:** the Jilin benchmark is an observational comparator; being above it is not automatically an operational breach.
- **No causal inference:** observed regional, courier or AOI associations may reflect case mix, task timing, correlated events or other unobserved conditions.
- **No verified impact:** delay minutes are not labor cost or financial loss; no intervention was implemented to establish improvement.
- **Not a population guarantee:** this dataset should not be treated as the entirety of Cainiao's operations.

**Interpretation rule:** Findings define *where to inspect the evidence next*, not *who caused the delay* or *which intervention is already proven effective*.

## Sources

- [Cainiao-AI/LaDe-P dataset card](https://huggingface.co/datasets/Cainiao-AI/LaDe-P) (dataset listed under Apache-2.0; see source terms).
- [Original LaDe research](https://arxiv.org/abs/2306.10675).
- [LaDe dataset repository](https://github.com/wenhaomin/LaDe).

## 8. Courier–day table denominator and selection

SQ4 filters the courier–day table to groups with `Late Pickup Count > 0`. The records in those retained groups are a conditional subset, not a regional or city-wide baseline. Source recomputation with all regions and months selected gives 6,827 pickups and 514 late pickups (7.5289%) across the retained courier–day groups. This is a source-derived subtotal; the displayed Power BI grand total has not been executed in this review and must be checked separately, since measure totals need not sum visible rows. The city baseline is 514 / 261,801 (0.1963%). Selecting an AOI further restricts the scope of each courier–day row. A 100% row rate based on one pickup is not evidence of consistently poor performance.

The duration chart can cross-highlight the selected AOI while retaining the surrounding regional bars. Highlighted and background counts refer to different scopes. Read the selected mark and table together; do not add highlighted counts to the background counts.

## 9. Meaning of non-late and featured cases

The strict deadline rule classifies 75,841 pickups before the window start as non-late. Non-late is not equivalent to full appointment-window compliance. The investigation concerns missed window-end deadlines, not both early and late service deviations.

Regions 74, 131 and 122 are featured because they have the three largest positive full-period share gaps. Region 91 also has a positive gap; its elevated relative rates occur in May and June. The web case study is a selected explanation; the Power BI regional comparison retains all 15 regions.

The top-level investigation candidates and the Region 122 courier–day example are nested scopes, not four independent priorities. Six monthly benchmark exceedances are descriptive evidence of recurrence, not six independent statistical tests or proof of a stable cause.
