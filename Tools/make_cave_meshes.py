"""Cave props built from convex pieces (each piece = convex hull of its points):
  RedCrystalCluster.obj  - glowing crystal shards (fits the RedCrystal prefab's unit cube)
  ExitPortal.obj         - round stone platform with rim stones and glowing runes
                           (fits the ExitPlate prefab: unit cube squashed to y*0.05)
  ExitArch.obj           - stone archway "door" in metres, pivot at the bottom centre
  Boulder.obj            - low-poly rock that fills a unit cube (fits a Cube's Box Collider)
Flat shaded; several materials per file become sub-meshes in Unity.
"""
import math
import sys
import numpy as np
from scipy.spatial import ConvexHull

OUT = sys.argv[1]
rng = np.random.default_rng(3)


def piece(points):
    """Convex hull triangles of a point set, wound so normals face outward."""
    pts = np.asarray(points, float)
    hull = ConvexHull(pts)
    centre = pts.mean(axis=0)
    tris = []
    for simplex in hull.simplices:
        a, b, c = pts[simplex]
        if np.dot(np.cross(b - a, c - a), (a + b + c) / 3 - centre) < 0:
            b, c = c, b
        tris.append((a, b, c))
    return tris


def write_obj(name, groups, world_scale=(1, 1, 1), tile=1.0):
    """groups: list of (material_name, triangles).
    UVs: box projection in world metres (mesh coords * world_scale), one texture copy per `tile` metres."""
    v, vt, vn, f = [], [], [], []
    ws = np.asarray(world_scale, float)
    for material, tris in groups:
        f.append(f"usemtl {material}")
        for a, b, c in tris:
            n = np.cross(b - a, c - a)
            n /= np.linalg.norm(n)
            vn.append(n)
            axis = int(np.argmax(np.abs(n * [1 / ws[0], 1 / ws[1], 1 / ws[2]] * ws)))
            base = len(v)
            for p in (a, b, c):
                w = p * ws
                uv = (w[0], w[2]) if axis == 1 else (w[2], w[1]) if axis == 0 else (w[0], w[1])
                vt.append((uv[0] / tile, uv[1] / tile))
            v += [a, b, c]
            k = len(vn)
            f.append(f"f {base + 1}/{base + 1}/{k} {base + 2}/{base + 2}/{k} {base + 3}/{base + 3}/{k}")
    lines = [f"# {name} - generated for the Mirror assignment", f"o {name}"]
    lines += ["v %.5f %.5f %.5f" % tuple(p) for p in v]
    lines += ["vt %.5f %.5f" % tuple(t) for t in vt]
    lines += ["vn %.5f %.5f %.5f" % tuple(n) for n in vn]
    lines += f
    open(f"{OUT}/{name}.obj", "w", encoding="ascii").write("\n".join(lines) + "\n")
    print(name, sum(len(t) for _, t in groups), "triangles")


def shard(base, direction, length, radius, sides=6):
    """Hexagonal crystal: prism with a pointed tip."""
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    u = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    base = np.asarray(base, float)
    tip_len = radius * 1.9
    twist = rng.random() * math.pi
    pts = []
    for k in range(sides):
        a = twist + 2 * math.pi * k / sides
        off = (u * math.cos(a) + w * math.sin(a)) * radius
        pts.append(base + off)
        pts.append(base + d * (length - tip_len) + off * 0.92)
    pts.append(base + d * length)
    return piece(pts)


def wedge(r_in, r_out, a0, a1, y0, y1, steps=2):
    """Convex ring segment between two angles (in the XZ plane)."""
    pts = []
    for a in np.linspace(a0, a1, steps + 1):
        for r in (r_in, r_out):
            for y in (y0, y1):
                pts.append((r * math.cos(a), y, r * math.sin(a)))
    return piece(pts)


def cylinder(radius, y0, y1, sides=24):
    return piece([(radius * math.cos(a), y, radius * math.sin(a))
                  for a in np.linspace(0, 2 * math.pi, sides, endpoint=False) for y in (y0, y1)])


