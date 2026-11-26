# Reproduction and Power BI refresh

## 1. Obtain the source

Download the original `pickup_jl.csv` from the [official LaDe pickup directory](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/pickup). Save it as `data/raw/pickup_jl.csv`. Do not substitute delivery records or a different city. The expected source has 19 columns and 261,801 unique orders.

## 2. Prepare and validate

From the repository root, with Python 3.9 or newer (review run: Python 3.12.10):

```bash
python scripts/prepare_pickup_jl.py data/raw/pickup_jl.csv
python validation/verify_pickup_jl.py data/raw/pickup_jl.csv
python validation/check_package.py
python validation/test_preparation.py
node validation/check_embed_config.cjs
```

The first command writes `data/processed/pickup_jl_powerbi_ready.csv`, retaining the original fields and adding ten analytical columns. No rows are dropped, no GPS values are imputed, and non-late delay minutes are blank. All four analytical timestamps use the artificial year 2000. Month and date grouping uses the pickup timestamp.

The source verification is specific to the published snapshot: different data should fail its known-value checks. The package check verifies file identity and internal links, not DAX execution. The Python commands above require only the standard library; the embed/configuration test requires Node.js 22 or newer. The source verifier first enforces the published CSV checksum, then checks known values and the website monthly table. Preparation rejects duplicate IDs, empty files and malformed rows, and replaces the output only after success. The raw and prepared CSVs are deliberately excluded from version control.

## 3. Refresh a working copy of the report

1. Open `dashboard/LaDe_Pickup_Investigation.pbix` in Power BI Desktop and save a working copy.
2. Open **Transform data**, select **FactPickup**, and edit its **Source** step to point to the prepared CSV. The saved report contains the author's original local source path; it will not exist on another machine.
3. Alternatively, use the query in `powerbi/FactPickup.m`, changing only `SourceCsvPath` to the actual absolute path. The reference query retains the extracted transformation steps.
4. Confirm the 29 input columns and their types, then **Close & Apply**.
5. Clear analytical selections and verify 261,801 pickups, 514 late pickups, 0.1963%, median late delay 63 and total delay 71,025 minutes.
6. Run the interaction checks in `docs/acceptance.md` before replacing a published report.

The distributed PBIX is unchanged from the latest input ZIP selected by the owner. The inherited manifest had the previous PBIX hash; this release records the actual latest-input hash. Exported DAX/M files are readable reference definitions; they are not a PBIP/TMDL deployment project and cannot rebuild the complete report layout automatically. Desktop refresh has not been run in the packaging environment.

## 4. Inspect the analytical implementation

- `powerbi/measures.dax`: all 16 measures extracted from the saved model, including home-table and display-folder annotations.
- `powerbi/calculated-columns.dax`: extracted calculated columns.
- `powerbi/calculated-tables.dax`: the four analytical dimensions; automatic date tables omitted.
- `powerbi/FactPickup.m`: extracted source query with a portable source-path variable in this reference copy.

The PBIX remains the report artifact. The exported code does not change its measures, relationships, sorting or filters.

## Optional saved-model reconciliation

To reproduce the ten-column comparison with the saved model (not DAX execution):

```bash
python -m pip install -r validation/requirements-inspection.txt
python validation/compare_prepared_model.py dashboard/LaDe_Pickup_Investigation.pbix data/processed/pickup_jl_powerbi_ready.csv
```

The tool decodes stored table values. Timestamp comparisons round to source precision (whole seconds) to account for binary-decoder floating-point artifacts. This does not test Power BI Desktop refresh or report interactions.

## Optional browser regression check

These dependencies are for local validation only; the website has no runtime library dependencies.

```bash
python -m pip install playwright==1.65.2
python -m playwright install chromium
python validation/test_website.py
```

Alternatively pass `--browser` with an installed Chromium/Chrome executable path. Results and screenshots go to ignored `validation/browser-results/`. The test starts and stops its own loopback HTTP server, simulates a GitHub Pages project prefix, and intercepts its synthetic embed request locally. It does not test a real Power BI report. Do not run these assertion-based browser tests with Python `-O`.

The GitHub check workflow runs the standard-library package/preparation tests and Node configuration tests only. It does not download the source CSV, install PBIXRay, run browser checks or deploy Pages. Run the source, model and browser checks locally as needed; save their logs before publishing a changed dataset or narrative.

## Source identity

Expected SHA-256 for `pickup_jl.csv`: `ac5b9f76605b544bd19d79703d137c8656c5395dfaeeb297e3b10ea6b30c3eb1`.
Download the CSV from the linked original pickup directory, not a parquet export of the dataset viewer. A reformatted CSV can represent the same records but fails this byte-identity check; investigate the difference instead of silently changing the release checksum. The source is excluded from the distribution; the imported PBIX model remains included.
