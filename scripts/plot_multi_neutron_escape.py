#!/usr/bin/env python3
"""Reproduce the multi-neutron escape survival-curve plot from Events ntuples.

python plot_multi_neutron_escape.py build/outputs/proton_100MeV_Vacuum_seed1.root:Vacuum \
    build/outputs/proton_100MeV_Aluminum_seed1.root:Aluminum \
    build/outputs/proton_100MeV_Tungsten_seed1.root:Tungsten \
    build/outputs/proton_100MeV_WGPu_seed1.root:WGPu \
    --ref <old_Vacuum.root>:Vacuum --ref <old_WGPu.root>:WGPu ...   # optional overlay of old runs
    --out multi_neutron_escape.png

Needs numpy, matplotlib and uproot (pip install uproot); no ROOT install required.
"""

import argparse

import matplotlib.pyplot as plt
import plot_style  # noqa: F401  (shared font sizes)
from matplotlib.ticker import MaxNLocator
import numpy as np
import uproot

COLORS = {
    "Vacuum": "#9e9e9e",
    "Aluminum": "#4169e1",
    "Tungsten": "#4caf50",
    "WGPu": "#d9413b",
}
REF_COLORS = {  # darker shade of each material for the old/reference runs
    "Vacuum": "#555555",
    "Aluminum": "#1a3a8f",
    "Tungsten": "#1e6b22",
    "WGPu": "#8b1a14",
}


def survival_curve(n_escaped: np.ndarray, n_max: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """P(>= n) for n = 0..n_max, with sqrt(N) errors: sqrt(events with >= n) / total events."""
    total = len(n_escaped)
    ns = np.arange(0, n_max + 1)
    k = np.array([(n_escaped >= n).sum() for n in ns])
    return ns, k / total, np.sqrt(k) / total


def build_curve(spec: str, panel: str | None = None):
    path, label = spec.rsplit(":", 1)
    with uproot.open(path) as f:
        column = {"downstream": "nHitDownstream", "transverse": "nHitTransverse"}.get(panel, "nEscapedTotal")
        # ponytail: pre-rename runs store nHitSide/nHitEnd; drop this once they are rerun.
        if column not in f["Events"]:
            column = {"nHitDownstream": "nHitSide", "nHitTransverse": "nHitEnd"}[column]
        n_escaped = f["Events"][column].array(library="np")
    ns, probs, errs = survival_curve(n_escaped, int(n_escaped.max()))
    keep = probs > 0
    return label, len(n_escaped), ns[keep], probs[keep], errs[keep]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="path.root:Label pairs (new runs)")
    ap.add_argument("--ref", action="append", default=[], help="path.root:Label pairs (old runs to overlay)")
    ap.add_argument("--out", default="multi_neutron_escape.png")
    ap.add_argument("--panel", choices=["downstream", "transverse"],
                    help="count neutrons entering this ScoringPanel (downstream=+x behind payload on the "
                         "beam line, transverse=+z at 90 deg to the beam); needs runs with panel tallies")
    args = ap.parse_args()

    curves = [build_curve(spec, args.panel) for spec in args.files]
    refs = [build_curve(spec, args.panel) for spec in args.ref]
    full_events = max(n for _, n, _, _, _ in curves)
    n_max = max(ns.max() for _, _, ns, _, _ in curves + refs)

    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    for label, n_events, ns, probs, errs in curves:
        color = COLORS.get(label, "black")
        name = label if n_events >= full_events else f"{label} ({n_events} evt, partial)"
        # Dashed line carries the legend entry; dots + sqrt(N) bars are drawn separately so the legend shows only the line.
        ax.plot(ns, probs, "--", color=color, lw=2, alpha=0.7, label=name)
        # ponytail: a single-event point's lower bar reaches 0, which a log axis can't draw; it runs off the bottom.
        ax.errorbar(ns, probs, yerr=errs, fmt="o", color=color, ms=8, capsize=3, elinewidth=1.2)

    ax.set_yscale("log")
    # Floor just under one event (1/N), so single-event tail points stay on the plot.
    ax.set_ylim(0.5 / full_events, 2.0)
    ax.set_xlim(-0.5, n_max + 0.5)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    what = f"Neutrons Entering {args.panel.title()} Panel" if args.panel else "Escaping Neutrons"
    ax.set_xlabel(f"{what} (per Proton)")
    ax.set_ylabel("Probability of ≥ N")
    ax.set_title(f"{args.panel.title()} Panel Multi-Neutron Escape Probability" if args.panel
                 else "Probability of Multi-Neutron Escapes")
    ax.grid(True, color="#e5e5e5")
    ax.set_axisbelow(True)
    for label, _, xs, ys, _ in refs:
        color = REF_COLORS.get(label, "dimgray")
        ax.plot(xs, ys, "-", color=color, lw=1.5, alpha=0.8, label=f"{label} (old)")
        ax.plot(xs, ys, "s", color=color, ms=6, mfc="none", mew=1.5)

    ax.legend(title="Sphere Material", handlelength=2.5,
              ncol=2 if args.ref else 1)
    fig.tight_layout()
    fig.savefig(args.out, dpi=200)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
