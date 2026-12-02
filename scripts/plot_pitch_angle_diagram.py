"""Unlabeled 3D sketch of the pitch angle for slides.

A section of the cylindrical bus hull (axis along B, as in the sim) is drawn with simple lighting. The field
line B runs above it; a proton leaves the field line heading for the hull at pitch angle alpha,
shown as a filled red wedge.

The 3D scene is projected by hand onto a 2D matplotlib canvas (orthographic camera), so draw order is explicit
and arrows stay crisp; save as .svg/.pdf for vector output. The drawing helpers are shared with
plot_pitch_angle_same_hit.py.

Usage: python scripts/plot_pitch_angle_diagram.py -o plots/pitch_angle_diagram.png [--alpha 65]
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon

AZ, EL = np.radians(-58), np.radians(24)            # camera azimuth / elevation
CAM = np.array([np.cos(EL) * np.cos(AZ), np.cos(EL) * np.sin(AZ), np.sin(EL)])
RIGHT = np.array([-np.sin(AZ), np.cos(AZ), 0.0])
UP = np.cross(CAM, RIGHT)
LIGHT = np.array([-0.35, -0.55, 0.76]); LIGHT /= np.linalg.norm(LIGHT)   # toward the light

R, X0, X1, YM, THICK = 3.5, -0.6, 2.4, 1.25, 0.09   # hull: cylinder radius, x range, half-width, wall
ZB = 1.05                                            # height of the field line above the hull top
NAVY, GREEN, RED = "#1f3a93", "#2e8b3a", "#d62728"


def proj(p):
    p = np.atleast_2d(p)
    return np.c_[p @ RIGHT, p @ UP]


def hull_z(y):
    return np.sqrt(R**2 - y**2) - R                  # top of the hull is z = 0 at y = 0


def poly(ax, pts3, **kw):
    ax.add_patch(Polygon(proj(np.asarray(pts3)), closed=True, **kw))


def line(ax, pts3, **kw):
    ax.plot(*proj(np.asarray(pts3)).T, **kw)


def arrow(ax, a, b, color, width):
    (x0, y0), (x1, y1) = proj(a)[0], proj(b)[0]
    style = f"simple,tail_width={width},head_width={2.6 * width},head_length={2.4 * width}"
    return ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=1, color=color,
                                        ec="white", lw=1.2, joinstyle="miter", shrinkA=0, shrinkB=0, zorder=6))


def new_figure():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_aspect("equal")
    ax.set_axis_off()
    return fig, ax


def draw_hull(ax):
    # Top surface: strips along x, shaded by the surface normal.
    ys = np.linspace(-YM, YM, 120)
    for ya, yb in zip(ys[:-1], ys[1:]):
        ym = 0.5 * (ya + yb)
        n = np.array([0, ym, hull_z(ym) + R]) / R
        g = 0.50 + 0.38 * max(n @ LIGHT, 0)
        c = (g, g, g * 1.02)
        poly(ax, [[X0, ya, hull_z(ya)], [X1, ya, hull_z(ya)], [X1, yb, hull_z(yb)], [X0, yb, hull_z(yb)]],
             fc=c, ec=c, lw=0.5, zorder=1)
    # Wall thickness: the +x end cap and the near (-y) edge.
    cap = [[X1, y, hull_z(y)] for y in ys] + [[X1, y, hull_z(y) - THICK] for y in ys[::-1]]
    poly(ax, cap, fc="0.42", ec="0.42", lw=0.5, zorder=1)
    poly(ax, [[X0, -YM, hull_z(YM)], [X1, -YM, hull_z(YM)], [X1, -YM, hull_z(YM) - THICK],
              [X0, -YM, hull_z(YM) - THICK]], fc="0.35", ec="0.35", lw=0.5, zorder=1)
    line(ax, [[X0, y, hull_z(y)] for y in ys] + [[X1, YM, hull_z(YM)]], color="0.3", lw=0.8, zorder=1)
    # Satellite interior: the two visible faces continue below the wall in light gray, fading out downward.
    # Nested translucent layers (all starting at the wall) stack into a smooth fade with no seams between strips.
    z = lambda y, dd: hull_z(y) - THICK - dd
    for db in np.linspace(0.4, 0.01, 40):
        kw = dict(alpha=0.06, lw=0, zorder=0.5)
        poly(ax, [[X0, -YM, z(YM, 0)], [X1, -YM, z(YM, 0)], [X1, -YM, z(YM, db)], [X0, -YM, z(YM, db)]],
             fc="0.55", **kw)
        poly(ax, [[X1, y, z(y, 0)] for y in ys] + [[X1, y, z(y, db)] for y in ys[::-1]], fc="0.65", **kw)


def draw_field(ax, zb=ZB):
    arrow(ax, [X0 + 0.1, 0, zb], [X1 - 0.05, 0, zb], NAVY, 9)


def draw_proton(ax, H, al, r_in=0.2, r_out=0.6, tip_frac=0.72, zb=ZB):
    """Proton at pitch angle al (rad, azimuth 0) leaving the field line and heading for hull point H, with its
    pitch-angle band. Nothing overlaps: the proton starts a gap below the field line, and the band (drawn in
    screen space) stays a fixed distance from both arrows."""
    d = np.array([np.cos(al), 0, -np.sin(al)])
    T = H - zb / np.sin(al) * d                      # where the path meets the field line
    tip = T + tip_frac * (H - T)
    line(ax, [tip, H], color=GREEN, lw=3, ls=(0, (1.5, 2)), zorder=5)

    c = proj(T)[0]
    ang = lambda v: np.degrees(np.arctan2(*(proj(T + v)[0] - c)[::-1]))
    a_v, a_B = ang(d), ang(np.array([1.0, 0, 0]))
    off = 0.07  # clearance from each arrow's centerline (screen units)

    def arc_pts(r):  # arc at radius r, inset so it stays `off` away from both arrow centerlines
        m = np.degrees(np.arcsin(off / r))
        t = np.radians(np.linspace(a_v + m, a_B - m, 60))
        return c + r * np.c_[np.cos(t), np.sin(t)]

    ax.add_patch(Polygon(np.vstack([arc_pts(r_out), arc_pts(r_in)[::-1]]), fc=RED, alpha=0.3, lw=0, zorder=5.5))
    ax.plot(*arc_pts(r_out).T, color=RED, lw=4, solid_capstyle="round", zorder=7)
    arrow(ax, T + 0.12 * d, tip, GREEN, 10)


def draw_hit(ax, H):
    ax.scatter(*proj(H).T, s=70, color=GREEN, ec="white", lw=1.5, zorder=5)


def save(fig, ax, out):
    ax.autoscale_view()
    fig.savefig(out, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.05)
    print(f"wrote {out}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-o", "--out", default="plots/pitch_angle_diagram.png")
    p.add_argument("--alpha", type=float, default=65.0, help="pitch angle drawn, deg")
    o = p.parse_args()
    al = np.radians(o.alpha)

    fig, ax = new_figure()
    draw_hull(ax)
    H = np.array([0.25 + ZB / np.tan(al), 0, 0])     # keeps the proton's start at x = 0.25, as before
    draw_hit(ax, H)
    draw_proton(ax, H, al)
    draw_field(ax)
    save(fig, ax, o.out)


if __name__ == "__main__":
    main()
