# Public research datasets

This directory is populated by `python scripts/download_public_datasets.py`.

| Dataset | Purpose | Source |
|---|---|---|
| UCI Thyroid Disease (ID 102) | Thyroid classification/research benchmark | https://archive.ics.uci.edu/dataset/102/thyroid+disease |
| Pima Indians Diabetes (ID 17) | Diabetes/metabolic research benchmark | https://archive.ics.uci.edu/dataset/17/pima+indians+diabetes |

The downloader writes CSV files and a SHA-256 manifest. The files are downloaded from the UCI Machine Learning Repository at runtime and are intentionally not checked into Git because dataset redistribution terms and repository size should be respected. The dashboard reads them from this directory after download.

**Important:** these are de-identified public research/benchmark datasets, not current clinic records, not representative of every population, and not suitable for individual diagnosis or treatment. The Pima dataset has known population and sampling limitations. Missing-value conventions (including zero-coded values in some fields) must be handled explicitly. Use dataset documentation, preserve source attribution, and conduct data-quality and bias assessment before model training.
