"""Three degrees: a book as big as an island. One tower with its cap on, and two whose caps are about to land."""
from props import *

X, Y, Z = 8.6, 6.6, .56  # the open book and the height of its pages


def volume(b, T, title, color, w, d, h, ink='#f3e6c4', size=None):
    """A closed book lying down, spine to -Y."""
    c, page, t = paint(color, .55, vary=.04), mat('pages', '#f1e8d2', .9, vary=.03, ribs=0), .035
    b.shape([rrect(-w / 2, -d / 2, w / 2, d / 2, .02)], 0, t, c, 'xy', T)
    b.shape([rrect(-w / 2, -d / 2, w / 2, d / 2, .02)], h - t, h, c, 'xy', T)
    b.shape([[(-d / 2, 0)] + [(-d / 2 - .045 * sin(pi * i / 8), h * i / 8) for i in range(1, 8)] +
            [(-d / 2, h), (-d / 2 + .04, h), (-d / 2 + .04, 0)]], -w / 2, w / 2, c, 'yz', T)
    b.shape([rrect(-w / 2 + .05, -d / 2 + .02, w / 2 - .05, d / 2 - .05, 0)], t, h - t, page, 'xy', T)
    for i in range(1, 5):
        z = t + (h - 2 * t) * i / 5
        b.shape([rrect(-w / 2 + .045, -d / 2 + .02, w / 2 - .045, d / 2 - .045, 0)], z - .003, z + .003, mat('page lines', '#d8ccb0', .9, vary=0), 'xy', T)
    gold = paint(ink, .45)
    [b.shape([rrect(s * w * .455 - .012, h * .1, s * w * .455 + .012, h * .9, 0)], -d / 2 - .05, -d / 2 + .01, gold, 'xz', T) for s in (-1, 1)]
    text(title, size or min(h * .62, w * .84 / max(1, len(title)) / .62), .008, gold, T @
         Matrix.Translation((0, -d / 2 - .049, h * .5 - .355 * (size or min(h * .62, w * .84 / max(1, len(title)) / .62)))))


