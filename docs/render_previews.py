"""Render the preview images in docs/ from out/opus_output_gear.stl.

Run after cad/opus_output_gear.py:
    pip install trimesh matplotlib networkx rtree
    python3 docs/render_previews.py
"""

import math
import sys
from pathlib import Path

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
import opus_output_gear as G  # noqa: E402

DOCS = ROOT / "docs"
FILL = "#9fb3c8"
EDGE = "#1f2d3d"


def views(mesh):
    light = np.array([0.3, -0.5, 0.8])
    light /= np.linalg.norm(light)
    fig = plt.figure(figsize=(16, 8))
    shade = 0.35 + 0.65 * np.clip(np.abs(mesh.face_normals @ light), 0, 1)
    colors = np.c_[shade * 0.35, shade * 0.45, shade * 0.6, np.ones(len(shade))]
    b = mesh.bounds
    c, r = b.mean(0), (b[1] - b[0]).max() / 2 * 0.72  # crop the empty margins
    for i, (el, az, title) in enumerate([(35, -60, "top (burr side)"),
                                          (-35, -60, "bottom (gearbox side)")]):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(mesh.triangles, facecolors=colors, edgecolor="none"))
        ax.set_xlim(c[0] - r, c[0] + r)
        ax.set_ylim(c[1] - r, c[1] + r)
        ax.set_zlim(c[2] - r, c[2] + r)
        ax.view_init(el, az)
        ax.set_box_aspect((1, 1, 1))
        ax.set_axis_off()
        ax.set_title(title, y=0.95)
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.95, wspace=0)
    plt.savefig(DOCS / "preview.png", dpi=70)
    plt.close(fig)


def section_patch(mesh, origin, normal, axes):
    """Filled section of the mesh; axes picks which 3D coords map to (u, v)."""
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    verts, codes = [], []
    for loop in sec.discrete:
        uv = loop[:, axes]
        verts += list(uv) + [uv[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(uv) - 1) + [MPath.CLOSEPOLY]
    return PathPatch(MPath(verts, codes), facecolor=FILL, edgecolor=EDGE, lw=0.8)


def decorate(ax, xlim, ylim, title):
    top = G.TOTAL_H
    ax.axhline(top, color="#c0392b", ls="--", lw=0.8)
    ax.text(xlim[0] + 0.5, top + 0.3, "top plane (burr seat)", color="#c0392b", fontsize=8)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.set_title(title)
    ax.set_ylabel("z (mm, from bottom face)")


def section_along_spoke(mesh):
    a = math.radians(G.SPOKE_ANGLE0)
    # plane containing the axis and the first spoke's centerline
    normal = [math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0]
    assert abs(G.SPOKE_ANGLE0 - 90) < 1e-9, "axes mapping below assumes spoke along +y"
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.add_patch(section_patch(mesh, [0, 0, 0], normal, [1, 2]))
    decorate(ax, (-38, 38), (-1, 32),
             "Section along a spoke (spoke on the right, hub in the middle)")
    ax.set_xlabel("radial position (mm)")
    plt.tight_layout()
    plt.savefig(DOCS / "section_along_spoke.png", dpi=70)
    plt.close(fig)


def section_across_spoke(mesh, r=18.0):
    """Plane perpendicular to the first spoke, at radius r (midway hub to bore)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [2.2, 1]})
    for ax in (ax1, ax2):
        ax.add_patch(section_patch(mesh, [0, r, 0], [0, 1, 0], [0, 2]))
        ax.set_xlabel("tangential position (mm)")
    decorate(ax1, (-33, 33), (-1, 32), f"Section across a spoke, {r:g} mm from the axis")
    decorate(ax2, (-7, 7), (4, 27), "close-up of the spoke")
    plt.tight_layout()
    plt.savefig(DOCS / "section_across_spoke.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    mesh = trimesh.load(ROOT / "out" / "opus_output_gear.stl")
    views(mesh)
    section_along_spoke(mesh)
    section_across_spoke(mesh)
    print("wrote", *sorted(p.name for p in DOCS.glob("*.png")))
