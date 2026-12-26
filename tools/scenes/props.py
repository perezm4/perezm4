"""Things that appear in more than one scene: people, birds, clothes, books, lamps."""
from kit import *

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/fonts/Inter-SemiBold.ttf')
paint = lambda c, r=.6, **k: mat(f'paint {c} {r} {sorted(k.items())}', c, r, **k)
cloth = lambda c: mat('cloth ' + c, c, .92, vary=.04, vscale=6, bump=.12, bscale=60)
wood = lambda c='#b98755': mat('wood ' + c, c, .55, vary=.07, vscale=2.2, island=.12)


def lathe(b, x, y, z, prof, m, n=20, T=None):
    """A turned piece: prof is a list of (radius, height)."""
    V, F = [], []
    k = len(prof)
    for r, h in prof:
        V += [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), h) for i in range(n)]
    for j in range(k - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    return b.add(V, F, m, (T or Matrix.Identity(4)) @ Matrix.Translation((x, y, z)))


def limb(b, p, q, r, m, r2=None, n=12):
    p, q = Vector(p), Vector(q)
    r2 = r2 or r
    b.tube([p, q], r, m, n, r2=r2)
    b.ball(*p, r, m, n=n)
    b.ball(*q, r2, m, n=n)


def figure(
    b,
    x,
    y,
    z=0,
    turn=0.,
    coat='#2f5fb5',
    legs='#2b3040',
    hair='#4a3222',
    skin='#eab793',
    tall=1.,
    arms=None,
    hat=None,
    scarf=None,
    apron=None,
    step=.0,
    sit=False,
    hood=False,
    shoes='#23262c',
    logo=None,
    long=False,
        beard=False):
    """A little person looking along +Y, turned by turn. arms: where the two hands are."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(tall, 4)
    P = lambda *q: tuple(M @ Vector(q))
    C, G, K = cloth(coat), cloth(legs), paint(skin, .55, sss=.12)
    r = tall
    hip = .56
    for s in (-1, 1):
        foot = (s * .115, s * step, .07) if not sit else (s * .12, .5, hip - .46)
        knee = (s * .115, s * step * .5 + .02, .32) if not sit else (s * .12, .42, hip - .02)
        limb(b, P(s * .1, 0, hip), P(*knee), .1 * r, G, .088 * r)
        limb(b, P(*knee), P(foot[0], foot[1], foot[2] + .06), .088 * r, G, .075 * r)
        b.ball(0, 0, 0, .1, paint(shoes, .7), .85, 1.45, .62, 12, M @ Matrix.Translation((foot[0], foot[1] + .05, foot[2] - .005)))
    lathe(b, 0, 0, hip - .1, [(.0, 0), (.19, .0), (.225, .07), (.225, .2), (.22, .38), (.2, .52), (.13, .6), (.07, .64)], C, 18, M @ Matrix.Diagonal((1, .82, 1, 1)))
    if apron:
        b.shape([rrect(-.15, hip - .12, .15, hip + .38, .05)], .172, .2, cloth(apron), 'xz', M)
    if logo:
        b.ball(0, 0, 0, .03, paint(logo, .6), 1.4, .3, 1, 8, M @ Matrix.Translation((0, .185, hip + .34)))
    for s, hand in zip((-1, 1), arms or ((-.3, .06, .62), (.3, .06, .62))):
        sh = Vector((s * .2, 0, hip + .42))
        h = Vector(hand)
        d = h - sh
        e = sh + d * .5 + Vector((s * .07, -.07, -.05)) * (1.2 if d.length < .42 else .5)
        limb(b, P(*sh), P(*e), .075 * r, C, .066 * r)
        limb(b, P(*e), P(*h), .066 * r, C, .055 * r)
        b.ball(*P(*(h + d.normalized() * .03)), .052 * r, K, n=10)
    b.cyl(*P(0, 0, hip + .5), .06 * r, .12 * r, K, 12)
    hz = hip + .78
    b.ball(0, 0, 0, .2, K, 1, .96, 1.02, 22, M @ Matrix.Translation((0, 0, hz)))
    for s in (-1, 1):
        b.ball(0, 0, 0, .021, paint('#1b1d22', .3), 1, .6, 1.25, 8, M @ Matrix.Translation((s * .075, .186, hz + .005)))
    b.ball(0, 0, 0, .026, K, 1, 1, .9, 8, M @ Matrix.Translation((0, .2, hz - .035)))
    if hood:
        b.ball(0, 0, 0, .235, C, 1, 1, 1.04, 20, M @ Matrix.Translation((0, -.055, hz + .015)))
        b.ball(0, 0, 0, .15, C, 1.25, .9, .5, 16, M @ Matrix.Translation((0, -.05, hip + .53)))
    elif hat:
        T = cloth(hat)
        lathe(b, 0, -.01, hz + .02, [(.0, 0), (.212, 0), (.218, .05), (.205, .09), (.2, .1), (.17, .19), (.09, .245), (.0, .26)], T, 20, M)
        b.ball(*P(0, -.01, hz + .3), .055 * r, cloth('#f3eee4'), n=10)
        b.ball(0, 0, 0, .195, paint(hair, .8), 1.02, .9, .8, 18, M @ Matrix.Translation((0, -.045, hz - .02)))
    else:
        b.ball(0, 0, 0, .212, paint(hair, .75), 1.02, .98, .95, 20, M @ Matrix.Translation((0, -.05, hz + .05)))
        b.ball(0, 0, 0, .1, paint(hair, .75), 1.75, .8, .55, 14, M @ Matrix.Translation((0, .11, hz + .165)))
    if long:
        b.ball(0, 0, 0, .19, paint(hair, .75), 1.02, .62, 1.3, 18, M @ Matrix.Translation((0, -.1, hz - .13)))
    if beard:
        b.ball(0, 0, 0, .15, paint(hair, .8), 1.05, .8, .7, 16, M @ Matrix.Translation((0, .075, hz - .11)))
    if scarf:
        b.ball(0, 0, 0, .14, cloth(scarf), 1.12, 1, .5, 16, M @ Matrix.Translation((0, .01, hip + .55)))
        b.box(*(M @ Vector((.07, .185, hip + .2)))[:], .09 * r, .04 * r, .34 * r, cloth(scarf), turn)
    return M


def puffin(b, x, y, z, k=1., turn=0.):
    """The bird of the south coast: black coat, white face and that beak."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(k, 4)
    A = lambda *q: M @ Matrix.Translation(q)
    K, W, O, R, Y_ = paint('#1d2128', .7), paint('#f6f3ec', .8), paint('#f07a22', .45), paint('#d23a22', .45), paint('#f2b632', .45)
    b.ball(0, 0, 0, .16, K, 1, .95, 1.12, 18, A(0, -.012, .2))
    b.ball(0, 0, 0, .14, W, .95, .95, 1.08, 18, A(0, .045, .185))
    b.ball(0, 0, 0, .125, K, 1, 1, .98, 18, A(0, -.012, .405))
    b.ball(0, 0, 0, .112, W, 1.06, .7, .86, 18, A(0, .045, .4))
    for y0, y1, h0, h1, c in ((.09, .125, .088, .078, paint('#55637a', .5)), (.125, .15, .078, .066, Y_), (.15, .235, .066, .012, R)):
        b.add([(sx * w, yy, .4 - .012 + sz * h) for yy, h, w in ((y0, h0, .046), (y1, h1, .04)) for sx in (-1, 1)
              for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], c, M)
    for s in (-1, 1):
        b.ball(0, 0, 0, .019, K, n=8, T=A(s * .066, .116, .43))
        b.ball(0, 0, 0, .06, O, .9, 1.5, .3, 10, A(s * .065, .06, .014))
        b.ball(0, 0, 0, .1, K, .32, .85, 1.3, 12, A(s * .152, -.02, .22))


def mug(b, x, y, z, c, k=1.): lathe(b, x, y, z, [(.045 * k, 0), (.06 * k, .01 * k), (.06 * k, .13 * k), (.05 * k, .13 * k), (.048 * k, .1 * k)], paint(c, .3, coat=.4), 14); b.tube(
    [(x + .058 * k + .035 * k * sin(a), y, z + .066 * k + .035 * k * cos(a)) for a in [i * pi / 6 for i in range(7)]], .011 * k, paint(c, .3, coat=.4), 6)


def jar(b, x, y, z, c, lid='#d8b25a', k=1.): lathe(b, x, y, z, [(.06 * k, 0), (.068 * k, .012 * k), (.068 * k, .12 * k),
                                                                (.05 * k, .15 * k)], paint(c, .18, coat=.6), 14); b.cyl(x, y, z + .148 * k, .058 * k, .035 * k, paint(lid, .35), 14)


def books(b, x, y, z, w, r, axis='x', h=.3, d=.2, lean=True):
    """A row of books w long."""
    u = 0
    while u < w - .03:
        t = r.uniform(.028, .062)
        q = h * r.uniform(.72, 1)
        c = paint(r.choice(BOOKS), .65)
        p = (x + u + t / 2, y) if axis == 'x' else (x, y + u + t / 2)
        s = (t * .94, d) if axis == 'x' else (d, t * .94)
        b.box(*p, z, *s, q, c)
        b.box(*p, z + q * .7, s[0] * 1.02, s[1] * 1.02, .014, paint('#e9d9a8', .5))
        u += t


BOOKS = ['#a5352f', '#24507f', '#2c6b55', '#d99a2b', '#5b4486', '#e6ddca', '#37404c', '#b9643a', '#3d8a8a', '#7b2f45']
KNIT = [('#efe8da', '#2b3a55', '#b8422f'), ('#2b3a55', '#efe8da', '#d99a2b'), ('#8a8f96', '#23272e', '#efe8da'), ('#a5352f', '#efe8da',
                                                                                                                  '#23272e'), ('#2c6b55', '#efe8da', '#d99a2b'), ('#5a4632', '#efe8da', '#b8422f'), ('#3d7f94', '#efe8da', '#23272e')]


def folded(b, x, y, z, knit, w=.46, d=.36, h=.105):
    """A folded wool jumper with its band of pattern."""
    a, c, e = (cloth(q) for q in knit)
    b.ball(0, 0, 0, .5, a, w * 1.06, d * 1.06, h * 1.15, 18, Matrix.Translation((x, y, z + h / 2)))
    b.box(x, y, z + .006, w, d, h - .012, a)
    for i in range(7):
        u = (i - 3) * w / 7.4
        b.box(x + u, y - d / 2 - .004, z + h * .32, w / 16, .012, h * .4, c)
        b.box(x + u + w / 15, y - d / 2 - .004, z + h * .46, w / 24, .012, h * .14, e)
    for i in range(5):
        u = (i - 2) * d / 5.6
        b.box(x + w / 2 + .004, y + u, z + h * .32, .012, d / 13, h * .4, c)


def jumper(b, T, knit, k=1., plain=False, hood=False, mark=None):
    """A jumper as seen on a hanger: flat in XZ, looking to -Y. T places it."""
    a, c, e = (cloth(q) for q in knit)
    O = [(-.2, 0), (.2, 0), (.215, .36), (.36, .1), (.455, .16), (.3, .56), (.21, .66), (.09, .7), (.055, .665),
         (-.055, .665), (-.09, .7), (-.21, .66), (-.3, .56), (-.455, .16), (-.36, .1), (-.215, .36)]
    S = T @ Matrix.Scale(k, 4)
    b.shape([O], -.055, .055, a, 'xz', S)
    if hood:
        b.ball(0, 0, 0, .13, a, 1.15, .62, .72, 16, S @ Matrix.Translation((0, .01, .7)))
    if mark:
        b.ball(0, 0, 0, .026, paint(mark, .5), 1.5, .3, .9, 10, S @ Matrix.Translation((0, -.06, .5)))
    for x0, z0, w, h in ((-.2, 0, .4, .05), (-.43, .115, .1, .05), (.33, .115, .1, .05)):
        b.shape([[(x0, z0), (x0 + w, z0), (x0 + w, z0 + h), (x0, z0 + h)]], -.059, .059, c if not plain else a, 'xz', S)
    if plain:
        return
    for R, m, n, t in ((.3, c, 15, .017), (.25, e, 13, .013), (.205, c, 11, .017), (.16, e, 8, .012)):
        for i in range(n):
            g = pi + (i + .5) * pi / n
            px, pz = R * cos(g) * 1.02, .68 + R * sin(g) * 1.0
            if abs(px) < .3:
                b.shape([[(px - t, pz), (px, pz - t), (px + t, pz), (px, pz + t)]], -.066, -.05, m, 'xz', S)


def hanger(b, T, k=1.): m = paint('#2a2d33', .4, metal=.6); S = T @ Matrix.Scale(k, 4); b.tube([S @ Vector(q) for q in ((-.2, 0, .64), (0, 0, .74), (.2, 0, .64))], .012 * k, m, 6); b.tube(
    [S @ Vector((.035 * sin(a), 0, .79 + .035 * cos(a) * 1)) for a in [i * pi / 5 - .4 for i in range(7)]], .009 * k, m, 6)


def plant(b, x, y, z, k=1., pot='#c96f4a', r=random.Random(5)):
    lathe(b, x, y, z, [(.1 * k, 0), (.14 * k, .22 * k), (.15 * k, .22 * k), (.15 * k, .26 * k), (.12 * k, .26 * k), (.12 * k, .22 * k)], paint(pot, .7), 18)
    g = [mat('leaf a', '#3f7d4b', .6, vary=.1), mat('leaf b', '#5c9a57', .6, vary=.1)]
    for i in range(17):
        a, t, l = i * 2.4, r.uniform(.25, .95), r.uniform(.3, .55) * k
        p = Vector((x, y, z + .24 * k))
        q = p + Vector((cos(a) * sin(t), sin(a) * sin(t), cos(t))) * l
        b.tube([p, q], .008 * k, g[0], 5)
        d = (q - p).normalized()
        T = Matrix.Translation(q) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4()
        b.ball(0, 0, 0, .1 * k, g[i % 2], 1.25, .62, .12, 10, T)


def pendant(b, x, y, z, top, shade, on, k=1., power=60):
    b.tube([(x, y, z + .2 * k), (x, y, top)], .01, paint('#20242b', .5), 6)
    lathe(b, x, y, z, [(.26 * k, 0), (.25 * k, .03 * k), (.12 * k, .2 * k), (.05 * k, .26 * k)], paint(shade, .35, coat=.3), 24)
    b.ball(x, y, z + .035 * k, .075 * k, mat('bulb on' if on else 'bulb off', '#fff3d8', emit='#ffc67d', power=22 if on else 1.2, vary=0), n=14)
    if on:
        lamp(x, y, z - .1, '#ffc489', power, .12)


def text(s, size, depth, m, T, align='CENTER', font=FONT, bevel=0., flat=False):
    c = bpy.data.curves.new('text', 'FONT')
    c.body = s
    c.size = size
    c.extrude = depth / 2
    c.bevel_depth = bevel
    c.align_x = align
    c.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('text', c)
    o.matrix_world = T if flat else T @ Matrix.Rotation(pi / 2, 4, 'X')
    c.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    return o


def sign(s, size, x, y, z, night, back='#7a4210', color='#e2951c'):
    """Letters on the roof: the front shines, the sides stay dark so that they read at night too."""
    text(s, size, .13, paint(back, .5), Matrix.Translation((x, y, z)), bevel=.006)
    text(s, size, .012, mat('sign ' + color, color if not night else '#ffa63d', .4, vary=0,
         emit='#ff8f1f', power=2.1 if night else .22), Matrix.Translation((x, y - .078, z)), bevel=.003)


def strip(b, pts, w, m, side, lift=.0):
    """A ribbon of paper w wide along pts; side is the direction of its width."""
    s = Vector(side).normalized() * w / 2
    P = [Vector(p) for p in pts]
    V = [q for p in P for q in (p - s, p + s)]
    b.add(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], m)


