"""The title: a street in Reykjavik where the letters of the name are the houses."""
from kit import *

H, S, D = 5., 1.12, 1.9  # height, stroke and depth of a letter
def bowl(w, z0): return arc(w - 1.35, z0 + 1.35, 1.35, 270, 360) + arc(w - 1.35, H - 1.35, 1.35, 0, 90)


def LETTERS():
    e = [(0, 0), (2.85, 0), (2.85, S), (S, S), (S, 1.94), (2.5, 1.94), (2.5, 3.06), (S, 3.06), (S, H - S), (2.85, H - S), (2.85, H), (0, H)]
    g = [(3.3, 2.78), (1.72, 2.78), (1.72, 1.86), (2.18, 1.86)] + arc(1.68, 1.62, .5, 0, -90) + arc(1.62, 1.62, .5, -90, -180) + arc(1.62, 3.38, .5, 180, 90) + \
        arc(1.68, 3.38, .5, 90, 0) + [(3.3, 3.38)] + arc(1.8, 3.5, 1.5, 0, 90) + arc(1.5, 3.5, 1.5, 90, 180) + arc(1.5, 1.5, 1.5, 180, 270) + arc(1.8, 1.5, 1.5, 270, 360)
    hole = lambda w: rrect(S, 3.06, w - S, H - S, .08, .36, .36, .08)
    return {
        'D': (3.25, [rrect(0, 0, 3.25, H, 0, 1.5, 1.5, 0), rrect(S, S, 3.25 - S, H - S, .08, .5, .5, .08)]),
        'I': (1.24, [rrect(0, 0, 1.24, H)]),
        'E': (2.85, [e]), 'G': (3.3, [g]),
        'O': (3.4, [rrect(0, 0, 3.4, H, 1.5), rrect(S, S, 3.4 - S, H - S, .5)]),
        'P': (3.2, [[(0, 0), (S, 0), (S, 1.94)] + bowl(3.2, 1.94) + [(0, H)], hole(3.2)]),
        'R': (3.35, [[(0, 0), (S, 0), (S, 1.94), (1.32, 1.94), (2.02, 0), (3.35, 0), (2.5, 2.1)] + arc(1.87, 3.25, 1.35, -58, 0) + arc(1.87, H - 1.35, 1.35, 0, 90) + [(0, H)], hole(3.2)]),
        'Z': (3.1, [[(0, 0), (3.1, 0), (3.1, S), (1.6, S), (3.1, 3.72), (3.1, H), (0, H), (0, H - S), (1.5, H - S), (0, 1.28)]]),
    }


def inside(p, P):
    c = False
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        if (z0 > p[1]) != (z1 > p[1]) and p[0] < (x1 - x0) * (p[1] - z0) / (z1 - z0) + x0:
            c = not c
    return c


def fits(loops, x, z, w, h, g=.17):
    for i in range(5):
        for j in range(5):
            p = (x + (w / 2 + g) * (i / 2 - 1), z - g + (h + 2 * g) * j / 4)
            if not inside(p, loops[0]) or any(inside(p, q) for q in loops[1:]):
                return False
    return True


