# Calibration-set label flips and class-imbalance treatments

[Русская версия](README_RU.md) · [Study protocol](docs/protocol.md) · [Results and verification](docs/check_map.md)

Supplementary research materials by I. Y. Oleinikov for the manuscript **Changes in predictive loss after calibration-set label flips: a comparison of class-imbalance treatments**.

The study compares logistic regression and LightGBM trained without imbalance correction (None), with class weighting (CW) and with SMOTENC. It examines the change in predictive loss when approximately 10% of calibration-set labels are inverted, using shared masks and fixed base predictions for each model.

**Version:** 1.1.4 adds compact summaries of fitted calibration parameters verified against retained historical artifacts. The [1.1.3 evidence snapshot](https://github.com/Vexen100/calibration-label-noise/tree/69ce076912aba6e3be1e55e13edb24721db1d615) contains the routing specifications and detailed aggregate evidence. The original [1.1.1 research snapshot](https://github.com/Vexen100/calibration-label-noise/tree/ff4c184e9dcb8f833a48947d1b3473822693332d) and [1.1.2 presentation snapshot](https://github.com/Vexen100/calibration-label-noise/tree/7b4073264c3818edc66a5166c76d9b4f4f7d4c47) remain available. Existing scientific code, parameters, losses and figures are unchanged.

## Main findings

| Training treatment | Mean increase in NLL (nats/record) | Mean increase in Brier score |
|---|---:|---:|
| None | 0.021381 | 0.0057524 |
| CW | 0.021436 | 0.0058441 |
| SMOTENC | 0.020271 | 0.0058092 |

Across the studied conditions, both losses increased in all 270 matched original-versus-flipped comparisons per metric. The mean SMOTENC–None contrast was −0.001110 for NLL (73/90 negative; 5.19% of the mean None increase) and +0.0000568 for Brier score (43/90 negative). SMOTENC had higher absolute losses in all 120 matched level comparisons per metric. A smaller increase does not imply a lower final loss. These are descriptive results for the selected datasets and the specified noise scenario, not general superiority or a significance test.

## Quick start

Python 3.10 or later; standard library only. No dataset downloads, third-party packages or model training are required for aggregate analysis.

```bash
git clone https://github.com/Vexen100/calibration-label-noise.git
cd calibration-label-noise
python -I -B experiments/check_all.py
```

A successful run ends with `PASS_ALL_AGGREGATE_CHECKS`. It verifies file integrity, 90 matched contrasts per metric, 141 numerical entries in Tables 5–8, four dataset-exclusion keys and eight corresponding means, 24 Figure 2 points, 12 Figure 3 sign groups and 11 histogram bins. See the [result-to-file map](docs/check_map.md) for what is calculated versus reported.

For the original research snapshot, use `git checkout ff4c184e9dcb8f833a48947d1b3473822693332d` before running the same command. For interactive analysis, open the [Jupyter notebook](experiments/experiments_process.ipynb) from the repository root or `experiments/` in a Jupyter Python kernel.

The extended evidence also checks the 45 partition counts, 45 mask summaries, 90 uncalibrated losses and 360 condition diagnostics and [six calibration-parameter summaries](experiments/calibrator_summary.csv); see the [detailed verification](docs/secondary_results.md#detailed-historical-summaries).

## Experimental design

Three binary tabular datasets × five group-aware splits × two classifiers × three training treatments = 90 base models. Each model has four calibrations (original labels and three shared flip masks), giving 360 test-set assessments. Test labels are unchanged. The primary comparison is the matched difference in NLL increases between SMOTENC and None, with equal dataset weights.

![Figure 1. Paired experimental design: 90 base models and 360 calibrated assessments.](figures/figure1.png)

[Full protocol](docs/protocol.md) · [Dataset definitions](docs/datasets.md) · [Model parameters](parameters/model_parameters.json)

## Results and figures

![Figure 2. SMOTENC minus None: mean absolute loss differences before and after calibration-label inversion. Connecting lines are not uncertainty intervals.](figures/figure2.png)

| Material | File |
|---|---|
| 360 saved NLL and Brier estimates | [results.csv](experiments/results.csv) |
| 168 indexed manuscript entries (including reported summaries) | [published_tables.csv](experiments/published_tables.csv) |
| Figure 2: numerical coordinates | [figure2_points.csv](experiments/figure2_points.csv) |
| Figure 3: contrast distributions and signs | [image](figures/figure3.png), [histogram.csv](experiments/histogram.csv), [figure3_signs.csv](experiments/figure3_signs.csv) |
| Dataset-exclusion analysis | [leave_one_dataset_out.csv](experiments/leave_one_dataset_out.csv) |
| Pooled diagnostics and controls | [secondary_pooled.csv](experiments/secondary_pooled.csv), [constant_control_pooled.csv](experiments/constant_control_pooled.csv) |

The PNGs are exact copies of the manuscript figures. The separate command `python -I -B experiments/export_figure_data.py --check` checks the numerical plot inputs for None and SMOTENC only. Use `check_all.py` to validate the full saved grid, including CW. It checks numerical figure inputs, not pixel-level figure reconstruction.

## Repository structure

| Path | Contents |
|---|---|
| `experiments/` | Saved losses, pooled summaries, analysis and numerical plot inputs |
| `parameters/` | Dataset, feature and model specifications; historical environment |
| `src/` | Scientific implementation components |
| `docs/` | [Protocol](docs/protocol.md), [datasets](docs/datasets.md), [implementation](docs/implementation.md), [results](docs/results.md), [pooled diagnostics](docs/secondary_results.md), [result-to-file map](docs/check_map.md) |
| `figures/` | Original manuscript figures |
| `.github/workflows/` | Automated aggregate checks on clean checkouts |
| `SHA256SUMS` | File integrity manifest |
| `CITATION.cff` | Software citation metadata |

## Data, environment and scope

The three source datasets are available from the UCI Machine Learning Repository through [dataset links](docs/datasets.md). The executable workflow starts from saved condition-level losses and pooled diagnostic statistics. It reproduces their aggregate analysis, not exact historical model refitting on the original partitions and masks. Table 4 is also checked from the recorded split and mask counts. The extended evidence checks condition-level diagnostics and raw NLL. See [exact routing and optional mask regeneration](docs/protocol.md#exact-historical-routing-and-random-keys) and [detailed evidence](docs/secondary_results.md#detailed-historical-summaries). The original source records are not redistributed. The implementation components use [requirements.txt](requirements.txt); the experimental Linux x86_64 CPython 3.13 environment is documented in [parameters/](parameters/).

## Licence and citation

Software: [MIT](LICENSE). Original aggregate results, figures and documentation: [CC BY 4.0](LICENSE-DATA.md). Third-party data and dependencies retain their original terms; see [NOTICE](NOTICE.md).

Cite I. Y. Oleinikov, *Calibration-set label flips and class-imbalance treatments*, the version and exact commit used. See [CITATION.cff](CITATION.cff). For the extended evidence, cite the exact version and commit used; for the original materials cite the 1.1.1 snapshot above. Questions about the materials may be submitted through [GitHub Issues](https://github.com/Vexen100/calibration-label-noise/issues).
