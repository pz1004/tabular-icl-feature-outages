# Serving decisions when outages persist or alternate

The same 20 requests were served with their two outages grouped into consecutive runs or alternating. Fresh weights were loaded when a reduced context was built. Shared weights were reused across contexts. Fast denotes TabPFN-3.5-Fast.

## Table S1. Datasets with a change in serving outcome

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

## Table S2. Time and log loss with one reduced context slot and shared weights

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

[Paired elapsed times and losses](tables/operator-choices.csv)