def box(x0, x1, y0, y1, z0, z1):
    return piece([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


# ---------- Red crystal cluster (prefab scales it to 0.5 x 1 x 0.5 m) ----------
crystal = []
crystal += shard((0.0, -0.55, 0.0), (0.05, 1, 0.03), 1.05, 0.20)          # tall centre shard
for ang, tilt, length, radius in [(0.3, 0.55, 0.72, 0.15), (1.7, 0.70, 0.55, 0.13),
                                  (3.0, 0.50, 0.80, 0.16), (4.3, 0.75, 0.50, 0.12),
                                  (5.4, 0.60, 0.62, 0.14)]:
    out = np.array([math.cos(ang), 0, math.sin(ang)])
    start = out * 0.12 + np.array([0, -0.55, 0])
    crystal += shard(start, out * tilt + np.array([0, 1, 0]), length, radius)
pts = np.array([p for t in crystal for p in t])
assert np.abs(pts[:, [0, 2]]).max() <= 0.5 and pts[:, 1].max() <= 0.52, "crystal leaves its box"
write_obj("RedCrystalCluster", [("CrystalRed", crystal)])


# ---------- Exit portal (prefab scale 1.6 x 0.05 x 1.6; y_mesh = height_m / 0.05 - 0.5) ----------
def h(metres):
    return metres / 0.05 - 0.5


glow, stone = [], []
stone += cylinder(0.50, h(0.0), h(0.035), 32)                              # platform
for i in range(12):                                                         # rim stones
    a0 = 2 * math.pi * i / 12 + 0.03
    a1 = 2 * math.pi * (i + 1) / 12 - 0.03
    stone += wedge(0.40, 0.50, a0, a1, h(0.0), h(0.09 + 0.03 * rng.random()))
for i in range(24):                                                         # glowing rune ring
    a0 = 2 * math.pi * i / 24 + 0.02
    a1 = 2 * math.pi * (i + 1) / 24 - 0.02
    glow += wedge(0.25, 0.31, a0, a1, h(0.02), h(0.045), 1)
glow += cylinder(0.08, h(0.02), h(0.045), 16)                               # centre gem of light
for i in range(4):                                                          # four spokes
    a = math.pi / 4 + i * math.pi / 2
    glow += wedge(0.11, 0.22, a - 0.06, a + 0.06, h(0.02), h(0.045), 1)
write_obj("ExitPortal", [("ExitGlow", glow), ("ExitStone", stone)], world_scale=(1.6, 0.05, 1.6), tile=1.0)


# ---------- Stone archway (metres, opening faces -Z, pivot at bottom centre) ----------
arch = []
for side in (-1, 1):
    arch += box(side * 0.60, side * 0.95, 0.0, 1.60, -0.20, 0.20)           # pillar
    arch += box(side * 0.55, side * 1.02, 0.0, 0.25, -0.26, 0.26)           # plinth
    arch += box(side * 0.56, side * 1.00, 1.50, 1.62, -0.24, 0.24)          # capital
blocks = 9
for i in range(blocks):                                                     # voussoir stones
    a0 = math.pi * i / blocks + 0.012
    a1 = math.pi * (i + 1) / blocks - 0.012
    r_out = 1.06 if i == blocks // 2 else 0.95                              # keystone sticks out
    pts = []
    for a in (a0, a1):
        for r in (0.60, r_out):
            for z in (-0.20, 0.20):
                pts.append((r * math.cos(a), 1.60 + r * math.sin(a), z))
    arch += piece(pts)
void_pts = [(x, y, z) for x in (-0.6, 0.6) for y in (0.0, 1.6) for z in (0.06, 0.14)]
void_pts += [(0.6 * math.cos(a), 1.6 + 0.6 * math.sin(a), z)
             for a in np.linspace(0, math.pi, 16) for z in (0.06, 0.14)]
write_obj("ExitArch", [("ArchStone", arch), ("ArchVoid", piece(void_pts))], tile=1.5)


# ---------- Boulder (fills a unit cube so it matches a Cube's Box Collider) ----------
def boulder(seed, count=70):
    r = np.random.default_rng(seed)
    pts = []
    for _ in range(count):
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        p = np.sign(d) * np.abs(d) ** 0.55          # push towards a rounded box
        p = p / np.abs(p).max() * 0.5 * r.uniform(0.84, 1.0)
        pts.append(p)
    pts = np.array(pts)
    pts[:, 1] = np.maximum(pts[:, 1], -0.5)         # flat-ish bottom resting on the floor
    low = pts[:, 1] < -0.38
    pts[low, 1] = -0.5
    return np.clip(pts, -0.5, 0.5)


write_obj("Boulder", [("CaveRock", piece(boulder(11)))], tile=0.6)
