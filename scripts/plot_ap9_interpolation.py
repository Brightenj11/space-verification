"""How the gun turns the discrete AP9 pitch x energy table into a continuous j(alpha, E).

(a) Energy: at each tabulated pitch angle, log-log (power-law) interpolation between table energies.
(b) Pitch angle: at a fixed energy, linear interpolation between tabulated angles, mirrored about
    90 deg, zero below the smallest tabulated angle (loss cone). Shown normalized to j(90 deg).
(c) The resulting continuum, with the table's grid points overlaid.
A worked example point (QUERY_A, QUERY_E) is traced through all three panels.
Same interpolation as PMPrimaryGenerator::BuildCdf.

Usage: python scripts/plot_ap9_interpolation.py macros/ap9_pitch_1000km.csv -o plots/ap9_interpolation.png
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

import plot_style  # noqa: F401  (shared font sizes)
from plot_energies_and_angles_heatmap import flux_at_energy, read_table

QUERY_A, QUERY_E = 72.0, 35.0  # deg, MeV: off-grid in both axes
SLICE_E = [1, 10, 100, 400]    # MeV, energies drawn in panel (b)


def j_angle(angles, j_at_e, a):
    """Linear in pitch angle, mirrored about 90 deg, 0 inside the loss cone."""
    folded = np.minimum(a, 180 - a)
    return np.where(folded < angles[0], 0, np.interp(folded, angles, j_at_e))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", nargs="?", default="macros/ap9_pitch_1000km.csv")
    p.add_argument("-o", "--out", default="plots/ap9_interpolation.png")
    o = p.parse_args()
    angles, energies, flux = read_table(o.csv)

    e_fine = np.geomspace(energies[0], energies[-1], 400)
    j_fine = np.array([flux_at_energy(energies, flux, e) for e in e_fine]).T  # [table angle][e]
    a_fine = np.linspace(40, 140, 401)
    colors = plt.cm.viridis(np.linspace(0, 0.9, len(angles)))

    # Worked example: energy step first (at the two bracketing angles), then the angle step.
    jq_rows = flux_at_energy(energies, flux, QUERY_E)
    k = np.searchsorted(angles, QUERY_A)
    jq = j_angle(angles, jq_rows, QUERY_A)

    fig, axs = plt.subplots(1, 3, figsize=(21, 6.5), constrained_layout=True)

    # (a) energy interpolation
    ax = axs[0]
    for i, (a, c) in enumerate(zip(angles, colors)):
        ax.loglog(e_fine, j_fine[i], color=c, lw=1.5, label=f"{a:g}°")
        ax.loglog(energies, flux[i], "o", color=c, ms=5)
    for i in (k - 1, k):
        ax.plot(QUERY_E, jq_rows[i], "*", color="crimson", ms=14, mec="k", zorder=5)
    ax.axvline(QUERY_E, color="crimson", ls=":", lw=1)
    ax.set_xlabel("Proton Energy (MeV)")
    ax.set_ylabel("j (#/cm²/s/sr/MeV)")
    ax.set_title("(a) Energy: power law between table points")
    ax.legend(title="Pitch angle", ncol=2, loc="lower left")
    ax.set_ylim(1e-8, None)
    ax.grid(True, which="major", alpha=0.3)

    # (b) pitch-angle interpolation, each energy normalized to its 90 deg value
    ax = axs[1]
    for e, c in zip(SLICE_E, plt.cm.plasma(np.linspace(0, 0.8, len(SLICE_E)))):
        row = flux_at_energy(energies, flux, e)
        ax.plot(a_fine, j_angle(angles, row, a_fine) / row[-1], color=c, lw=1.5, label=f"{e:g} MeV")
        ax.plot(np.r_[angles, 180 - angles[:-1]], np.r_[row, row[:-1]] / row[-1], "o", color=c, ms=5)
    ax.plot(a_fine, j_angle(angles, jq_rows, a_fine) / jq_rows[-1], "--", color="crimson", lw=1.2)
    ax.plot(angles[[k - 1, k]], jq_rows[[k - 1, k]] / jq_rows[-1], "*", color="crimson", ms=10, mec="k")
    ax.plot(QUERY_A, jq / jq_rows[-1], "*", color="crimson", ms=16, mec="k", zorder=5,
            label=f"{QUERY_A:g}°, {QUERY_E:g} MeV")
    ax.axvspan(40, angles[0], color="0.85")
    ax.axvspan(180 - angles[0], 140, color="0.85")
    ax.text(50, 0.5, "loss cone\nj = 0", ha="center")
    ax.axvline(90, color="0.5", ls=":", lw=1)
    ax.set_xlabel("Pitch Angle (degrees)")
    ax.set_ylabel("j / j(90°)")
    ax.set_title("(b) Pitch angle: linear, mirrored about 90°")
    ax.set_xlim(40, 140)
    ax.legend(loc="upper left", fontsize=plot_style.FS - 2)
    ax.grid(True, alpha=0.3)

    # (c) the continuum
    ax = axs[2]
    J = np.array([j_angle(angles, j_fine[:, ie], a_fine) for ie in range(len(e_fine))])  # [e][a]
    floor = 1e-10 * J.max()
    mesh = ax.pcolormesh(a_fine, e_fine, np.ma.masked_less(J, floor), shading="auto",
                         norm=LogNorm(floor, J.max()), cmap="viridis")
    ax.set_facecolor("0.85")
    A, E = np.meshgrid(np.r_[angles, 180 - angles[:-1]], energies)
    ax.plot(A, E, "w.", ms=3)
    ax.plot(QUERY_A, QUERY_E, "*", color="crimson", ms=16, mec="k")
    ax.set_yscale("log")
    ax.set_xlabel("Pitch Angle (degrees)")
    ax.set_ylabel("Proton Energy (MeV)")
    ax.set_title("(c) Continuous j(α, E); dots = AP9 table")
    fig.colorbar(mesh, ax=ax, label="j (#/cm²/s/sr/MeV)")

    fig.savefig(o.out, dpi=200)
    print(f"j({QUERY_A:g}°, {QUERY_E:g} MeV) = {jq:.4e}  (from {jq_rows[k-1]:.4e} @ {angles[k-1]:g}°,"
          f" {jq_rows[k]:.4e} @ {angles[k]:g}°)")
    print(f"wrote {o.out}")


if __name__ == "__main__":
    main()
