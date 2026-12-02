import os, sys
import numpy as np
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "scripts"))
import plot_style
 
E_MAX = 1e3  # MeV

def load(path):
    e, r = np.loadtxt(os.path.join(HERE, path), delimiter=",", skiprows=2, usecols=(0, 1), unpack=True)
    keep = e <= E_MAX
    return e[keep], r[keep]

al_e, al_r = load("pstar_Al.csv")
w_e, w_r = load("pstar_W.csv")
pu_e, pu_r = load("pstar_Pu.csv")

al_density, w_density, pu_density = 2.7, 19.3, 19.84 # g/cm^3

fig, ax = plt.subplots(figsize=(12, 8))
plt.plot(al_e, al_r / al_density * 10, label='Al (PSTAR)')
plt.plot(w_e, w_r / w_density * 10, label='W (PSTAR)')
plt.plot(pu_e, pu_r / pu_density * 10, label='Pu (Geant4)')
plt.axvline(100, color='gray', linestyle='--')
plt.xlabel('Energy (MeV)')
plt.ylabel('Projected range (mm)')
plt.xscale('log')
plt.yscale('log')
plt.legend()
plt.show()