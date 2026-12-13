# Implementation components

`src/nominal.py` provides training-set transformations and fixed categorical encoding. `src/modeling.py` provides binary-label validation, class weights, resampling and model construction. `src/metrics.py` provides probability clipping, positive-class probabilities and logarithmic loss. `src/calibration.py` provides checked calls, iteration diagnostics and a logistic recalibration helper. In the experiment, the calibrator fitting stage used the same model constructor, checked-call and iteration-diagnostic functions. Imports and module layout are adapted to the repository.

The implementation components accept prepared arrays; dependencies and parameter values are listed in `requirements.txt` and `parameters/`. The executable result-analysis entry point is `experiments/check_all.py`, which uses the condition-level loss and pooled-statistic CSV files. See [protocol](protocol.md) for the experimental design and [results](results.md) for the aggregate workflow.

## Component identifiers and environment

The constructor `model_for` accepts `LR` and `LGBM`; the public CSV label for the latter is `LightGBM`. The base LR uses 10,000 iterations for a non-None seed and the recalibrator uses 2,000 with a None seed. The documented `fit_intercept=True` and `boosting_type="gbdt"` are library defaults in the specified historical versions. The aggregate CLI has no third-party dependency; model constructors and scoring helpers use `requirements.txt`. The notebook additionally requires a Jupyter kernel. The Linux/CPython 3.13 environment lock records the dependencies used for the experiment.
