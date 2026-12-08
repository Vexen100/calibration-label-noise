# Calibration-set label flips and class-imbalance treatments

[Русская версия](README_RU.md)

Supplementary research materials for the manuscript **Changes in predictive loss after calibration-set label flips: a comparison of class-imbalance treatments**. This study compares logistic regression and LightGBM trained with no imbalance correction, class weighting and SMOTENC, using a fixed calibration-set label-flip scenario. The main empirical result is a smaller mean increase in NLL for SMOTENC than for uncorrected training, despite higher absolute losses. The mean contrast for the Brier score has the opposite sign.

These supplementary materials accompany a manuscript. No journal DOI or publication date has been assigned.

## Repository structure

```text
src/                 Selected scientific implementation components
parameters/          Dataset, feature and model specifications; environment
experiments/         Saved results and reproducible aggregate analysis
docs/                Data attribution, protocol and implementation notes
README.md            This guide
README_RU.md         Russian guide
requirements.txt     Dependencies for the source excerpts (optional)
LICENSE              MIT licence for software
LICENSE-DATA.md      CC BY 4.0 for original data and documentation
NOTICE.md            Attribution and licence scope
SHA256SUMS           File integrity checks
```

## Quick start

No dependencies or downloads are required to check the saved aggregate results. From the repository root, using Python 3.10 or later:

```bash
python -I -B experiments/verify_files.py
python -I -B experiments/analysis.py
```

The scripts should report `PASS` for the file manifest and aggregate checks. The main results are NLL contrast about −0.001110 (73 negative out of 90), Brier contrast about +0.0000568 (43 negative out of 90), and higher absolute NLL and Brier losses for SMOTENC in 120/120 matched comparisons. An optional notebook, `experiments/experiments_process.ipynb`, runs the same analysis. See [results documentation](docs/results.md) for what is and is not checked.

## Datasets and implementation

See [datasets](docs/datasets.md), [protocol](docs/protocol.md) and [implementation notes](docs/implementation.md). For optional work with selected source components, the dependencies are listed in `requirements.txt`; the historical Linux x86_64 CPython 3.13 environment is documented in `parameters/`. The exact frozen experiment driver and reconstruction keys are not included; this is **aggregate-result verification and selected implementation disclosure, not full experimental replication**. The components were not rerun in the historical environment. No private records or individual model outputs are distributed.

## Licence

The author’s software is licensed under [MIT](LICENSE); original aggregate results and documentation under [CC BY 4.0](LICENSE-DATA.md). Third-party datasets and dependencies retain their original terms (see [NOTICE](NOTICE.md)).

## Citation

Please refer to the manuscript by its title and author, I. Y. Oleinikov. A permanent paper citation and release identifier can be added after publication. No DOI has yet been assigned to this manuscript.
