# Claim-to-file verification map

| Manuscript object | Input | Check / boundary |
|---|---|---|
| Table 1 | Cited primary publications and LWCal code | Literature comparison; not an experimental result |
| Table 2 | `parameters/features.csv`, `parameters/datasets.csv`, `experiments/published_tables.csv` | Feature counts and printed prevalence arithmetic; no reconstruction of cohorts |
| Table 3 | `parameters/model_parameters.json`, environment files, `src/` | Documented settings and selected implementation; no historical execution |
| Table 4 | `experiments/published_tables.csv` | Printed values; internal historical summary check, not external split-level reconstruction |
| Table 5 | `experiments/results.csv`, `secondary_pooled.csv` | 30 calibrated-loss/contrast positions from public scores and 3 raw means from pooled contributions |
| Table 6 | `experiments/secondary_pooled.csv`, `constant_control_pooled.csv`, `results.csv` | 18 positions re-aggregated from historical pooled comparison counts and loss sums |
| Table 7 | `experiments/results.csv` | 72 positions, descriptive matched contrasts and SDs |
| Table 8 | `experiments/secondary_pooled.csv` | 18 positions re-aggregated from pooled ECE and absolute bias sums |
| Figures 2–3 | `experiments/results.csv`, `histogram.csv`, `figure2_points.csv`, `figure3_signs.csv` | Numerical coordinates, signs and frequencies; no assertion of image-byte regeneration |
| Leave one dataset out | `experiments/leave_one_dataset_out.csv`, `results.csv` | Eight descriptive means, not external validation |
| Other convergence/overlap/clipping/parameter summaries | Manuscript and retained internal summaries | Not independently recovered from public files |

One command: `python -I -B experiments/check_all.py`. It checks manifest integrity, the 102 original score-derived cells and the 39 additional pooled-derived positions (141 distinct cells in Tables 5–8). The same command regenerates and checks 24 Figure 2 points and 12 Figure 3 sign groups without creating images. It does not test the training pipeline or reproduce individual predictions. The remaining 27 of 168 printed positions are T2 (12) and T4 (15); T2 includes three prevalence arithmetic checks. The paper has three further feature-ratio positions not in that CSV. These scopes are not interchangeable.
