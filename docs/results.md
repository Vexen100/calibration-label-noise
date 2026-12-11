# Results files

- `experiments/results.csv`: 360 condition-level NLL and Brier estimates, rounded to nine decimal places. Rows are indexed by dataset, split alias S01–S05, learner, training treatment and calibration condition. `original` is the reference; `flip1`–`flip3` denote matched masks. NLL is in nats per record, Brier score is dimensionless. The split and mask identifiers are aliases.
- `experiments/published_tables.csv`: 168 numeric entries from Tables 2 and 4–8, indexed by table and semantic labels. Split supports and additional diagnostic summaries are represented by their reported values.
- `experiments/histogram.csv`: eleven histogram intervals from Figure 3; `scale=1000` refers to the plot's scaled contrasts. `left` is inclusive and `right` exclusive, with open ends represented by `-inf`/`inf`.
- `experiments/leave_one_dataset_out.csv`: descriptive means after excluding each dataset from the aggregate, rather than evaluating a held-out dataset.
- `experiments/secondary_pooled.csv` and `constant_control_pooled.csv`: pooled contributions for the control comparisons and calibration diagnostics; see [pooled diagnostics](secondary_results.md).
- `experiments/figure2_points.csv` and `figure3_signs.csv`: numerical plot inputs.

`analysis.py` recalculates 90 matched contrasts per metric, 102 numerical entries in Tables 5 and 7, subgroup means, sample SDs and sign counts, 11 histogram frequencies and eight dataset-exclusion means. `verify_secondary.py` calculates 39 further entries from pooled statistics and losses. `export_figure_data.py --check` checks 24 Figure 2 coordinates and 12 Figure 3 sign groups. Together, the scripts reproduce the aggregate analysis from the rounded loss estimates and pooled contributions. See the [result-to-file map](check_map.md) for the precise input of each calculation.
