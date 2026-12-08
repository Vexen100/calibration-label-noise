# Datasets

The three source datasets are available from the UCI Machine Learning Repository. Download them from their original publishers; this repository does not redistribute source records.

- Sakar, C., & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). Diabetes 130-US Hospitals for Years 1999-2008 [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5230J — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The study uses 8, 23 and 37 predictor fields, respectively, as listed in `parameters/features.csv`. Online Shoppers uses a group fingerprint of the original session context, not a verified user identifier. Credit Default uses the technical source ID only for grouping, not as a feature. Diabetes 130 uses patient grouping and excludes 2,423 episodes with discharge disposition codes 11, 13, 14, 19, 20, 21. The eligible dataset contains 99,343 completed hospital episodes. This is a retrospective comparison, not a clinical admission-time prediction or prospective validation. Preprocessing, resampling, grouping and the artificial changes to calibration labels are study-specific transformations.

`parameters/datasets.csv` records the size and SHA-256 of the historical source archives; upstream packaging can change. A checksum match is not a test of predictive reproducibility. Data attribution does not establish a privacy or ethics exemption.