def snowline(b, loops, ox, y0, y1, m, t=.2):
    """Snow resting on everything that looks up in an outline."""
    for k, l in enumerate(loops):
        P = list(l) if (area(l) > 0) == (k == 0) else list(l)[::-1]
        n = len(P)
        up = []
        for i in range(n):
            a, q = P[i], P[(i + 1) % n]
            d = hypot(q[0] - a[0], q[1] - a[1]) or 1e-6
            up.append((a[0] - q[0]) / d > .32 and d > 1e-5)
        if not any(up):
            continue
        st = next((i for i in range(n) if up[i] and not up[i - 1]), 0)
        i = 0
        while i < n:
            if not up[(st + i) % n]:
                i += 1
                continue
            run = [P[(st + i) % n]]
            while i < n and up[(st + i) % n]:
                run.append(P[(st + i + 1) % n])
                i += 1
            # even steps along the run
            pts, L = [], [0]
            for a, q in zip(run, run[1:]):
                L.append(L[-1] + hypot(q[0] - a[0], q[1] - a[1]))
            if L[-1] < .25:
                continue
            m_ = max(4, int(L[-1] / .09))
            for j in range(m_ + 1):
                u = L[-1] * j / m_
                k2 = max(0, min(len(run) - 2, next((q for q in range(len(L) - 1) if L[q + 1] >= u), len(run) - 2)))
                f = (u - L[k2]) / ((L[k2 + 1] - L[k2]) or 1)
                pts.append((run[k2][0] + (run[k2 + 1][0] - run[k2][0]) * f, run[k2][1] + (run[k2 + 1][1] - run[k2][1]) * f, u))
            ph = rnd.random() * 9
            top = []
            for j, (x, z, u) in enumerate(pts):
                a, q = pts[max(0, j - 1)], pts[min(m_, j + 1)]
                dx, dz = q[0] - a[0], q[1] - a[1]
                d = hypot(dx, dz) or 1
                nx, nz = dz / d, -dx / d
                e = min(u, L[-1] - u)
                th = t * min(1, (e / .2 + .12)) ** .5 * (1 + .22 * sin(u * 2.3 + ph) + .1 * sin(u * 5.1 + ph)) * max(.25, nz) ** .6
                top.append((x + nx * th * .55, z + th * (.45 + .55 * nz)))
            low = [(x, z - .03) for x, z, _ in pts]
            poly = low + top[::-1]
            b.shape([[(ox + x, z) for x, z in poly]], y0, y1, m)


def window(b, x, z, w, h, y, lit, P, style=0):
    b.box(x, y - .02, z - .07, w + .16, .1, h + .14, P['trim'])
    b.box(x, y - .052, z, w, .06, h, P['lit'][lit] if lit is not None else P['dark'])
    if lit is None and rnd.random() < .45:  # curtains
        for q in (-1, 1):
            b.box(x + q * w * .36, y - .078, z, w * .24, .02, h, P['curtain'])
    b.box(x, y - .085, z, .045, .03, h, P['trim'])
    b.box(x, y - .085, z + h * (.62 if style else .5), w, .03, .045, P['trim'])
    b.box(x, y - .09, z - .1, w + .26, .17, .06, P['trim'])
    b.box(x, y - .1, z - .045, w + .2, .14, .05, P['snow'])
    if style == 2 and NIGHT_():  # the advent light of seven candles that every Icelandic window has in December
        for i in range(7):
            b.ball(x + (i - 3) * .058, y - .09, z + .06 + (3 - abs(i - 3)) * .05, .02, P['candle'], n=6)


def NIGHT_(): return kit_night[0]


kit_night, other, moody = [False], [False], []  # by night? the other state of the changing windows? where they are


def letter(ch, ox, colour, P, number, door=None):
    w, loops = LETTERS()[ch]
    y = -D / 2
    b = Build('letter ' + ch)
    wall = mat('iron ' + colour, colour, .5, ribs=.17, rib=.42, vary=.045, vscale=1.3, coat=.15)
    at = [[(ox + x, z) for x, z in l] for l in loops]
    b.shape(at, y, -y, wall)
    b.done(0)  # no bevel: the trim hides the edges
    t = Build('trim')
    for l in at:
        t.tube([(x, y - .015, z) for x, z in l], .055, P['trim'], 6, True)
    s = Build('snow')
    snowline(s, loops, ox, y - .1, -y + .06, P['snow'])
    rows, r = [.25, 1.22, 2.19, 3.16, 4.13], random.Random(number * 31 + 5)
    ww, wh = .46, .6
    for k, z in enumerate(rows):
        x, run = 0., []
        while x < w:
            if fits(loops, x, z, ww, wh):
                run.append(x)
            elif run:
                spread(run, z, k, ox, y, t, P, r, ww, wh, door)
            if not fits(loops, x, z, ww, wh):
                run = []
            x += .02
        if run:
            spread(run, z, k, ox, y, t, P, r, ww, wh, door)
    t.done(.012, 1)
    s.done(.07, 3, 50)
    return w


