"""Unlabeled slide sketch: several protons at different angles (all at azimuth 0, i.e. in one plane) converging on
the same point at the center of the hull, to show that the sim currently uses one fixed hit point.

The arrows are laid out symmetrically *on screen* (equal angles either side of vertical) and their top corners
sit at one height. Each screen direction is a real direction in the protons' plane; the matching pitch angles
(from the hull's long axis, i.e. B along the bus axis) are printed. Same style as plot_pitch_angle_diagram.py.

Usage: python scripts/plot_pitch_angle_same_hit.py -o plots/pitch_angle_same_hit.png [--spread 32]
"""
import argparse

import numpy as np
from matplotlib.patches import Polygon

from plot_pitch_angle_diagram import GREEN, X0, X1, draw_hit, draw_hull, new_figure, proj, save

W = 0.068                       # arrow shaft width, screen units (matches plot_pitch_angle_diagram's arrows)
HEAD_W, HEAD_L = 2.6 * W, 2.4 * W
MID_EXTRA = 0.08                # how much higher the vertical arrow's top reaches than the angled ones (screen)


def pitch_deg(u):
    """Pitch angle of the 3D direction in the x-z plane whose screen projection points along u."""
    M = np.c_[proj([1, 0, 0])[0], proj([0, 0, 1])[0]]   # screen images of x and z
    c, k = np.linalg.solve(M, u)                        # d = c*x + k*z projects onto u
    return np.degrees(np.arctan2(-k, c))


def flat_arrow(ax, tail, tip, color):
    """Arrow polygon in screen units with a square tail."""
    u = (tip - tail) / np.linalg.norm(tip - tail)
    n = np.array([-u[1], u[0]])
    base = tip - HEAD_L * u
    pts = [tail + n * W / 2, base + n * W / 2, base + n * HEAD_W / 2, tip,
           base - n * HEAD_W / 2, base - n * W / 2, tail - n * W / 2]
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec="white", lw=1.2, joinstyle="miter", zorder=6))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-o", "--out", default="plots/pitch_angle_same_hit.png")
    p.add_argument("--spread", type=float, default=32.0, help="screen angle of the outer arrows from vertical, deg")
    o = p.parse_args()

    fig, ax = new_figure()
    draw_hull(ax)
    H = np.array([0.5 * (X0 + X1), 0, 0])           # center of the hull surface
    draw_hit(ax, H)
    h = proj(H)[0]
    y_top, arrow_len = h[1] + 1.25, 0.6              # height of every arrow's top corner; arrow length (screen)
    for phi in np.radians([-o.spread, 0.0, o.spread]):
        u = np.array([np.sin(phi), -np.cos(phi)])     # screen direction of travel, pointing at H
        n = np.array([-u[1], u[0]])
        # Tail center sits half the tail's tilt below y_top, so the tail's top corner is exactly at y_top.
        tail_y = y_top - W / 2 * abs(n[1])
        tail = h + (tail_y - h[1]) / u[1] * u
        tip = tail + arrow_len * u
        if phi == 0:                                  # middle arrow: same tip, top raised a little above the rest
            tail = tail - MID_EXTRA * u
        ax.plot(*np.c_[tip, h], color=GREEN, lw=3, ls=(0, (1.5, 2)), zorder=5)
        flat_arrow(ax, tail, tip, GREEN)
        print(f"screen {np.degrees(phi):+.0f} deg -> pitch angle {pitch_deg(u):.0f} deg")
    save(fig, ax, o.out)


if __name__ == "__main__":
    main()
