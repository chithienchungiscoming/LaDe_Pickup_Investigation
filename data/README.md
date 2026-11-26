# Data source

Source: Cainiao-AI LaDe-P, Jilin pickup subset. [Dataset card](https://huggingface.co/datasets/Cainiao-AI/LaDe-P) · [CSV directory](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/pickup) · [Research paper](https://arxiv.org/abs/2306.10675).

Download `pickup_jl.csv` separately into `data/raw/`. Run `scripts/prepare_pickup_jl.py` to create the prepared source. Raw and prepared CSV files are not included in this package or tracked by Git.

The PBIX is an import-mode report and contains its saved data model. Excluding the standalone CSV does not mean that the distributed PBIX contains no underlying records. A public Power BI embed likewise exposes the report and underlying model data.

The source card lists Apache-2.0. Source data and associated rights remain subject to the upstream terms and attribution requirements. The technical year 2000 is added for processing; it does not establish the historical year.
