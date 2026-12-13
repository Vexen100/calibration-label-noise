# Result-to-file map

The analysis uses condition-level loss estimates and pooled diagnostic statistics. The table identifies the inputs and the calculation performed for each manuscript object.

| Manuscript object | Input | Analysis |
|---|---|---|
| Table 1 | Cited publications and LWCal code | Literature comparison |
| Table 2 | `parameters/features.csv`, `parameters/datasets.csv`, `experiments/published_tables.csv` | Feature counts and prevalence arithmetic |
| Table 3 | `parameters/model_parameters.json`, environment files, `src/` | Parameter specifications and implementation components |
| Table 4 | `experiments/published_tables.csv` | Reported split supports and calibration-label proportions |
| Table 5 | `experiments/results.csv`, `secondary_pooled.csv` | 30 calibrated-loss/contrast entries and 3 uncalibrated NLL means |
| Table 6 | `experiments/secondary_pooled.csv`, `constant_control_pooled.csv`, `results.csv` | 18 pooled comparison entries |
| Table 7 | `experiments/results.csv` | 72 matched-contrast entries and descriptive SDs |
| Table 8 | `experiments/secondary_pooled.csv` | 18 pooled ECE and bias entries |
| Figures 2–3 | `experiments/results.csv`, `histogram.csv`, `figure2_points.csv`, `figure3_signs.csv` | Numerical coordinates, signs and frequencies |
| Dataset exclusion | `experiments/leave_one_dataset_out.csv`, `results.csv` | Eight descriptive means |
| Further convergence, overlap, clipping and parameter statistics | Manuscript | Reported experiment summaries |

Run `python -I -B experiments/check_all.py`: 102 loss-derived and 39 pooled-derived entries (141 distinct cells in Tables 5–8); 24 Figure 2 points, 12 Figure 3 sign groups and 11 histogram bins. The 168-entry table CSV also indexes 12 Table 2 and 15 Table 4 entries. Three prevalence calculations for Table 2 are checked; the feature list describes three additional feature ratios. Table 4 and individual diagnostic statistics are reconstructed from saved historical aggregate summaries, not model predictions. The Table 4 key inventory is checked separately. The analysis validates the histogram edges, admissible pooled control values and tie counts for comparisons with base predictions. `verify_secondary.py` validates the complete condition key grid. `export_figure_data.py --check` checks the plotted None/SMOTENC coordinates and signs, not the unused CW conditions. The executable analysis operates at the aggregate level.

The evidence extension adds `verify_detail.py`: recorded partition counts and mask summaries support the 15 Table 4 entries and recorded Table 2 totals; condition-level diagnostics and raw NLL support the pooled statistics, ECE sign disagreements, signed bias, and control comparisons, including means of the TRAIN constant by dataset. The optional `--regenerate-masks` test requires NumPy 2.3.5 and regenerates the 45 local-position hashes without data or training. See [exact routing](protocol.md#exact-historical-routing-and-random-keys) and [detailed summaries](secondary_results.md#detailed-historical-summaries). This is a new check of saved evidence, not an independent rerun of historical model training or scoring. The six rows in `experiments/calibrator_summary.csv` report fitted-parameter counts, minima, means and maximum iterations independently extracted from retained CAL and fit-audit artifacts. The public checker verifies the counts, positivity, directions of mean changes and iteration bound from the summaries, not the underlying individual coefficients. Individual overlap, clipping and source membership assertions remain reported historical information where primary inputs are absent.
