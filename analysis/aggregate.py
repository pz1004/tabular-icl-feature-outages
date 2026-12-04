"""Public table replay from per-mask losses, paired trace totals and grouped singleton sums."""

import numpy as np
import pandas as pd

FAMILIES = ["banknote", "htru", "grid", "chess", "bts", "nhanes", "nhis", "higgs"]
SPLITS = [4201, 4207, 4211]
TIES = list(range(6101, 6109))
MODELS = ["tabicl", "fast"]
KEY = ["model", "family"]
COHORT = ["model", "cohort"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(folder, name):
    return pd.read_csv(folder / (name + ".csv"), float_precision="round_trip")


def save(folder, name, table):
    table.to_csv(folder / (name + ".csv"), index=False, float_format="%.17g")


def cohort(f):
    return "previously screened" if f in FAMILIES[:4] else "newly prepared"


def weighted(frame, metrics, extra=()):
    keys = KEY + list(extra)
    cells = frame.groupby(keys + ["split", "percent", "stratum"], as_index=False)[metrics].mean()
    require(cells.groupby(keys + ["split"]).size().eq(4).all(), "Missing primary cell")
    splits = cells.groupby(keys + ["split"], as_index=False)[metrics].mean()
    require(splits.groupby(keys).size().eq(3).all(), "Missing split")
    return splits.groupby(keys, as_index=False)[metrics].mean()


def threshold_intervals(source, masks):
    endpoints = load(source, "registered-sensitivity")[
        KEY + ["effect", "low", "high"]
    ].drop_duplicates()
    require(
        len(endpoints) == len(MODELS) * len(FAMILIES) and not endpoints.duplicated(KEY).any(),
        "Expected one primary interval per classifier and dataset",
    )
    # A mask appearing in two selection strata contributes once to the mask counts.
    pair_keys = KEY + ["split", "job"]
    pairs = masks.drop_duplicates(pair_keys)
    flags = load(source.parent / "comparisons", "mask-scores").query("action == 'donor'")
    flags = flags.rename(columns={"seed": "split"})
    pairs = pairs.merge(
        flags[pair_keys + ["equals_projection"]], on=pair_keys, how="left", validate="one_to_one"
    )
    require(pairs.equals_projection.notna().all(), "Missing donor probability comparisons")
    by_dataset = pairs.groupby(KEY)
    results = []
    for row in endpoints.itertuples(index=False):
        subset = by_dataset.get_group((row.model, row.family))
        differences = subset.donor - subset.projection
        exact = int(subset.equals_projection.sum())
        for band in [0.005, 0.01, 0.02]:
            if exact == len(subset):
                interpretation = "identical probabilities"
            elif row.low > band:
                interpretation = "interval above positive band"
            elif row.high < -band:
                interpretation = "interval below negative band"
            elif row.low >= -band and row.high <= band:
                interpretation = "interval within band"
            else:
                interpretation = "interval crosses a band boundary"
            results.append(
                dict(
                    model=row.model,
                    family=row.family,
                    band=band,
                    effect=row.effect,
                    low=row.low,
                    high=row.high,
                    interpretation=interpretation,
                    distinct_split_mask_pairs=len(subset),
                    masks_above=int((differences > band).sum()),
                    masks_below=int((differences < -band).sum()),
                    exact_masks=exact,
                )
            )
    return pd.DataFrame(results)


def baseline(source, dest):
    b = load(source, "registered-mask-loss")
    require(
        b[["model", "job"]].drop_duplicates().shape[0] == 370
        and not b.duplicated(["model", "job", "percent", "stratum"]).any(),
        "Registered mask inventory",
    )
    cols = ["prior", "clean", "native", "projection", "donor", "uniform"]
    f = weighted(b, cols)
    f["cohort"] = f.family.map(cohort)
    f["prior_minus_clean"] = f.prior - f.clean
    f["donor_minus_projection"] = f.donor - f.projection
    save(dest, "cohort-family", f)
    save(
        dest,
        "cohort-summary",
        f.groupby(COHORT, as_index=False)[
            cols + ["prior_minus_clean", "donor_minus_projection"]
        ].mean(),
    )
    cuts = []
    for (m, c), d in f.groupby(COHORT):
        for th in [0.005, 0.01, 0.02]:
            v = d.donor_minus_projection
            cuts.append(
                dict(
                    model=m,
                    cohort=c,
                    threshold=th,
                    projection_lower=int((v > th).sum()),
                    donor_lower=int((v < -th).sum()),
                    within=int((v.abs() <= th).sum()),
                    families=len(v),
                )
            )
    save(dest, "registered-threshold-counts", pd.DataFrame(cuts))
    save(dest, "registered-threshold-intervals", threshold_intervals(source, b))
    prev = load(source, "registered-onset")
    cols = ["native_loss", "projection_loss", "native_seconds", "projection_seconds"]
    r = prev.groupby(KEY, as_index=False)[cols].mean()
    r["delta_loss"] = r.projection_loss - r.native_loss
    r["delta_seconds"] = r.projection_seconds - r.native_seconds
    save(dest, "six-row", r)
    b = b.drop_duplicates(["model", "job"]).copy()
    b["gap"] = b.donor - b.projection
    adverse = []
    for k, g in b.groupby(KEY):
        for direction, idx in [("projection", g.gap.idxmin()), ("donor", g.gap.idxmax())]:
            adverse.append(
                dict(
                    g.loc[idx, ["model", "family", "split", "job", "mask", "gap"]],
                    adverse_to=direction,
                )
            )
    save(dest, "adverse-registered", pd.DataFrame(adverse))
    return f


def ties(source, dest, base):
    d = load(source, "tie-mask-loss")
    keys = ["model", "family", "split", "job"]
    require(
        len(d) == 2960
        and not d.duplicated(keys + ["tie_seed"]).any()
        and d.groupby(keys).tie_seed.agg(set).map(lambda v: v == set(TIES)).all(),
        "Missing or duplicated tie scores",
    )
    b = load(source, "registered-mask-loss")
    v = d.merge(
        b[keys + ["percent", "stratum", "projection", "mask"]],
        on=keys,
        how="left",
        validate="many_to_many",
    )
    require(v.stratum.notna().all() and len(v) == len(b) * 8, "Unmatched tie job")
    f = weighted(v, ["loss"], ["tie_seed"]).rename(columns={"loss": "randomized_donor"})
    f = f.merge(base, on=KEY, validate="many_to_one")
    f["randomized_gap"] = f.randomized_donor - f.projection
    f["change_in_gap"] = f.randomized_donor - f.donor
    save(dest, "tie-family-seed", f)
    cols = [
        "prior",
        "projection",
        "donor",
        "uniform",
        "randomized_donor",
        "randomized_gap",
        "change_in_gap",
    ]
    suite = f.groupby(["model", "tie_seed"], as_index=False)[cols].mean()
    save(dest, "tie-eight-family-seed", suite)
    stats = pd.concat([f, suite.assign(family="eight-family mean")], ignore_index=True).groupby(KEY)
    r = stats.agg(
        randomized_gap_mean=("randomized_gap", "mean"),
        randomized_gap_min=("randomized_gap", "min"),
        randomized_gap_max=("randomized_gap", "max"),
        registered_gap=("donor_minus_projection", "first"),
        prior=("prior", "first"),
        uniform=("uniform", "first"),
        projection=("projection", "first"),
        registered_donor=("donor", "first"),
        randomized_donor_mean=("randomized_donor", "mean"),
    ).reset_index()
    r["registered_gap"] = r.registered_donor - r.projection
    save(dest, "tie-range", r)
    cuts = []
    for (m, c, s), g in f.groupby(["model", "cohort", "tie_seed"]):
        for th in [0.005, 0.01, 0.02]:
            cut = g.randomized_gap
            cuts.append(
                dict(
                    model=m,
                    cohort=c,
                    tie_seed=s,
                    threshold=th,
                    projection_lower=int((cut > th).sum()),
                    donor_lower=int((cut < -th).sum()),
                    within=int((cut.abs() <= th).sum()),
                )
            )
    save(dest, "tie-threshold-counts", pd.DataFrame(cuts))
    masks = v.drop_duplicates(keys + ["tie_seed"]).copy()
    masks["gap"] = masks.loss - masks.projection
    adv = []
    for _, g in masks.groupby(KEY + ["tie_seed"]):
        for act, idx in [("projection", g.gap.idxmin()), ("donor", g.gap.idxmax())]:
            adv.append(
                dict(
                    g.loc[idx, ["model", "family", "split", "job", "mask", "tie_seed", "gap"]],
                    adverse_to=act,
                )
            )
    save(dest, "adverse-randomized", pd.DataFrame(adv))


def singleton(source, dest):
    g = load(source, "singleton-group-sums")
    require(
        not g.duplicated(KEY + ["split", "group"]).any()
        and len(g.groupby(KEY)) == 16
        and (g.groupby(KEY + ["split"]).n.sum() == 64).all(),
        "Incomplete singleton group sums",
    )
    cols = ["native_loss", "native_seconds", "projection_loss", "projection_seconds"]
    result = []
    for (model, family), d in g.groupby(KEY):
        rng = np.random.default_rng(61231)
        n_groups = int(d.group.max() + 1)
        require(
            set(d.group) == set(range(n_groups)) and sorted(d.split.unique()) == SPLITS,
            "Singleton groups",
        )
        mats = []
        for split in SPLITS:
            v = d[d.split == split].set_index("group").reindex(range(n_groups), fill_value=0)
            mats.append(v[["n", *cols]].to_numpy())
        totals = np.array([x.sum(axis=0) for x in mats])
        point = (totals[:, 1:] / totals[:, :1]).mean(axis=0)
        draws = []
        valid = 0
        rejected = 0
        while valid < 5000:
            counts = rng.multinomial(
                n_groups, np.full(n_groups, 1 / n_groups), size=min(64, 5000 - valid)
            )
            terms = np.stack([counts @ mat for mat in mats])
            good = (terms[:, :, 0] > 0).all(axis=0)
            rejected += int((~good).sum())
            if good.any():
                part = (terms[:, good, 1:] / terms[:, good, :1]).mean(axis=0)
                draws.append(part[:, 2:] - part[:, :2])
                valid += len(part)
        ci = np.quantile(np.vstack(draws), [0.025, 0.975], axis=0)
        result.append(
            dict(
                model=model,
                family=family,
                records=192,
                groups=n_groups,
                redrawn=rejected,
                **dict(zip(cols, point)),
                delta_loss=point[2] - point[0],
                loss_lo=ci[0, 0],
                loss_hi=ci[1, 0],
                delta_seconds=point[3] - point[1],
                seconds_lo=ci[0, 1],
                seconds_hi=ci[1, 1]
            )
        )
    r = pd.DataFrame(result)
    save(dest, "expanded-first-response", r)
    b = weighted(load(source, "matched-batch"), ["native", "projection"])
    b["delta_loss"] = b.projection - b.native
    save(dest, "matched-batch", b)
    base = load(dest, "cohort-family")
    b = b.rename(columns={"delta_loss": "matched_batch"})
    merged = (
        r[KEY + ["delta_loss", "loss_lo", "loss_hi"]]
        .rename(columns={"delta_loss": "expanded_singleton"})
        .merge(b[KEY + ["matched_batch"]], on=KEY)
        .merge(
            load(dest, "six-row")[KEY + ["delta_loss"]].rename(columns={"delta_loss": "six_row"}),
            on=KEY,
        )
    )
    merged = merged.merge(base[KEY + ["native", "projection"]], on=KEY)
    merged["registered_full_batch"] = merged.projection - merged.native
    save(dest, "serving-mode-comparison", merged.drop(columns=["native", "projection"]))


def relation(loss_delta, time_delta, unstable):
    if unstable:
        return "timing order indeterminate"
    if time_delta == 0 or loss_delta == 0:
        return "tied endpoint"
    if loss_delta < 0:
        return "projection dominates" if time_delta < 0 else "native faster, projection lower loss"
    return "native dominates" if time_delta > 0 else "projection faster, native lower loss"


def streams(source, dest):
    df = load(source, "streams")
    config = KEY + ["weight", "slots", "kv"]
    keys = config + ["run", "percent", "rotation"]
    require(
        len(df) == 5760 and not df.duplicated(keys + ["action"]).any(),
        "Missing or duplicated traces",
    )
    returns = load(source, "stream-returns")
    order_keys = keys + ["action"]
    require(not returns.duplicated(order_keys + ["return_index"]).any(), "Duplicate return")
    available = df.dropna(subset=["seconds"]).set_index(order_keys).sort_index()
    require(len(returns) == 20 * len(available), "Missing cumulative returns")
    positions = returns.groupby(order_keys, sort=False).cumcount().to_numpy() + 1
    require(
        np.array_equal(positions, returns.return_index)
        and (returns.elapsed > 0).all()
        and (returns.groupby(order_keys, sort=False).elapsed.diff().dropna() > 0).all(),
        "Reordered or invalid elapsed time",
    )
    last = returns[returns.return_index == 20].set_index(order_keys).sort_index()
    require(
        last.index.equals(available.index) and np.array_equal(last.elapsed, available.seconds),
        "Trace total differs from last return",
    )
    require(
        set(df.action) == {"projection", "native"}
        and set(df.status) <= {"complete", "memory-limited", "probability-parity-failed"},
        "Unknown status or action",
    )
    family = []
    forecasts = []
    for vals, d in df.groupby(config + ["run"]):
        info = dict(zip(config + ["run"], vals))
        require(
            len(d) == 24 and len(d.groupby(["percent", "rotation"])) == 12, "Incomplete family grid"
        )
        complete = d[d.status == "complete"]
        nc = complete.shape[0] // 2
        if nc < 12:
            family.append(
                dict(
                    info,
                    complete_trace_pairs=nc,
                    relation="incomplete",
                    failures=" | ".join(sorted(set(d.failure.dropna()))),
                )
            )
            continue
        m = d.pivot(index=["percent", "rotation"], columns="action", values=["seconds", "loss"])
        delta = m["seconds"].projection - m["seconds"].native
        require(np.isfinite(m.to_numpy()).all(), "Nonfinite timing evidence")
        rot = delta.groupby("rotation").mean()
        changes = sum(
            len(set(np.sign(g))) > 1
            for _, g in delta.groupby(
                [
                    delta.index.get_level_values("percent"),
                    delta.index.get_level_values("rotation") % 3,
                ]
            )
        )
        unstable = changes > 0 or len(set(np.sign(rot))) > 1
        dl = float((m["loss"].projection - m["loss"].native).mean())
        dt = float(delta.mean())
        info.update(
            complete_trace_pairs=nc,
            delta_seconds=dt,
            delta_loss=dl,
            order_changes=changes,
            min_rotation=float(rot.min()),
            max_rotation=float(rot.max()),
            relation=relation(dl, dt, unstable),
        )
        for a in ["native", "projection"]:
            z = d[d.action == a]
            for k in [
                "seconds",
                "loss",
                "setup",
                "initialization",
                "builds",
                "evictions",
                "checkpoint_loads",
                "disk_reads",
                "resident_seconds",
            ]:
                info[a + "_" + k] = z[k].mean()
            info[a + "_peak_gpu_bytes"] = z.peak_gpu_reserved.max()
        family.append(info)
        if info["run"] == 5:
            usable = d.dropna(subset=["forecast"])
            if len(usable) != 24:
                continue
            wide = usable.pivot(
                index=["percent", "rotation"], columns="action", values=["seconds", "forecast"]
            )
            measured_sign = np.sign(wide.seconds.projection - wide.seconds.native)
            forecast_sign = np.sign(wide.forecast.projection - wide.forecast.native)
            fi = {k: info[k] for k in config}
            for a in ["projection", "native"]:
                err = wide.seconds[a] - wide.forecast[a]
                fi[a + "_predicted_seconds"] = wide.forecast[a].mean()
                fi[a + "_mae"] = err.abs().mean()
                fi[a + "_bias"] = err.mean()
            fi.update(
                pair_mismatches=int((measured_sign != forecast_sign).sum()),
                pairs=len(wide),
                measured_faster_sign=int(np.sign(dt)),
                predicted_faster_sign=int(
                    np.sign((wide.forecast.projection - wide.forecast.native).mean())
                ),
            )
            fi["family_speed_choice_changed"] = (
                fi["measured_faster_sign"] != fi["predicted_faster_sign"]
            )
            forecasts.append(fi)
    f = pd.DataFrame(family)
    save(dest, "operator-choices", f)
    save(
        dest,
        "five-request-predictions",
        pd.DataFrame(forecasts, columns=list(forecasts[0]) if forecasts else config + ["pairs"]),
    )
    trans = []
    for vals, d in f.groupby(config):
        dd = d.set_index("run")
        require(set(dd.index) == {1, 5, 10}, "Missing run length")
        r = {
            k: dd.loc[n, "relation"] for k, n in [("grouped", 10), ("five", 5), ("alternating", 1)]
        }
        ok = all(
            v not in ("incomplete", "timing order indeterminate", "tied endpoint")
            for v in [r["grouped"], r["alternating"]]
        )
        trans.append(
            dict(
                zip(config, vals),
                **r,
                order_stable_endpoints=ok,
                stable_speed_reversal=bool(
                    ok
                    and np.sign(dd.loc[1, "delta_seconds"]) != np.sign(dd.loc[10, "delta_seconds"])
                ),
                stable_choice_change=bool(ok and r["grouped"] != r["alternating"])
            )
        )
    transitions = pd.DataFrame(trans)
    save(dest, "schedule-transitions", transitions)
    registered = load(source, "registered-persistence").set_index(KEY)
    lookup = transitions.set_index(config)
    controls = []
    for m in MODELS:
        for fam in FAMILIES:
            observed = registered.loc[m, fam]
            fresh = lookup.loc[(m, fam, "fresh", 1, False)]
            shared = lookup.loc[(m, fam, "shared", 1, False)]
            kv = lookup.loc[(m, fam, "shared", 1, True)] if m == "tabicl" else None
            pool = [fresh, shared] + ([kv] if kv is not None else [])
            reference_choices = (fresh.grouped, fresh.alternating)
            same = all(
                row.stable_choice_change and (row.grouped, row.alternating) == reference_choices
                for row in pool
            )
            two = lookup.loc[(m, fam, "shared", 2, m == "tabicl")]
            controls.append(
                dict(
                    model=m,
                    family=fam,
                    registered_speed_reversal=observed.stable_time_reversal,
                    fresh_one_slot=fresh.stable_speed_reversal,
                    shared_one_slot=shared.stable_speed_reversal,
                    kv_one_slot=kv.stable_speed_reversal if kv is not None else None,
                    shared_two_slots=two.stable_speed_reversal,
                    same_joint_transition_across_one_slot_controls=same,
                    grouped=fresh.grouped if same else "",
                    alternating=fresh.alternating if same else "",
                    stable_reversal_across_one_slot_controls=all(
                        row.stable_speed_reversal for row in pool
                    )
                    and same,
                )
            )
    save(dest, "cache-transitions", pd.DataFrame(controls))


def rebuild_tables(evidence, tables):
    """Compute all tabular results from the public analysis inputs."""
    tables.mkdir()
    base = baseline(evidence, tables)
    ties(evidence, tables, base)
    singleton(evidence, tables)
    streams(evidence, tables)