def spread(run, z, k, ox, y, t, P, r, ww, wh, door):
    a, q = run[0], run[-1]
    n = int((q - a) / .82) + 1
    for i in range(n):
        x = (a + q) / 2 if n == 1 else a + (q - a) * i / (n - 1)
        if k == 0 and door is not None and i == door % n:
            doorway(t, ox + x, y, P, r)
            continue
        lit, style = r.choice([0, 0, 1, 1, 2, None]) if NIGHT_() else None, r.choice([0, 1, 1, 2, 2])
        if NIGHT_() and style != 2 and random.Random(int(ox * 100) + k * 17 + i * 5).random() < .42:
            moody.append((ox + x, y - .1, z + wh / 2))
            lit = lit if not other[0] else 1 if lit is None else None
        window(t, ox + x, z, ww, wh, y, lit, P, style)


def doorway(b, x, y, P, r):
    c = r.choice(P['doors'])
    b.box(x, y - .02, 0, .74, .12, 1.08, P['trim'])
    b.box(x, y - .05, .1, .52, .1, .92, c)
    b.box(x, y - .105, .62, .3, .03, .26, P['lit'][1] if NIGHT_() else P['dark'])
    b.ball(x + .18, y - .12, .52, .03, P['brass'], n=8)
    b.box(x, y - .22, 0, .8, .42, .1, P['stone'])
    b.box(x, y - .42, 0, .95, .5, .05, P['stone'])
    b.box(x, y - .2, 1.12, .92, .42, .06, P['trim'])
    b.box(x, y - .2, 1.18, .88, .4, .09, P['snow'])
    b.box(x - .46, y - .09, .86, .09, .1, .15, P['lamp'])
    if NIGHT_():
        lamp(x - .46, y - .28, .84, '#ffc27a', 5, .05)


def church(x, y, P):
    b, g, s = Build('church'), Build('glass'), Build('church snow')
    c = P['concrete']
    def pipe(px, w, h, d, yy, tip=.24): b.shape([[(px - w / 2, 0), (px + w / 2, 0), (px + w / 2, h - tip), (px, h), (px - w / 2, h - tip)]], yy - d / 2, yy + d / 2, c)
    b.box(x, y + .5, 0, 2.3, 2.2, 7.4, c)
    b.box(x, y + .5, 7.4, 1.86, 1.86, 1.0, c)
    b.box(x, y + .5, 8.4, 1.46, 1.46, .55, c)
    b.cyl(x, y + .5, 8.95, .92, 1.5, P['copper'], 4, 0, rz=pi / 4)
    b.box(x, y + .5, 10.35, .06, .06, .62, P['brass'])
    b.box(x, y + .5, 10.68, .3, .06, .06, P['brass'])
    for i in range(9):
        px = x + (i - 4) * .262
        pipe(px, .17, [6.2, 6.9, 7.5, 8.0, 8.35, 8.0, 7.5, 6.9, 6.2][i], .3, y - .68, .2)
    for sd in (-1, 1):
        for i in range(13):
            h = 6.1 * math.exp(-i * .155) + .55
            px = x + sd * (1.32 + i * .285)
            pipe(px, .25, h, 1.0 - i * .02, y - .3 + i * .03)
            s.shape([[(px - .15, h - .3), (px - .15, h - .22), (px, h + .07), (px + .15, h - .22), (px + .15, h - .3), (px, h - .04)]], y - .84 + i * .03, y + .22, P['snow'])
        for k in range(3):
            g.box(x + sd * .57, y + .5 - .94, 7.52, .13, .03, .72, P['lit'][1] if NIGHT_() else P['dark'])
    for i in range(-1, 2):
        g.box(x + i * .524, y - .9 + .235, 3.6 + (.7 if i == 0 else 0), .1, .06, 2.0, P['lit'][0] if NIGHT_() else P['dark'])
    g.cyl(x, y - .85, 6.6, .36, .06, P['trim'], 32, rx=pi / 2)
    g.cyl(x, y - .9, 6.6, .3, .03, P['face'], 32, rx=pi / 2)
    g.box(x, y - .94, 6.6, .035, .02, .23, P['iron'])
    g.box(x + .07, y - .94, 6.585, .15, .02, .035, P['iron'])
    b.shape([[(x - .8, 0), (x + .8, 0), (x + .8, 2.05), (x, 2.85), (x - .8, 2.05)]], y - 1.25, y - .5, c)
    g.shape([[(x - .5, 0), (x + .5, 0), (x + .5, 1.55), (x, 2.1), (x - .5, 1.55)]], y - 1.29, y - 1.2, P['wood'])
    g.box(x, y - 1.3, 0, .04, .04, 1.95, P['iron'])
    g.shape([[(x - .28, 1.3), (x + .28, 1.3), (x + .28, 1.56), (x, 1.86), (x - .28, 1.56)]], y - 1.32, y - 1.24, P['lit'][1] if NIGHT_() else P['dark'])
    for i in range(4):
        b.box(x, y - 1.4 - i * .2, 0, 2.3 + i * .24, .5, .32 - i * .08, P['stone'])
    s.box(x, y - .9, 2.78, .2, .8, .1, P['snow'])
    b.done(.022)
    g.done(.01, 1)
    s.done(.03, 2, 50)


