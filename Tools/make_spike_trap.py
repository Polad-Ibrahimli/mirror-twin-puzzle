"""Spike trap models for the SpikeTile prefab (made to be readable from the high game camera).

  python Tools/make_spike_trap.py Assets/Models grate   -> "glowing grate" (the one in use)
  python Tools/make_spike_trap.py Assets/Models bed     -> "spike bed"

  grate: a glowing plate under a dark iron grate, with 5 short spikes poking up
  bed:   a glowing warning border + 4 x 4 chunky, light-steel pyramid spikes

The trap is written as THREE separate models, one material each, so no material slot order matters:
  SpikeTrapGlow.obj   - the glowing part   -> on the SpikeTile root, material TrapGlow
  SpikeTrapIron.obj   - frame / grate      -> child "Grate",  material SpikeDark
  SpikeTrapSteel.obj  - the spikes         -> child "Spikes", material SpikeMetal
(The children sit at local (0, 0, 0) with scale 1, so they use the same squashed space as the root.)

The SpikeTile prefab's root is scaled (TILE, 0.05, TILE) = (1.8, 0.05, 1.8) and sits at y = 0.03, so everything is
built in real metres round that pivot and then divided by the scale (like ExitPortal.obj).
The trigger collider is not part of the mesh, so gameplay does not change.
"""
import math
import sys
import numpy as np
from scipy.spatial import ConvexHull

OUT = sys.argv[1]
DESIGN = sys.argv[2] if len(sys.argv) > 2 else "bed"
TILE = 1.8                           # width of the trap in metres (= the prefab root's X/Z scale)
HALF = TILE / 2
SCALE = np.array([TILE, 0.05, TILE]) # the prefab root's scale (Y squashed to 0.05)
FLOOR = -0.03                        # the floor, relative to the root's pivot
rng = np.random.default_rng(5)       # fixed seed: always the same trap


def piece(points):
    """Convex hull of points (in metres), triangles wound so normals face outward."""
    pts = np.asarray(points, float)
    hull = ConvexHull(pts)
    centre = pts.mean(axis=0)
    tris = []
    for a, b, c in pts[hull.simplices]:
        if np.dot(np.cross(b - a, c - a), (a + b + c) / 3 - centre) < 0:
            b, c = c, b
        tris.append((a, b, c))
    return tris


def box(x0, x1, y0, y1, z0, z1):
    return piece([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def frame(outer, inner, y0, y1):
    """Square ring of four boxes."""
    return (box(-outer, outer, y0, y1, inner, outer) + box(-outer, outer, y0, y1, -outer, -inner)
            + box(-outer, -inner, y0, y1, -inner, inner) + box(inner, outer, y0, y1, -inner, inner))


def pyramid(cx, cz, half, base_y, height, tilt=0.0, tilt_dir=0.0, sides=4):
    """Chunky spike: a pyramid (4 sides) whose tip may lean a little."""
    turn = math.pi / 4 if sides == 4 else rng.random() * math.pi
    base = [(cx + half * math.cos(turn + 2 * math.pi * k / sides), base_y,
             cz + half * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)]
    lean = height * math.tan(tilt)
    tip = (cx + lean * math.cos(tilt_dir), base_y + height, cz + lean * math.sin(tilt_dir))
    return piece(base + [tip])


iron, steel, glow = [], [], []

INNER = HALF - 0.1                   # inside edge of the 10 cm frame

if DESIGN == "bed":
    # Glowing warning border, a dark plate, a grid of chunky pyramid spikes
    glow += frame(HALF, INNER, FLOOR, 0.035)
    iron += box(-INNER, INNER, FLOOR, 0.015, -INNER, INNER)
    cells = np.linspace(-INNER + 0.14, INNER - 0.14, 5)
    for gx in cells:
        for gz in cells:
            steel += pyramid(gx + rng.uniform(-0.015, 0.015), gz + rng.uniform(-0.015, 0.015),
                             half=0.15, base_y=0.015, height=rng.uniform(0.20, 0.30),
                             tilt=math.radians(rng.uniform(0, 5)), tilt_dir=rng.uniform(0, 2 * math.pi))
elif DESIGN == "grate":
    # Iron frame, glowing plate below, an iron grate on top (a bar every 20 cm), tall spikes through it
    iron += frame(HALF, INNER, FLOOR, 0.05)
    glow += box(-INNER, INNER, FLOOR, -0.01, -INNER, INNER)
    bars = np.arange(0.1, INNER, 0.2)                                   # 0.1, 0.3, 0.5, 0.7
    for b in np.concatenate([-bars, bars]):
        iron += box(b - 0.025, b + 0.025, -0.01, 0.03, -INNER, INNER)  # bars along z
        iron += box(-INNER, INNER, -0.01, 0.03, b - 0.025, b + 0.025)  # bars along x
    # 4 x 4 tall spikes, each in an opening of the grate, leaning a little in random directions
    spots = (-0.6, -0.2, 0.2, 0.6)
    for cx in spots:
        for cz in spots:
            steel += pyramid(cx, cz, half=0.085, base_y=0.0, height=rng.uniform(0.85, 1.0),
                             tilt=math.radians(rng.uniform(0, 6)), tilt_dir=rng.uniform(0, 2 * math.pi), sides=6)
else:
    raise SystemExit("design must be 'bed' or 'grate'")


def write_obj(name, groups):
    v, vt, vn, f = [], [], [], []
    for material, tris in groups:
        f.append(f"usemtl {material}")
        for a, b, c in tris:
            corners = [p / SCALE for p in (a, b, c)]          # metres -> mesh units
            n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            vn.append(n / np.linalg.norm(n))
            axis = int(np.argmax(np.abs(np.cross(b - a, c - a))))
            base = len(v)
            for p, q in zip((a, b, c), corners):
                uv = (p[0], p[2]) if axis == 1 else (p[2], p[1]) if axis == 0 else (p[0], p[1])
                vt.append((uv[0] / 0.5, uv[1] / 0.5))
                v.append(q)
            k = len(vn)
            f.append(f"f {base + 1}/{base + 1}/{k} {base + 2}/{base + 2}/{k} {base + 3}/{base + 3}/{k}")
    lines = [f"# {name} ({DESIGN}) - generated for the Mirror assignment", f"o {name}"]
    lines += ["v %.5f %.5f %.5f" % tuple(p) for p in v]
    lines += ["vt %.5f %.5f" % tuple(t) for t in vt]
    lines += ["vn %.5f %.5f %.5f" % tuple(n) for n in vn]
    lines += f
    open(f"{OUT}/{name}.obj", "w", encoding="ascii").write("\n".join(lines) + "\n")
    print(name, DESIGN, sum(len(t) for _, t in groups), "triangles")


# One model per material: each part gets exactly the material of the object it is on.
write_obj("SpikeTrapGlow", [("TrapGlow", glow)])
write_obj("SpikeTrapIron", [("TrapIron", iron)])
write_obj("SpikeTrapSteel", [("TrapSteel", steel)])
