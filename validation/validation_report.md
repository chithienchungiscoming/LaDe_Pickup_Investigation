# Release verification — 2026-11-27

This report supersedes the validation claims shipped in the input ZIP. Checks were executed again using Python 3.12.10, Node.js 24.22.3, PBIXRay 0.15.5, pandas 2.2.3 and Playwright 1.65.2. The browser was installed Chrome/Chromium 138.0.7204.101 on Windows; hosted Linux CI was not run.

## Executed

Automated results below apply to the PBIX identified by the SHA-256 recorded in this report.

| Check | Result | Evidence |
|---|---|---|
| Input inventory | 33 files inspected. Latest ZIP differs from initial extraction only in PBIX; its inherited PBIX hash is stale | Original ZIP |
| Protected report/code | PBIX and four DAX/M files unchanged byte-for-byte against input ZIP | [Protected files](protected_files.json) |
| PBIX identity | Latest-input SHA-256 recorded; inherited stale manifest corrected | [Manifest](release_manifest.json) |
| Original CSV | Downloaded again from original LaDe pickup directory; hash matches supplied manifest | [Source log](source_validation.txt) |
| Source findings | Counts, region/day/courier/AOI scopes, monthly comparisons, severity, early/equal-deadline records, GPS missingness, reused AOI IDs, retained-group subtotal and share-gap ranking passed | Source log |
| Website monthly data | All 18 displayed monthly table rates match source recalculation | Source log |
| Preparation | 261,801 rows / 29 columns rebuilt | [Preparation log](preparation_run.txt) |
| Saved model | Ten derived columns match all 261,801 orders; unique IDs required on both sides | [Comparison log](model_comparison_run.txt), [summary](prepared_model_comparison.json) |
| Preparation regression | Equality, early/cross-date/fractional delay, missing GPS, duplicate IDs, empty source, invalid date/window, same-path rejection and atomic output preservation passed | [Tests](preparation_tests.txt) |
| Static package | HTML/Markdown local paths, HTML target anchors, duplicate IDs, required files and PBIX checksum passed | [Package log](package_checks.txt) |
| Configuration | Actual config parses; invalid URLs retain fallback; synthetic URL creates iframe on request; project/account/custom-domain repository routing passed | [Node log](embed_checks.txt) |
| Browser | 1440, 768, 390, 320 px: no horizontal page overflow or section-label overlap; no JS exceptions; project-prefix local HTTP links/PBIX download; keyboard skip/details/scroll and reduced motion passed | [Browser result](website_checks.json), [runner](test_website.py) |
| Embed fallback | JS disabled and empty/invalid configurations preserve download; synthetic report loads only on activation; simulated unavailable iframe retains escape links | Browser result; synthetic requests intercepted locally |
| Syntax | Six Python modules compiled | [Syntax log](syntax_checks.txt) |

Full-page screenshots were visually reviewed at desktop and mobile sizes. Muted text `#8097AF` has calculated contrast ratios 4.79–6.18 against the four dark theme backgrounds. This is a scoped accessibility review, not full WCAG certification or a screen-reader test. Horizontal scrolling inside the chart/data table remains intentional and keyboard accessible.

Release screenshots: [desktop 1440 px](screenshots/desktop-1440.png), [mobile 390 px](screenshots/mobile-390.png).

Source SHA-256: `ac5b9f76605b544bd19d79703d137c8656c5395dfaeeb297e3b10ea6b30c3eb1`.
PBIX SHA-256: `96057d8d8fafc728815c08753cbe505fb6aee47e804148ee99217207eb40e8f8`.
Source/prepared CSVs, temporary environments and browser dependencies are excluded. The PBIX contains its imported model.

## PBIX findings — read-only, no changes

- FactPickup's saved source is `C:\Users\LEGION\Downloads\pickup_jl_powerbi_ready.csv`. Refresh elsewhere requires changing the path in a working copy.
- All 16 measure expressions match the supplied DAX reference. Decoded metadata contains the four active fact-to-dimension relationships and expected MonthName/late-delay-group sorting. PBIXRay's convenience relationship view returned empty; querying decoded Relationship metadata directly revealed nine rows (four analytical and five automatic date relationships). An empty decoder summary was not treated as a broken model.
- Report/Layout contains Navigation plus four analytical pages. SQ4 table visual `1b8434cd2d1a48e483f2` groups by DimDate.Date and DimCourier.courier_id with `Late Pickup Count > 0`. Source recomputation confirms 6,827 records and 514 late records across retained groups. The displayed grand total/filter propagation still need runtime testing; measure totals are not assumed to sum visible rows.
- Regional Share removes DimRegion only; Overall Late Rate removes DimRegion, DimAOI and DimCourier. Methodology now distinguishes these scopes. No measure, filter, sorting or interaction was changed.
- No confirmed KPI-value defect was found in saved fact-table reconciliation. This does not establish correctness of every DAX/runtime scenario.

The historical file “LaDe Project 11(2).pbix” was not supplied independently. Identity is verified byte-for-byte against the frozen latest ZIP selected by the owner, not an independent acceptance record. The inherited manifest mismatched that binary and was corrected. See [latest PBIX review](pbix-input-review.md).

## External references checked

Readable pages retrieved on 2026-11-27: [dataset card](https://huggingface.co/datasets/Cainiao-AI/LaDe-P), [CSV directory](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/pickup), [paper](https://arxiv.org/abs/2306.10675), [LaDe repository](https://github.com/wenhaomin/LaDe), [RouteCast attribution](https://github.com/alexbiuckians/RouteCast), [PBIXRay](https://github.com/Hugoberry/pbixray), [Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), and [Power BI publish to web](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-publish-to-web). Retrieval is not a guarantee of future availability or a signed-out Power BI test.

## Not executed / not established

- Power BI Desktop opening/rendering, refresh, DAX execution, slicers, tooltips, navigation, sorting behavior and cross-highlighting.
- A real Power BI embed, anonymous access or publication: no real URL supplied or invented.
- Hosted GitHub Actions or GitHub Pages deployment. Local workflow commands passed; workflow has read-only repository permissions and ten-minute timeout.
- Safari, Firefox, physical mobile devices, screen readers and comprehensive accessibility audit. 320 CSS-pixel reflow was tested; actual browser zoom was not separately tested.
- Appointment-window sensitivity/standardization: code/results absent, so its claimed conclusion was removed.

Follow [runtime acceptance](../docs/acceptance.md) and [publishing](../docs/publishing.md). No external account was published to or modified.

## Integrity

Run `python validation/check_package.py --checksums` on the delivered folder to check release hashes. The checksum file excludes itself. Intentional config/document edits invalidate their recorded hashes; ordinary CI does not enforce this snapshot. Source/model/browser checks are local optional steps; the lightweight GitHub workflow does not claim to run them.
