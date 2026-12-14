#Reference: Anthropic 2026, Claude Sonnet 5.5, "Python CSV bar chart to SVG" https://claude.ai/share/eae9403b-de5b-459a-9ac1-3010995fa965

#!/usr/bin/env python3
"""Bar chart of latency / bandwidth from a benchmark CSV, exported to SVG.

Two CSV layouts are supported (detected from the header):

  1) No test column  ->  bars grouped by PARTITION, one coloured bar per SYSTEM
       system,partition,avg_latency_us,avg_bandwidth_MBps,latency_samples,bandwidth_samples

  2) With test column -> bars grouped by (SYSTEM, PARTITION), one coloured bar per TEST
       system,partition,test,avg_latency_us,avg_bandwidth_MBps,latency_samples,bandwidth_samples

Usage:
    python plot_bench.py results.csv -o results.svg
    python plot_bench.py results.csv --metric latency --log
"""
import argparse
import csv
from collections import OrderedDict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Keep text as real <text> elements in the SVG (selectable, editable, smaller)
plt.rcParams["svg.fonttype"] = "none"

COLOURS = [
    "#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2",
    "#B279A2", "#EECA3B", "#9D755D", "#BAB0AC", "#FF9DA6",
]

METRICS = {
    "latency": ("avg_latency_us", "latency_samples", "Avg latency (µs)"),
    "bandwidth": ("avg_bandwidth_MBps", "bandwidth_samples", "Avg bandwidth (MB/s)"),
}


def load(path):
    """Return (groups, series, series_name).

    groups: OrderedDict[group_label] -> {series_value: [row, ...]}
    series: list of series values in order of first appearance (one colour each)
    series_name: "system" or "test" (used as legend title)
    """
    groups = OrderedDict()
    series = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        fields = [c.strip() for c in (reader.fieldnames or [])]
        has_test = "test" in fields
        series_name = "test" if has_test else "system"
        for row in reader:
            row = {k.strip(): (v or "").strip() for k, v in row.items() if k}
            if has_test:
                label = f"{row['system']}\n{row['partition']}"
                s = row["test"]
            else:
                label = row["partition"]
                s = row["system"]
            if s not in series:
                series.append(s)
            groups.setdefault(label, {}).setdefault(s, []).append(row)
    return groups, series, series_name


def value(rows, val_col, n_col):
    """Sample-weighted mean if the same series appears more than once in a group."""
    vals, weights = [], []
    for r in rows:
        try:
            v = float(r[val_col])
        except (ValueError, KeyError):
            continue
        try:
            w = float(r[n_col])
        except (ValueError, KeyError):
            w = 1.0
        vals.append(v)
        weights.append(w if w > 0 else 1.0)
    if not vals:
        return None
    return sum(v * w for v, w in zip(vals, weights)) / sum(weights)


def draw(ax, groups, series, metric, log, headroom):
    val_col, n_col, ylabel = METRICS[metric]
    n = len(series)
    bar_w = 0.8 / n

    for i, s in enumerate(series):
        xs, ys = [], []
        for g, label in enumerate(groups):
            v = value(groups[label].get(s, []), val_col, n_col)
            if v is not None:
                xs.append(g + (i - (n - 1) / 2) * bar_w)
                ys.append(v)
        ax.bar(xs, ys, width=bar_w, color=COLOURS[i % len(COLOURS)], label=s)

    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(list(groups))
    ax.set_ylabel(ylabel)
    if log:
        ax.set_yscale("log")
    ax.margins(y=headroom)  # empty space above the tallest bar
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def avoid_label_overlap(fig, axes):
    """If any neighbouring x tick labels still overlap, rotate them until they don't."""
    def overlaps(ax):
        fig.canvas.draw()
        r = fig.canvas.get_renderer()
        boxes = [t.get_window_extent(r) for t in ax.get_xticklabels() if t.get_text()]
        boxes.sort(key=lambda b: b.x0)
        return any(a.x1 > b.x0 for a, b in zip(boxes, boxes[1:]))

    if not any(overlaps(ax) for ax in axes):
        return
    for angle in (30, 45, 60, 90):
        for ax in axes:
            for t in ax.get_xticklabels():
                t.set_rotation(angle)
                t.set_ha("right")
                t.set_rotation_mode("anchor")
        fig.tight_layout()
        if not any(overlaps(ax) for ax in axes):
            return


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("-o", "--output", default="benchmark.svg")
    ap.add_argument("--metric", choices=["latency", "bandwidth", "both"], default="both")
    ap.add_argument("--log", action="store_true", help="log-scale y axis")
    ap.add_argument("--title", default="")
    ap.add_argument("--headroom", type=float, default=0.2,
                    help="extra space above the tallest bar as a fraction of the axis (default 0.2)")
    args = ap.parse_args()

    groups, series, series_name = load(args.csv)
    if not groups:
        raise SystemExit("No rows found in CSV.")
    if len(series) > len(COLOURS):
        print(f"warning: {len(series)} distinct {series_name} values, colours will repeat")

    metrics = ["latency", "bandwidth"] if args.metric == "both" else [args.metric]
    # Width per group: enough for its bars AND for its (longest line of) label
    longest = max(len(line) for label in groups for line in label.split("\n"))
    per_group = max(0.45 * len(series) + 0.4, 0.1 * longest + 0.3)
    width = max(7, per_group * len(groups) + 2)
    fig, axes = plt.subplots(len(metrics), 1, figsize=(width, 4 * len(metrics)), squeeze=False)

    for ax, m in zip(axes[:, 0], metrics):
        draw(ax, groups, series, m, args.log, args.headroom)

    # Legend sits to the right of the plot area so it never overlaps the bars
    axes[0, 0].legend(title=series_name, frameon=False,
                      loc="upper left", bbox_to_anchor=(1.01, 1.0), borderaxespad=0)
    if args.title:
        fig.suptitle(args.title, y=1.0)
    fig.tight_layout()
    avoid_label_overlap(fig, axes[:, 0])
    fig.savefig(args.output, format="svg", bbox_inches="tight", pad_inches=0.3)
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()