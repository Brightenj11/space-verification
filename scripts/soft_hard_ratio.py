#!/usr/bin/env python3
"""Soft/hard ratio of escaping neutrons (EscapeNeutrons.escapeE_MeV): soft = 0-6 MeV, hard = 6-10 MeV.

Usage (from the repo root):
    python3 scripts/soft_hard_ratio.py                       # all build/outputs/proton_ap9_*_seed1.root
    python3 scripts/soft_hard_ratio.py build/outputs/a.root build/outputs/b.root
"""
import glob
import sys

import numpy as np
import uproot

SOFT = (0.0, 6.0)   # MeV
HARD = (6.0, 10.0)  # MeV; neutrons above 10 MeV are in neither bin


def counts(path):
    e = uproot.open(path)["EscapeNeutrons"]["escapeE_MeV"].array(library="np")
    soft = int(((e >= SOFT[0]) & (e < SOFT[1])).sum())
    hard = int(((e >= HARD[0]) & (e < HARD[1])).sum())
    return soft, hard


def main():
    paths = sys.argv[1:] or sorted(glob.glob("build/outputs/proton_ap9_*_seed1.root"))
    if not paths:
        sys.exit("no ROOT files given or found in build/outputs/")
    # ponytail: plain count ratios, no error bars; add an eventID bootstrap if the differences need significance
    print(f"{'file':40s} {'soft':>9s} {'hard':>8s} {'soft/hard':>9s} {'hard/soft':>9s}")
    for p in paths:
        s, h = counts(p)
        sh = s / h if h else np.nan
        hs = h / s if s else np.nan
        print(f"{p.split('/')[-1]:40s} {s:9d} {h:8d} {sh:9.2f} {hs:9.3f}")


if __name__ == "__main__":
    main()
