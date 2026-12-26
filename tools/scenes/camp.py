"""The survival game: a camp for two, with its cabin, its mine, its garden and whatever watches from the trees."""
from props import *

S = 7.0  # side of the island


def pine(b, s, x, y, z, k, green, snow, r):
    b.cyl(x, y, z - .1, .09 * k, .5 * k, wood('#6a4a32'), 9)
    for i in range(5):
        h = z + .28 * k + i * .3 * k
        q = .56 * k * (1 - i / 5.8)
        b.cyl(x, y, h, q, .5 * k, green, 11, q * .1, rz=i * 1.3 + x, rx=r.uniform(-.03, .03))
        s.cyl(x, y, h + .13 * k, q * .74, .38 * k, snow, 11, q * .06, rz=i * 1.3 + x + .3)


def sheep(b, x, y, z, turn, c='#f1ebdd', k=1.):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(k, 4)
    A = lambda *q: M @ Matrix.Translation(q)
    wool, dk = cloth(c), paint('#2b2826', .7)
    r = random.Random(int(x * 90))
    for i in range(26):
        a, u = i * 2.4, r.uniform(-1, 1)
        b.ball(0, 0, 0, .095, wool, n=9, T=A(.15 * sqrt_(1 - u * u) * cos(a), .23 * u, .33 + .13 * sqrt_(1 - u * u) * sin(a)))
    b.ball(0, 0, 0, .18, wool, 1, 1.45, .92, 14, A(0, 0, .33))
    b.ball(0, 0, 0, .085, dk, .9, 1.3, 1, 12, A(0, .33, .42))
    b.ball(0, 0, 0, .075, wool, 1.1, .8, .8, 10, A(0, .27, .5))
    for s in (-1, 1):
        b.ball(0, 0, 0, .04, dk, 1.5, .6, .6, 8, A(s * .1, .29, .46))
        [b.tube([M @ Vector((s * .09, q, .22)), M @ Vector((s * .09, q, 0))], .028 * k, dk, 7) for q in (-.15, .15)]
        b.tube([M @ Vector(q) for q in ((s * .06, .27, .52), (s * .14, .22, .57), (s * .17, .27, .5), (s * .13, .33, .47))], .022 * k, paint('#d8c49a', .6), 7, r2=.006)


sqrt_ = lambda v: max(0, v) ** .5


