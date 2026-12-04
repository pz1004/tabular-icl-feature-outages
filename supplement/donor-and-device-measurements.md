# Donor computation and shared-device measurements

Counts below describe the prespecified mask and serving experiments unless a row specifies randomized donor ties. A split–mask comparison uses the same evaluation records under both actions.

| Measurement | TabICLv2 | TabPFN-3.5-Fast |
|---|---:|---:|
| Evaluation masks requesting nearest donors | 422 | 422 |
| Masks with fewer than eight eligible donors | 0 | 0 |
| Primary split–mask comparisons with identical donor and projected probabilities | 0 of 185 | 0 of 185 |
| Randomized split–mask–seed combinations reusing identical inputs | 811 | 811 |
| Randomized split–mask–seed combinations requiring inference | 669 | 669 |
| Exactly equal probabilities under grouped and alternating schedules, across six actions | 7,724 of 11,520 | 11,520 of 11,520 |
| Maximum absolute probability difference between schedules | 1.07e-06 | 0 |
| Median device utilization (number of samples) | 96% (22,764) | 81% (3,058) |
| Process snapshots with two or more compute processes | 22,439 of 22,631 | 2,591 of 3,039 |
| Peak GPU memory reserved in the timing stage (GiB) | 0.51 | 0.88 |

On 89 of 185 primary split–mask comparisons, donors tied at the eighth position could supply different missing blocks for at least one query. Identical-input reuse refers to all eight completed input matrices for that seed. [Cutoff audit](evidence/cutoff-audit.csv) · [Per-seed mask losses](evidence/tie-mask-loss.csv)

For each classifier and cache setting, the paired timing measurements show how changing the request order affected elapsed time, memory use and the number of context builds. The schedule comparisons also identify the datasets on which the faster action depended on measurement order. [Timings by configuration](tables/operator-choices.csv) · [Changes between schedules](tables/schedule-transitions.csv)

The device summaries give the utilization and process counts for each stage of the experiments. The probability comparisons pair the same queries in grouped and alternating schedules. [Device summaries](comparisons/stage-summary.csv) · [Paired probabilities by schedule](comparisons/schedule-probability-agreement.csv)

## Recoverability of a missing block

We masked candidate blocks in three grouped cross-validation folds of the training records. For each hidden numerical field, we used the continuous ranked probability score to evaluate the distribution of the eight nearest donor values. For a categorical field, we used the multiclass Brier score. The reference distribution used all eligible donors in the fitting fold. Within each field we summed the scores for each distribution over the same observed validation entries. The proportional improvement was one minus the ratio of the nearest-donor total to the reference total. We averaged these improvements across fields in the block with a positive reference total.

For each dataset, split and outage size, we calculated Spearman’s correlation across blocks from the high and low ends of the recoverability ranking. The predictive outcome for each block was projected minus full-feature log loss on the same evaluation records. The dataset-level summary takes the median correlation across splits and outage sizes. [Correlations by split and outage size](comparisons/recoverability.csv)

## Model settings and context checks

We used TabICLv2 package version 2.2.0 with the ensemble size set to eight. For TabPFN-3.5-Fast, we used one estimator and cached the fitted preprocessing for each set of fields. The Fast runs on the RTX 2080 Ti had limits of 9.5 GiB of reserved GPU memory and 120 seconds per prediction pass of up to 256 records.

On the MAGIC development dataset, we compared predictions after loading fresh weights and after sharing the resident network across two reduced contexts. We tested Fast with fitted preprocessing and TabICLv2 with key/value caching both disabled and enabled. Within each configuration, fresh and shared weights gave identical probabilities on the two test queries. Returning to the first context reproduced its prediction exactly. Both checks used a prespecified tolerance of 0.00001 in absolute probability. The reduced contexts fitted their preprocessing separately, and the parameters of the shared network retained their original values.
