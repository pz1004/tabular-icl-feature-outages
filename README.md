# Prediction during a feature outage

Supplementary data and analysis for *Prediction During a Feature Outage: Rebuild the Context or Reconstruct the Query?* The study compared three ways to make predictions when a known block of measurements disappears. Native handling marks the missing fields in each query. Projection removes the fields from the query and the labeled context. Donor reconstruction fills the block from similar training records and averages predictions across eight donors. We measured predictive loss and serving time for TabICLv2 and TabPFN-3.5-Fast across eight binary classification datasets.

## Explore the results

| Question | Where to look |
|---|---|
| Which outcomes, predictors and groups define each task, and which candidates qualified? | [Dataset guide](supplement/datasets.md) · [Eligibility and class counts for the nine candidates](supplement/cohort-eligibility.csv) · [Source files and checksums](supplement/dataset-release-files.csv) |
| How much did projection and donor reconstruction differ? | [Loss by dataset](supplement/tables/cohort-family.csv) · [Paired intervals](supplement/tables/registered-threshold-intervals.csv) · [Sensitivity to donor ties](supplement/tables/tie-range.csv) |
| How did the comparison change between a first request and a batch? | [First-request and batch comparisons](supplement/tables/serving-mode-comparison.csv) · [192-record first-request estimates](supplement/tables/expanded-first-response.csv) |
| When did alternating outages change which method was faster? | [Supplementary Tables S1 and S2](supplement/serving-decisions.md) · [Time and loss by configuration](supplement/tables/operator-choices.csv) |
| What happened when development loss determined the choice between projection and donors? | [Development losses, selected actions and evaluation losses](supplement/comparisons/development-action-selection.csv) |
| Which models, hardware and controls were used? | [Model settings and checkpoint sources](supplement/model-settings.json) · [Donor and device measurements](supplement/donor-and-device-measurements.md) · [Development and control comparisons](supplement/comparisons/) |

In the primary loss comparison, a positive donor-minus-projection value favors projection. In the serving comparisons, a negative projected-minus-native time means projection served the same requests faster. Log loss is measured in nats and elapsed time in seconds. Timing measurements were taken on a shared RTX 2080 Ti. The two classifiers appear in the CSVs as `tabicl` and `fast`.

## Reproduce the analysis

From the repository root, use Python 3.11 on Linux and install the analysis dependencies in a virtual environment. The script runs on a CPU using the released measurements.

```sh
python3.11 -m venv .venv-replay
. .venv-replay/bin/activate
python -m pip install -r requirements.txt
python -B analysis/reproduce.py
```

The script verifies the SHA-256 inventory, writes and checks 18 CSV tables, regenerates Tables S1 and S2, and draws the outage-onset figure. It recomputes all 16 primary loss contrasts and the counts at each of three thresholds. The primary interval classifications use the published bootstrap endpoints. The 192-record first-request intervals are resampled from group totals. To keep the CSVs, Markdown tables and figure, provide a new output directory.

```sh
python -B analysis/reproduce.py --output-dir ../feature-outage-results
```

## What the released measurements support

- **Primary loss comparison.** The point estimates can be recomputed from the mean losses for each outage mask. The released sensitivity data supply the paired bootstrap endpoints. Drawing new intervals for this comparison requires the underlying grouped losses. [Mask-level losses](supplement/evidence/registered-mask-loss.csv) · [Interval data](supplement/evidence/registered-sensitivity.csv)
- **Donor matching.** In the per-seed comparison, subtract `randomized_donor` from `uniform` and average the eight datasets within each seed. Positive values mean that matching on the observed fields improved prediction. The `donor` column gives the same nearest-donor rule with ties resolved by source identifier. [Losses by dataset and tie seed](supplement/tables/tie-family-seed.csv)
- **Selecting an action using development records.** The rule chose between projection and donors separately for each classifier, dataset, split, outage size and mask-selection method. Applying it requires knowing whether a mask came from the random or the correlation-based selection procedure. The released cells give development losses for both actions and the evaluation loss for the selected action. [Development and evaluation results](supplement/comparisons/development-action-selection.csv)
- **Threshold counts.** For each classifier and dataset, `distinct_split_mask_pairs` counts each set of removed fields once per split. Banknote has seven distinct sets and 21 split–mask pairs across three splits. In the interval data, `masks_above` and `masks_below` count pairs whose donor-minus-projection loss exceeds the positive threshold or falls below the negative threshold. The tables of threshold counts group the eight datasets into two cohorts of four and count dataset means. With randomized donor ties, Fast favored donors by more than 0.02 nats on two of 185 split–mask pairs under every seed. Zero of eight dataset means favored donors by that margin under any seed. [Registered counts by cohort](supplement/tables/registered-threshold-counts.csv) · [Randomized counts by cohort and seed](supplement/tables/tie-threshold-counts.csv) · [Losses by split, mask and seed](supplement/evidence/tie-mask-loss.csv)
- **First requests.** The 192-record experiment used 64 records per split. Group totals support 5,000 paired bootstrap draws. The group code is a dataset-local ordinal. For groups of size one, the loss and time are one record’s values averaged across the mask conditions. Source identifiers, original outcomes and ordered model predictions are held separately. The six first arrivals in the timing windows form a separate sample. [Group totals](supplement/evidence/singleton-group-sums.csv) · [Timing-window measurements](supplement/evidence/registered-onset.csv)
- **Serving time.** Figure 1 uses released dataset-level contrasts for one and ten requests. To recover the direct timing comparison, select `kind=onset`, `cache=resident`, `volume=10`, `action=donor` and `alternative=projection` in the figure data, then average `delta_seconds` across datasets separately for each classifier. Table 8 uses 16 dataset–classifier summaries from the one-slot experiment with fresh weights. Recalculating those summaries across measurement orders would require the original timing traces. The expanded experiment includes 5,760 action traces and elapsed time at each successive return, so its comparisons across request order, context capacity and weight reuse can be recomputed. [Figure data](supplement/comparisons/family-contrasts.csv) · [Table 8 summaries](supplement/evidence/registered-persistence.csv) · [Expanded stream totals](supplement/evidence/streams.csv) · [Cumulative times](supplement/evidence/stream-returns.csv)
