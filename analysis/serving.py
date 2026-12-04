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
        "# Serving decisions when outages persist or alternate",
        "",
        "The same 20 requests were served with their two outages grouped into consecutive runs or "
        "alternating. Fresh weights were loaded when a reduced context was built. Shared weights "
        "were reused across contexts. Fast denotes TabPFN-3.5-Fast.",
        "",
        "## Table S1. Datasets with a change in serving outcome",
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
            "## Table S2. Time and log loss with one reduced context slot and shared weights",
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
    lines.extend(["", "[Paired elapsed times and losses](tables/operator-choices.csv)", ""])
    return "\n".join(lines)
