"""Tileable cave textures: rock wall + stone floor, each with an albedo and a normal map."""
import sys
import numpy as np
from PIL import Image

N = 512
OUT = sys.argv[1]
rng = np.random.default_rng(7)


def fractal(octaves=6, falloff=2.0):
    """Tileable fractal noise: filter white noise in frequency space (wraps perfectly)."""
    f = np.fft.fftfreq(N)
    r = np.sqrt(f[None, :] ** 2 + f[:, None] ** 2)
    r[0, 0] = 1
    spectrum = np.fft.fft2(rng.standard_normal((N, N))) / r ** falloff
    spectrum[0, 0] = 0
    h = np.real(np.fft.ifft2(spectrum))
    return (h - h.min()) / (h.max() - h.min())


def voronoi(points):
    """Tileable Voronoi: distance to nearest (F1) and second nearest (F2) cell point."""
    pts = rng.random((points, 2))
    shifts = np.array([(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    all_pts = (pts[None, :, :] + shifts[:, None, :]).reshape(-1, 2).astype(np.float32)
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32) / N
    f1 = np.empty((N, N), np.float32)
    f2 = np.empty((N, N), np.float32)
    for row in range(0, N, 32):                      # in chunks to keep memory low
        px = xs[row:row + 32, :, None]
        py = ys[row:row + 32, :, None]
        d = np.sqrt((px - all_pts[:, 0]) ** 2 + (py - all_pts[:, 1]) ** 2)
        d.sort(axis=2)
        f1[row:row + 32] = d[:, :, 0]
        f2[row:row + 32] = d[:, :, 1]
    return f1, f2


def normal_map(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))


def albedo(height, dark, light, speckle):
    t = np.clip(height, 0, 1)[..., None]
    col = np.array(dark)[None, None] * (1 - t) + np.array(light)[None, None] * t
    col *= 1 + (rng.random((N, N, 1)) - 0.5) * speckle
    return Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8))


# Rock wall: big lumpy fractal + sharp cracks from Voronoi edges
big = fractal(falloff=1.6)
fine = fractal(falloff=1.1)
f1, f2 = voronoi(26)
cracks = np.clip((f2 - f1) * 14, 0, 1)            # 0 on cell edges -> dark cracks
rock_h = 0.6 * big + 0.25 * fine + 0.15 * cracks
rock_h = (rock_h - rock_h.min()) / (rock_h.max() - rock_h.min())
albedo(rock_h * (0.55 + 0.45 * cracks), (0.05, 0.045, 0.045), (0.36, 0.33, 0.30), 0.12).save(f"{OUT}/CaveRock_Albedo.png")
normal_map(rock_h, 9.0).save(f"{OUT}/CaveRock_Normal.png")

# Floor: worn flagstones (Voronoi cells) with gritty fractal on top
g1, g2 = voronoi(18)
edge = np.clip((g2 - g1) * 22, 0, 1)
stones = np.sqrt(edge)                              # rounded stone tops, low grooves
grit = fractal(falloff=0.9)
floor_h = 0.75 * stones + 0.25 * grit
floor_h = (floor_h - floor_h.min()) / (floor_h.max() - floor_h.min())
albedo(floor_h, (0.03, 0.03, 0.035), (0.24, 0.23, 0.22), 0.18).save(f"{OUT}/CaveFloor_Albedo.png")
normal_map(floor_h, 7.0).save(f"{OUT}/CaveFloor_Normal.png")
print("textures written")
