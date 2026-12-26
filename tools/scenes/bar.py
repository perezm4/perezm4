"""The Bookstore Bar in Reykjavik: a bookshop that became a bar, with a band every night and a queue at the door."""
from props import *

X, Y, G1, HW = 8.4, 7.2, 2.75, 4.75  # floor, height of the gallery and of the walls
CREAM, SKIN = '#efe8da', ['#eab793', '#d99f78', '#f2c9a8', '#a9704c', '#8a5638', '#f0bd9a']
HAIR = ['#4a3222', '#1f1a18', '#d9b26a', '#8f4a26', '#5b3a24', '#c98f4a', '#2b211c']
COAT = ['#c93d34', '#24507f', '#e2951c', '#2f7d5b', '#7a56b5', '#efe8da', '#23272e', '#3d8a8a', '#d95d8a', '#55637a']


def beer(b, x, y, z, k=1.): lathe(b, x, y, z, [(.042 * k, 0), (.056 * k, .15 * k)], mat('beer', '#e8a01e', .12, vary=0, coat=1, emit='#ffab1f',
                                                                                        power=.35), 12); lathe(b, x, y, z + .15 * k, [(.056 * k, 0), (.06 * k, .02 * k), (.045 * k, .045 * k)], paint('#fff7e6', .9), 12)


def cocktail(b, x, y, z, c): lathe(b, x, y, z, [(.05, 0), (.012, .012), (.01, .09), (.07, .17)], mat('drink ' + c, c, .1, vary=0, coat=1, emit=c, power=.5), 14)


def bottle(b, x, y, z, c, k=1.): lathe(b, x, y, z, [(.05 * k, 0), (.055 * k, .02), (.055 * k, .19 * k), (.02 * k, .26 * k), (.018 * k, .36 * k), (.023 * k, .37 * k)], mat(
    'bottle ' + c, c, .08, vary=0, coat=1, emit=c, power=.45), 12); b.cyl(x, y, z + .07 * k, .057 * k, .08 * k, paint('#f3ead7', .7), 12)


def piano(b, x, y, z, turn=0.):
    """A grand piano; the player sits at y < 0 looking to +Y."""
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    black, gold = mat('lacquer', '#14151a', .12, vary=0, coat=1), paint('#d9a63f', .3, metal=.8)
    O = [(0, .2), (1.45, .2), (1.45, .85), (1.41, 1.02), (1.28, 1.2), (1.08, 1.36), (.88, 1.5), (.74, 1.68), (.62, 1.84), (.44, 1.93), (.22, 1.93), (.06, 1.84), (0, 1.7)]
    I = [(.05 + p[0] * .935, .3 + (p[1] - .2) * .89) for p in O]
    b.shape([O, I], .58, .88, black, 'xy', T)
    b.shape([O], .56, .6, black, 'xy', T)
    b.shape([I], .74, .76, gold, 'xy', T)
    for i in range(24):
        u = .1 + i * .055
        q = max(p[1] for p in O if p[0] >= u - .1) - .14
        b.tube([T @ Vector((u, .36, .772)), T @ Vector((u - .02 * (i < 8), min(q, 1.78), .772))], .004, paint('#f0e2b8', .3, metal=.9), 4)
    L = T @ Matrix.Translation((0, 0, .9)) @ Matrix.Rotation(-radians(48), 4, 'Y')
    b.shape([O], 0, .035, black, 'xy', L)
    b.tube([T @ Vector((1.3, .9, .86)), L @ Vector((1.12, .9, 0))], .014, black, 6)
    b.shape([rrect(-.02, -.12, 1.47, .22, .02)], .56, .66, black, 'xy', T)
    b.shape([rrect(.06, -.09, 1.39, .08, .0)], .66, .69, paint('#fbf8f0', .3), 'xy', T)
    for i in range(27):
        if i % 7 not in (2, 6):
            b.shape([rrect(.09 + i * .048, -.01, .118 + i * .048, .08, 0)], .69, .71, black, 'xy', T)
    b.shape([rrect(.3, 0, 1.15, .3, .02)], .2, .215, black, 'xz', T @ Matrix.Translation((0, 0, .86)))
    for px, py in ((.12, .3), (1.33, .3), (.36, 1.66)):
        lathe(b, *(T @ Vector((px, py, 0))), [(.03, 0), (.045, .06), (.035, .1), (.06, .56)], black, 10)