def pile(b, x, y, z, items):
    for title, color, w, d, h, turn in items:
        volume(b, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z'), title, color, w, d, h)
        z += h + .002
    return z


FELT = ['#20242e']  # by night the caps need a lighter cloth to stand out from the page


def cap(b, T, tassel, k=1.):
    S = T @ Matrix.Scale(k, 4)
    blk, cord = mat('felt', FELT[0], .85, vary=.03, bump=.1, bscale=60), paint(tassel, .6)
    lathe(b, 0, 0, 0, [(.4, 0), (.42, .02), (.41, .24), (.3, .3)], blk, 26, S)
    b.shape([rrect(-.62, -.62, .62, .62, .02)], .3, .345, blk, 'xy', S @ Matrix.Rotation(pi / 4 + .25, 4, 'Z'))
    b.ball(0, 0, 0, .05, cord, 1, 1, .6, 10, S @ Matrix.Translation((0, 0, .36)))
    e = [(0, 0, .37), (.3, -.24, .366), (.52, -.44, .355), (.57, -.49, .29), (.575, -.5, .12)]
    b.tube([S @ Vector(q) for q in e], .016 * k, cord, 7)
    b.cyl(*(S @ Vector((.575, -.5, .09))), .035 * k, .05 * k, cord, 10)
    [b.tube([S @ Vector((.575 + .02 * cos(a), -.5 + .02 * sin(a), .1)), S @ Vector((.575 + .055 * cos(a), -.5 + .055 * sin(a), -.1))], .012 * k, cord, 5)
     for a in [i * pi / 5 for i in range(10)]]


def build(night=False, part='all'):
    FELT[0] = '#4a5a86' if night else '#20242e'
    r = random.Random(3)
    iron, gold, red, ink = paint('#2a2e36', .45, metal=.5), paint('#e0ac3c', .28, metal=.95), paint('#c93d34', .5), mat('print', '#5d5a55', .9, vary=0)
    # the caps that are about to land
    t1, t2, t3 = (2.15, 5.0), (6.1, 5.35), (7.2, 1.85)
    if part == 'caps':
        h = Build('caps')
        cap(h, Matrix.Translation((*t2, 3.55)) @ Matrix.Rotation(-.14, 4, 'Y') @ Matrix.Rotation(.1, 4, 'X'), '#e0ac3c', 1.12)
        cap(h, Matrix.Translation((*t3, 2.25)) @ Matrix.Rotation(.12, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Rotation(.5, 4, 'Z'), '#1aa492', 1.12)
        h.done(.008, 2)
        lights(night)
        return {}

    # open book
    g = Build('book')
    n = 9
    prof = lambda k: [(.06, 0), (X - .06, 0)] + [(X - .06 - .02 * k / n, Z * k / n)] + [(X / 2 + 1.05, (Z + .02) * k / n)] + [(X / 2 + 1.05 - 1.03 * i / 9, (Z + .02) * k / n * (1 - .52 * (i / 9) ** 2.6))
                                                                                                                              for i in range(1, 10)] + [(X / 2 - 1.05 + 1.03 * i / 9, (Z + .02) * k / n * (1 - .52 * (i / 9) ** 2.6)) for i in range(9, 0, -1)] + [(X / 2 - 1.05, (Z + .02) * k / n)] + [(.06 + .02 * k / n, Z * k / n)]
    a, c = mat('paper a', '#f6f0e0', .9, vary=.02), mat('paper b', '#dfd5bd', .9, vary=.02)
    for k in range(n, 0, -1):
        e = .008 * (k % 2)
        g.shape([prof(k)], .06 + e, Y - .06 - e, a if k % 2 else c, 'xz') if k == n else g.shape([[(x + (e if x < 1 else -e if x > X - 1 else 0), z)
                                                                                                   for x, z in prof(k)]], .055 - .0008 * (n - k) + e, Y - .055 - e, a if k % 2 else c, 'xz')
    cov = paint('#1f4a4a', .6, vary=.05)
    g.shape([rrect(-.14, -.14, X / 2 - .1, Y + .14, .12)], -.1, 0, cov, 'xy')
    g.shape([rrect(X / 2 + .1, -.14, X + .14, Y + .14, .12)], -.1, 0, cov, 'xy')
    g.shape([rrect(X / 2 - .14, -.14, X / 2 + .14, Y + .14, 0)], -.13, -.02, cov, 'xy')
    g.done(.012, 2)
    rb = Build('ribbon')
    strip(rb, [(X / 2 + .12 + .05 * sin(i * .5), 3.0 - i * .3, Z * .56 + .03) for i in range(10)] + [(X / 2 + .16, .02, .33),
          (X / 2 + .17, -.14, .2), (X / 2 + .17, -.24, -.2), (X / 2 + .15, -.26, -.7), (X / 2 + .2, -.3, -1.15)], .2, red, (1, 0, 0))
    rb.done(0)

    # what is printed on it
    flat = lambda s, size, x, y, m=ink, al='LEFT': text(s, size, .004, m, Matrix.Translation((x, y, Z + .03)), al, flat=True)
    p = Build('print')
    flat('Computer Engineering', .3, .42, .92)
    flat('done', .24, .42, .52, paint('#1aa492', .6))
    flat('Business Management', .25, 4.95, .5)
    flat('and Economics', .25, 4.95, .2)
    p.shape([[(1.2, .6), (1.27, .53), (1.46, .74), (1.42, .78), (1.27, .61), (1.24, .64)]], Z - .01, Z + .03, paint('#1aa492', .6), 'xy')
    p.done(0)

    # towers
    b = Build('towers')
    z1 = pile(b, *t1, Z, [('COMPUTER ENGINEERING', '#1c7f73', 2.5, 1.75, .5, .03), ('ALGORITHMS', '#e2951c', 2.1, 1.5, .36, -.08),
              ('OPERATING SYSTEMS', '#24507f', 2.2, 1.55, .38, .1), ('NETWORKS', '#a5352f', 1.9, 1.45, .3, -.05), ('DATABASES', '#5b4486', 2.0, 1.4, .34, .14)])
    z2 = pile(b, *t2, Z, [('BUSINESS MANAGEMENT', '#24507f', 2.5, 1.75, .5, -.03), ('ACCOUNTING', '#c93d34', 2.1, 1.5, .34, .09),
              ('MARKETING', '#d95d8a', 2.0, 1.5, .32, -.1), ('STRATEGY', '#2c6b55', 1.95, 1.4, .36, .05), ('FINANCE', '#e2951c', 1.9, 1.4, .3, -.12)])
    z3 = pile(b, *t3, Z, [('ECONOMICS', '#5b4486', 2.3, 1.7, .5, .04), ('STATISTICS', '#3d8a8a', 2.05, 1.5, .34, -.08), ('ECONOMETRICS', '#b9643a', 2.0, 1.45, .34, .1)])
    b.done(.01, 2)
    h = Build('cap')
    cap(h, Matrix.Translation((t1[0] - .05, t1[1] - .05, z1)) @ Matrix.Rotation(.04, 4, 'Y'), '#c93d34', 1.12)
    D = Matrix.Translation((3.3, 3.2, Z + .13)) @ Matrix.Rotation(.6, 4, 'Z')  # rolled diploma
    par = paint('#f7efdc', .8)
    h.tube([D @ Vector((-.62, 0, 0)), D @ Vector((.62, 0, 0))], .125, par, 22)
    [h.tube([D @ Vector((s * .6, 0, 0)), D @ Vector((s * .63, 0, 0))], .095, paint('#d8c9a4', .9), 18) for s in (-1, 1)]
    h.tube([D @ Vector((-.07, 0, 0)), D @ Vector((.07, 0, 0))], .134, red, 22)
    for s in (-1, 1):
        h.ball(0, 0, 0, .1, red, 1.1, .6, .5, 12, D @ Matrix.Translation((s * .1, -.1, .09)) @ Matrix.Rotation(s * .5, 4, 'Y'))
        strip(h, [D @ Vector((s * .03, -.1, .08)), D @ Vector((s * .1, -.22, -.03)), D @ Vector((s * .16, -.38, -.115))], .07, red, D.to_3x3() @ Vector((1, 0, 0)))
    h.done(.008, 2)

    # computer engineering: a laptop with code, and coffee
    q = Build('things')
    T = Matrix.Translation((1.5, 2.15, Z)) @ Matrix.Rotation(-.12, 4, 'Z')
    al = paint('#aab0b9', .3, metal=.85)
    q.shape([rrect(-.95, -.62, .95, .62, .07)], .01, .08, al, 'xy', T)
    kd = paint('#23272e', .6)
    q.shape([rrect(-.82, -.14, .82, .5, .03)], .08, .083, kd, 'xy', T)
    q.shape([rrect(-.3, -.52, .3, -.2, .03)], .08, .083, paint('#969ca6', .35, metal=.7), 'xy', T)
    for i in range(12):
        for j in range(4):
            q.shape([rrect(-.8 + i * .134, -.12 + j * .152, -.69 + i * .134, .008 + j * .152, .012, n=3)], .083, .098, paint('#343a44', .6), 'xy', T)
    S_ = T @ Matrix.Translation((0, .62, .08)) @ Matrix.Rotation(-.28, 4, 'X')
    q.shape([rrect(-.95, 0, .95, 1.22, .07)], -.02, .03, al, 'xz', S_)
    q.shape([rrect(-.89, .06, .89, 1.16, .03)], -.026, -.02, mat('code screen', '#10151d', .25, vary=0, emit='#101a28', power=1, coat=.6), 'xz', S_)
    cols = ['#ff7a59', '#7ee0c3', '#8ab8ff', '#f2c14e', '#d9a6ff', '#dfe6ee']
    for j in range(9):
        u = -.8 + [0, .1, .1, .2, .2, .1, .1, 0, 0][j]
        for k in range(r.choice([2, 3, 3])):
            w = r.uniform(.12, .42)
            c_ = r.choice(cols)
            q.shape([rrect(u, 1.02 - j * .108, u + w, 1.055 - j * .108, .01, n=3)], -.032, -.026,
                    mat('code ' + c_, c_, .4, vary=0, emit=c_, power=3 if night else 1.1), 'xz', S_)
            u += w + .06
    M = (3.5, 1.6)
    lathe(q, *M, Z, [(.28, 0), (.31, .03), (.31, .62), (.27, .62), (.27, .5)], paint('#f2ede3', .3, coat=.5), 30)
    q.cyl(*M, Z + .5, .27, .015, mat('coffee', '#3a2114', .2, coat=.6), 26)
    q.tube([(M[0] + .3 + .19 * sin(a_), M[1], Z + .33 + .19 * cos(a_)) for a_ in [i * pi / 8 for i in range(9)]], .045, paint('#f2ede3', .3, coat=.5), 10)
    q.tube([(M[0] + .312 * cos(a_), M[1] + .312 * sin(a_), Z + .4) for a_ in [i * pi / 16 for i in range(32)]], .012, paint('#1aa492', .4), 6, True)
    # business and economics: coins that grow, a plant in the last one, a pencil, a calculator, an hourglass almost empty
    for i, k in enumerate((3, 5, 8, 11)):
        for j in range(k):
            q.cyl(4.72 + i * .52 + r.uniform(-.015, .015), 2.75 - i * .12 + r.uniform(-.015, .015), Z + j * .072, .23, .062, gold, 28)
    x, y = 4.72 + 3 * .52, 2.75 - .36
    g_ = [mat('leaf a', '#3f7d4b', .6, vary=.1), mat('leaf b', '#6cae5b', .6, vary=.1)]
    zt = Z + 11 * .072
    q.tube([(x, y, zt), (x + .02, y, zt + .24), (x - .01, y, zt + .44)], .02, g_[0], 7)
    for s, zz, k in ((-1, .3, 1), (1, .36, 1.1), (-1, .46, .7)):
        q.ball(0, 0, 0, .16 * k, g_[1], 1.2, .6, .16, 12, Matrix.Translation((x + s * .15 * k, y, zt + zz)) @ Matrix.Rotation(-s * .45, 4, 'Y'))
    P = Matrix.Translation((5.2, 1.75, Z + .07)) @ Matrix.Rotation(-.35, 4, 'Z')
    q.tube([P @ Vector((-.7, 0, 0)), P @ Vector((.72, 0, 0))], .066, paint('#f2b632', .5), 6)
    q.tube([P @ Vector((.72, 0, 0)), P @ Vector((.93, 0, 0))], .066, paint('#ecd2a4', .8), 6, r2=.02)
    q.tube([P @ Vector((.9, 0, 0)), P @ Vector((.96, 0, 0))], .028, kd, 6, r2=.004)
    q.tube([P @ Vector((-.8, 0, 0)), P @ Vector((-.7, 0, 0))], .068, paint('#c6ccd4', .3, metal=.8), 10)
    q.tube([P @ Vector((-.94, 0, 0)), P @ Vector((-.8, 0, 0))], .066, paint('#e88a8f', .8), 10)
    C = Matrix.Translation((8.0, 3.75, Z)) @ Matrix.Rotation(.18, 4, 'Z')
    q.shape([rrect(-.4, -.58, .4, .58, .07)], 0, .12, paint('#2b3040', .5), 'xy', C)
    q.shape([rrect(-.31, .24, .31, .47, .02)], .12, .126, mat('lcd', '#b9d3b4', .3, vary=0, emit='#b9d8b0', power=1.6 if night else .3), 'xy', C)
    text('3', .2, .004, kd, C @ Matrix.Translation((.2, .28, .13)), flat=True)
    for i in range(4):
        for j in range(4):
            q.shape([rrect(-.32 + i * .17, -.5 + j * .17, -.2 + i * .17, -.38 + j * .17, .02, n=3)], .12, .15, paint('#e2951c' if i == 3 else '#d9dde3', .5), 'xy', C)
    hx, hy, sand = 4.0, 4.55, mat('sand', '#e9b44c', .8, vary=.04)
    brass = paint('#b9823a', .35, metal=.8)
    for z in (Z, Z + 1.38):
        q.cyl(hx, hy, z, .36, .08, wood('#6b4527'), 28)
    for a_ in (.5, 2.6, 4.7):
        q.cyl(hx + .29 * cos(a_), hy + .29 * sin(a_), Z + .08, .024, 1.3, brass, 8)
    lathe(q, hx, hy, Z + .08, [(.05, 0), (.24, .03), (.25, .25), (.16, .46), (.02, .62)], sand, 24)
    lathe(q, hx, hy, Z + .76, [(.015, 0), (.045, .1)], sand, 14)
    q.tube([(hx, hy, Z + .6), (hx, hy, Z + .82)], .009, sand, 6)
    q.done(.008, 2)
    gl = Build('glass')
    lathe(gl, hx, hy, Z + .08, [(.1, 0), (.27, .03), (.28, .3), (.17, .52), (.035, .65), (.17, .78),
          (.28, 1.0), (.27, 1.27), (.1, 1.3)], mat('clear', '#eaf4ff', .03, vary=0, alpha=.16, coat=1), 28)
    gl.done(0)

    # the lamp, and the one who is studying
    l = Build('lamp')
    lx, ly = 4.05, 6.05
    o_ = paint('#e2572c', .35, coat=.5)
    lathe(l, lx, ly, Z - .02, [(.42, 0), (.42, .07), (.3, .12), (.06, .15)], o_, 30)
    e1, e2, e3 = (lx, ly, Z + .1), (lx - .35, ly - .1, 3.1), (lx + .55, ly - .95, 4.35)
    l.tube([e1, e2], .04, iron, 10)
    l.tube([e2, e3], .04, iron, 10)
    l.ball(*e2, .085, o_, n=14)
    l.ball(*e3, .075, o_, n=14)
    N = Matrix.Translation(e3) @ Matrix.Rotation(radians(-32), 4, 'X') @ Matrix.Rotation(radians(14), 4, 'Y')
    lathe(l, 0, 0, -.62, [(.52, 0), (.5, .02), (.3, .4), (.13, .52), (.1, .66), (.0, .68)], o_, 30, N)
    l.ball(0, 0, 0, .17, mat('lamp bulb', '#fff3d8', emit='#ffd08a', power=30 if night else 4, vary=0), n=16, T=N @ Matrix.Translation((0, 0, -.5)))
    l.done(.008, 2)
    if night:
        lamp(*(N @ Vector((0, 0, -.72))), '#ffc987', 1050, .3, 'SPOT', spot_size=radians(140), spot_blend=.7, aim=(5.0, 3.0, 0))
        lamp(1.5, 1.9, 1.3, '#9cc4ff', 14, .4)
    v = Build('student')
    by = t2[1] - 1.42
    ld = wood('#a8723f')
    tilt = .27
    for s in (-1, 1):
        v.tube([(t2[0] - .35 + s * .21, t2[1] - 1.5, Z), (t2[0] - .35 + s * .21, t2[1] - .86, z2 + .12)], .034, ld, 8)
    for i in range(7):
        u = (i + .7) / 7.4
        v.tube([(t2[0] - .56, t2[1] - 1.5 + .64 * u, Z + (z2 + .12 - Z) * u), (t2[0] - .14, t2[1] - 1.5 + .64 * u, Z + (z2 + .12 - Z) * u)], .026, ld, 8)
    u = .53
    fz = Z + (z2 + .12 - Z) * u
    M = figure(v, t2[0] - .35, t2[1] - 1.72 + .64 * u, fz - .0, 0, '#2f7d5b', '#2b3040', '#4a3222',
               arms=((-.2, .3, 1.56), (.2, .3, 1.56)), step=.1, shoes='#f2f1ee', scarf='#c93d34')
    v.done(.006, 1)
    lb = Build('last book')
    volume(lb, Matrix.Translation(M @ Vector((0, .36, 1.6))) @ Matrix.Rotation(.1, 4, 'Z'), 'THESIS', '#f2ede3', .95, .7, .22, '#c93d34')
    lb.done(.006, 1)
    lights(night)
    return dict(cap2=[(6.0, 5.1, 3.7)], cap3=[(7.15, 3.1, 3.0)], coffee=[(*M_, Z + .66)] if (M_ := (3.5, 1.6)) else [], tops=[(*t1, z1), (*t2, z2), (*t3, z3)])


def lights(night):
    if night:
        sky('#1b3266', .4, '#0b1428')
        sun(-110, 42, '#8fb4ff', 1.0, 6)
        sun(40, 30, '#7f9be0', .95, 25)
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.6, 2.2)


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out, *part = sys.argv[sys.argv.index('--') + 1:]
    A = build(mode == 'night', *part)
    w = 1000 * float(k)
    camera((4.3, 3.3, 1.2), 11.3, 30, 45)
    picture(out, int(w), int(w * .88), int(samples), .35 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A or None)
