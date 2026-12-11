# Pooled calibration and control statistics

The pooled statistics combine the three datasets and five partitions, separately for each training treatment and learner. There are six groups, each with 15 original and 45 flipped calibration conditions. Values are sums of condition-level metrics (not sums over records), rounded to nine decimal places. Counts refer to model conditions.

## Files and aggregation

`experiments/secondary_pooled.csv`: `sum_raw_nll` sums the 15 uncalibrated NLL estimates in each group. `*_lt`, `*_eq`, `*_gt` count negative, zero and positive differences relative to the named comparator (`constant` is the TRAIN-prevalence constant evaluated on TEST, `raw` the base prediction). `sum_ece10_*`, `sum_ece5_*` and `sum_abs_bias_flipped` sum equal-width ECE and absolute signed mean discrepancy values. ECE5 was calculated from adjacent pairs of the ten bins before pooling. `ece10_increased_count`, `ece5_increased_count` and `positive_bias_flipped_count` are condition counts.

`experiments/constant_control_pooled.csv`: sums of constant-prognosis NLL and BS over the 15 dataset/partition combinations. Each constant uses the original TRAIN positive share as its probability, evaluated on original TEST labels. Division by 15 gives the control mean. Learners and treatments share this reference within a partition.

## Recalculate the pooled results

`experiments/verify_secondary.py` combines these inputs with `results.csv` and compares the results with `published_tables.csv`. In Table 5, the raw mean is the summed raw NLL divided by 30 per method. In Table 6, the four comparison fractions use the summed negative counts by learner; the two mean differences subtract the raw or constant mean from the flipped NLL mean. In Table 8, each mean is the sum of the appropriate metric divided by 30 or 90; R equals 100 times the mean absolute bias divided by the mean ECE10 in flipped conditions. This calculation covers 39 distinct numerical entries.

The inputs are pooled at treatment/learner level. They support re-aggregation, not recovery of individual condition metrics, partitions, predictions or reliability bins. For the other reported entries, see the [result-to-file map](check_map.md).