def build(night=False):
    r = random.Random(21)
    snow = mat('snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9)
    grass, dirt, rock = mat(
        'meadow', '#6aa24c', .9, vary=.09, vscale=.9, bump=.25, bscale=26), mat(
        'soil', '#6e4c33', .95, vary=.08, bump=.3), mat(
            'stone', '#838a95', .85, vary=.05, island=.12, bump=.4, bscale=7)
    iron, oak, log = paint('#2a2e36', .45, metal=.6), wood('#a8723f'), wood('#8a5a34')
    green = mat('pine', '#2a6149', .85, vary=.1, vscale=5, island=.13)
    water = mat('water', '#3f9fc4', .06, vary=.05, vscale=1.2, coat=1, emit='#2b8fb8', power=.1 if night else .05)

    # ground with a pond cut out of the front corner, softened
    g = Build('ground')
    px, py, pr = 5.2, 1.62, 1.36
    O = [(0, 0), (S, 0), (S, S), (0, S)]
    P = [(px + pr * (1 + .09 * sin(3 * a + 1)) * cos(a), py + pr * (1 + .09 * sin(3 * a + 1)) * sin(a)) for a in [i * pi / 20 for i in range(40)]]
    g.shape([O, P], -.42, 0, grass, 'xy')
    for x, y, q, h in ((1.8, 5.2, 1.75, .45), (2.7, 5.75, 1.15, .3), (1.1, 4.0, 1.0, .28), (5.55, 5.5, 1.35, .24), (3.8, 5.9, 1.0, .2)):
        g.ball(x, y, -.05, q, grass, 1, 1, h / q * 1.0, 24)
    m = g.done(0, melt=.07)
    base = Build('soil')
    base.box(S / 2, S / 2, -.78, S - .04, S - .04, .42, dirt)
    base.done(.03)
    w = Build('water')
    w.shape([[(px + (pr + .1) * (1 + .09 * sin(3 * a + 1)) * cos(a), py + (pr + .1) * (1 + .09 * sin(3 * a + 1)) * sin(a))
            for a in [i * pi / 20 for i in range(40)]]], -.36, -.13, water, 'xy')
    cliff((((0, 0), (S, 0)), ((S, 0), (S, S))), -.7, r, (.45, 1.75), .3, 3, .35)
    # the pond runs over the edge
    w.shape([[(4.95, -.02), (5.75, -.02), (5.75, .5), (4.95, .5)]], -.3, -.125, water, 'xy')
    foam = mat('foam', '#e9f7ff', .4, vary=.02, emit='#bfe8ff', power=.16 if night else .08)
    way = lambda l, d=0.: [(.3, -.13), (.05, -.132), (-.12, -.16 - d), (-.27, -.3), (-.38, -.62), (-.42, -1.1), (-.44, -.62 - l * .8), (-.45, -.62 - l)]
    r = random.Random(60 + FRAME)
    for i in range(26):
        x = 4.97 + i * .031
        l = 1.0 + .75 * sin(pi * (i + .5) / 26) + r.uniform(-.22, .22)
        w.tube([(x + r.uniform(-.006, .006) * j, y - r.uniform(0, .02), z) for j, (y, z) in enumerate(way(l))], .034, foam if i % 5 in (1, 3) else water, 6, r2=.012)
    for i in range(26):
        u = r.random()
        w.ball(5.35 + r.uniform(-.44, .44), -.4 - .1 * u, -.4 - u * 1.7, r.uniform(.014, .036), foam, n=7)
    for i in range(9):
        w.ball(4.95 + i * .1, .08 + r.uniform(-.05, .05), -.12, r.uniform(.03, .055), foam, 1.3, 1, .5, 8)
    w.done(.01, 1)
    r = random.Random(22)
    st = Build('stones')
    for i in range(30):
        a = i * pi / 15 + .1
        q = pr * (1 + .09 * sin(3 * a + 1)) + r.uniform(0, .1)
        x, y = px + q * cos(a), py + q * sin(a)
        if y > .25 and x < S - .12 and not (2.6 < a % (2 * pi) < 3.5):
            st.ball(x, y, -.03, r.uniform(.07, .15), rock, r.uniform(.9, 1.4), r.uniform(.8, 1.2), .72, 7)
    # mountain with the mine
    for x, y, q, h in ((.75, 6.1, 1.05, 2.5), (1.55, 6.35, .95, 2.05), (.45, 5.1, .85, 1.75), (2.35, 6.45, .72, 1.4), (1.3, 5.55, .8, 1.35), (.35, 4.35, .55, 1.0)):
        st.cyl(x, y, 0, q, h * .62, rock, 7, q * .74, rz=x * 3)
        st.cyl(x + .04, y, h * .6, q * .74, h * .46, rock, 7, q * .12, rz=x * 5)
    st.done(.05, 2)
    sc = Build('snow caps')
    for x, y, q, h in ((.75, 6.1, 1.05, 2.5), (1.55, 6.35, .95, 2.05), (.45, 5.1, .85, 1.75), (2.35, 6.45, .72, 1.4)):
        sc.cyl(x + .04, y, h * .8, q * .5, h * .29, snow, 7, q * .07, rz=x * 5)
    sc.done(.05, 2)
    mn = Build('mine')
    mx, my = 1.72, 4.98
    hole = mat('dark', '#0b0c10', 1, vary=0)
    T = Matrix.Translation((mx, my, .22)) @ Matrix.Rotation(.45, 4, 'Z')
    mn.shape([rrect(-.4, 0, .4, .98, .16)], -.12, .5, hole, 'xz', T)
    for s in (-1, 1):
        mn.shape([rrect(s * .43 - .07, 0, s * .43 + .07, 1.02, .01)], -.2, .1, log, 'xz', T)
    mn.shape([rrect(-.62, 1.0, .62, 1.17, .01)], -.24, .1, log, 'xz', T)
    mn.shape([[(-.2, .56), (.2, .56), (.0, .74)]], -.13, -.121, hole, 'xz', T)
    for s in (-1, 1):
        mn.tube([T @ Vector((s * .17, .3, .03)), T @ Vector((s * .17, -1.0, -.12))], .02, iron, 6)
    for i in range(6):
        mn.shape([rrect(-.28, -.015, .28, .015, 0)], -.02, .02, log, 'xz', T @ Matrix.Translation((0, -.02 - i * .18, .005 - i * .024)))
    C = T @ Matrix.Translation((0, -.72, -.05))
    mn.shape([[(-.27, .14), (.27, .14), (.32, .46), (-.32, .46)]], -.24, .24, paint('#5b626d', .5, metal=.5), 'xz', C)
    mn.shape([rrect(-.34, .42, .34, .48, 0)], -.27, .27, iron, 'xz', C)
    ore = [mat('ore ' + c, c, .25, vary=.05, coat=.6, emit=c, power=p if night else .12) for c, p in (('#58d5ff', 2.4), ('#f2b632', 1.4), ('#ff6a5c', 1.6))]
    for i in range(15):
        p = C @ Vector((r.uniform(-.22, .22), r.uniform(-.17, .17), .47 + r.uniform(0, .1)))
        mn.cyl(*p, .07, .12, ore[i % 3], 6, .03, rx=r.uniform(-1, 1), ry=r.uniform(-1, 1))
    for s in (-1, 1):
        for q in (-.15, .15):
            p = C @ Vector((s * .22, q, .09))
            mn.ball(*p, .075, iron, n=10)
    for x, y, z, k in ((.98, 4.72, .55, 1), (2.62, 5.95, .45, .8), (1.05, 5.0, 1.3, .7)):
        [mn.cyl(x + .09 * cos(i * 2.2), y + .09 * sin(i * 2.2), z, .05 * k, r.uniform(.2, .42) * k,
                ore[0], 6, .012, rx=r.uniform(-.6, .1), ry=r.uniform(-.1, .7)) for i in range(5)]
    mn.box(*(T @ Vector((.62, -.2, .55))), .1, .1, .16, mat('lantern', '#ffd98a', emit='#ffb14a', power=26 if night else 2, vary=0))
    mn.box(*(T @ Vector((.62, -.2, .71))), .14, .14, .03, iron)
    night and lamp(*(T @ Vector((.62, -.45, .6))), '#ffb765', 26, .06)
    mn.done(.012, 2)

    # the cabin
    c = Build('cabin')
    x0, x1, y0, y1, h = 3.0, 4.9, 4.75, 6.15, 1.12
    n = 7
    q = h / n
    ends = paint('#d9b483', .7)
    for i in range(n):
        z = i * q + .06
        for y in (y0, y1):
            c.cyl(x0 - .14, y, z + q / 2, q * .56, x1 - x0 + .28, log, 10, ry=pi / 2)
            c.cyl(x1 + .141, y, z + q / 2, q * .44, .008, ends, 10, ry=pi / 2)
        for x in (x0, x1):
            c.cyl(x, y0 - .14, z + q, q * .56, y1 - y0 + .28, log, 10, rx=-pi / 2)
            c.cyl(x, y0 - .149, z + q, q * .44, .008, ends, 10, rx=-pi / 2)
    c.box((x0 + x1) / 2, (y0 + y1) / 2, .02, x1 - x0, y1 - y0, h, log)
    my_ = (y0 + y1) / 2
    for x in (x0 + .01, x1 - .01):
        c.shape([[(y0 - .02, h), (y1 + .02, h), (my_, h + .78)]], x - .05, x + .05, log, 'yz')
    roof = wood('#6f4d33')
    ang = atan2(.78, (y1 - y0) / 2)
    for s in (-1, 1):
        for i in range(12):
            t_ = (i + .5) / 12
            c.box(x0 - .28 + t_ * (x1 - x0 + .56), my_ + s * .46, h + .37, (x1 - x0 + .56) / 12 - .012, 1.24, .05, roof, rx=-s * ang)
    c.done(.012, 2)
    rs = Build('roof snow')
    for s in (-1, 1):
        rs.box((x0 + x1) / 2, my_ + s * .43, h + .48, x1 - x0 + .5, 1.12, .1, snow, rx=-s * ang)
    for i in range(16):
        rs.ball(x0 - .2 + i * .152, my_ - .93, h + .02, r.uniform(.06, .1), snow, 1.3, 1, .8, 8)
    rs.done(0, melt=.04)
    d = Build('door')
    dx = 3.62
    lit = mat('window', '#ffcf7d' if night else '#4c6478', .2, vary=0, emit='#ffb14a', power=7 if night else .12, coat=1)
    d.box(dx, y0 - .1, .04, .52, .08, .86, wood('#5a3722'))
    d.box(dx, y0 - .13, .08, .44, .06, .78, wood('#a8653a'))
    d.ball(dx + .15, y0 - .17, .46, .025, paint('#d9a63f', .3, metal=.9), n=8)
    d.box(dx, y0 - .3, -.02, .8, .36, .08, oak)
    d.box(4.42, y0 - .1, .44, .46, .05, .4, lit)
    d.box(x1 + .1, my_, .46, .05, .56, .42, lit)
    for a in (-.23, 0, .23):
        d.box(4.42 + a, y0 - .13, .42, .04, .04, .44, oak)
    for a in (.42, .62, .84):
        d.box(4.42, y0 - .13, a, .5, .04, .04, oak)
        d.box(x1 + .13, my_, a + .02, .04, .6, .04, oak)
    for a in (-.28, 0, .28):
        d.box(x1 + .13, my_ + a, .44, .04, .04, .46, oak)
    d.box(4.35, 5.75, 1.2, .34, .34, 1.05, rock)
    d.box(4.35, 5.75, 2.22, .42, .42, .08, rock)
    d.box(4.35, 5.75, 2.3, .36, .36, .06, snow)
    for j in range(4):
        for i in range(5 - j % 2):
            d.cyl(x1 + .2, y0 + .05 + i * .14 + (j % 2) * .07 - .02, .07 + j * .12, .062, .5, log, 9, ry=pi / 2) if j < 3 else None
    d.done(.008, 2)
    night and (lamp(3.9, y0 - .5, .8, '#ffb765', 22, .1), lamp(x1 + .5, my_, .7, '#ffb765', 16, .1))

    # trees and what lives between them
    b, s = Build('pines'), Build('pine snow')
    for x, y, k in ((6.35, 6.35, 1.12), (5.6, 6.5, .92), (6.5, 5.35, .95), (5.75, 5.6, .78),
                    (6.55, 4.45, .72), (.45, 3.35, .98), (1.05, 3.75, .72), (.4, 2.5, .72), (2.95, 6.7, .8)):
        pine(b, s, x, y, .05, k, green, snow, r)
    b.done(.012, 1)
    s.done(.02, 2)
    e = Build('eyes')
    eye = mat('eyes', '#ffd23a', .4, vary=0, emit='#ffb01f', power=14 if night else 0)
    if night and FRAME != 2:
        for x, y, z in ((6.28, 5.72, .4), (6.12, 4.9, .34), (.82, 3.0, .36)):
            [e.ball(x + a, y + a, z, .03, eye, 1.2, 1.2, .8, 8) for a in (-.045, .045)]
    fur, fw, fk = paint('#d9702a', .8), paint('#f6efe2', .8), paint('#2a211d', .8)
    F = Matrix.Translation((2.35, 3.95, .03)) @ Matrix.Rotation(radians(-120), 4, 'Z')
    A = lambda *q: F @ Matrix.Translation(q)
    e.ball(0, 0, 0, .13, fur, .85, 1.6, .9, 14, A(0, 0, .25))
    e.ball(0, 0, 0, .11, fur, 1, 1, .92, 14, A(0, .25, .37))
    e.ball(0, 0, 0, .06, fw, .8, 1.5, .7, 10, A(0, .34, .34))
    e.ball(0, 0, 0, .02, fk, n=6, T=A(0, .43, .35))
    e.ball(0, 0, 0, .1, fur, .8, 2.0, .8, 12, A(0, -.34, .24))
    e.ball(0, 0, 0, .07, fw, .8, 1.3, .8, 10, A(0, -.52, .25))
    for s_ in (-1, 1):
        e.cyl(*(F @ Vector((s_ * .065, .22, .44))), .04, .11, fur, 6, .0)
        e.ball(0, 0, 0, .014, fk, n=6, T=A(s_ * .05, .34, .41))
        [e.tube([F @ Vector((s_ * .06, q_, .2)), F @ Vector((s_ * .06, q_, .0))], .024, fk, 6) for q_ in (-.12, .13)]
    sheep(e, 2.95, .62, .0, 1.9)
    sheep(e, 3.5, 1.08, .0, .5, '#5a4636', .82)
    e.done(0)

    # garden
    k = Build('garden')
    gx, gy = 1.35, 1.35
    for i in range(3):
        k.box(gx - .55 + i * .55, gy, -.02, .42, 1.6, .11, dirt)
    leaf, pum, car = mat('crop', '#4f9a3c', .8, island=.15), mat('pumpkin', '#e8832a', .55, vary=.05), mat('cabbage', '#8fc45a', .7, island=.1)
    for i in range(5):
        y = gy - .64 + i * .32
        [k.ball(gx - .55 + .055 * cos(a), y + .055 * sin(a), .15, .085, pum, .75, .75, .95, 9) for a in [q_ * pi / 3 for q_ in range(6)]]
        k.cyl(gx - .55, y, .21, .015, .06, leaf, 6)
        [k.ball(gx + .06 * cos(a * 2.1) * (a > 0), y + .06 * sin(a * 2.1) * (a > 0), .13, .09, car, 1, 1, .8, 9) for a in range(4)]
        [k.tube([(gx + .55, y, .06), (gx + .55 + .09 * cos(a), y + .09 * sin(a), .27)], .013, leaf, 5, r2=.022) for a in [q_ * 1.3 for q_ in range(5)]]
        k.ball(gx + .55, y, .1, .035, paint('#f07a22', .6), n=8)

    def fence(p, q):
        L = hypot(q[0] - p[0], q[1] - p[1])
        n_ = max(1, round(L / .42))
        for i in range(n_ + 1):
            k.box(p[0] + (q[0] - p[0]) * i / n_, p[1] + (q[1] - p[1]) * i / n_, -.05, .07, .07, .46, oak)
        for z in (.16, .31):
            k.tube([(*p, z), (*q, z)], .024, oak, 6)
    fence((.4, .4), (2.3, .4))
    fence((2.3, .4), (2.3, 1.2))
    fence((2.3, 1.75), (2.3, 2.3))
    fence((2.3, 2.3), (.4, 2.3))
    fence((.4, 2.3), (.4, .4))
    sx, sy = .85, 2.05  # scarecrow
    k.box(sx, sy, 0, .05, .05, .95, oak)
    k.box(sx, sy, .68, .62, .05, .05, oak)
    k.box(sx, sy, .45, .26, .14, .3, cloth('#a5352f'))
    k.ball(sx, sy, .98, .11, cloth('#e2c58a'), n=12)
    lathe(k, sx, sy, 1.04, [(.2, 0), (.2, .02), (.1, .03), (.07, .16)], cloth('#8a5a34'), 14)
    k.done(.008, 1)

    # fire, pot, stump, chest, jetty
    f = Build('camp')
    fx, fy = 3.75, 2.75
    for i in range(10):
        a = i * pi / 5
        f.ball(fx + .32 * cos(a), fy + .32 * sin(a), .03, .1, rock, 1, 1, .8, 7)
    for i in range(5):
        a = i * 2 * pi / 5
        f.tube([(fx + .24 * cos(a), fy + .24 * sin(a), .04), (fx, fy, .3)], .042, log, 7)
    for a in (.6, 2.7, 4.8):
        f.tube([(fx + .42 * cos(a), fy + .42 * sin(a), 0), (fx, fy, 1.05)], .018, iron, 6)
    f.tube([(fx, fy, 1.03), (fx, fy, .78)], .008, iron, 5)
    lathe(f, fx, fy, .5, [(.05, 0), (.15, .05), (.16, .2), (.14, .24), (.145, .26)], iron, 16)
    f.cyl(fx, fy, .735, .135, .01, mat('stew', '#c9622a', .4), 14)
    for x, y, a in ((3.02, 2.35, 1.1), (4.2, 3.42, -.35)):
        f.cyl(x - .42 * cos(a), y - .42 * sin(a), .14, .13, .84, log, 10, ry=pi / 2, rz=a)
        f.cyl(x + .422 * cos(a), y + .422 * sin(a), .14, .11, .01, ends, 10, ry=pi / 2, rz=a)
    f.cyl(4.72, 3.9, -.03, .2, .3, log, 12)
    f.cyl(4.72, 3.9, .271, .17, .01, ends, 12)
    f.tube([(4.72, 3.86, .32), (5.0, 3.62, .72)], .02, oak, 6)
    f.shape([[(-.02, -.05), (.13, -.09), (.13, .09), (-.02, .05)]], -.015, .015, paint('#c6ccd4', .3, metal=.85),
            'xz', Matrix.Translation((4.72, 3.87, .32)) @ Matrix.Rotation(-.8, 4, 'Z') @ Matrix.Rotation(.9, 4, 'Y'))
    for i in range(7):
        f.cyl(5.15 + (i % 4) * .14 - .2 + (i // 4) * .07, 4.05, .05 + i // 4 * .12, .065, .5, log, 9, rx=-pi / 2)
        f.cyl(5.15 + (i % 4) * .14 - .2 + (i // 4) * .07, 4.045, .05 + i // 4 * .12, .054, .008, ends, 9, rx=pi / 2)
    D = Matrix.Translation((2.62, 3.12, .0)) @ Matrix.Rotation(-.5, 4, 'Z')
    bx = lambda a, mm: f.shape([rrect(a[0], a[2], a[1], a[3], .0)], a[4], a[5], mm, 'xz', D)
    bx((-.26, .26, 0, .26, -.17, .17), wood('#8a5a30'))
    bx((-.27, .27, .26, .36, -.18, .18), wood('#9a6838'))
    [bx((s_ * .17 - .03, s_ * .17 + .03, 0, .37, -.185, .185), iron) for s_ in (-1, 1)]
    bx((-.04, .04, .2, .3, -.2, -.17), paint('#e0ac3c', .3, metal=.9))
    for i in range(7):
        f.box(4.32 + i * .155, 1.72, -.02, .14, .52, .05, oak)
    for x in (4.4, 5.3):
        [f.cyl(x, y, -.4, .045, .56, log, 8) for y in (1.45, 1.99)]
    for x, y in ((6.35, 2.35), (6.5, 1.05), (4.35, .62)):
        [f.tube([(x + dx_, y + dx_ * .6, -.12), (x + dx_ * 1.5, y + dx_ * .8, r.uniform(.3, .5))], .012, leaf, 5) for dx_ in (-.1, -.04, .03, .09)]
        f.cyl(x + .04, y + .02, .32, .026, .13, paint('#6a3f22', .8), 7)
    for x, y, q_ in ((5.9, 1.25, .13), (6.05, 1.62, .1), (4.75, .95, .11)):
        f.cyl(x, y, -.128, q_, .012, leaf, 12)
        f.ball(x + .03, y, -.09, .04, paint('#f7c3d6', .6), n=8)
    f.done(.008, 1)
    from arena import fire
    fl = Build('flames')
    hot = fire('campfire', [(0, '#fff2ae'), (.4, '#ffbd3a'), (.75, '#ff6a24'), (1, '#d42a1c')], 7 if night else 3)
    for dx_, dy_, h_, q_ in ((.02 * beat(), 0, .5 + .06 * beat(.25), .13), (.1, .03 * beat(.5), .36 + .07 * beat(.6), .09),
                             (-.09, .02, .38 + .08 * beat(.1), .09), (.02, -.1, .32 + .07 * beat(.4), .085), (-.03 + .03 * beat(.2), .1, .4 + .06 * beat(.8), .09)):
        fl.ball(fx + dx_, fy + dy_, .13, q_, hot, n=10)
        fl.cyl(fx + dx_, fy + dy_, .15, q_ * .95, h_ * .8, hot, 10, .01)
    fl.done(0, melt=.025)
    lamp(fx, fy, .55, '#ff9238', (150 if night else 14) * (1 + .09 * beat(.15)), .15)

    # two players
    v = Build('players')
    figure(v, 3.05, 2.35, -.16, atan2(fy - 2.35, fx - 3.05) - pi / 2, '#2f7d5b', '#4a3b2c', '#6b4226',
           arms=((-.18, .45, .98), (.18, .42, 1.0)), sit=True, scarf='#c93d34', shoes='#4a3222')
    mug(v, 3.33, 2.55, .72, '#efe8da', .9)
    M = figure(v, 5.2, 1.76, .03, radians(-150), '#e2951c', '#39465c', '#d9b26a', arms=((-.12, .36, 1.0), (.14, .42, 1.1)), hat='#c93d34', shoes='#4a3222')
    tip = M @ Vector((.25, 1.35, 1.75 + .05 * beat()))
    v.tube([M @ Vector((-.1, .2, .85)), M @ Vector((.1, .8, 1.42)), tip], .016, wood('#5a3722'), 6, r2=.006)
    line = (tip.x + .06, tip.y - .1, -.1)
    v.tube([tip, line], .003, paint('#e8eef5', .4), 4)
    v.ball(*line, .035, paint('#d9402f', .4), n=8)
    v.cyl(4.42, 1.95, .03, .1, .17, paint('#8d949e', .4, metal=.6), 14, .12)
    v.done(.006, 1)
    # grass tufts, flowers, snow in the corners
    z = Build('tufts')
    for i in range(120):
        x, y = r.uniform(.12, S - .12), r.uniform(.12, S - .12)
        if hypot(x - px, y - py) < pr + .25 or .3 < x < 2.4 and .3 < y < 2.4 or hypot(x - fx, y - fy) < .6 or 2.7 < x < 5.4 and 4.3 < y or x < 2.6 and y > 3.9:
            continue
        [z.tube([(x + a, y + a * .5, -.03), (x + a * 1.9, y + a, r.uniform(.08, .19))], .011, leaf, 4, r2=.003) for a in (-.04, 0, .04)]
        if i % 5 == 0:
            z.ball(x + .06, y, .1, .032, paint(['#f6f1e6', '#f2c14e', '#d95d8a', '#9db8ff'][i // 5 % 4], .7), n=7)
    z.done(0)
    q2 = Build('snow patches')
    for x, y, q_ in ((6.4, 6.4, .55), (6.5, 5.8, .4), (5.9, 6.5, .45), (6.5, 4.9, .36), (5.1, 6.6, .4),
                     (4.2, 6.7, .3), (.42, 3.0, .32), (.45, 3.9, .32), (6.62, 3.9, .26)):
        q2.ball(x, y, 0, q_, snow, 1.1, 1.1, .28, 14)
    q2.done(0, melt=.05)
    if night:
        sky('#1d2f66', .42, '#0b1428')
        sun(-110, 45, '#8fb0ff', 1.15, 6)
        sun(40, 35, '#6f8fd6', .42, 25)
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.7, 2.2)
    return dict(smoke=[(4.35, 5.75, 2.4)], fire=[(fx, fy, .9)], fall=[(5.35, -.2, -.5)], pond=[(px, py, -.12)])


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out = sys.argv[sys.argv.index('--') + 1:][:4]
    A = build(mode == 'night')
    w = 1000 * float(k)
    camera((3.5, 3.5, .0), 11.0, 30, 45)
    picture(out, int(w), int(w * .94), int(samples), .5 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A)
