"""Plot loss and elapsed time for the first request and the first ten requests during an outage."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from aggregate import FAMILIES, load
from serving import FAMILY_LABELS, MODEL_LABELS


def draw_figure(comparisons, output):
    data = load(comparisons, "family-contrasts")
    data = data.query(
        "kind == 'onset' and cache == 'resident' and action == 'projection' and alternative == 'native'"
    )
    fig, axes = plt.subplots(2, 2, figsize=(4.85, 5.75), sharey=True)
    series = [(1, "o", -0.14, "#1e577b"), (10, "s", 0.14, "#a45216")]
    outcomes = [
        ("delta_loss", "Difference in log loss (nats)"),
        ("delta_seconds", "Difference in total time (s)"),
    ]
    for col, (model, name) in enumerate(MODEL_LABELS.items()):
        for row, (metric, title) in enumerate(outcomes):
            ax = axes[row, col]
            for volume, marker, offset, color in series:
                points = data[(data.model == model) & (data.volume == volume)].set_index("family")
                if not points.index.is_unique or set(points.index) != set(FAMILIES):
                    raise ValueError(f"Incomplete onset contrasts for {model} at {volume} requests")
                for y, family in enumerate(FAMILIES):
                    point = points.loc[family]
                    hollow = metric == "delta_seconds" and point.time_sign_changes
                    ax.plot(
                        point[metric],
                        y + offset,
                        marker=marker,
                        ls="none",
                        mfc="none" if hollow else color,
                        mec=color,
                        ms=3.7,
                        mew=0.85,
                    )
            if row == 0:
                ax.set_title(name, fontsize=9)
            ax.set_xlabel(title, fontsize=7.6)
            ax.axvline(0, color="#777777", lw=0.65, zorder=0)
            ax.spines[["right", "top"]].set_visible(False)
            ax.tick_params(labelsize=7, length=2.5)
            ax.set_yticks(range(len(FAMILIES)), [FAMILY_LABELS[f] for f in FAMILIES])
            ax.set_ylim(len(FAMILIES) - 0.45, -0.55)
            ax.grid(axis="y", lw=0.25, color="#cacaca", zorder=0)
    handles = [
        Line2D([], [], marker=marker, color=color, ls="none", ms=4, label=label)
        for (_, marker, _, color), label in zip(series, ["First request", "First 10 requests"])
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.subplots_adjust(left=0.235, right=0.98, bottom=0.12, top=0.96, hspace=0.36, wspace=0.20)
    fig.savefig(output, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
