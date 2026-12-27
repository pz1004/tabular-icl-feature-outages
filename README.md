# Choosing When to Build a Reduced Context for Tabular Inference During Feature Outages

**Sooyoung Jang and Changbeom Choi**

This is the official repository for the study. The R13a manuscript cites [snapshot e9feec0](https://github.com/pz1004/tabular-icl-feature-outages/tree/e9feec05ea76d0e5b1880572aeafd85878289397) for the dataset definitions, mask losses, short shared-GPU timings and analysis code. The manuscript’s separate numerical supplement contains the dedicated-GPU measurements and the replay of the main forecasts.

## When does a build pay off?

When a block of measurements disappears, a service can drop those fields from both the labeled context and the query. This projection costs time to build but can save work on later requests. We study when those savings cover the build cost, how many contexts to retain and how a limit on predictive loss changes the choice.

| Policy | How the service answers a request |
|---|---|
| Native (N) | Keep the full context and mark unavailable query fields as missing. |
| Inline projection (I) | Use a cached reduced context or build it before answering. |
| Background projection (G) | On a miss, queue the build and use native service for that mask until the context is ready. |

For each of eight tasks, we timed six pairs of 20-request runs to forecast when cumulative inline time would first fall to or below native time. We froze the forecasts before testing TabICLv2 on held-out queries with two alternating masks, 50% feature outages and two cached slots.

- **Break-even request.** The median absolute relative error in the predicted request count was 4.52% across the seven tasks that crossed. Banknote had yet to cross at 5,730 requests.
- **Route choice.** At 300, 600, 1,200 and 3,000 requests, the forecast picked the faster fixed route in 31 of 32 task–length comparisons. Mean excess time was 0.006 ms per request before profiling costs. The four lengths use overlapping prefixes of the same streams.
- **Unknown outage length.** In a retrospective replay over 20–3,000 requests, delaying construction until a timing threshold was reached limited the peak task-averaged excess to 1.74 ms per request. The corresponding peaks were 46.8 for always building and 2.55 for native service.
- **Cost of profiling.** One cycle contains one outage at each length for each task. Without a loss constraint, savings covered the cost of all eight profiles in the first cycle against native service and the 23rd against always building inline. With a 0.01-nat limit on mean calibrated loss above projection, payback against always building took 100 cycles when profiling all tasks and 51 when profiling only the four that qualified for native service. This retrospective calculation assumes stable timings and available loss estimates.

## What you can reproduce here

| Question | Repository files |
|---|---|
| How were the eight tasks, groups and outage masks defined? | [Dataset guide](supplement/datasets.md) · [Nine candidates](supplement/cohort-eligibility.csv) · [Source files and checksums](supplement/dataset-release-files.csv) |
| How did native and projected predictions differ before calibration? | [Loss by split and mask](supplement/evidence/registered-mask-loss.csv) · [Weighted means by task](supplement/tables/cohort-family.csv) |
| How did mask order, weight reuse and cache capacity affect the short E1 runs? | [Serving guide](supplement/serving-decisions.md) · [Configuration summaries](supplement/tables/operator-choices.csv) · [Trace totals](supplement/evidence/streams.csv) · [Cumulative times](supplement/evidence/stream-returns.csv) |
| How did first responses compare with batches? | [First-response group totals](supplement/evidence/singleton-group-sums.csv) · [192-record estimates](supplement/tables/expanded-first-response.csv) · [Batch comparison](supplement/tables/serving-mode-comparison.csv) |
| What model settings and additional controls were used? | [Model settings](supplement/model-settings.json) · [Donor reconstruction, tie sensitivity and device measurements](supplement/donor-and-device-measurements.md) · [Development comparisons](supplement/comparisons/) |

From the repository root on Linux, run the CPU replay with Python 3.11.

```sh
python3.11 -m venv .venv-replay
. .venv-replay/bin/activate
python -m pip install -r requirements.txt
python -B analysis/reproduce.py
```

The script verifies [SHA256.json](SHA256.json), rebuilds and checks 18 CSV files and two E1 schedule tables, checks 16 donor–projection loss contrasts and draws an outage-onset plot. The plot and schedule tables are additional repository analyses. To keep the outputs, choose a directory that does not yet exist.

```sh
python -B analysis/reproduce.py --output-dir ../feature-outage-results
```

## What requires the R13a numerical supplement

All physical timing experiments used the same RTX 2080 Ti. **E1** shared the GPU with the desktop. **E2** measured costs again with the desktop stopped and fixed the forecasts. **E3** tested them in five consecutive passes on one day with the desktop stopped.

The paths below are relative to the root of the extracted `numerical-supplement.zip` supplied with the manuscript. Use the same Python environment and run these commands from that directory.

```sh
sha256sum -c SHA256SUMS
python -B serving-study/verify.py
python -B profile-analysis/replay_profiles.py
python -B profile-analysis/payback.py
python -B profile-analysis/eligibility.py
python -B profile-analysis/sensitivity.py
python -B profile-analysis/decision_checks.py
```

| R13a result | Files inside the numerical supplement |
|---|---|
| First crossing and fixed-route choices (Figure 2, Table 2) | `serving-study/transfer/score.csv` and `serving-study/transfer/decisions.csv`. Select `omit_session=0` for all five passes in the decisions file. |
| Deferred builds when outage length is unknown, fixed-length payback and profile reuse (Figures 3–4, Section S2) | `profile-analysis/deferred.csv`, `profile-analysis/lengths.csv` and `profile-analysis/reuse.csv` |
| Minimum capacity that beats native service and fastest tested capacity (Figure 5, Section S4) | `serving-study/evidence/paired-forecasts.csv` and `serving-study/evidence/four-times.csv` |
| Measured Chess queue and simulated arrivals (Tables 4–5) | `serving-study/evidence/queue.csv` for the live experiment and `serving-study/queue-replay.csv` for the E2-based simulation |
| Retrospective loss limits, screening and payback (Table 6, Figure 7, Section S8) | `profile-analysis/joint-routes.csv`, `profile-analysis/tolerances.csv` and `profile-analysis/pass-payback.csv` |

Both replays use stored measurements and run without a GPU. The releases exclude individual outcomes, ordered prediction probabilities, donor identities, original grouped losses and model weights. The numerical supplement provides aggregate calibrated losses. Fitting the temperatures again requires the underlying records.
