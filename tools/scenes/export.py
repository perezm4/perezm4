"""Turns the pictures of renders/ into the small files of art/scenes/, and notes where everything is.
   Blender -b --factory-startup -P export.py -- [scene ...]
Of every step of a movement only what changes is kept, with soft edges, to be laid over the first picture."""
import bpy, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT = os.path.join(HERE, '../../renders'), os.path.join(HERE, '../../art/scenes')


def load(name):
    p = os.path.join(IN, name + '.png')
    if not os.path.exists(p):
        return None
    im = bpy.data.images.load(p)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def save(a, name, quality):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.colorspace_settings.name = 'Non-Color'
    im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(np.clip(a[::-1], 0, 1).astype(np.float32).ravel())
    im.file_format = 'WEBP'
    p = os.path.join(OUT, name + '.webp')
    im.save(filepath=p, quality=quality)
    bpy.data.images.remove(im)
    return os.path.getsize(p)


def box(m, r):
    """Mean over a square of side 2r + 1."""
    for ax in (0, 1):
        n = m.shape[ax]
        c = np.concatenate([np.zeros_like(np.take(m, [0], ax)), np.cumsum(m, ax, dtype=np.float64)], ax)
        lo, hi = np.clip(np.arange(n) - r, 0, n), np.clip(np.arange(n) + r + 1, 0, n)
        m = (np.take(c, hi, ax) - np.take(c, lo, ax)) / (2 * r + 1)
    return m


def bounds(m, pad=0):
    y, x = np.where(m.any(1))[0], np.where(m.any(0))[0]
    return max(0, x[0] - pad), max(0, y[0] - pad), min(m.shape[1], x[-1] + 1 + pad), min(m.shape[0], y[-1] + 1 + pad)


def scene(name, index):
    entry = {}
    for mode in ('day', 'night'):
        base = load(f'{name}-{mode}')
        if base is None:
            return
        x0, y0, x1, y1 = bounds(base[..., 3] > .012, 2)
        cut = lambda a: a[y0:y1, x0:x1]
        b = cut(base)
        e = dict(w=int(x1 - x0), h=int(y1 - y0), steps=[], parts={})
        mul = lambda a: a[..., :3] * a[..., 3:]
        pre = mul(b)
        edge = [k for k, t in zip(('left', 'top', 'right', 'bottom'), (x0 == 0, y0 == 0, x1 == base.shape[1], y1 == base.shape[0])) if t]
        if edge:
            print('CROPPED', name, mode, edge)
        steps = [cut(s) for s in (load(f'{name}-{mode}-{f}') for f in range(1, 4)) if s is not None]
        grow = lambda m, r: box(m.astype(np.float32), r) > 1e-4
        # where the outline itself moves, the first picture would show behind the others: that piece is taken out of it and kept as step 0
        hole = np.zeros(b.shape[:2], bool)
        for s in steps:
            hole |= box((np.abs(s[..., 3] - b[..., 3]) > .25).astype(np.float32), 1) > .3
        hole = grow(hole, 4) if hole.sum() > 12 else hole & False
        soft = lambda m: np.maximum(np.clip(box(grow(m, 3).astype(np.float32), 3) * 1.25 - .1, 0, 1), grow(m, 1))
        first = b.copy()
        first[..., 3] *= ~hole
        e['bytes'] = save(first, f'{name}-{mode}', 84)

        def keep(s, m, f):
            q = s.copy()
            q[..., 3] *= m
            a = bounds(m > .004, 1)
            e['steps'].append(dict(step=f, x=int(a[0]), y=int(a[1]), w=int(a[2] - a[0]), h=int(a[3] - a[1]),
                              bytes=save(q[a[1]:a[3], a[0]:a[2]], f'{name}-{mode}-{f}', 80)))
            left = np.abs(mul(q) + mul(first) * (1 - q[..., 3:]) - mul(s)).max(2)
            print(f'  step {f}: {(m > .01).mean() * 100:.1f} % of the picture, differences over 0.15: {(left > .15).sum()} dots')
        if hole.any():
            keep(b, soft(hole), 0)
        for f, s in enumerate(steps, 1):
            d = np.maximum(np.abs(mul(s) - pre).max(2), np.abs(s[..., 3] - b[..., 3]))
            keep(s, soft(grow(box((box(d, 1) > .03).astype(np.float32), 1) > .5, 3) | hole), f)
        for part in ('caps', 'load', 'car1', 'car2', 'car3'):
            s = load(f'{name}-{mode}-{part}')
            if s is None:
                continue
            a = bounds(s[..., 3] > .012, 2)
            e['parts'][part] = dict(x=int(a[0] - x0), y=int(a[1] - y0), w=int(a[2] - a[0]), h=int(a[3] - a[1]),
                                    bytes=save(s[a[1]:a[3], a[0]:a[2]], f'{name}-{mode}-{part}', 84))
        p = os.path.join(IN, f'{name}-{mode}.json')
        if os.path.exists(p):
            e['points'] = {k: [[round(float(x - x0), 2), round(float(y - y0), 2)] for x, y in v] for k, v in json.load(open(p)).items()}
        s = load(f'{name}-{mode}-windows')
        if s is not None:  # windows that go on and off: each one apart, a little bigger than itself for its glow
            s = cut(s)
            e['windows'] = []
            for i, (x, y) in enumerate(e['points'].pop('windows')):
                X0, Y0 = int(x) - 22, int(y) - 26
                q = s[Y0:Y0 + 53, X0:X0 + 45].copy()
                v, u = np.mgrid[0:q.shape[0], 0:q.shape[1]]
                q[..., 3] *= np.clip(np.minimum(np.minimum(u, 44 - u), np.minimum(v, 52 - v)) / 5, 0, 1)
                e['windows'].append(dict(x=X0, y=Y0, w=45, h=53, bytes=save(q, f'{name}-{mode}-w{i}', 78)))
        entry[mode] = e
        total = e['bytes'] + sum(q['bytes'] for q in e['steps'] + e.get('windows', [])) + sum(q['bytes'] for q in e['parts'].values())
        print(f'{name} {mode}: {e["w"]} x {e["h"]}, {total // 1024} KB')
    index[name] = entry


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'index.json')
    index = json.load(open(p)) if os.path.exists(p) else {}
    for name in sys.argv[sys.argv.index('--') + 1:] or ('title', 'shop', 'bar', 'arena', 'camp', 'brand', 'degrees', 'harbour', 'harbourn'):
        scene(name, index)
    json.dump(index, open(p, 'w'), indent=1)
