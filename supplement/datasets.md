# Datasets, predictors and grouping

Eight binary prediction tasks met the eligibility rules. Each training, development, calibration and evaluation subset had to contain 128–1,024 records and at least 20 examples of each class. The cohort file gives the record and class counts for each of the nine candidates across three splits and four roles. For the eligibility table in Supporting Information Section S1, take the minimum of `records` and the minimum across `class_0` and `class_1` over the 12 rows per dataset. The two minima may come from different subsets. The screening register covers the earlier data-availability screen. [Cohort eligibility](cohort-eligibility.csv) · [Preliminary screening register](prior-screening-register.csv)

The release inventory gives the original download URL, file size and SHA-256 checksum for each source, including the 12 monthly flight archives. [Source files and checksums](dataset-release-files.csv)

The study used split seeds 4201, 4207 and 4211. The four roles were disjoint within a split. Records could recur across splits. The main timing experiments used split 4201. The E3 test excluded the 60 records used to measure each task’s E2 profile.

## Reading the mask losses

The [mask-level file](evidence/registered-mask-loss.csv) lists raw fields removed before encoding. The `mask` column uses zero-based indices in the predictor order below. Each field counts as one outage unit except for the four Electrical Grid powers, which form one unit. An outage removes 25% or 50% of the units, rounded up.

For each classifier, dataset, split and size, assign half the weight to the `correlated` row and one sixth to each of the three `random` rows. Keep both contributions when two rows identify the same fields. For example, Banknote mask `1` on split 4201 at 25% appears in both strata. Each classifier has 192 weighted rows covering 185 distinct split–mask pairs. Average equally over sizes and splits to obtain the [task means](tables/cohort-family.csv).

For the uncalibrated comparison in Section 5.4, average the `native` and `projection` columns across the eight tasks separately for each model. For `tabicl` (TabICLv2), these means are 0.7238 and 0.3891 nats per request. The other model code is `fast` (TabPFN-3.5-Fast).

Section S1.1 describes temperature fitting on separate calibration records for each route and mask. The retrospective E3 screen uses calibrated losses on timed prefixes of the alternating stream. See `profile-analysis/loss-input.csv` in the [numerical supplement](../README.md#what-requires-the-r13a-numerical-supplement) for those aggregate inputs.

## Targets and predictor order

| Dataset | Prediction target | Predictors in study order | Partition and resampling groups |
|---|---|---|---|
| Banknote | Banknote authenticity | Variance, skewness and kurtosis of the wavelet-transformed image, followed by image entropy. | Records with identical four-field vectors shared a group. |
| HTRU2 | Pulsar or spurious detection | `Profile_mean`, `Profile_stdev`, `Profile_skewness`, `Profile_kurtosis`, `DM_mean`, `DM_stdev`, `DM_skewness`, `DM_kurtosis` (release ARFF labels). | Records with identical eight-field vectors shared a group. |
| Electrical Grid | Local stability of the simulated grid | Reaction times `tau1`–`tau4`, powers `p1`–`p4`, then price elasticities `g1`–`g4`. The four powers formed one outage unit. | Groups retained the producer and treated permutations of the three consumer tuples as the same configuration. |
| Chess KR–KP | Whether White can win the endgame | The first 36 categorical board descriptors in the order specified in the distributor's `kr-vs-kp.names` file. The final field in `kr-vs-kp.data` is the outcome. | Positions with identical descriptor vectors shared a group. |
| BTS flights | Arrival delay of at least 15 minutes | Month, weekday, reporting carrier, origin airport, destination airport, scheduled departure time, scheduled arrival time, scheduled elapsed time and distance. The first five fields were categorical. Clock times were measured in minutes from midnight. | We separated calendar windows with buffers and kept each aircraft in a single role. We resampled by day of service. |
| NHANES | Published senior or non-senior age group | Sex (`RIAGENDR`), vigorous work activity (`PAQ605`), body mass index (`BMXBMI`), fasting glucose (`LBXGLU`), reported diabetes diagnosis (`DIQ010`), two-hour glucose (`LBXGLT`) and insulin (`LBXIN`). | Each respondent (`SEQN`) formed one group. We used the CDC demographics file only to describe coverage of survey design variables. |
| NHIS | Reported prior depression diagnosis | Age (`AGEP_A`), region (`REGION`), urban–rural classification (`URBRRL`), Hispanic origin and race (`HISPALLP_A`), education (`EDUCP_A`), marital status (`MARITAL_A`) and US birth (`NATUSBORN_A`). All fields except age were categorical. | Members of a household (`HHX`) shared a group. |
| HIGGS | Simulated Higgs signal or background | The first 21 low-level measurements in release order. These comprise lepton transverse momentum, pseudorapidity and azimuth, missing-energy magnitude and azimuth, then transverse momentum, pseudorapidity, azimuth and the b-tag value for each of four jets. | The last 500,000 events supplied the evaluation pool. Events with the same retained predictor vector shared a group. We removed groups that occurred on both sides of the evaluation boundary. |
| AI4I (excluded) | Machine failure | Product type, air temperature, process temperature, rotational speed, torque and tool wear. | We partitioned the production sequence chronologically, applied buffers at the boundaries and grouped runs of 32 consecutive original identifiers. Two calibration sets contained 19 failures. The eligibility minimum was 20. |

For Banknote, HTRU2, Electrical Grid and Chess, we allocated groups by majority class and applied a stratified cap within each role. For the surveys, a seeded ordering of respondent or household identifiers determined the four roles, and each selected group stayed intact. The NHANES and NHIS estimates describe the released survey samples.

HTRU2 mask indices follow the original numeric column order in `HTRU_2.csv`. For each set of four fields, the distributor’s `Readme.txt` calls the third and fourth statistics excess kurtosis and skewness, reversing the order of the ARFF labels shown above. [HTRU2 variable descriptions](https://archive.ics.uci.edu/dataset/372/htru2)

## Data sources

The UCI Machine Learning Repository distributes Banknote, HTRU2, Electrical Grid, Chess KR–KP, HIGGS, AI4I and the 2013–14 NHANES age-prediction subset. The US National Center for Health Statistics produces NHANES and the National Health Interview Survey, including the 2023 NHIS Sample Adult file. The US Bureau of Transportation Statistics distributes the 2023 airline on-time records. The release inventory identifies the specific files used in the analysis. [Evaluation sources](dataset-release-files.csv)

Four separate UCI datasets supplied the development comparisons. [MAGIC Gamma Telescope](https://doi.org/10.24432/C52C8B) · [Phishing Websites](https://doi.org/10.24432/C51W2X) · [Rice (Cammeo and Osmancik)](https://doi.org/10.24432/C5MW4Z) · [Spambase](https://doi.org/10.24432/C53G6X)
