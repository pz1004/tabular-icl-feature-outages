# E1 short streams on the shared GPU

These tables compare native handling (N) with inline projection (I) over 20 requests on the shared RTX 2080 Ti. For each outage size, the same query–mask pairs appear in runs of ten, runs of five and strict alternation (one request per mask at a time). Fast denotes TabPFN-3.5-Fast.

The full context starts ready and the reduced slots start empty. A miss builds a reduced context before the reply. Fresh weights reload the network at each build. Shared weights let the contexts reuse the resident network. For example, with strict alternation and shared weights, cached TabICLv2 on Chess built 20 times with one slot and twice with two slots.

In [the configuration summaries](tables/operator-choices.csv), `delta_seconds` and `delta_loss` are projection minus native. Negative values favor projection. The retrospective E3 loss screen in Section 5.4 uses the reverse subtraction, calibrated native minus projected loss in nats per request.

## Changes between grouped and alternating masks

Each setting compares runs of ten requests per outage with strict alternation on eight datasets. A dataset contributes to the first count when both schedules have distinct losses and the same method is faster across measurement orders within each schedule. The next two counts describe changes between schedules among those datasets.

| Classifier | Weights | Reduced context slots | Key/value cache | Both schedules resolved | Faster method changed | Faster or lower-loss method changed |
|---|---|---:|---|---:|---:|---:|
| TabICLv2 | fresh | 1 | off | 3 | 2 | 2 |
| TabICLv2 | fresh | 2 | off | 2 | 0 | 0 |
| TabICLv2 | shared | 1 | off | 2 | 1 | 1 |
| TabICLv2 | shared | 1 | on | 8 | 0 | 0 |
| TabICLv2 | shared | 2 | off | 7 | 0 | 0 |
| TabICLv2 | shared | 2 | on | 8 | 0 | 0 |
| Fast | fresh | 1 | off | 7 | 1 | 1 |
| Fast | fresh | 2 | off | 7 | 0 | 0 |
| Fast | shared | 1 | off | 2 | 2 | 2 |
| Fast | shared | 2 | off | 4 | 0 | 0 |

[Schedule comparisons by dataset](tables/schedule-transitions.csv)

## Time and log loss with one reduced context slot and shared weights

Each column gives the outcome for one schedule. “Timing order-dependent” means that the timing comparison changed direction with measurement order.

| Classifier | Key/value cache | Dataset | Runs of ten | Runs of five | Alternating |
|---|---|---|---|---|---|
| TabICLv2 | off | Banknote | Projection faster and lower loss | Projection faster and lower loss | Native faster, projection lower loss |
| TabICLv2 | off | HTRU2 | Projection faster and lower loss | Projection faster and lower loss | Timing order-dependent |
| TabICLv2 | off | Electrical Grid | Projection faster and lower loss | Timing order-dependent | Timing order-dependent |
| TabICLv2 | off | Chess KR–KP | Projection faster and lower loss | Projection faster and lower loss | Timing order-dependent |
| TabICLv2 | off | BTS | Projection faster, native lower loss | Projection faster, native lower loss | Timing order-dependent |
| TabICLv2 | off | NHANES | Projection faster and lower loss | Projection faster and lower loss | Timing order-dependent |
| TabICLv2 | off | NHIS | Projection faster and lower loss | Projection faster and lower loss | Projection faster and lower loss |
| TabICLv2 | off | HIGGS | Projection faster and lower loss | Timing order-dependent | Timing order-dependent |
| TabICLv2 | on | Banknote | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | HTRU2 | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | Electrical Grid | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | Chess KR–KP | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | BTS | Native faster and lower loss | Native faster and lower loss | Native faster and lower loss |
| TabICLv2 | on | NHANES | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | NHIS | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| TabICLv2 | on | HIGGS | Native faster, projection lower loss | Native faster, projection lower loss | Native faster, projection lower loss |
| Fast | off | Banknote | Timing order-dependent | Timing order-dependent | Native faster, projection lower loss |
| Fast | off | HTRU2 | Projection faster, native lower loss | Timing order-dependent | Timing order-dependent |
| Fast | off | Electrical Grid | Timing order-dependent | Timing order-dependent | Timing order-dependent |
| Fast | off | Chess KR–KP | Projection faster and lower loss | Projection faster and lower loss | Native faster, projection lower loss |
| Fast | off | BTS | Projection faster, native lower loss | Timing order-dependent | Native faster and lower loss |
| Fast | off | NHANES | Timing order-dependent | Timing order-dependent | Native faster, projection lower loss |
| Fast | off | NHIS | Timing order-dependent | Timing order-dependent | Native faster, projection lower loss |
| Fast | off | HIGGS | Projection faster and lower loss | Projection faster and lower loss | Timing order-dependent |

## From short windows to forecasts

The [one-slot fresh-weight summaries](evidence/registered-persistence.csv) give 16 task–classifier comparisons. The expanded experiment supplies [5,760 action traces](evidence/streams.csv) and [cumulative times](evidence/stream-returns.csv). The tables above pool 25% and 50% outages. For size-specific estimates, pair native and projection rows by model, family, percent, rotation, weight, slots, kv and run.

For two alternating masks with two cached slots, the first two requests build both contexts. The remaining 18 requests estimate the saving per reuse. E2 repeated the measurements on the dedicated device before E3 tested the frozen forecasts. The dedicated runs and four-mask capacity tests are in the separate R13a numerical supplement.
