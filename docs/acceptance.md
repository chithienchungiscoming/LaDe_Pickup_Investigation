# Runtime acceptance checks

The checks actually executed on 2026-11-27 are listed in the validation report. This checklist is a set of runtime expectations, not a record of completed Desktop or Service testing. The checks below apply when opening a refreshed report or testing the public embed. They are not marked passed by the Python validation script.

| Scenario | Expected behavior |
|---|---|
| Navigation | Each button opens its intended analytical page; navigation does not reset data selections unexpectedly |
| Latest-input layout | Confirm the uppercase Navigation title fits and all 20 analytical visuals render. The latest input removed cached query/dataTransforms fields; see validation/pbix-input-review.md |
| SQ1, full period | 261,801 observed; 514 late; 0.1963%; median late delay 63; total delay 71,025 |
| SQ1 duration counts | 248, 98, 106, 45, 15, 2 for <1h, 1–<2h, 2–<5h, 5–<12h, 12–<24h, ≥24h |
| SQ2, July | 48,305 observed; 176 late; Jilin 0.3644%; Region 91 at 0.2848% is not above benchmark |
| SQ2 interactions | Month affects both chart and table; selecting a regional bar does not remove the other regions from the comparison table |
| SQ2 multi-month | Benchmark is total late / total observed across selected months, not a simple average of monthly rates |
| SQ3, Region 131 | Regional rate above Jilin in all six months; 67 late days / 169 observed days |
| SQ3, Region 122 | 75 late overall; 72 in July; 71 on July 4–6 |
| SQ4, all regions | AOIs distinguished by RegionAOIKey; table retains courier–days with at least one late pickup |
| SQ4 table total, all/all | Source-derived retained-group subtotal: 6,827 observed; 514 late; 7.5289%. Verify the displayed grand total separately and record any difference; DAX grand totals need not sum visible rows. This subset is not the city baseline |
| SQ4, Region 122 / July / AOI 22630 | July 5, courier 13636: 8 late / 14 observed in selected AOI; other AOIs excluded from this row scope |
| SQ4, Region 74 / AOI 18980 | One late pickup, 178 minutes; June 30 courier 6550 has 1/1 within this selected courier–day–AOI scope |
| Embedded report | Works signed out; slicers, tooltips, page navigation and reset/clear behavior match the Desktop report |
| Website | Case-study figures remain fixed while report selections change; PBIX download and source links work |

The saved report may open with selections already active. Clear them before checking full-period totals. The source date's year is unavailable; do not interpret the technical year 2000 as the collection year.
