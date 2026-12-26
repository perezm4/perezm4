"""The Cobblemon RPG: a player and a creature, face to face and with no turns. The creature is an invention of ours."""
from props import *

U, N = .55, 12  # a block, and blocks per side
SIDE = U * N


def fire(name, stops, power):
    """Bright in the middle and red at the rim, so that a solid looks like flame."""
    if name in kit_mats():
        return kit_mats()[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N_ = t.nodes.new
    o, e, r, l = N_('ShaderNodeOutputMaterial'), N_('ShaderNodeEmission'), N_('ShaderNodeValToRGB'), N_('ShaderNodeLayerWeight')
    l.inputs[0].default_value = .42
    t.links.new(l.outputs['Facing'], r.inputs[0])
    t.links.new(r.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], o.inputs[0])
    e.inputs[1].default_value = power
    c = r.color_ramp
    while len(c.elements) < len(stops):
        c.elements.new(.5)
    for k, (p, col) in zip(c.elements, stops):
        k.position = p
        k.color = (*rgb(col), 1)
    kit_mats()[name] = m
    return m


def kit_mats():
    import kit
    return kit._mats


def beast(b, gem, x, y, z, turn, k=1.):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(-.022 * beat(), 4,
                                                                                        'X') @ Matrix.Diagonal((k * (1 + .008 * beat(.25)), k, k * (1 + .012 * beat()), 1))
    A = lambda *q: M @ Matrix.Translation(q)
    P = lambda *q: tuple(M @ Vector(q))
    skin, dk, belly, bone, am = mat(
        'hide', '#5a3fa6', .55, vary=.08, vscale=4, sss=.08), mat(
        'hide dark', '#3f2a7d', .6, vary=.06), mat(
            'belly', '#ecd9ae', .7, vary=.04), paint(
                '#f3ead2', .5), mat(
                    'amber', '#ffae34', .18, vary=.05, emit='#ff9c1a', power=1.6 if gem else .5, coat=.6)
    b.ball(0, 0, 0, .64, skin, 1, .95, 1.12, 28, A(0, 0, .92))
    b.ball(0, 0, 0, .54, belly, .92, .72, 1.12, 26, A(0, .27, .86))
    for i in range(5):
        b.tube([P(.42 * sin(a) * (1 - abs(i - 2) * .06), .27 + .54 * .72 * cos(a) * (.985 - abs(i - 2) * .05), .5 + i * .19)
               for a in [j * pi / 14 - pi / 3.4 for j in range(9)]], .012 * k, paint('#cfb27c', .8), 6)
    for s in (-1, 1):
        b.ball(0, 0, 0, .34, skin, .9, 1.05, 1.1, 20, A(s * .42, .04, .42))
        b.ball(0, 0, 0, .24, dk, 1, 1.45, .62, 18, A(s * .44, .22, .13))
        for i in range(3):
            b.cyl(*P(s * .44 + (i - 1) * .13, .5, .1), .055 * k, .15 * k, bone, 8, 0, rz=turn, rx=-pi / 2)
        sh, el, ha = (s * .52, .2, 1.32), (s * .84, .34, 1.16), (s * .8, .74, 1.42)
        limb(b, P(*sh), P(*el), .17 * k, skin, .135 * k)
        limb(b, P(*el), P(*ha), .135 * k, skin, .115 * k)
        b.ball(*P(s * .8, .8, 1.46), .135 * k, dk, n=14)
        for i in range(3):
            p, d = Vector((s * .8 + (i - 1) * .085, .88, 1.52)), Vector(((i - 1) * .05, .12, .07))
            b.tube([P(*p), P(*(p + d * 1.4))], .036 * k, bone, 8, r2=.004)
        hn = [(s * .24, .16, 2.3), (s * .4, .02, 2.52), (s * .52, -.16, 2.68), (s * .55, -.36, 2.78)]
        b.tube([P(*q) for q in hn], .1 * k, bone, 12, r2=.02 * k)
        b.add([P(s * .4, .1, 2.12), P(s * .44, .22, 1.94), P(s * .86, -.12, 2.14), P(s * .42, .02, 1.98)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], dk)
        b.ball(0, 0, 0, .125, paint('#fff6df', .3), 1, .55, 1.05, 16, A(s * .235, .7, 2.06))
        b.ball(0, 0, 0, .078, mat('iris', '#ffb31f', .3, emit='#ff9d14', power=1.2, vary=0), 1, .5, 1.15, 14, A(s * .22, .748, 2.055))
        b.ball(0, 0, 0, .036, paint('#14101f', .3), .7, .5, 1.6, 10, A(s * .215, .782, 2.055))
        b.add([P(s * .08, .79, 2.13), P(s * .4, .66, 2.27), P(s * .4, .58, 2.33), P(s * .08, .7, 2.21), P(s * .08, .6, 2.14),
              P(s * .4, .52, 2.27)], [(0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)], dk)
        b.ball(0, 0, 0, .022, dk, n=8, T=A(s * .075, 1.035, 1.93))
    b.ball(0, 0, 0, .5, skin, 1.03, 1, .9, 26, A(0, .3, 1.98))
    b.ball(0, 0, 0, .3, skin, 1.12, 1.1, .68, 22, A(0, .74, 1.86))
    b.ball(0, 0, 0, .27, belly, 1.05, 1.15, .42, 20, A(0, .66, 1.5))
    b.ball(0, 0, 0, .23, fire('throat', [(0, '#fff0a8'), (.6, '#ff8a1f'), (1, '#c4261a')], 3.2), 1.1, 1, .8, 18, A(0, .66, 1.67))
    for i in range(6):
        a = (i - 2.5) * .36
        b.cyl(*P(.3 * sin(a), .72 + .29 * cos(a), 1.79), .032 * k, .1 * k, bone, 7, 0, rx=pi)
        b.cyl(*P(.26 * sin(a), .68 + .27 * cos(a), 1.53), .028 * k, .09 * k, bone, 7, 0)
    tail = [(0, -.42, .62), (.05, -.85, .42), (.22, -1.25, .42), (.5, -1.52, .66), (.74 + .02 * beat(.25), -1.58, 1.0), (.84 + .06 * beat(.25), -1.5, 1.3)]
    b.tube([P(*q) for q in tail], .3 * k, skin, 18, r2=.09 * k)
    for (px, py, pz), h, t in (((0, -.18, 2.3), .34, -.5), ((0, -.42, 1.95), .4, -.9), ((0, -.6, 1.55), .44, -1.1),
                               ((0, -.66, 1.15), .4, -1.25), ((.03, -.78, .72), .32, -.9), ((.2, -1.18, .62), .26, -.5)):
        b.add([tuple(A(px, py, pz) @ Matrix.Rotation(-t, 4, 'X') @ Vector(q))
              for q in ((-.07, 0, -.06), (0, .13, -.06), (.07, 0, -.06), (0, -.13, -.06), (0, 0, h))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], am)
    for dx, dy, t, u, h in ((0, 0, 0, 0, .46), (.08, .02, .5, .2, .34), (-.09, 0, -.55, .1, .33), (.02, -.08, .1, -.6, .3), (0, .1, 0, .6, .28)):
        b.cyl(*P(.84 + dx + .06 * beat(.25), -1.5 + dy, 1.28), .085 * k, h * k * (1 + .12 * beat(dx * 9)), am, 6, .0, rx=-u, ry=t)
    return M @ Vector((0, 1.02, 1.66))


