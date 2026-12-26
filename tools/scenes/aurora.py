"""Two curtains of northern lights for the night title. Blender -b --factory-startup -P aurora.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from export import save

W, H = 480, 108


def curtain(seed, base, colors):
    r = np.random.default_rng(seed)
    x = np.linspace(0, 1, W)
    y = np.linspace(0, 1, H)[:, None]
    out = np.zeros((H, W, 4))
    for k, (a, b, h) in enumerate(base):
        foot = a + b * np.sin(x * (5.5 + k * 1.7) + seed + k * 2) + .05 * np.sin(x * 17 + k * 3 + seed)
        rays = np.zeros(W)
        for f in (9, 23, 47, 90):
            rays += np.sin(x * f * (1 + .07 * k) * 2 + r.uniform(0, 7)) / f ** .35
        rays = .62 + .38 * rays / np.abs(rays).max()
        d = foot - y
        up = np.where(d > 0, np.exp(-d / (h * (.6 + .4 * rays))), np.exp(d / .035))
        side = np.clip(np.minimum(x, 1 - x) / .22, 0, 1) ** 1.4
        v = up * rays * side * np.clip(y / .16, 0, 1) * np.clip((1 - y) / .14, 0, 1)
        t = np.clip(d / h, 0, 1)[..., None]
        c = np.array(colors[k][0]) * (1 - t) + np.array(colors[k][1]) * t
        al = (v * .62)[..., None]
        out[..., :3] = (out[..., :3] * out[..., 3:] * (1 - al) + c * al) / np.maximum(out[..., 3:] * (1 - al) + al, 1e-5)
        out[..., 3:] = out[..., 3:] * (1 - al) + al
    return out.astype(np.float32)


green, teal, violet = (.24, .92, .56), (.10, .72, .70), (.52, .36, .86)
save(curtain(3, [(.74, .10, .34), (.56, .13, .26)], [(green, violet), (teal, violet)]), 'aurora-1', 82)
save(curtain(8, [(.68, .12, .30), (.80, .08, .36)], [(teal, violet), (green, teal)]), 'aurora-2', 82)
