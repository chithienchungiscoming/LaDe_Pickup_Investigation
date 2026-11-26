# Latest-input PBIX review

The input ZIP in Downloads changed during review. The owner explicitly selected the latest ZIP and requested re-review. A fixed local copy was taken before continuing. This release uses its PBIX without editing it.

| Item | Initial extraction | Latest input / delivered PBIX |
|---|---|---|
| PBIX bytes | 21,548,847 | 21,542,461 |
| SHA-256 | `698208602dec0b0222e1929f9865f15170df4e0e4caaf29314eb5d54f62b701d` | `96057d8d8fafc728815c08753cbe505fb6aee47e804148ee99217207eb40e8f8` |

The latest ZIP retained the old PBIX hash in both manifests. This was a confirmed **high-impact release-integrity defect**, corrected in release metadata only. The other 32 ZIP files were unchanged from the initial extraction. The full latest-input ZIP hash is recorded in release_manifest.json and protected_files.json.

Read-only comparison of the two PBIX containers found changes in **Report/Layout** and **SecurityBindings** only; **DataModel is byte-identical**. All 16 measures, calculated-column/table expressions and Power Query expression match the earlier model. The new PBIX was independently decoded again and all ten derived columns match 261,801 source orders (model_comparison_run.txt).

Decoded Report/Layout comparison found 42 changed paths:

- Navigation visual index 21 changes its two-line title to a single paragraph: `WHERE SHOULD WE INVESTIGATE PICKUP DELAYS?` at 30 pt.
- Navigation visual index 22 changes color-string letter case only.
- Forty top-level `query` / `dataTransforms` fields are removed across 20 analytical visual containers. Their config/prototypeQuery and filter definitions are retained. This is an observed serialization difference, not proof of broken visuals.

These differences originated in the selected input PBIX, not this review. No filters, prototype-query sorting, interaction configuration, measure or KPI definition was changed by the review. Before publication, open this exact latest file in Power BI Desktop and check all pages, the longer Navigation title and all analytical visuals. Desktop rendering/refresh and Power BI Service acceptance remain **not run**. The file has not been silently repaired or replaced with the earlier report.