def person(b, x, y, P, coat, hat, z=0, tall=.92, turn=0, legs='#2b2f3a'):
    k = tall / .92
    T = lambda dx, dy: (x + dx * cos(turn) - dy * sin(turn), y + dx * sin(turn) + dy * cos(turn))
    L, C, HT = mat('cloth ' + legs, legs, .9), mat('cloth ' + coat, coat, .9), mat('cloth ' + hat, hat, .95)
    for sd in (-1, 1):
        q = T(sd * .075 * k, sd * .05 * k)
        b.box(*q, z, .1 * k, .13 * k, .34 * k, L, turn)
    b.cyl(*T(0, 0), z + .3 * k, .155 * k, .36 * k, C, 14, .115 * k)
    for sd in (-1, 1):
        q = T(sd * .17 * k, 0)
        b.cyl(*q, z + .34 * k, .048 * k, .3 * k, C, 8)
    b.ball(*T(0, 0), z + .77 * k, .115 * k, P['skin'], n=14)
    b.ball(*T(0, .012), z + .81 * k, .122 * k, HT, sz=.82, n=14)
    b.ball(*T(0, .012), z + .93 * k, .035 * k, HT, n=8)
    b.cyl(*T(0, 0), z + .64 * k, .1 * k, .07 * k, HT, 12)


def pine(b, s, x, y, h, P, r=random.Random(3)):
    b.cyl(x, y, 0, .07 * h / 2, h * .25, P['bark'], 8)
    n = 5
    for i in range(n):
        z = h * (.16 + .165 * i)
        R = h * .27 * (1 - i / (n + .8))
        a = r.random() * 6
        b.cyl(x, y, z, R, h * .3, P['pine'], 11, R * .12, rz=a)
        s.cyl(x, y, z + h * .07, R * .8, h * .235, P['snow'], 11, R * .06, rz=a + .3)
    s.ball(x, y, h * 1.0, h * .025, P['snow'], n=8)


def lantern(b, x, y, P, h=2.5):
    b.cyl(x, y, 0, .09, .16, P['iron'], 10)
    b.cyl(x, y, .1, .035, h, P['iron'], 8)
    b.cyl(x, y, h + .06, .06, .06, P['iron'], 8, .14)
    b.cyl(x, y, h + .12, .1, .26, P['lamp'], 8, .15)
    b.cyl(x, y, h + .38, .19, .13, P['iron'], 8, .03)
    b.cyl(x, y, h + .42, .17, .12, P['snow'], 8, .04)
    if NIGHT_():
        lamp(x, y - .24, h + .2, '#ffb765', 60, .12)


def car(b, s, x, y, P, colour, left=False):
    c = mat('car ' + colour, colour, .25, coat=1, vary=0)
    k = -1 if left else 1
    X = lambda q: x + k * q
    prof = [(-1.0, .2), (1.0, .2), (1.03, .5), (.62, .56), (.38, .86), (-.62, .88), (-.93, .58), (-1.02, .5)]
    top = [(X(a), z) for a, z in prof]
    b.shape([top if k > 0 else top[::-1]], y - .4, y + .4, c)
    for a, q in ((-.05, .34), (-.5, .28)):
        b.box(X(a + .06), y - .405, .6, q + .06, .02, .2, P['dark'])
    for a in (-.62, .64):
        for d in (-.38, .38):
            b.cyl(X(a), y + d + .06, .2, .2, .12, P['rubber'], 18, rx=pi / 2)
            b.cyl(X(a), y + d - .062, .2, .1, .02, P['steel'], 12, rx=pi / 2)
    b.box(X(1.0), y - .26, .42, .05, .14, .09, P['lamp'])
    b.box(X(1.0), y + .26, .42, .05, .14, .09, P['lamp'])
    b.box(X(-1.0), y - .28, .44, .04, .12, .08, P['tail'])
    s.shape([[(X(a), z) for a, z in ([(-.62, .87), (.36, .85), (.3, .96), (-.55, .98)] if k > 0 else [(.36, .85), (-.62, .87), (-.55, .98), (.3, .96)])]], y - .37, y + .37, P['snow'])
    if NIGHT_():
        lamp(X(1.6), y - .1, .4, '#ffe6bd', 14, .08)


