"""Trapped protons (AP9) and electrons (AE9) vs altitude, from the Irene runs in inclination_altitude_AP9_data.

For each Irene file (one altitude x inclination, ~2 days of 1-min orbit points, omni differential flux), the
spectrum is integrated over time and divided by the duration (orbit average), then averaged over the
inclinations (10, 40, 60, 90 deg) at each altitude. From that spectrum j(E):
  - integral_flux_p_e_vs_altitude.png : int j dE (#/cm^2/s over the tabulated band)
  - mean_energy_p_e_vs_altitude.png   : flux-weighted mean energy int E j dE / int j dE
  - spectra_p_e_by_altitude.png       : j(E) at a few altitudes, with the 100 MeV / 1 MeV benchmark energies marked

Usage: python3 van_allen_belt_p_e_energies.py
"""
import glob, os, re, sys
import numpy as np
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plot_style  

DATA = os.path.join(HERE, "..", "..", "inclination_altitude_AP9_data")
MODELS = {"AP9": ("Protons", 100.0), "AE9": ("Electrons", 1.0)}  # name, benchmark energy (MeV)
SPECTRA_ALTS = [300, 800, 1500, 2000]  # km, subset drawn on the spectra plot


def orbit_avg_spectrum(path):
    """Time-averaged omni differential flux (#/cm^2/s/MeV) per energy for one Irene file, plus the energy grid."""
    energies = next(np.array(l.split(":")[1].split(), float) for l in open(path) if l.startswith("# Energy levels"))
    d = np.loadtxt(path, delimiter=",", comments="#")
    t_days, diff_flux = d[:, 0], d[:, 4:]                   # cols: mjd, x, y, z, then one per energy
    return np.trapezoid(diff_flux, t_days, axis=0) / (t_days[-1] - t_days[0]), energies


fig, ax = plt.subplots(figsize=(10, 6))
fig_e, ax_e = plt.subplots(figsize=(10, 6))
fig_s, axs = plt.subplots(1, 2, figsize=(15, 6))
for ax_sp, (model, (name, e_bench)) in zip(axs, MODELS.items()):
    per_alt, grids = {}, []  # alt -> {inc: orbit-averaged spectrum}
    for f in glob.glob(os.path.join(DATA, f"*km_*deg_omni.{model}.output_mean_flux.txt")):
        alt, inc = map(int, re.match(r"(\d+)km_(\d+)deg", os.path.basename(f)).groups())
        per_alt.setdefault(alt, {})[inc], e = orbit_avg_spectrum(f)
        grids.append(e)
    # some AP9 runs stop at 700 MeV instead of 1200 MeV; keep the grid every file shares (all start at the same energy)
    energies = min(grids, key=len)
    assert all(np.array_equal(g[:len(energies)], energies) for g in grids), "energy grids differ"
    alts = sorted(per_alt)
    spec = {a: np.mean([s[:len(energies)] for s in per_alt[a].values()], axis=0) for a in alts}  # inclination avg
    flux = np.array([np.trapezoid(spec[a], energies) for a in alts])
    mean_e = np.array([np.trapezoid(spec[a] * energies, energies) for a in alts]) / flux
    for a, m, me in zip(alts, flux, mean_e):
        print(f"{model} {a:>5} km  incs {sorted(per_alt[a])}  flux {m:.4e} #/cm^2/s  <E> {me:.3g} MeV")
    band = f"{name} ({energies[0]:g}–{energies[-1]:g} MeV)"
    ax.semilogy(alts, flux, "o-", label=band)
    ax_e.semilogy(alts, mean_e, "o-", label=band)

    # spectra: zeros (above the model's cutoff) can't go on a log axis, so drop them
    for a in SPECTRA_ALTS:
        pos = spec[a] > 0
        ax_sp.loglog(energies[pos], spec[a][pos], "o-", label=f"{a} km")
    ax_sp.axvline(e_bench, color="gray", ls="--", lw=1.2)
    # ax_sp.text(e_bench, 0.97, f" {e_bench:g} MeV", transform=ax_sp.get_xaxis_transform(), va="top")
    ax_sp.set_title(name)
    ax_sp.set_xlabel("Energy (MeV)")
    ax_sp.legend(title="Altitude")

ax.set_xlabel("Altitude (km)")
ax.set_ylabel("Integral flux (#/cm²/s)")
# ax.set_title("Orbit-averaged flux, mean over 10/40/60/90° inclinations")
# ax.grid(True, which="both", alpha=0.3)
ax.legend()
fig.tight_layout()
out = os.path.join(DATA, "integral_flux_p_e_vs_altitude.png")
fig.savefig(out, dpi=150)
print("saved", out)

ax_e.set_xlabel("Altitude (km)")
ax_e.set_ylabel("Flux-weighted mean energy (MeV)")
ax_e.set_title("Mean energy, mean over 10/40/60/90° inclinations")
# ax_e.grid(True, which="both", alpha=0.3)
ax_e.legend()
fig_e.tight_layout()
out = os.path.join(DATA, "mean_energy_p_e_vs_altitude.png")
fig_e.savefig(out, dpi=150)
print("saved", out)

axs[0].set_ylabel("Differential flux (#/cm²/s/MeV)")
# fig_s.suptitle("Orbit-averaged omnidirectional spectra, mean over 10/40/60/90° inclinations",
#                fontsize=plt.rcParams["axes.titlesize"])
fig_s.tight_layout()
out = os.path.join(DATA, "spectra_p_e_by_altitude.png")
fig_s.savefig(out, dpi=150)
print("saved", out)