def drums(b, x, y, z, turn):
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    shell, skin, steel, brass = mat('drum', '#a5262a', .2, coat=1), paint('#f6f1e6', .6), paint('#b9bec6', .25, metal=.9), paint('#e0ac3c', .22, metal=.95)
    b.cyl(*(T @ Vector((0, .22, .3))), .3, .42, shell, 26, rx=-pi / 2, rz=turn + pi)
    b.cyl(*(T @ Vector((0, .245, .3))), .285, .015, skin, 26, rx=-pi / 2, rz=turn)
    b.cyl(*(T @ Vector((0, .2, .3))), .315, .04, steel, 26, rx=-pi / 2, rz=turn)
    for px, py, pz, r, h in ((-.18, 0, .68, .15, .17), (.17, 0, .68, .165, .18), (.52, -.32, .2, .21, .36), (-.45, -.3, .5, .19, .11)):
        p = T @ Vector((px, py, pz))
        b.cyl(*p, r, h, shell, 20)
        b.cyl(p.x, p.y, p.z + h - .005, r * .96, .012, skin, 20)
        b.cyl(p.x, p.y, p.z + h - .03, r * 1.04, .025, steel, 20)
    for px, py, pz, r, a in ((-.62, .05, 1.12, .24, .22), (.6, .08, 1.18, .27, -.2), (-.72, -.42, .86, .18, 0)):
        p = T @ Vector((px, py, pz))
        b.tube([(p.x, p.y, z), tuple(p)], .012, steel, 6)
        b.cyl(*p, r, .012, brass, 24, .03, rx=a, rz=turn)
        b.ball(*p, .025, brass, n=8)


def guitar(b, M, c, bass=False):
    """Hung on the figure whose matrix is M."""
    S = M @ Matrix.Translation((.03, .245, .8)) @ Matrix.Rotation(.42, 4, 'Y')
    neck = .62 if bass else .5
    b.shape([[(.2 * cos(a) * (1 + .12 * cos(2 * a)), .145 * sin(a) * (1 - .22 * cos(2 * a)))
            for a in [i * pi / 14 for i in range(28)]]], -.03, .03, mat('guitar ' + c, c, .15, coat=1, vary=.02), 'xz', S)
    b.shape([rrect(-neck - .12, -.022, -.05, .022, 0)], .03, .05, wood('#5a3722'), 'xz', S)
    b.shape([rrect(-neck - .24, -.04, -neck - .1, .04, .01)], .025, .05, wood('#5a3722'), 'xz', S)
    b.shape([rrect(-.02, -.05, .1, .05, .01)], .03, .042, paint('#f4efe6', .4), 'xz', S)


def shelfwall(b, u0, u1, z0, z1, rows, r, axis, m, glow, d=.3):
    """Bookcases that cover a wall. axis 'x': on the wall y = Y; 'y': on the wall x = 0."""
    put = lambda u, v, z, w, q, h, mm: b.box(u, Y - v, z, w, q, h, mm) if axis == 'x' else b.box(v, u, z, q, w, h, mm)
    n = max(1, round((u1 - u0) / 1.12))
    w = (u1 - u0) / n
    h = (z1 - z0) / rows
    put((u0 + u1) / 2, .012, z0, u1 - u0, .02, z1 - z0, glow)
    for i in range(n + 1):
        put(u0 + i * w, d / 2, z0, .055, d, z1 - z0, m)
    for j in range(rows + 1):
        put((u0 + u1) / 2, d / 2, z0 + j * h - (.04 if j == rows else 0), u1 - u0, d + .01, .04, m)
    for i in range(n):
        for j in range(rows):
            u, z, e = u0 + i * w + .05, z0 + j * h + .04, u0 + (i + 1) * w - .04
            while u < e - .06:
                k = r.random()
                l = min(r.uniform(.3, .62), e - u)
                if k < .86:
                    books(b, u if axis == 'x' else d / 2 + .02, Y - d / 2 - .02 if axis == 'x' else u, z, l, r, axis, (h - .05) * .97, d * .66)
                    u += l + (.0 if r.random() < .6 else .06)
                else:
                    for q in range(r.choice([2, 3, 4])):
                        put(u + .16, d / 2 + .02, z + q * .052, .28 - r.random() * .05, .2, .046, paint(r.choice(BOOKS), .65))
                    u += .36