def build(night=False, part='all'):
    kit_night[0], other[0] = night, part == 'windows'
    moody.clear()
    P = dict(
        trim=mat(
            'trim', '#f3eee4', .6, vary=.02), snow=mat(
            'snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9), dark=mat(
                'pane', '#22344a', .08, vary=0, spec=.8), curtain=mat(
                    'curtain', '#cfd8df', .9, vary=.08), candle=mat(
                        'candle', '#fff1cf', emit='#ffd9a0', power=30, vary=0), lit=[
                            mat(
                                'lit0', '#c98a3a', emit='#ffa032', power=2.1, vary=.16, vscale=3.3), mat(
                                    'lit1', '#d8a050', emit='#ffb54a', power=2.7, vary=.16, vscale=3.3), mat(
                                        'lit2', '#b8652a', emit='#ff7f26', power=1.7, vary=.16, vscale=3.3)], lamp=mat(
                                            'lamp', '#fff0d2', emit='#ffcb85', power=26 if night else .6, vary=0), tail=mat(
                                                'tail', '#d8352c', emit='#ff2a1c', power=6 if night else .3, vary=0), face=mat(
                                                    'face', '#16222f', .3, vary=0), doors=[
                                                        mat(
                                                            'door ' + c, c, .45) for c in (
                                                                '#a8322d', '#1f4e79', '#2d6a4f', '#e0a02f')], brass=mat(
                                                                    'brass', '#d8a441', .3, 1.), iron=mat(
                                                                        'black iron', '#1d2127', .5, .4), steel=mat(
                                                                            'steel', '#b9c0c7', .3, .9), rubber=mat(
                                                                                'rubber', '#15171a', .8), stone=mat(
                                                                                    'stone', '#8d9299', .85, island=.1, bump=.3), concrete=mat(
                                                                                        'concrete', '#d5cfc3', .8, vary=.05, vscale=1.2, bump=.12, bscale=14), copper=mat(
                                                                                            'copper', '#8fae9f', .55, vary=.08), wood=mat(
                                                                                                'oak door', '#5b3b26', .6), bark=mat(
                                                                                                    'bark', '#57402f', .9), pine=mat(
                                                                                                        'pine', '#1f5040', .85, vary=.12, vscale=5, island=.12), skin=mat(
                                                                                                            'skin', '#e8b791', .6), basalt=mat(
                                                                                                                'basalt', '#474d57', .8, vary=.07, vscale=2, island=.24, bump=.35, bscale=7), soil=mat(
                                                                                                                    'soil', '#4a3a30', .95, vary=.12), road=mat(
                                                                                                                        'road', '#4b525c', .85, vary=.09, vscale=1.4, bump=.2, bscale=20))
    if night:
        sky('#1c3468', .5, '#0b1428')
        sun(-150, 34, '#9fc0ff', 1.3, 4)
        sun(18, 40, '#5f84d8', .6, 25)
        sun(-25, 8, '#6f8fd6', .7, 20)
    else:
        sky('#a9cbf2', 1.0, '#dfeaf5')
        sun(-38, 33, '#ffe0b8', 4.6, 1.6)

    gap, sp = 4.9, .5
    word = [('D', '#148a7c'), ('I', '#e2951c'), ('E', '#c93d34'), ('G', '#2a5cb8'), ('O', '#7a56b5'), None,
            ('P', '#c93d34'), ('E', '#e2951c'), ('R', '#148a7c'), ('E', '#7a56b5'), ('Z', '#2a5cb8')]
    W = sum(LETTERS()[w[0]][0] + sp if w else gap - sp for w in word) - sp
    x = -W / 2
    mid, spots = 0, []
    for k, w in enumerate(word):
        if not w:
            mid = x - sp + gap / 2
            x += gap - sp
            continue
        wd = letter(w[0], x, w[1], P, k, {0: 0, 1: 0, 3: 1, 4: 1, 6: 0, 7: 1, 8: 0, 10: 1}.get(k))
        spots.append((w[0], x, wd))
        if k == 7:
            a = Build('accent')
            a.shape([[(x + .95, 5.42), (x + 1.85, 5.42), (x + 2.75, 6.4), (x + 1.6, 6.4)]], -.55, .55, mat('iron ' + w[1], w[1]))
            a.done(.03)
            q = Build()
            snowline(q, [[(.95, 5.42), (1.85, 5.42), (2.75, 6.4), (1.6, 6.4)]], x, -.62, .62, P['snow'], .16)
            q.done(.06, 3, 50)
        x += wd + sp
    # the cars drive on their own: each one is drawn apart, over an invisible road that only takes its shadow
    cars = dict(car1=(-W / 2 + 6.5, -2.98, '#c8372f', False), car2=(W / 2 - 7.7, -2.42, '#3c6fb4', True), car3=(mid + 5.0, -2.98, '#e9b23a', False))
    if part in cars:
        for o in list(bpy.data.objects):
            if o.type != 'LIGHT':
                bpy.data.objects.remove(o)
        cx, cy, col, left = cars[part]
        a, q = Build('car'), Build('car snow')
        car(a, q, cx, cy, P, col, left)
        a.done(.012, 2)
        q.done(.03, 2)
        f = Build('road')
        f.box(cx, cy, -.02, 9, 3, .02, P['road'])
        f.done(0).is_shadow_catcher = True
        if night:  # the light that the street would give it
            for dx in (-3.6, 0, 3.6):
                lamp(cx + dx, -5.2, 1.4, '#ffcf9a', 95, 2.2, 'AREA', aim=(cx + dx, -1, 1.6))
                lamp(cx + dx + 1.8, -1.74, 2.7, '#ffb765', 60, .12)
        return dict(W=2 * (W / 2 + 1.7), mid=mid, pots=[], around=[(cx - 2.6, cy - 2.2, -.05), (cx + 3.2, cy + 1.2, 1.3)])
    church(mid, 3.3, P)

    # the land: snow, a cleared road and the cliff of basalt columns below
    L = W / 2 + 1.7
    b = Build('ground')
    land = rrect(-L, -3.95, L, 5.4, 2.6, 2.6, 2.2, 2.2, 14)
    land = [(px + .16 * sin(py * 2.1 + px * .7), py + .13 * sin(px * 1.9)) for px, py in land]
    b.shape([land], -.34, -.02, P['snow'], 'xy')
    b.shape([[(px * .992, py * .985 + .02) for px, py in land]], -.75, -.3, P['soil'], 'xy')
    b.done(.09, 4, 50)
    r = random.Random(11)
    c, cs = Build('cliff'), Build('cliff snow')
    R = .36
    for row in range(4):
        for i in range(int(2 * L / (R * 1.74)) + 2):
            px = -L + (i + (row % 2) / 2) * R * 1.74
            ex = max(0, abs(px) - (L - 2.4)) / 2.4
            py = -4.08 + row * R * 1.5 + 2.1 * (1 - (1 - min(1, ex) ** 2) ** .5)
            if abs(px) > L - .1:
                continue
            keel = 1 - abs(px / L) ** 3
            top = -.36 - (r.random() * .22 if row else r.choice([.1, .25, .55, .95]))
            bot = -.9 - (1.15 + .5 * sin(px * .55) + r.random() * .7 + row * .35) * (.35 + .65 * keel)
            c.cyl(px, py, bot, R * .97, top - bot, P['basalt'], 6, rz=pi / 6)
            if not row and top < -.4:
                cs.cyl(px, py, top - .01, R * .86, .09, P['snow'], 6, R * .7, rz=pi / 6)
    c.done(.03, 2)
    cs.done(.03, 2)
    road = Build('road')
    road.box(0, -2.72, -.015, 2 * L - 1.5, 1.3, .03, P['road'])
    road.done(0)
    pt = Build('paint')
    w = mat('paint', '#e8e4d8', .8)
    for i in range(int((2 * L - 3) / 1.3)):
        pt.box(-L + 2 + i * 1.3, -2.72, .017, .6, .06, .004, w)
    for i, col in enumerate(('#d9473c', '#ea8a2f', '#efc93f', '#3f9b62', '#3a6fc0', '#7a55b0')):
        pt.box(mid + (i - 2.5) * .36, .02, -.01, .33, 4.1, .03, mat('stripe ' + col, col, .85, vary=.1, vscale=4))
    pt.done(0)
    bank = Build('banks')
    for i in range(150):
        px = r.uniform(-L + 1.2, L - 1.2)
        py = r.choice([-1.98, -3.5]) + r.uniform(-.09, .09)
        if abs(px - mid) < 1.35 and py > -2.5:
            continue
        q = r.uniform(.1, .26)
        bank.ball(px, py, -.02, q, P['snow'], 1.6, .9, .7, 10)
    for i in range(46):
        px = r.uniform(-L + 1.5, L - 1.5)
        py = r.uniform(1.3, 4.6)
        if abs(px - mid) > 1.7:
            bank.ball(px, py, -.08, r.uniform(.3, .8), P['snow'], 1.5, 1, .45, 12)
    bank.done(0)

    t, ts, pr, prs = Build('trees'), Build('trees snow'), Build('props'), Build('props snow')
    for px, py, h in ((-L + 1.0, 1.2, 3.0), (-L + 1.9, 2.8, 3.9), (-L + .9, 3.6, 2.5), (-L + 1.0, -1.2, 1.9), (L - 1.0, 1.1, 3.3), (L - 1.8, 2.9, 4.1),
                      (L - .9, 3.5, 2.6), (L - .95, -1.3, 2.1), (mid - 1.75, -.35, 1.5), (mid + 1.75, -.35, 1.6), (mid - 1.9, 1.2, 1.9), (mid + 1.9, 1.3, 2.0)):
        pine(t, ts, px, py, h, P, r)
    for px in (spots[0][1] + 3.5, spots[2][1] + 3.1, spots[4][1] - .25, spots[5][1] - .32, spots[6][1] + 3.1, spots[8][1] - .25, spots[9][1] + 3.35):
        lantern(pr, px, -1.5, P)
    # Leif Eriksson on his prow, and the flag
    pr.shape([[(mid - .42, 1.5), (mid, .95), (mid + .42, 1.5), (mid + .3, 2.0), (mid - .3, 2.0)]], 0, .55, P['stone'], 'xy')
    person(pr, mid, 1.55, P, '#4f6f62', '#4f6f62', .55, .8, legs='#4f6f62')
    fx = mid + 1.35
    pr.cyl(fx, .5, 0, .03, 3.7, P['trim'], 8)
    fl = lambda c: mat('flag ' + c, c, .8, vary=0)
    for (x0, x1, z0, z1, col, d) in ((.04, 1.0, 2.95, 3.63, '#1d4fa0', 0), (.27, .47, 2.95, 3.63, '#ffffff', .008),
                                     (.04, 1.0, 3.19, 3.39, '#ffffff', .008), (.32, .42, 2.95, 3.63, '#d72f32', .016), (.04, 1.0, 3.24, 3.34, '#d72f32', .016)):
        n = 8
        wave = lambda u, k, p: u * sin(u * k - 2 * pi * FRAME / FRAMES + p)
        V = [(fx + x0 + (x1 - x0) * i / n, .5 - d + .1 * wave(x0 + (x1 - x0) * i / n, 6, 0),
              z + .06 * wave(x0 + (x1 - x0) * i / n, 5, 1)) for z in (z0, z1) for i in range(n + 1)]
        pr.add(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], fl(col))
    for j, a in enumerate(((mid - .55, -1.5, '#e0a02f', '#a8322d'), (mid - .2, -1.62, '#7a55b0', '#efe3cc'), (spots[1][1] + 1.7, -1.55, '#c8423a', '#2b2f3a'), (
            spots[3][1] + 1.3, -1.6, '#2d6a4f', '#e0a02f'), (spots[7][1] + 1.6, -1.55, '#2f5fb5', '#c8423a'), (spots[9][1] + 1.2, -1.6, '#efe3cc', '#1b8f82'))):
        person(pr, a[0] + .05 * beat(j * .3), a[1], P, a[2], a[3], .035 * hop(j * .37), turn=r.uniform(-.6, .6) + .3 * beat(j * .3))
    person(pr, mid + .75, -1.35, P, '#2f8f83', '#e39c26', .16 * hop(), tall=.62)
    # a snowman, a bench and a gull that watches from a letter
    sx = spots[2][1] + 1.7
    for z, q in ((.2, .26), (.55, .19), (.83, .13)):
        prs.ball(sx - .3, -1.55, z, q, P['snow'], n=16)
    pr.cyl(sx - .3, -1.68, .84, .025, .14, mat('carrot', '#ec7a24', .7), 8, 0, rx=pi / 2)
    pr.cyl(sx - .3, -1.55, .93, .1, .13, P['iron'], 12)
    pr.cyl(sx - .3, -1.55, .92, .15, .02, P['iron'], 14)
    for sx_, z in ((spots[0][1] + .5, 5.2), (spots[8][1] + 2.2, 5.2), (spots[4][1] + 1.7, 5.2), (spots[4][1] + 2.15, 5.17)):
        pr.ball(sx_, -.4, z + .13, .12, P['trim'], 1.5, .8, .8, 12)
        pr.ball(sx_ + .15, -.4, z + .25, .065, P['trim'], n=10)
        pr.cyl(sx_ + .2, -.4, z + .25, .022, .08, mat('beak', '#eab030', .5), 6, 0, ry=pi / 2)
        pr.box(sx_ - .12, -.4, z + .13, .22, .13, .04, P['stone'], ry=.2)
    # chimneys and little lights strung from roof to roof
    ch = Build('chimneys')
    chs = Build('chimneys snow')
    pots = []
    for k, dx in ((1, .8), (3, 2.1), (6, 1.9), (9, .7)):
        w = spots[k]
        px = w[1] + dx if k != 9 else w[1] + 2.4
        ch.box(px, .45, H - .2, .42, .42, .95, mat('brick', '#8f4a3a', .85, island=.1, bump=.3))
        ch.box(px, .45, H + .72, .52, .52, .09, P['stone'])
        chs.box(px, .45, H + .81, .46, .46, .08, P['snow'])
        pots.append((px, .45, H + .95))
    ch.done(.02)
    chs.done(.05, 3)
    li = Build('lights')
    bulbs = [mat('bulb ' + c, c, emit=c, power=(4 if FRAME == j else 24) if night else .8, vary=0) for j, c in enumerate(('#ffcf7a', '#ff7a5c', '#7fd6ff', '#9be27a'))]
    for a, q in zip(spots, spots[1:]):
        if q[1] - a[1] - a[2] > 1:
            continue
        x0, x1 = a[1] + a[2] - .35, q[1] + .3
        pts = [(x0 + (x1 - x0) * i / 8, -1.02, H - .12 - .5 * (1 - (i / 4 - 1) ** 2)) for i in range(9)]
        li.tube(pts, .012, P['iron'], 5)
        for i in range(1, 8):
            li.ball(pts[i][0], -1.03, pts[i][2] - .05, .045, bulbs[(i + spots.index(a)) % 4], n=8)
    li.done(0)
    for o, bv in ((t, .012), (ts, .02), (pr, .012), (prs, .03)):
        o.done(bv, 2)
    if night:
        lamp(mid, -.6, .5, '#ffd9a6', 260, .4, 'SPOT', aim=(mid, 3.3, 6.5), spot_size=radians(75), spot_blend=.8)
        for q in spots:
            lamp(q[1] + q[2] / 2, -5.2, 1.4, '#ffcf9a', 70, 2.2, 'AREA', aim=(q[1] + q[2] / 2, -1, 2.6))
    return dict(W=2 * L, mid=mid, pots=pots)


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out, *part = sys.argv[sys.argv.index('--') + 1:]
    q = build(mode == 'night', *part)
    w = 1692 * float(k)
    camera((0, 0, 3.62), q['W'] + .7, 21, 0)
    picture(out, int(w), int(w * .4), int(samples), .15 if mode == 'night' else .1,
            anchors=None if part else dict(pots=q['pots'], windows=moody, road=[(-q['W'] / 2 + .9, -2.7, 0), (q['W'] / 2 - .9, -2.7, 0)]), around=q.get('around'))
