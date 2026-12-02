# Geant4 range log (range_pstar_*.mac) -> PSTAR-style CSV: mean projected range per energy, in g/cm^2.
# usage (from this folder): python3 range_log_to_csv.py ../../geant4-11-CUBES/build/range_pstar_Pu.log Pu 19.84
import sys, statistics as st

log, mat, rho = sys.argv[1], sys.argv[2], float(sys.argv[3])
FRONT_MM = -2500.0  # slab front face z (5 m slab centred at 0), matches the macro
runs, E = {}, None
for line in open(log):
    if line.startswith("/gun/energy"): E = float(line.split()[1])
    elif "PEND " in line:
        z, L, ke, proc = line.split("PEND ")[1].split()
        if float(ke) == 0: runs.setdefault(E, []).append(float(z) - FRONT_MM)  # stopped inside the slab

with open(f"pstar_{mat}.csv", "w") as f:
    f.write(f"# Geant4 (FTFP_INCLXX_HP, nuclear interactions off), protons in {mat} (rho = {rho} g/cm3): "
            f"kinetic energy vs mean projected range; n = protons stopped per energy\n")
    f.write("E_MeV,projected_range_g_cm2,n\n")
    for e in sorted(runs):
        f.write(f"{e:.3E},{st.fmean(runs[e])/10*rho:.4E},{len(runs[e])}\n")
print(f"wrote pstar_{mat}.csv: {len(runs)} energies, min n = {min(map(len, runs.values()))}")
