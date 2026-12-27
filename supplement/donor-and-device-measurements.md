# Donor controls and shared-GPU measurements

The [main serving comparison](../README.md) asks when to keep the full context and when to build a reduced one. As an additional control, donor reconstruction fills the missing block from eight similar training records and averages the eight predictions. The E3 fixed-route comparison uses native handling and inline projection only.

The table covers donor matching and the shared RTX 2080 Ti measurements. A split–mask comparison uses the same evaluation records under both actions. For the dedicated E2 and E3 device checks, see Supporting Information Section S5 and the separate numerical supplement.

| Measurement | TabICLv2 | TabPFN-3.5-Fast |
|---|---:|---:|
| Evaluation masks requesting nearest donors | 422 | 422 |
| Masks with fewer than eight eligible donors | 0 | 0 |
| Distinct split–mask comparisons with identical donor and projected probabilities | 0 of 185 | 0 of 185 |
| Randomized split–mask–seed combinations reusing identical inputs | 811 | 811 |
| Randomized split–mask–seed combinations requiring inference | 669 | 669 |
| Exactly equal probabilities under grouped and alternating schedules, across six actions | 7,724 of 11,520 | 11,520 of 11,520 |
| Maximum absolute probability difference between schedules | 1.07e-06 | 0 |
| Median device utilization (number of samples) | 96% (22,764) | 81% (3,058) |
| Process snapshots with two or more compute processes | 22,439 of 22,631 | 2,591 of 3,039 |
| Peak GPU memory reserved in the timing stage (GiB) | 0.51 | 0.88 |

On 89 of 185 distinct split–mask comparisons, donors tied at the eighth position could supply different missing blocks for at least one query. Identical-input reuse refers to all eight completed input matrices for that seed. [Cutoff audit](evidence/cutoff-audit.csv) · [Per-seed mask losses](evidence/tie-mask-loss.csv)

For each classifier and cache setting, the paired timing measurements show how changing the request order affected elapsed time, memory use and the number of context builds. The schedule comparisons also identify the datasets on which the faster action depended on measurement order. [Timings by configuration](tables/operator-choices.csv) · [Changes between schedules](tables/schedule-transitions.csv)

The device summaries give the utilization and process counts for each stage of the experiments. The probability comparisons pair the same queries in grouped and alternating schedules. [Device summaries](comparisons/stage-summary.csv) · [Paired probabilities by schedule](comparisons/schedule-probability-agreement.csv)

## Reading the additional comparisons

- **Loss contrasts.** A positive `donor_minus_projection` in the [task means](tables/cohort-family.csv) favors projection. The replay checks 16 contrasts against the [supplied interval estimates](evidence/registered-sensitivity.csv). Computing fresh paired intervals would require the underlying grouped losses. The 0.005, 0.01 and 0.02-nat bands here concern donors versus projection. The R13a loss screen compares calibrated native and projected predictions.
- **Ties.** In the [per-seed table](tables/tie-family-seed.csv), subtract `randomized_donor` from `uniform` and average the eight tasks within each classifier and seed. A positive value favors matching on observed fields. The `donor` column uses the same nearest-donor rule with ties resolved by source identifier.
- **Threshold counts.** In the interval file, `masks_above` and `masks_below` count split–mask pairs beyond the positive and negative thresholds. Banknote has seven distinct masks and 21 pairs across three splits. The [fixed-tie](tables/registered-threshold-counts.csv) and [randomized-tie](tables/tie-threshold-counts.csv) tables count dataset means in two cohorts of four. For Fast, donors improved loss by more than 0.02 nats on two of 185 pairs under each randomized seed. No dataset mean met that condition.
- **Development choices.** The [selection file](comparisons/development-action-selection.csv) gives development losses for projection and donors and the evaluation loss of the selected action. Selection uses the classifier, dataset, split, outage size and mask-selection procedure.
- **First responses.** The [group totals](evidence/singleton-group-sums.csv) cover 64 records per split and support 5,000 paired bootstrap draws for the [192-record estimates](tables/expanded-first-response.csv). Group codes are local ordinals. For singleton groups the values average one record over masks. The [six arrivals in the timing windows](evidence/registered-onset.csv) form a separate sample.
- **Onset plot.** To recover the ten-request donor–projection contrast from [the plot inputs](comparisons/family-contrasts.csv), select `kind=onset`, `cache=resident`, `volume=10`, `action=donor` and `alternative=projection`. Average `delta_seconds` across datasets separately for each classifier.

## Recoverability of a missing block

We masked candidate blocks in three grouped cross-validation folds of the training records. For each hidden numerical field, we used the continuous ranked probability score to evaluate the distribution of the eight nearest donor values. For a categorical field, we used the multiclass Brier score. The reference distribution used all eligible donors in the fitting fold. Within each field we summed the scores for each distribution over the same observed validation entries. The proportional improvement was one minus the ratio of the nearest-donor total to the reference total. We averaged these improvements across fields in the block with a positive reference total.

For each dataset, split and outage size, we calculated Spearman’s correlation across blocks from the high and low ends of the recoverability ranking. The predictive outcome for each block was projected minus full-feature log loss on the same evaluation records. The dataset-level summary takes the median correlation across splits and outage sizes. [Correlations by split and outage size](comparisons/recoverability.csv)

## Model settings and context checks

We used TabICLv2 package version 2.2.0 with the ensemble size set to eight. For TabPFN-3.5-Fast, we used one estimator and cached the fitted preprocessing for each set of fields. The Fast runs on the RTX 2080 Ti had limits of 9.5 GiB of reserved GPU memory and 120 seconds per prediction pass of up to 256 records.

On the MAGIC development dataset, we compared predictions after loading fresh weights and after sharing the resident network across two reduced contexts. We tested Fast with fitted preprocessing and TabICLv2 with key/value caching both disabled and enabled. Within each configuration, fresh and shared weights gave identical probabilities on the two test queries. Returning to the first context reproduced its prediction exactly. Both checks used a prespecified tolerance of 0.00001 in absolute probability. The reduced contexts fitted their preprocessing separately, and the parameters of the shared network retained their original values.