def build(night=False):
    r = random.Random(12)
    W = lambda c, **k: paint(c, .85, vary=.03, **k)
    P = dict(z=0)
    shelf_, oak, dark, iron, white, snow = wood('#6b4527'), wood('#a8723f'), paint(
        '#1d2027', .45), paint(
        '#2a2e36', .4, metal=.5), paint(
            '#f2ede3', .6), mat(
                'snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9)
    glow = mat('shelf light', '#ffcf8c', .8, vary=0, emit='#ffae52', power=1.5 if night else .5)
    red = mat('carpet', '#b3221f', .95, vary=.05, vscale=8, bump=.2, bscale=80)
    concrete = mat('floor', '#6d6a68', .32, vary=.07, vscale=1.1, coat=.25)
    steel = paint('#b9bec6', .25, metal=.9)

    # ground, pavement on the street side
    g = Build('ground')
    g.box(X / 2, Y / 2, -.4, X, Y, .4, concrete)
    g.box(X / 2, Y / 2 - .7, -.64, X, Y + 1.4, .26, mat('underlay', '#5a5048', .95, vary=.1))
    g.box(X / 2, -.05, -.16, X, .1, .2, iron)
    g.box(X - .04, Y / 2, -.3, .1, Y, .34, iron)
    g.done(.012)
    pv = Build('pavers')
    st = mat('pavers', '#8a8f98', .85, vary=.05, island=.12, bump=.25)
    for i in range(20):
        for j in range(3):
            pv.box((i + .5) * .42, -1.17 + j * .42, -.38, .4, .4, .22 + r.uniform(-.008, .008), st)
    pv.done(.015, 2)
    sn = Build('snow')
    for i in range(46):
        x = .1 + i * .182
        sn.ball(x, -1.3 + r.uniform(-.05, .05), -.17, r.uniform(.09, .2), snow, 1.4, 1.1, .75, 12)
    for x, y, q in ((.35, -.5, .4), (.75, -.95, .34), (X - .35, -1.05, .34)):
        sn.ball(x, y, -.19, q, snow, 1.2, 1.1, .8, 16)
    sn.done(0, melt=.045)
    cliff((((0, -1.4), (X, -1.4)), ((X, -1.4), (X, Y))), -.52, r, (.5, 1.75), .3, 3)

    # walls, gallery, columns and beams
    w = Build('walls')
    wall = W('#3b2f2b')
    w.shape([[(-.25, 0), (X, 0), (X, HW), (-.25, HW)]], Y, Y + .25, wall)
    w.shape([[(0, 0), (Y, 0), (Y, HW), (0, HW)]], -.25, 0, wall, 'yz')
    w.box(-.125, Y / 2 + .12, HW, .34, Y + .3, .08, white)
    w.box(X / 2 - .1, Y + .125, HW, X + .34, .34, .08, white)
    w.done(.015)
    d, ys = .98, 3.35
    f = Build('gallery')
    f.box(X / 2, Y - d / 2, G1 - .12, X, d, .12, oak)
    f.box(d / 2, (ys + Y) / 2, G1 - .12, d, Y - ys, .12, oak)
    f.box((X + d) / 2, Y - d, G1 - .17, X - d, .07, .2, iron)
    f.box(d, (ys + Y - d) / 2, G1 - .17, .07, Y - ys - d, .2, iron)
    for x, y in ((d, Y - d), (4.35, Y - d), (X - .06, Y - d), (d, ys + .05)):
        f.box(x, y, 0, .11, .11, G1 - .1, iron)
    f.done(.012)
    rl = Build('railing')

    def rail(p, q, z0, z1=None, posts=.55):
        p, q = Vector((*p, z0)), Vector((*q, z1 if z1 is not None else z0))
        n = max(2, round((q - p).length / posts))
        up = Vector((0, 0, .92))
        rl.tube([p + up, q + up], .028, oak, 8)
        for i in range(n + 1):
            a = p.lerp(q, i / n)
            rl.tube([a, a + up], .014, steel, 6)
        for k in (.18, .36, .54, .72):
            rl.tube([p + Vector((0, 0, k)), q + Vector((0, 0, k))], .007, steel, 5)
    rail((d, Y - d), (X, Y - d), G1)
    rail((d, ys + .05), (d, Y - d), G1)
    # stairs along the left wall
    n = 13
    y0 = .35
    for i in range(n):
        rl.box(.52, y0 + (i + .5) * (ys - y0) / n, (i + 1) * G1 / n - .06, .86, .27, .06, oak)
    for x in (.09, .95):
        rl.shape([[(y0 - .05, 0), (y0 + .2, 0), (ys + .02, G1 - .17), (ys + .02, G1 + .02), (ys - .1, G1 + .02), (y0 - .05, .12)]], x - .025, x + .025, iron, 'yz')
    rail((.95, y0 + .1), (.95, ys), .16, G1)
    rl.done(.006, 1)

    # books, floor to ceiling
    s = Build('books')
    shelfwall(s, ys - .05, Y - .3, .32, G1 - .14, 6, r, 'y', shelf_, glow)
    shelfwall(s, .1, Y - .3, G1 + .02, HW - .06, 5, r, 'y', shelf_, glow)
    shelfwall(s, .1, ys - .1, .02, G1 - .02, 7, r, 'y', shelf_, glow)
    shelfwall(s, .3, 4.45, .32, G1 - .14, 6, r, 'x', shelf_, glow)
    shelfwall(s, .3, X - .05, G1 + .02, HW - .06, 5, r, 'x', shelf_, glow)
    s.done(.004, 1)

    # stage
    t = Build('stage')
    Q = [(0, 3.45), (2.95, 3.45), (4.2, 4.7), (4.2, Y), (0, Y)]
    t.shape([Q], 0, .29, dark, 'xy')
    t.shape([[(.0, 3.5), (2.93, 3.5), (4.15, 4.72), (4.15, Y), (0, Y)]], .29, .325, red, 'xy')
    t.done(.012)
    e = Build('stage bulbs')
    edge = [(1.05, 3.43), (2.96, 3.43), (4.22, 4.69), (4.22, 6.2)]
    bulb = mat('foot bulb', '#ffe2a8', .4, vary=0, emit='#ffc261', power=16 if night else 2.2)
    for (xa, ya), (xb, yb) in zip(edge, edge[1:]):
        L = hypot(xb - xa, yb - ya)
        k = int(L / .24)
        for i in range(k):
            e.ball(xa + (xb - xa) * (i + .5) / k, ya + (yb - ya) * (i + .5) / k, .17, .036, bulb, n=8)
    e.done(0)
    z = .325
    face = radians(-135)
    b = Build('band')
    piano(b, .52, 4.42, z)
    b.box(1.24, 3.95, z + .02, .56, .3, .4, dark)
    b.box(1.24, 3.95, z + .42, .6, .34, .07, mat('stool', '#7a1f22', .5))
    figure(b, 1.24, 3.93, z - .07, .06 * beat(), '#23272e', '#1c1f26',
           HAIR[1], arms=((-.26 - .06 * beat(), .46, .82 + .07 * hop()), (.26 + .06 * beat(), .46, .82 + .07 * hop(.5))), sit=True, long=True)
    M = figure(b, 2.72, 4.32, z, face, '#d9a02c', '#2b3040', '#8f3f22', arms=((-.42 - .06 * beat(), .2, 1.12 + .22 * beat()), (.09, .24, 1.2)), long=True, step=.05)
    mic = M @ Vector((.05, .26, 1.24))
    b.tube([M @ Vector((.05, .34, 0)), mic], .012, iron, 6)
    b.cyl(*(M @ Vector((.05, .34, 0))), .15, .025, iron, 16)
    b.ball(*mic, .042, steel, n=10)
    M = figure(b, 3.72, 5.55, z, face - .15, '#2f7d5b', '#23272e', HAIR[2], arms=((-.5, .28, 1.08), (.12, .3, .8 + .07 * beat())), step=.12, beard=True)
    guitar(b, M, '#e2642c')
    M = figure(b, 2.12, 5.62, z, face + .1, '#efe8da', '#37404c', HAIR[0], skin=SKIN[4], arms=((-.52, .26, 1.1), (.12, .3, .8 + .07 * beat(.5))), hat='#23272e')
    guitar(b, M, '#e8d9b0', True)
    drums(b, 2.92, 5.95, z, pi - .5 + .2)
    dl, dr = 1.02 + .24 * hop(), 1.02 + .24 * hop(.5)
    figure(b, 3.12, 6.5, z + .02, pi - .3, '#c93d34', '#23272e', HAIR[3], arms=((-.3, .42, dl), (.34, .46, dr)), sit=True)
    b.cyl(3.12, 6.5, z, .17, .46, dark, 16)
    for a, q in (((-.3, .42, dl), (-.18, .72, dl * 1.5 - .56)), ((.34, .46, dr), (.2, .78, dr * 1.5 - .6))):
        D = Matrix.Translation((3.12, 6.5, z + .02)) @ Matrix.Rotation(pi - .3, 4, 'Z')
        b.tube([D @ Vector(a), D @ Vector(q)], .011, wood('#d9b483'), 6)
    for x, y, k in ((3.93, 6.35, 1), (1.55, 6.25, .9)):
        b.box(x, y, z, .48, .3, .52 * k, dark)
        b.box(x, y - .155, z + .05, .42, .015, .34 * k, mat('cloth amp', '#4a4038', .9, bump=.3, bscale=120))
        b.box(x, y - .158, z + .42 * k, .42, .012, .07, paint('#d9a63f', .4))
    for x, y, a in ((2.05, 3.72, 0), (3.6, 4.35, .78)):
        b.shape([[(-.17, 0), (.17, 0), (.17, .08), (-.06, .28), (-.17, .28)]], -.2, .2, dark, 'yz', Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z'))
    for x, y in ((.55, 6.75), (4.02, 4.9)):
        b.box(x, y, z, .36, .34, .95, dark)
        [b.cyl(x, y - .172, z + zz, q, .02, paint('#34383f', .5), 18, rx=pi / 2) for zz, q in ((.28, .13), (.62, .1))]
    b.done(.006, 1)

    # the bar
    k = Build('bar')
    a, q, cy = 4.75, X - .12, 5.2
    k.box((a + q) / 2, cy, 0, q - a, .5, 1.0, wood('#5a3820'))
    k.box((a + q) / 2, cy - .03, 1.0, q - a + .1, .66, .07, mat('bar top', '#8c5a30', .18, vary=.08, coat=.9))
    k.box(q - .22, (cy + Y) / 2, 0, .44, Y - cy - .2, 1.0, wood('#5a3820'))
    k.box(q - .22, (cy + Y) / 2, 1.0, .54, Y - cy, .07, mat('bar top', '#8c5a30'))
    for i in range(8):
        x = a + .22 + i * (q - a - .44) / 7
        k.box(x, cy - .262, .1, .36, .03, .78, wood('#6f4728'))
        k.box(x, cy - .28, .18, .24, .02, .6, wood('#5a3820'))
    k.tube([(a, cy - .42, .2), (q, cy - .42, .2)], .026, paint('#d9a63f', .25, metal=.9), 10)
    [k.tube([(x, cy - .42, .2), (x, cy - .25, .2)], .016, paint('#d9a63f', .25, metal=.9), 8) for x in (a + .3, (a + q) / 2, q - .3)]
    bx = (a + q) / 2
    k.box(bx, Y - .16, 0, q - a, .32, .92, wood('#5a3820'))
    k.box(bx, Y - .16, .92, q - a, .36, .05, mat('bar top', '#8c5a30'))
    k.box(bx, Y - .02, .97, q - a, .03, 1.55, mat('bar light', '#ffdf9e', .6, vary=0, emit='#ffc063', power=4.2 if night else 1.6))
    drinks = ['#2f8f4e', '#c9421f', '#e8a01e', '#3f7fd0', '#8a3fb0', '#d9d3c4', '#7a3a18', '#28a39a', '#d84f86', '#f0c93a']
    for j in range(3):
        zz = .97 + j * .46
        if j:
            k.box(bx, Y - .15, zz - .03, q - a, .28, .035, wood('#6f4728'))
        x = a + .12
        while x < q - .1:
            bottle(k, x, Y - .17 + r.uniform(-.03, .03), zz, r.choice(drinks), r.uniform(.84, 1.08))
            x += r.uniform(.118, .15)
    for i in range(4):
        k.box(a + i * (q - a) / 3, Y - .15, .95, .06, .3, 1.55, wood('#5a3820'))
    # taps, glasses, till, lamp shades and stools
    k.tube([(5.75, cy + .08, 1.07), (5.75, cy + .08, 1.38)], .045, paint('#d9a63f', .2, metal=.95), 12)
    k.tube([(5.45, cy + .08, 1.4), (6.05, cy + .08, 1.4)], .05, paint('#d9a63f', .2, metal=.95), 12)
    for i, c in enumerate(('#c93d34', '#efe8da', '#24507f', '#2f7d5b')):
        x = 5.5 + i * .165
        k.tube([(x, cy + .08, 1.4), (x, cy + .02, 1.62)], .018, paint(c, .3), 8)
        k.tube([(x, cy + .05, 1.4), (x, cy - .08, 1.36), (x, cy - .08, 1.28)], .014, steel, 6)
    for x, y, c in ((5.0, 5.08, 0), (5.22, 5.18, '#ff5a7a'), (6.35, 5.06, 0), (6.55, 5.2, '#ffb02e'),
                    (7.05, 5.05, '#4fd0c0'), (7.55, 5.12, 0), (7.72, 5.22, 0), (7.9, 6.2, '#ff5a7a'), (7.95, 5.85, 0)):
        beer(k, x, y, 1.07, 1.15) if not c else cocktail(k, x, y, 1.07, c)
    for i in range(6):
        lathe(k, 7.2 + i % 3 * .13, cy + .16 + i // 3 * .11, 1.07, [(.035, 0), (.045, .12)], mat('glass cup', '#dfeefc', .05, vary=0, coat=1), 10)
    for i in range(4):
        x = 5.02 + i * .85
        k.cyl(x, 4.55, 0, .15, .03, iron, 16)
        k.tube([(x, 4.55, .02), (x, 4.55, .7)], .026, iron, 8)
        k.cyl(x, 4.55, .7, .17, .07, mat('stool', '#7a1f22', .5), 18)
    k.done(.006, 1)
    l = Build('lamps')
    for x in (4.98, 7.95):
        pendant(l, x, cy - .05, 2.2, 3.05, '#c93d34', night, .72, 26)
        l.tube([(x, cy - .05, 3.05), (x, Y - d, 3.05), (x, Y - d, G1 + .1)], .012, iron, 6)
    # spotlights on the rail, over the stage
    for i, (x, y, c) in enumerate(((d + .06, 3.9, '#ff4f8b'), (d + .06, 4.9, '#4fb4ff'), (d + .06, 5.8, '#ffb347'),
                                   (1.7, Y - d - .06, '#8d6bff'), (2.8, Y - d - .06, '#ff4f8b'), (3.9, Y - d - .06, '#4fb4ff'))):
        p, q_ = Vector((x, y, G1 + .08)), Vector((2.5, 4.9, .6))
        dr = (q_ - p).normalized()
        l.tube([p - dr * .1, p + dr * .16], .085, iron, 14)
        l.tube([p + dr * .161, p + dr * .17], .07, mat('spot ' + c, c, .4, vary=0, emit=c, power=18 if night else 2.5), 14)
        if night:
            lamp(*(p + dr * .3), c, 130, .06, 'SPOT', spot_size=radians(52), spot_blend=.6, aim=q_ + Vector(((i % 3 - 1) * .7, (i % 2) * .8, 0)))
    l.done(.004, 1)

    # everybody else
    c = Build('people')
    SH = '#23272e'
    screen = mat('phone', '#dff0ff', .3, vary=0, emit='#bfe2ff', power=5 if night else 1.4)
    sk = .11 * beat()
    M = figure(c, 6.6, 5.98, 0, pi, '#f4efe6', '#2b3040', '#3a2619', arms=((.2, .3, 1.36 + sk), (.42, .2, 1.5 + sk)), apron='#7a4a26', tall=1.08)
    S = M @ Matrix.Translation((.27, .3, 1.36 + sk)) @ Matrix.Rotation(.75, 4, 'Y')
    lathe(c, 0, 0, 0, [(.05, 0), (.066, .02), (.072, .17), (.05, .22), (.032, .23), (.03, .28), (.0, .285)], steel, 16, S)
    figure(c, 7.5, 6.1, 0, pi + .5, SH, '#37404c', HAIR[2], arms=((-.2, .4, .98), (.24, .42, 1.02)), apron='#7a4a26', long=True)
    beer(c, 7.67, 5.65, 1.02, 1.1)
    figure(c, 5.6, 6.1, 0, pi - .4, SH, '#2b3040', HAIR[1], skin=SKIN[3], arms=((-.2, .38, .95), (.22, .44, 1.12)), apron='#7a4a26')
    for i, (x, tn) in enumerate(((5.02, .25), (5.87, -.35), (6.72, .4), (7.57, -.1))):
        figure(c, x, 4.55, .2, tn, COAT[(i * 3 + 1) % 10], '#2b3040', HAIR[(i * 2) % 7], SKIN[i % 6], arms=((-.24, .4, .96), (.22, .42, .92)), sit=True, long=i % 2 == 0)
    crowd = [(3.2, 3.0, 0, 'up'), (3.95, 3.45, .2, 'phone'), (4.55, 3.95, .1, 'up'), (2.55, 2.55, -.1, 'beer'), (3.35, 2.25, .15, 'phone'), (4.15, 2.65, 0, 'up'), (4.85, 3.05, .3, 'hug'),
             (5.35, 3.3, -.35, 'beer'), (2.0, 2.95, -.3, 'up'), (1.75, 2.1, .3, 'phone'), (4.9, 2.1, -.2, 'up'), (3.75, 1.55, .4, 'beer'), (2.65, 1.5, -.35, 'up'), (5.75, 2.5, .5, 'phone')]
    for i, (x, y, tn, do) in enumerate(crowd):
        w_, up_ = .09 * beat(.25 + (i % 2) / 2), (.12 if do == 'up' else .035) * hop((i % 2) / 2)
        A_ = dict(up=((-.3 + w_, .12, 1.62), (.32 + w_, .08, 1.52)), phone=((-.3, .05, .64), (.16, .26, 1.6)),
                  beer=((-.3, .04, .62), (.26, .3, 1.14)), hug=((-.34, .0, 1.02), (.34, .02, 1.02)))[do]
        M = figure(c, x, y, up_, pi / 4 + tn, COAT[(i * 7 + 2) %
                                                   10], ['#2b3040', '#39465c', '#23272e', '#4a4038'][i %
                                                                                                     4], HAIR[(i * 3) %
                                                                                                              7], SKIN[(i * 5) %
                                                                                                                       6], r.uniform(.93, 1.06), A_, long=i %
                   3 == 0, step=.05 * (i %
                                       2))
        if do == 'phone':
            c.shape([rrect(-.075, 0, .075, .24, .015)], -.012, .012, dark, 'xz', M @ Matrix.Translation((.16, .29, 1.6)))
            c.shape([rrect(-.066, .01, .066, .23, .01)], -.016, -.011, screen, 'xz', M @ Matrix.Translation((.16, .29, 1.6)))
        if do == 'beer':
            beer(c, *(M @ Vector((.26, .36, 1.1))), 1.2)
    for i, (x, y, tn) in enumerate(((1.9, 6.42, pi), (3.0, 6.44, pi + .3), (4.1, 6.42, pi - .2), (5.6, 6.42, pi + .2), (6.3, 6.44, pi - .3), (7.6, 6.42, pi + .1))):
        figure(c, x, y, G1, tn, COAT[(i * 3 + 4) %
                                     10], '#2b3040', HAIR[(i * 5 + 1) %
                                                          7], SKIN[(i + 2) %
                                                                   6], arms=((-.2, .24, .98), (.2, .24, .98)) if i %
               3 else ((-.2, .24, .98), (.3 + .1 * beat(i / 4), .16, 1.5)), long=i %
               2 == 1)
    for i, (y, tn) in enumerate(((4.2, -pi / 2), (5.2, -pi / 2 + .2))):
        figure(c, .7, y, G1, tn, COAT[(i * 4 + 3) % 10], '#39465c', HAIR[(i * 3 + 2) % 7], SKIN[(i * 2 + 1) % 6], arms=((-.2, .24, .98), (.2, .24, .98)), long=i == 0)
    figure(c, .5, 1.55, 1.04, 0, '#7a56b5', '#2b3040', HAIR[5], arms=((-.3, .1, .66), (.3, .3, .95)), step=.14)
    # two tables near the street
    for x, y, R in ((6.75, 2.75, .52), (6.9, 1.05, .5), (1.75, .75, .46)):
        lathe(c, x, y, 0, [(.22, 0), (.2, .03), (.045, .06), (.045, .72)], iron, 16)
        c.cyl(x, y, .72, R, .05, oak, 28)
        c.ball(x, y, .86, .035, mat('candle', '#ffe2a8', emit='#ffb14a', power=26 if night else 3, vary=0), sz=1.6, n=8)
        lathe(c, x, y, .77, [(.045, 0), (.055, .06)], mat('candle cup', '#c93d34', .2, coat=1), 10)
        night and lamp(x, y, .98, '#ffb35c', 9, .05)
        for h in range(3):
            u = h * 2.1 + x
            beer(c, x + .28 * cos(u), y + .28 * sin(u), .77, 1.05) if h != 1 else cocktail(c, x + .28 * cos(u), y + .28 * sin(u), .77, '#ff5a7a')
        for h in range(3):
            u = h * 2.1 + x + .9 * (x > 6)
            cx, cy_ = x + .78 * cos(u), y + .78 * sin(u)
            c.cyl(cx, cy_, 0, .15, .44, wood('#8f5f35'), 14)
            figure(c, cx, cy_, -.08, atan2(y - cy_, x - cx) - pi / 2, COAT[int(x * 3 + h * 3) %
                                                                           10], '#2b3040', HAIR[int(y * 4 + h) %
                                                                                                7], SKIN[(h + int(x)) %
                                                                                                         6], arms=((-.2, .36, .84), (.2, .4, .88 + .3 * (h == 1))), sit=True, long=h == 1)
    c.done(.004, 1)

    # the door, and the queue in the snow
    o = Build('street')
    dx = 7.55
    for x in (dx - .55, dx + .55):
        o.box(x, 0, 0, .1, .16, 2.25, oak)
    o.box(dx, 0, 2.2, 1.24, .18, .14, oak)
    o.box(dx, -.2, 2.34, 1.5, .62, .05, paint('#a5262a', .6))
    o.box(dx, -.16, 2.39, 1.4, .5, .07, snow)
    for i in range(6):
        x = 1.55 + i * .78
        figure(o, x, -.72 + .1 * (i % 2), -.16, -pi / 2 + r.uniform(-.35, .35), COAT[(i * 3 + 1) % 10], '#2b3040', HAIR[i % 7], SKIN[(i * 2) % 6], r.uniform(.94, 1.05), hat=[
               None, '#c93d34', '#efe8da', None, '#e2951c', '#24507f'][i], scarf=['#efe8da', None, '#2f7d5b', '#c93d34', None, '#d95d8a'][i], hood=i == 3, arms=((-.27, .16, .72), (.27, .16, .72)) if i % 2 else None)
    figure(o, 6.72, -.45, -.16, pi / 2 + .2, '#1c1f26', '#1c1f26', HAIR[1], tall=1.14, arms=((-.24, .26, .9), (.24, .26, .84)), beard=True)
    for x in (6.35, 5.2):
        o.cyl(x, -.28, -.16, .1, .03, paint('#d9a63f', .3, metal=.9), 14)
        o.cyl(x, -.28, -.14, .022, .8, paint('#d9a63f', .3, metal=.9), 10)
        o.ball(x, -.28, .68, .04, paint('#d9a63f', .3, metal=.9), n=10)
    o.tube([(5.2 + 1.15 * u, -.28, .58 - .5 * u * (1 - u)) for u in [i / 10 for i in range(11)]], .024, mat('rope', '#a5262a', .8), 8)
    lx = .55
    o.cyl(lx, -.75, -.16, .1, .2, iron, 12)
    o.cyl(lx, -.75, 0, .038, 2.7, iron, 10)
    o.cyl(lx, -.75, 2.68, .07, .06, iron, 10, .16)
    o.cyl(lx, -.75, 2.74, .12, .3, mat('street lamp', '#fff0d2', emit='#ffcb85', power=24 if night else .7, vary=0), 10, .17)
    o.cyl(lx, -.75, 3.04, .22, .14, iron, 10, .04)
    o.cyl(lx, -.75, 3.1, .18, .12, snow, 10, .05)
    night and lamp(lx + .1, -.85, 2.55, '#ffb765', 60, .12)
    o.done(.008, 2)

    sign('HÚS MÁLS OG MENNINGAR', .62, X / 2 + .02, Y + .1, HW + .1, night)
    if night:
        sky('#1b3266', .42, '#0b1428')
        sun(-110, 42, '#8fb4ff', .9, 6)
        sun(40, 30, '#6f8fd6', .45, 25)
        lamp(X + 2.2, 4.4, 1.6, '#ffb765', 60, 1.2, 'AREA', aim=(X, 5.6, .5))
        lamp(5.6, 2.6, 5.8, '#ffc98a', 170, 3, 'AREA', aim=(5.2, 2.6, 0))
        lamp(bx, 6.3, 1.9, '#ffc37a', 26, .4)
        lamp(3.6, 6.7, 4.2, '#ffc37a', 30, .5)
        lamp(6.6, 6.7, 4.2, '#ffc37a', 30, .5)
        lamp(.7, 5, 4.2, '#ffc37a', 30, .5)
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.7, 2.2)
        lamp(4.8, 3, 6, '#fff0dc', 170, 3.5, 'AREA', aim=(4.4, 3.4, 0))
        lamp(3.9, 3.6, 3.3, '#ffdcae', 75, .6)
        lamp(bx, 6.3, 1.9, '#ffc37a', 22, .4)
    return dict(stage=[(2.4, 4.9, .33)], singer=[(2.72, 4.32, 2.0)], piano=[(1.2, 5.2, 1.5)], shaker=[tuple(S @ Vector((0, 0, .15)))], lamp=[(lx, -.75, 2.9)], spots=[(d + .06, 3.9, G1 + .08), (d + .06, 4.9,
                G1 + .08), (d + .06, 5.8, G1 + .08), (1.7, Y - d - .06, G1 + .08), (2.8, Y - d - .06, G1 + .08), (3.9, Y - d - .06, G1 + .08)], floor=[(1.6, 4.2, .33), (3.2, 4.4, .33), (2.4, 5.4, .33), (3.0, 5.6, .33)])


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out = sys.argv[sys.argv.index('--') + 1:][:4]
    A = build(mode == 'night')
    w = 1200 * float(k)
    camera((4.2, 2.9, 1.62), 12.75, 30, 45)
    picture(out, int(w), int(w * 1.0), int(samples), .5 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A)