def cliff(edges, z, r, deep=(.5, 1.5), R=.27, rows=2, snowy=.5, name='cliff'):
    """Columns of basalt hanging under the edge of a piece of land. edges: ((x0, y0), (x1, y1)) with the outside on the right."""
    c, s = Build(name), Build(name + ' snow')
    m, w = mat('basalt', '#474d57', .8, vary=.07, vscale=2, island=.24, bump=.35, bscale=7), mat('snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9)
    for (x0, y0), (x1, y1) in edges:
        L = hypot(x1 - x0, y1 - y0)
        u = ((x1 - x0) / L, (y1 - y0) / L)
        o = (u[1], -u[0])
        n = int(L / (R * 1.74))
        for row in range(rows):
            for i in range(n + 1):
                t = (i + (row % 2) / 2) / n
                if t > 1:
                    continue
                d = .06 - row * R * 1.5
                x, y = x0 + (x1 - x0) * t + o[0] * d, y0 + (y1 - y0) * t + o[1] * d
                keel = 1 - abs(2 * t - 1) ** 3
                top = z - (r.choice([.02, .06, .2, .42]) if not row else .02)
                bot = z - deep[0] - (deep[1] - deep[0]) * (.25 + .75 * keel) * r.uniform(.45, 1) - row * .22
                c.cyl(x, y, bot, R * .98, top - bot, m, 6, rz=atan2(u[1], u[0]) + pi / 6)
                if not row and top < z - .1 and r.random() < snowy:
                    s.cyl(x, y, top - .01, R * .86, .07, w, 6, R * .66, rz=atan2(u[1], u[0]) + pi / 6)
    c.done(.022, 2)
    s.done(.025, 2)
