"""Generate a faceted cut-gem mesh and a pointed spike mesh as flat-shaded OBJ files.

OBJ is right-handed with counter-clockwise front faces; Unity converts on import.
Every triangle gets its own vertices and normal, so the facets look sharp.
"""
import math
import sys
from pathlib import Path


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(v):
    length = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / length, v[1] / length, v[2] / length)


def write_obj(path, name, tris, axis_center):
    """tris: list of (a, b, c). Winding is fixed so each normal points away from the axis center."""
    verts, normals, faces = [], [], []
    for a, b, c in tris:
        n = cross(sub(b, a), sub(c, a))
        centroid = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3)
        out = sub(centroid, axis_center(centroid))
        if n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0:
            b, c = c, b
            n = (-n[0], -n[1], -n[2])
        normals.append(norm(n))
        base = len(verts)
        verts += [a, b, c]
        ni = len(normals)
        faces.append((base + 1, base + 2, base + 3, ni))
    lines = [f"# {name} - generated for the Mirror assignment", f"o {name}"]
    lines += [f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in verts]
    lines += [f"vn {x:.5f} {y:.5f} {z:.5f}" for x, y, z in normals]
    lines += [f"f {a}//{n} {b}//{n} {c}//{n}" for a, b, c, n in faces]
    Path(path).write_text("\n".join(lines) + "\n", encoding="ascii")
    print(f"{path}: {len(tris)} triangles")


def ring(count, radius, y, offset=0.0):
    return [(radius * math.cos(offset + 2 * math.pi * k / count), y,
             radius * math.sin(offset + 2 * math.pi * k / count)) for k in range(count)]


def gem():
    """Round brilliant-style cut, about 1 unit wide and 1 unit tall (fits the old sphere)."""
    n = 8                                   # table sides
    table = ring(n, 0.27, 0.32)             # flat top
    girdle_top = ring(2 * n, 0.5, 0.08)     # widest part, top edge
    girdle_bot = ring(2 * n, 0.5, 0.03)     # widest part, bottom edge
    pav_mid = ring(n, 0.30, -0.25, math.pi / n)   # pavilion break, between main facets
    culet = (0.0, -0.58, 0.0)               # bottom point
    tris = []
    top_center = (0.0, 0.32, 0.0)
    for i in range(n):                      # table
        tris.append((top_center, table[i], table[(i + 1) % n]))
    for i in range(n):                      # crown: star + upper girdle facets
        t0, t1 = table[i], table[(i + 1) % n]
        g = lambda k: girdle_top[k % (2 * n)]
        tris.append((t0, t1, g(2 * i + 1)))
        tris.append((t0, g(2 * i), g(2 * i + 1)))
        tris.append((t0, g(2 * i - 1), g(2 * i)))
    for k in range(2 * n):                  # girdle band
        a, b = girdle_top[k], girdle_top[(k + 1) % (2 * n)]
        c, d = girdle_bot[k], girdle_bot[(k + 1) % (2 * n)]
        tris += [(a, b, d), (a, d, c)]
    for i in range(n):                      # pavilion: lower girdle facets + mains
        m = pav_mid[i]
        g0, g1, g2 = girdle_bot[2 * i], girdle_bot[2 * i + 1], girdle_bot[(2 * i + 2) % (2 * n)]
        tris.append((g0, g1, m))
        tris.append((g1, g2, m))
        tris.append((m, g2, culet))
        tris.append((g0, m, culet))
    write_obj(sys.argv[1] + "/GemCut.obj", "GemCut", tris, lambda p: (0.0, 0.0, 0.0))


def spike():
    """Pointed 6-sided spike with a small collar, in the same box as Unity's cylinder
    (radius 0.5, y from -1 to +1), base lowered a bit so it sits on the tile."""
    sides = 6
    base = ring(sides, 0.5, -1.15)
    collar = ring(sides, 0.42, -0.85)
    tip = (0.0, 1.0, 0.0)
    bottom = (0.0, -1.15, 0.0)
    tris = []
    for i in range(sides):
        j = (i + 1) % sides
        tris.append((bottom, base[j], base[i]))                 # underside
        tris += [(base[i], base[j], collar[j]), (base[i], collar[j], collar[i])]   # collar
        tris.append((collar[i], collar[j], tip))                # blade
    write_obj(sys.argv[1] + "/SpikeCone.obj", "SpikeCone", tris, lambda p: (0.0, -0.9, 0.0))


gem()
spike()
