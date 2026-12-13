# Calibration-set label flips and class-imbalance treatments

[Русская версия](README_RU.md)

Supplementary research materials by I. Y. Oleinikov for **Changes in predictive loss after calibration-set label flips: a comparison of class-imbalance treatments**. The study compares logistic regression and LightGBM trained with no imbalance correction, class weighting and SMOTENC under a common calibration-label-flip scenario. SMOTENC shows a smaller mean increase in negative log-likelihood (NLL) than uncorrected training, despite higher absolute losses; the mean Brier-score contrast has the opposite sign.

## Reproduce the aggregate analysis

From the repository root, using Python 3.10 or later (standard library only):

```bash
python -I -B experiments/check_all.py
```

The command checks file integrity, recalculates 90 matched contrasts per metric and 141 numerical entries in Tables 5–8, and verifies the numerical inputs of Figures 2–3. The four leave-one-dataset-out keys and eight corresponding means are checked explicitly. The notebook `experiments/experiments_process.ipynb` runs the same analysis in a Jupyter Python kernel. The CLI needs only the standard library; the notebook needs a Jupyter environment. The command validates the study-specific grid, histogram intervals and comparisons with base predictions. To verify the numerical plot inputs separately:

```bash
python -I -B experiments/export_figure_data.py --check
```

The separate exporter checks the None/SMOTENC plot inputs only; use `check_all.py` to validate the entire saved grid, including CW. Table 4 provides the recorded split summaries; the workflow validates their identifiers.

The mean SMOTENC–None contrasts are approximately −0.001110 for NLL (73/90 negative) and +0.0000568 for Brier score (43/90 negative). SMOTENC has higher absolute losses in all 120 matched level comparisons per metric.

## Contents

| Path | Contents |
|---|---|
| `experiments/` | 360 condition-level loss estimates, pooled diagnostics, table values, analysis and numerical plot inputs |
| `parameters/` | Dataset, feature and model specifications; software versions and environment |
| `src/` | Preprocessing, resampling, modelling, calibration and scoring components |
| `docs/` | [Datasets](docs/datasets.md), [protocol](docs/protocol.md), [implementation](docs/implementation.md), [results](docs/results.md), [pooled diagnostics](docs/secondary_results.md), [result-to-file map](docs/check_map.md) |
| `SHA256SUMS` | File integrity manifest |
| `CITATION.cff` | Software citation metadata |

## Data and scope

The three source datasets are available from the UCI Machine Learning Repository through the links in [datasets](docs/datasets.md). The executable workflow starts from the saved condition-level losses and pooled diagnostic statistics. It reproduces their aggregate analysis; exact model refitting on the original partitions and masks is outside the supplied workflow. The implementation components use the dependencies in `requirements.txt`; the experimental Linux x86_64 CPython 3.13 environment is documented in `parameters/`.

## Licence and citation

Software: [MIT](LICENSE). Original aggregate results and documentation: [CC BY 4.0](LICENSE-DATA.md). Third-party data and dependencies retain their original terms; see [NOTICE](NOTICE.md).

Cite I. Y. Oleinikov, *Calibration-set label flips and class-imbalance treatments*, version 1.1.1, this repository and the commit used. See `CITATION.cff`.