def build(night=False):
    r = random.Random(9)
    g = [mat('grass', '#5f9a45', .85, vary=.06, vscale=1.4, island=.09), mat('dirt', '#7d5a3c', .95, island=.12, bump=.2),
         mat('rock', '#7f8691', .85, island=.13, bump=.25, bscale=12), mat('fringe', '#548b3d', .85, island=.12)]
    iron, snow = paint('#23272e', .45, metal=.4), None
    cx, cy = 3.45, 3.0
    H = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            d = (j - i) + 0.
            h = max(0, (j - i - 4.2) * .55 + r.uniform(-.35, .35))
            far = hypot((i + .5) * U - cx, (j + .5) * U - cy)
            H[i][j] = int(min(5, h)) if far > 2.45 else 0
    for i, j, h in ((0, 0, 1), (0, 1, 1), (11, 11, 1), (10, 11, 1), (11, 10, 1), (1, 0, 0)):
        H[i][j] = h
    t = Build('blocks')
    for i in range(N):
        for j in range(N):
            x, y, h = (i + .5) * U, (j + .5) * U, H[i][j]
            for z in range(-1, h + 1):
                topmost = z == h
                stone = h >= 3 and not topmost and r.random() < .75
                b = z * U - U
                t.box(x, y, b, U, U, U if not topmost else U - .13, g[2] if stone else g[1])
                if topmost:
                    t.box(x, y, b + U - .13, U, U, .13, g[0])
                    [t.box(x + (k - 1.5) * U / 4, y - U / 2 - .004, b + U - .13 - q, U / 4 - .01, .02, q, g[3])
                     for k, q in enumerate([r.choice([.05, .09, .13]) for _ in range(4)])]
                    [t.box(x + U / 2 + .004, y + (k - 1.5) * U / 4, b + U - .13 - q, .02, U / 4 - .01, q, g[3])
                     for k, q in enumerate([r.choice([.05, .09, .13]) for _ in range(4)])]
    t.done(.018, 2)
    top = lambda x, y: H[max(0, min(N - 1, int(x / U)))][max(0, min(N - 1, int(y / U)))] * U
    # the ring: worn stone with a circle of light
    a = Build('ring')
    slab = [mat('slab a', '#b5b1a6', .85, island=.12, bump=.25), mat('slab b', '#98968f', .85, island=.12, bump=.25)]
    for k, (r0, r1, n) in enumerate(((0, .55, 6), (.58, 1.1, 10), (1.24, 1.78, 16), (1.81, 2.3, 22))):
        for i in range(n):
            a0, a1 = 360 * i / n + 1.2 / (r1 + .2) + k * 9, 360 * (i + 1) / n - 1.2 / (r1 + .2) + k * 9
            if k == 3 and r.random() < .2:
                continue
            P = [(cx + r1 * cos(radians(a0 + (a1 - a0) * q / 5)), cy + r1 * sin(radians(a0 + (a1 - a0) * q / 5))) for q in range(6)] + \
                ([(cx + r0 * cos(radians(a1 + (a0 - a1) * q / 5)), cy + r0 * sin(radians(a1 + (a0 - a1) * q / 5))) for q in range(6)] if r0 else [(cx, cy)])
            a.shape([P], -.02, .07 + r.uniform(-.012, .012), slab[(i + k) % 2 if r.random() < .7 else 1], 'xy')
    rune = mat('rune', '#8fe8ff', .4, vary=0, emit='#54d6ff', power=7 if night else 1.3)
    n = 72
    a.shape([[(cx + 1.2 * cos(2 * pi * i / n), cy + 1.2 * sin(2 * pi * i / n)) for i in range(n)],
            [(cx + 1.135 * cos(2 * pi * i / n), cy + 1.135 * sin(2 * pi * i / n)) for i in range(n)]], 0, .066, rune, 'xy')
    for i in range(12):
        q = i * pi / 6 + .2
        T = Matrix.Translation((cx + 2.03 * cos(q), cy + 2.03 * sin(q), .085)) @ Matrix.Rotation(q, 4, 'Z')
        for bx, by, w, d in (((0, 0, .2, .028), (.05, .06, .028, .13)), ((0, 0, .028, .2), (.05, 0, .12, .028)), ((0, .05, .18, .028), (0, -.05, .18, .028)))[i % 3]:
            a.shape([[(bx - w / 2, by - d / 2), (bx + w / 2, by - d / 2), (bx + w / 2, by + d / 2), (bx - w / 2, by + d / 2)]], -.03, .006, rune, 'xy', T)
    a.done(.014, 2)
    # broken pillars with fire on the tall ones
    p = Build('pillars')
    s1, flame = slab[0], fire('flame', [(0, '#fff3b0'), (.5, '#ffb12e'), (1, '#ef4a22')], 5 if night else 2.2)
    for q, h in ((112, 2.1), (158, 1.7), (68, 1.2), (205, .55), (22, .42), (318, .34)):
        x, y = cx + 2.62 * cos(radians(q)), cy + 2.62 * sin(radians(q))
        z = top(x, y)
        p.box(x, y, z, .56, .56, .16, slab[1])
        m = max(2, int(h / .34))
        for i in range(m):
            p.cyl(x + r.uniform(-.012, .012), y, z + .16 + i * h / m, .2, h / m - .014, s1, 10, .195, rz=r.random())
        if h > 1.5:
            p.box(x, y, z + .16 + h, .54, .54, .13, slab[1])
            lathe(p, x, y, z + .29 + h, [(.1, 0), (.22, .1), (.24, .14)], iron, 14)
            [p.ball(x + dx, y + dy, z + .5 + h + dz, q2, flame, .8, .8, 1.5, 12) for dx, dy, dz, q2 in ((0, 0, .06, .13),
                                                                                                        (.07, .02, -.02 + .03 * beat(.3), .09), (-.07, -.02, .03 * beat(.8), .085), (.03 * beat(q), 0, .24 + .06 * beat(.25 + q), .06))]
            night and lamp(x + .1, y - .3, z + .75 + h, '#ff9a3c', 45, .12)
        elif h < .6:
            p.cyl(x + .5, y - .12, z + .2, .19, .62, s1, 10, rx=pi / 2, rz=.7)
    p.done(.02, 2)
    # square trees, crystals, flowers, a chest
    v = Build('leaves')
    wd = mat('trunk', '#6a4a32', .9, island=.08, bump=.2)

    def tree(x, y, h, cols, k):
        z = top(x, y)
        L = [mat('leaf ' + c, c, .8, island=.12, vary=.05) for c in cols]
        for i in range(h):
            v.box(x, y, z + i * .36, .3, .3, .36, wd)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(4):
                    e = abs(dx) + abs(dy) + (dz if dz > 1 else 0) * 1.1
                    if e < 3.4 + r.uniform(-.5, .5) * k:
                        v.box(x + dx * .37, y + dy * .37, z + (h - 1) * .36 + dz * .36, .37, .37, .36, r.choice(L))
    tree(.85, 5.55, 5, ('#e58fb0', '#f0aac3', '#d9779d'), 1)
    tree(.75, 3.0, 4, ('#3f8f6c', '#4fa37b', '#347a5c'), 1)
    tree(3.4, 6.05, 4, ('#e8a13a', '#f0b554', '#d98a2b'), 1)
    v.done(.02, 2)
    c = Build('crystals')
    cy_ = mat('crystal', '#9be9ff', .12, vary=.05, emit='#4fd0ff', power=2.6 if night else .35, coat=.8)
    for x, y, k in ((6.15, 5.7, 1), (.55, .55, .8), (6.2, .75, .62), (2.0, 5.9, .9)):
        z = top(x, y)
        for i in range(6):
            q = i * 2.4
            c.cyl(x + .13 * k * cos(q) * (i > 0), y + .13 * k * sin(q) * (i > 0), z - .04, .085 * k,
                  (.75 if not i else r.uniform(.3, .52)) * k, cy_, 6, .02, rx=.4 * sin(q) * (i > 0), ry=.4 * cos(q) * (i > 0))
        if night:
            lamp(x + .15, y - .25, z + .35, '#5fd4ff', 9 * k, .1)
    for i in range(46):
        x, y = r.uniform(.15, SIDE - .15), r.uniform(.15, SIDE - .15)
        if hypot(x - cx, y - cy) < 2.5:
            continue
        z = top(x, y)
        if i % 3:
            [c.box(x + dx, y + dx * .7, z, .02, .02, r.uniform(.08, .2), g[3], ry=dx * 2) for dx in (-.05, 0, .05)]
        else:
            c.box(x, y, z, .015, .015, .15, g[3])
            c.ball(x, y, z + .17, .045, paint(r.choice(['#f2c14e', '#f6f1e6', '#d95d8a', '#7fb2ff']), .7), n=8)
    c.done(.006, 1)
    h = Build('chest')
    x, y = 1.9, 4.55
    z = top(x, y)
    w, gd = wood('#8a5a30'), paint('#e0ac3c', .3, metal=.9)
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(.75, 4, 'Z')
    box = lambda a, m: h.add([tuple(T @ Vector((sx * a[3] / 2 + a[0], sy * a[4] / 2 + a[1], a[2] + sz * a[5]))) for sz in (0, 1)
                             for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    box((0, 0, 0, .8, .5, .36), w)
    box((0, .23, .34, .82, .1, .42), w)
    [box((sx * .3, 0, -.01, .07, .53, .39), gd) for sx in (-1, 1)]
    box((0, 0, .34, .7, .4, .05), mat('gold glow', '#ffd766', .3, emit='#ffc23a', power=3 if night else 1, vary=0))
    [h.ball(*(T @ Vector((r.uniform(-.28, .28), r.uniform(-.14, .14), .4))), .06, gd, n=8) for _ in range(16)]
    box((0, -.26, .2, .1, .03, .12), gd)
    h.done(.012, 2)

    # the two of them
    e = Vector((1, 1, 0)).normalized()
    hero, foe = Vector((cx, cy, .07)) - e * 1.62, Vector((cx, cy, .07)) + e * 1.42
    b = Build('beast')
    mouth = beast(b, night, foe.x, foe.y, .06, radians(135), .96)
    b.done(.012, 2)
    k = Build('hero')
    steel, gold, blue = paint('#c6ccd4', .28, metal=.85), paint('#e2b040', .3, metal=.9), paint('#2458b8', .4, coat=.4)
    lh, rh = (-.16, .5, .82), (.46, -.12, 1.42)
    M = figure(k, hero.x - .012 * beat(), hero.y - .012 * beat(), .07, radians(-45), '#2f62bf',
               '#39404e', '#6b4226', arms=(lh, rh), step=.2, scarf='#d9473c', shoes='#4a3222')
    A = lambda *q: M @ Matrix.Translation(q)
    hz = .56 + .78
    lathe(k, 0, 0, .56 + .02, [(.232, 0), (.24, .1), (.236, .34), (.2, .44)], steel, 20, M @ Matrix.Diagonal((1, .86, 1, 1)))
    for s in (-1, 1):
        k.ball(0, 0, 0, .125, steel, 1.05, 1, .8, 16, A(s * .235, 0, 1.0))
        k.ball(0, 0, 0, .13, steel, .32, .9, 1.1, 12, A(s * .19, .02, hz))
    lathe(k, 0, -.012, hz + .035, [(.226, 0), (.228, .04), (.205, .13), (.12, .2), (.0, .225)], steel, 22, M)
    lathe(k, 0, -.012, hz + .03, [(.236, 0), (.24, .02), (.236, .05)], gold, 22, M)
    for i in range(9):
        a_ = i / 8
        k.ball(0, 0, 0, .062 * (1 - .35 * a_), cloth('#d9473c'), .75, 1.1, 1.1, 10, A(0, .1 - .34 * a_, hz + .29 + .1 * sin(a_ * pi) - .16 * a_ * a_))
    cape = [[Vector((sx * (.2 + .13 * v), -.17 - .34 * v - .06 * sin(sx * 2.2 + v * 4 - pi * FRAME / 2) - .05 * v * beat(.25), 1.04 - .86 * v))
             for sx in [i / 4 - 1 for i in range(9)]] for v in [j / 7 for j in range(8)]]
    V = [tuple(M @ q) for row in cape for q in row] + [tuple(M @ (q + Vector((0, -.025, 0)))) for row in cape for q in row]
    F = [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(7) for i in range(8)]
    k.add(V, F + [tuple(72 + q for q in f[::-1]) for f in F], cloth('#c3392f'))
    S = M @ Matrix.Translation((lh[0] + .05, lh[1] + .1, lh[2] - .02)) @ Matrix.Rotation(-.12, 4, 'Z')
    sh = lambda q: [(-.34 * q, .4 * q), (0, .46 * q), (.34 * q, .4 * q), (.34 * q, 0), (.2 * q, -.3 * q), (0, -.46 * q), (-.2 * q, -.3 * q), (-.34 * q, 0)][::-1]
    k.shape([sh(1.0)], -.03, .03, gold, 'xz', S)
    k.shape([sh(.87)], .02, .055, blue, 'xz', S)
    k.shape([[(.17 * (1 if i % 2 else .42) * sin(i * pi / 4), .17 * (1 if i % 2 else .42) * cos(i * pi / 4)) for i in range(8)]], .05, .075, gold, 'xz', S)
    W = M @ Matrix.Translation(rh) @ Matrix.Rotation(.75, 4, 'X') @ Matrix.Rotation(-.3, 4, 'Y')
    q = lambda pts, a0, a1, m: k.shape([pts], a0, a1, m, 'xz', W)
    q([(-.055, .12), (.055, .12), (.05, 1.02), (0, 1.18), (-.05, 1.02)], -.018, .018,
      mat('blade', '#dfe9f5', .12, metal=.9, vary=0, emit='#9fd8ff', power=.5 if night else .05))
    q([(-.17, .07), (.17, .07), (.17, .13), (-.17, .13)], -.035, .035, gold)
    q([(-.028, -.14), (.028, -.14), (.028, .08), (-.028, .08)], -.028, .028, wood('#4a2f1e'))
    k.ball(0, 0, 0, .045, gold, n=10, T=W @ Matrix.Translation((0, 0, -.16)))
    k.done(.008, 2)
    # the breath of fire, broken by the shield
    hit = S @ Vector((0, .1, .04))
    f0, f1, f2 = Build('fire'), Build('fire core'), Build('sparks')
    d = hit - mouth
    side = Vector((1, -1, 0)).normalized()
    up = Vector((0, 0, 1))
    hot = fire('breath', [(0, '#fff2ae'), (.38, '#ffbd3a'), (.75, '#ff6a24'), (1, '#d42a1c')], 5.5 if night else 2.6)
    for i in range(26):
        u = i / 25
        w = .1 + .2 * u ** .8
        f0.ball(*(mouth + d * u * .97 + up * .035 * sin(u * 9) + side * .04 * cos(u * 8)), w * (1 + .17 * sin(i * 2.1 - pi * FRAME / 2)), hot, n=12)
    r = random.Random(40 + FRAME)
    for i in range(34):
        a_ = r.uniform(-pi, pi)
        l = r.uniform(.12, .52)
        q_ = hit + (side * cos(a_) + up * sin(a_)) * l * .95 - d.normalized() * (.05 - l * l * .9)
        f0.ball(*q_, .13 * (1 - l * 1.2) + .035, hot, n=10)
    f0.done(0, melt=.035)
    for i in range(34):
        a_ = r.uniform(-pi, pi)
        l = r.uniform(.5, 1.15)
        q_ = hit + (side * cos(a_) + up * abs(sin(a_)) * .9) * l + d.normalized() * l * r.uniform(-.2, .5)
        f2.ball(*q_, r.uniform(.012, .038), hot, n=8)
    f2.done(0)
    lamp(*(mouth + d * .75 + up * .1), '#ff9238', (95 if night else 22) * (1 + .1 * beat(.1)), .25)
    r = random.Random(77)
    # a small friend that cheers from behind
    c = Build('friend')
    fx, fy = hero.x - .78, hero.y + .52
    T = Matrix.Translation((fx, fy, top(fx, fy) + .13 * hop())) @ Matrix.Rotation(radians(-45), 4, 'Z')
    A = lambda *q: T @ Matrix.Translation(q)
    mint, mk = mat('mint', '#5fc9a8', .6, sss=.15, vary=.04), paint('#17221f', .3)
    c.ball(0, 0, 0, .27, mint, 1.06, 1, .94, 22, A(0, 0, .27))
    c.ball(0, 0, 0, .2, paint('#eafaf0', .7), 1, .6, .9, 18, A(0, .125, .23))
    for s in (-1, 1):
        c.ball(0, 0, 0, .033, mk, 1, .6, 1.35, 10, A(s * .095, .252, .34))
        c.ball(0, 0, 0, .11, mint, .55, .6, 1.7, 14, A(s * .16, -.02, .58) @ Matrix.Rotation(s * .35, 4, 'Y'))
        c.ball(0, 0, 0, .06, paint('#f59bb0', .7), .5, .4, 1.5, 10, A(s * .165, .045, .58) @ Matrix.Rotation(s * .35, 4, 'Y'))
        c.ball(0, 0, 0, .07, mint, 1.4, .8, .8, 12, A(s * .28, .04, .4) @ Matrix.Rotation(-s * .7, 4, 'Y'))
        c.ball(0, 0, 0, .08, mint, .9, 1.3, .5, 12, A(s * .12, .06, .03))
        c.ball(0, 0, 0, .035, paint('#f59bb0', .7), 1, .4, .7, 8, A(s * .17, .222, .275))
    c.done(0)
    cliff((((0, 0), (SIDE, 0)), ((SIDE, 0), (SIDE, SIDE))), -U, r, (.35, 1.5), .27, 3, .0)
    if night:
        sky('#1d2f66', .42, '#0b1428')
        sun(-110, 45, '#8fb0ff', 1.1, 6)
        sun(40, 35, '#6f8fd6', .42, 25)
        lamp(cx, cy, .5, '#59d2ff', 22, 1.2)
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.7, 2.2)
    return dict(foe=[tuple(foe + Vector((0, 0, 3.0)))], hero=[tuple(hero + Vector((0, 0, 2.0)))], hit=[tuple(hit)], belly=[tuple(foe + Vector((-.3, -.3, 1.1)))])


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out = sys.argv[sys.argv.index('--') + 1:][:4]
    A = build(mode == 'night')
    w = 1000 * float(k)
    camera((3.3, 3.3, .55), 10.2, 30, 45)
    picture(out, int(w), int(w * .98), int(samples), .5 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A)
