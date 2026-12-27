"""Format supplementary comparisons across serving schedules."""

from aggregate import FAMILIES, MODELS, load

MODEL_LABELS = {"tabicl": "TabICLv2", "fast": "Fast"}
FAMILY_LABELS = {
    "banknote": "Banknote",
    "htru": "HTRU2",
    "grid": "Electrical Grid",
    "chess": "Chess KR–KP",
    "bts": "BTS",
    "nhanes": "NHANES",
    "nhis": "NHIS",
    "higgs": "HIGGS",
}


def render_serving_supplement(tables):
    """Format the schedule transition counts and shared-weight comparisons."""
    transitions = load(tables, "schedule-transitions")
    lines = [
        "# E1 short streams on the shared GPU",
        "",
        "These tables compare native handling (N) with inline projection (I) over 20 requests "
        "on the shared RTX 2080 Ti. For each outage size, the same query–mask pairs appear in "
        "runs of ten, runs of five and strict alternation (one request per mask at a time). "
        "Fast denotes TabPFN-3.5-Fast.",
        "",
        "The full context starts ready and the reduced slots start empty. A miss builds a "
        "reduced context before the reply. Fresh weights reload the network at each build. "
        "Shared weights let the contexts reuse the resident network. For example, with strict "
        "alternation and shared weights, cached TabICLv2 on Chess built 20 times with one slot "
        "and twice with two slots.",
        "",
        "In [the configuration summaries](tables/operator-choices.csv), `delta_seconds` and "
        "`delta_loss` are projection minus native. Negative values favor projection. The "
        "retrospective E3 loss screen in Section 5.4 uses the reverse subtraction, calibrated "
        "native minus projected loss in nats per request.",
        "",
        "## Changes between grouped and alternating masks",
        "",
        "Each setting compares runs of ten requests per outage with strict alternation on eight datasets. "
        "A dataset contributes to the first count when both schedules have distinct losses and the "
        "same method is faster across measurement orders within each schedule. The next two counts "
        "describe changes between schedules among those datasets.",
        "",
        "| Classifier | Weights | Reduced context slots | Key/value cache | Both schedules resolved "
        "| Faster method changed | Faster or lower-loss method changed |",
        "|---|---|---:|---|---:|---:|---:|",
    ]
    for model in MODELS:
        subset = transitions[transitions.model == model]
        for (weight, slots, cached), cells in subset.groupby(["weight", "slots", "kv"]):
            lines.append(
                f"| {MODEL_LABELS[model]} | {weight} | {slots} | {'on' if cached else 'off'} "
                f"| {int(cells.order_stable_endpoints.sum())} | {int(cells.stable_speed_reversal.sum())} "
                f"| {int(cells.stable_choice_change.sum())} |"
            )
    lines.extend(
        [
            "",
            "[Schedule comparisons by dataset](tables/schedule-transitions.csv)",
            "",
            "## Time and log loss with one reduced context slot and shared weights",
            "",
            "Each column gives the outcome for one schedule. “Timing order-dependent” means that the "
            "timing comparison changed direction with measurement order.",
            "",
            "| Classifier | Key/value cache | Dataset | Runs of ten | Runs of five | Alternating |",
            "|---|---|---|---|---|---|",
        ]
    )
    outcomes = {
        "projection dominates": "Projection faster and lower loss",
        "native dominates": "Native faster and lower loss",
        "native faster, projection lower loss": "Native faster, projection lower loss",
        "projection faster, native lower loss": "Projection faster, native lower loss",
        "timing order indeterminate": "Timing order-dependent",
        "incomplete": "Incomplete",
        "tied endpoint": "Time or loss tied",
    }
    choices = load(tables, "operator-choices")
    one_slot = choices[(choices.weight == "shared") & (choices.slots == 1)]
    relations = one_slot.set_index(["model", "kv", "family", "run"]).relation
    for model, cached in [("tabicl", False), ("tabicl", True), ("fast", False)]:
        for family in FAMILIES:
            cells = [outcomes[relations.loc[model, cached, family, run]] for run in (10, 5, 1)]
            dataset = FAMILY_LABELS[family]
            lines.append(
                f"| {MODEL_LABELS[model]} | {'on' if cached else 'off'} | {dataset} | "
                + " | ".join(cells)
                + " |"
            )
    lines.extend(
        [
            "",
            "## From short windows to forecasts",
            "",
            "The [one-slot fresh-weight summaries](evidence/registered-persistence.csv) give "
            "16 task–classifier comparisons. The expanded experiment supplies "
            "[5,760 action traces](evidence/streams.csv) and [cumulative times](evidence/stream-returns.csv). "
            "The tables above pool 25% and 50% outages. For size-specific estimates, pair "
            "native and projection rows by model, family, percent, rotation, weight, slots, "
            "kv and run.",
            "",
            "For two alternating masks with two cached slots, the first two requests build "
            "both contexts. The remaining 18 requests estimate the saving per reuse. "
            "E2 repeated the measurements on the dedicated device before E3 tested the "
            "frozen forecasts. The dedicated runs and four-mask capacity tests are in the "
            "separate R13a numerical supplement.",
            "",
        ]
    )
    return "\n".join(lines)
