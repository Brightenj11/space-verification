"""Slide version of plot_ap9_interpolation.py panel (a): AP9 table values (dots) and the interpolated
spectrum the gun samples from (lines), one curve per pitch angle. No title or grid.

Energy: log-log (power law) between table energies, linear where one end is 0. Same as PMPrimaryGenerator::BuildCdf.

Usage: python scripts/plot_ap9_interpolation_simple.py macros/ap9_pitch_1000km.csv -o plots/ap9_interpolation_simple.png
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np

import plot_style  # noqa: F401  (shared font sizes)
from plot_energies_and_angles_heatmap import flux_at_energy, read_table


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", nargs="?", default="macros/ap9_pitch_1000km.csv")
    p.add_argument("-o", "--out", default="plots/ap9_interpolation_simple.png")
    o = p.parse_args()
    angles, energies, flux = read_table(o.csv)

    e_fine = np.geomspace(energies[0], energies[-1], 400)
    j_fine = np.array([flux_at_energy(energies, flux, e) for e in e_fine]).T  # [table angle][e]
    colors = plot_style.CMAP(np.linspace(0, 1, len(angles)))

    fig, ax = plt.subplots(figsize=(9, 6.5), constrained_layout=True)
    for i, (a, c) in enumerate(zip(angles, colors)):
        ax.loglog(e_fine, j_fine[i], color=c, label=f"{a:g}°")
        ax.loglog(energies, flux[i], "o", color=c)
    ax.set_xlabel("Proton Energy (MeV)")
    ax.set_ylabel("Flux (#/cm²/s/sr/MeV)")
    ax.set_ylim(1e-8, None)
    ax.legend(title="Pitch angle", ncol=2, loc="lower left")

    fig.savefig(o.out, dpi=200)
    print(f"wrote {o.out}")


if __name__ == "__main__":
    main()
