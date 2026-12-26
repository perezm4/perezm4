"""The stack, as it leaves the port of Reykjavik: every container is a language or a tool, and there are more of what is used most."""
from props import *

L, W, H = 2.62, 1.06, 1.12  # a container
TECH = {
    'Rust': (
        '#c4491f', '#fff4ec'), 'TypeScript': (
            '#2f6fc4', '#ffffff'), 'Java': (
                '#e08a1e', '#33200a'), 'Python': (
                    '#f2c53d', '#24507f'), 'SQL': (
                        '#5b6675', '#ffffff'), 'React': (
                            '#1f2a38', '#6fdcff'), 'Tauri': (
                                '#f0b429', '#17323a'), 'PostgreSQL': (
                                    '#2b5880', '#ffffff'), 'SQLite': (
                                        '#8cc3e0', '#12395a'), 'Tailwind': (
                                            '#149eb0', '#ffffff'), 'Hydrogen': (
                                                '#5d8f3b', '#ffffff'), 'Fabric': (
                                                    '#dccaa6', '#4a3722'), 'WebGL2': (
                                                        '#9c2230', '#ffffff'), 'Docker': (
                                                            '#1d63d8', '#ffffff'), '': (
                                                                '#8d949e', '#ffffff'), ' ': (
                                                                    '#a5352f', '#ffffff'), '  ': (
                                                                        '#2f7d5b', '#ffffff')}


def container(b, x, y, z, name, T=None):
    """Long side along x. The ribs are real, so the light finds them."""
    c, ink = TECH[name]
    m, dk = paint(c, .5, vary=.05), paint(c, .55, vary=.05, metal=.0)
    T = T or Matrix.Translation((x, y, z))
    a, d = L / 2, W / 2
    bx = lambda q, e, mm: b.shape([rrect(q[0], q[2], q[1], q[3], 0)], *e, mm, 'xz', T)
    bx((-a + .03, a - .03, .05, H - .05), (-d + .035, d - .035), m)
    post = paint(c, .45, coat=.2)
    for s in (-1, 1):
        for e in (-1, 1):
            bx((s * a - (.09 if s > 0 else 0), s * a + (.09 if s < 0 else 0), 0, H), sorted((e * d, e * (d - .09))), post)
            [bx((s * a - (.12 if s > 0 else 0), s * a + (.12 if s < 0 else 0), k, k + .07),
                sorted((e * (d + .004), e * (d - .12))), paint('#3a3f47', .5, metal=.5)) for k in (0, H - .07)]
        for k in (.0, H - .09):
            bx((-a, a, k, k + .09), sorted((s * d, s * (d - .07))), post)
            bx((s * a - (.07 if s > 0 else 0), s * a + (.07 if s < 0 else 0), k, k + .09), (-d, d), post)
    n = 19
    for i in range(n):
        u = -a + .16 + i * (L - .32) / (n - 1)
        bx((u - .028, u + .028, .09, H - .09), (-d + .012, d - .012), m)
    for i in range(4):
        u = -d + .2 + i * (W - .4) / 3
        b.shape([rrect(u - .02, .1, u + .02, H - .1, 0)], a - .04, a + .006, paint('#c6ccd4', .35, metal=.7), 'yz', T)
    for k in (.36, .66):
        b.shape([rrect(-d + .12, k, d - .12, k + .035, 0)], a - .03, a + .012, paint('#c6ccd4', .35, metal=.7), 'yz', T)
    if name.strip():
        size = min(.62, 2.12 / (len(name) * .56))
        plate = paint(c, .5, vary=.0)
        bx((-a + .2, a - .2, H / 2 - size * .62, H / 2 + size * .62), (-d + .005, 0), plate)
        text(name, size, .008, paint(ink, .5, vary=0), T @ Matrix.Translation((0, -d - .002, H / 2 - size * .36)))


def worker(b, x, y, z, turn, arms=None, vest='#e8832a', step=.0):
    M = figure(b, x, y, z, turn, vest, '#2b3a55', '#4a3222', arms=arms, step=step, shoes='#4a3222')
    y_ = paint('#f2ee6b', .5, emit='#f2ee6b', power=.25)
    [b.ball(0, 0, 0, .215, y_, 1.06, .9, .11, 18, M @ Matrix.Translation((0, 0, .56 + k))) for k in (.12, .3)]
    b.ball(0, 0, 0, .222, paint('#f6f3ec', .3, coat=.4), 1, 1, .82, 20, M @ Matrix.Translation((0, -.01, 1.4)))
    b.cyl(*(M @ Vector((0, .03, 1.37))), .245, .022, paint('#f6f3ec', .3, coat=.4), 20)
    return M


def lighthouse(o, gx, gy, conc, red, white, iron, night):
    lathe(o, gx, gy, 0, [(.62, 0), (.62, .18), (.5, .2)], conc, 20)
    for i in range(5):
        a_ = .46 - i * .045
        o.cyl(gx, gy, .2 + i * .52, a_, .52, red if i % 2 == 0 else white, 24, a_ - .045)
    o.cyl(gx, gy, 2.8, .4, .07, iron, 24)
    o.cyl(gx, gy, 2.87, .2, .42, mat('light', '#fff3c9', emit='#ffd774', power=30 if night else 2.5, vary=0), 18)
    [o.tube([(gx + .36 * cos(a_), gy + .36 * sin(a_), 2.86), (gx + .36 * cos(a_), gy + .36 * sin(a_), 3.08)], .012, white, 5) for a_ in [i * pi / 5 for i in range(10)]]
    o.tube([(gx + .36 * cos(a_), gy + .36 * sin(a_), 3.08) for a_ in [i * pi / 12 for i in range(24)]], .014, white, 5, True)
    o.cyl(gx, gy, 3.29, .3, .3, red, 20, .03)


def bollard(b, x, y, z): lathe(b, x, y, z, [(.13, 0), (.1, .05), (.09, .2), (.15, .24), (.15, .3), (.08, .33)], paint('#2a2e36', .45, metal=.5), 14)


def build(night=False, part='all', narrow=False):
    r = random.Random(17)
    iron, white, red, yel, snow = paint(
        '#2a2e36', .45, metal=.5), paint(
        '#f2f0ea', .5), paint(
            '#c93d34', .5), paint(
                '#f0b429', .45, coat=.3), mat(
                    'snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9)
    X, Y, q0 = (13.6, 8.8, 3.55) if not narrow else (8.5, 7.25, 1.95)
    cx, cy, hang = 3.3, 3.0, 3.7
    if part == 'load':  # what hangs from the crane, to be moved on its own
        a = Build('load')
        container(a, cx - 1.0, cy - 1.3, hang, 'Rust')
        u, v = cx - 1.0, cy - 1.3
        a.box(u, v, hang + H + .02, L * .98, W * .8, .09, yel)
        a.box(u, v, hang + H + .1, .7, .5, .12, iron)
        [a.tube([(u + s * .28, v + e * .18, hang + H + .2), (u + s * .22, v + e * .14, hang + H + 1.6)], .012, iron, 5) for s in (-1, 1) for e in (-1, 1)]
        a.done(.008, 1)
        lights(night, X, Y)
        return {}

    # sea and quay
    s = Build('sea')
    nx, ny = 90, 26
    water = mat('sea', '#1f6f8f', .12, vary=.06, vscale=.9, coat=.8, emit='#1d6d92', power=.1 if night else .04)
    wave = lambda x, y: .035 * sin(x * 2.1 + y * 1.3) + .025 * sin(x * 3.7 - y * 2.9 + 1) + .02 * sin(y * 5.1 + x)
    V = [(X * i / nx, (q0 + .1) * j / ny, -.75 + wave(X * i / nx, (q0 + .1) * j / ny)) for j in range(ny + 1) for i in range(nx + 1)]
    s.add(V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], water)
    deep = mat('sea side', '#1b5f80', .15, vary=.05, coat=.8, emit='#17587c', power=.1 if night else .04)
    lo = -1.9
    for j, f in ((0, lambda i: (X * i / nx, 0)), (1, lambda i: (X, (q0 + .1) * i / nx))): P = [f(i) for i in range(nx + 1)]; s.add([(x, y, -.75 + wave(x, y)) for x, y in P] + [(x, y, lo) for x, y in P], [(i + 1, i, nx + 1 + i, nx + 2 + i) for i in range(nx)], deep)
    s.done(0, angle=70)
    foam = Build('foam')
    fm = mat('foam', '#eaf6fb', .6, vary=0, emit='#dff2fb', power=.12 if night else .05)
    for i in range(60 if not narrow else 34):
        x = r.uniform(.2, X - .2)
        y = r.uniform(.12, q0 - .2)
        foam.box(x, y, -.745 + wave(x, y) + .03, r.uniform(.16, .5), .022, .012, fm)
    foam.done(0)
    q = Build('quay')
    conc = mat('concrete', '#9aa0a8', .8, vary=.05, vscale=1.1, bump=.15, bscale=16)
    q.box(X / 2, (q0 + Y) / 2, -1.9, X, Y - q0, 1.9, conc)
    q.box(X / 2, q0 + .13, .0, X, .26, .07, yel)
    for i in range(int(X / 1.2) + 1):
        q.box(.5 + i * 1.2, q0 - .05, -1.1, .22, .14, .95, paint('#17191d', .9))
    q.done(.02)
    jn = Build('joints')
    [jn.box(X * i / 6, (q0 + Y) / 2, -.004, .018, Y - q0, .008, paint('#7b818a', .9)) for i in range(1, 6)]
    text('REYKJAVÍK', .78, .012, paint('#eef0f2', .7), Matrix.Translation((X + .004, (q0 + Y) / 2 + .1, -1.25)) @ Matrix.Rotation(pi / 2, 4, 'Z'))
    if not narrow:
        [jn.box(.6 + i * .9, 5.42, -.003, .5, .07, .01, yel) for i in range(15)]
    jn.done(0)
    d = Build('quay things')
    [bollard(d, x, q0 + .5, 0) for x in ((1.2, 4.6, 8.0, 12.9) if not narrow else (.6, 8.0))]

    c = Build('containers')
    if narrow:  # stairs of containers, so that every name can be read on a phone
        rows = [(6.62, 4, ('Tailwind', 'SQLite')), (5.52, 3, ('Docker', 'React')), (4.42, 2, ('Java', 'Tauri')), (3.32, 1, ('Rust', 'TypeScript'))]
        for y, k, names in rows:
            for i, nm in enumerate(names):
                x = 1.72 + i * 2.72
                [container(c, x, y, z * H, ['', ' ', '  '][(z + i) % 3]) for z in range(k - 1)]
                container(c, x, y, (k - 1) * H, nm)
        for y, z, nm in ((6.62, 0, ''), (6.62, 1, 'Fabric'), (6.62, 2, 'WebGL2'), (6.62, 3, 'PostgreSQL'), (5.5, 0, 'Hydrogen')):
            container(c, 1.72 + 2 * 2.72, y, z * H, nm)
        container(c, 3.62, 1.0, .02, 'Python')
        container(c, 6.32, 1.0, .02, 'SQL')
    else:
        for i, nm in enumerate(('TypeScript', 'React', 'PostgreSQL', 'Tailwind')):
            x = 1.75 + i * 2.78
            container(c, x, 8.05, 0, ['', '  ', ' ', ''][i])
            container(c, x, 8.05, H, [' ', '', 'SQLite', '  '][i])
            container(c, x, 8.05, 2 * H, nm)
        for x, y, z, nm in ((4.7, 6.7, 0, 'Java'), (4.7, 6.7, H, 'Tauri'), (7.48, 6.7, 0, 'Docker'), (10.26, 6.7, 0, 'Rust'), (10.26, 6.7, H, 'Fabric')):
            container(c, x, y, z, nm)
        for i, (lo_, hi) in enumerate(((' ', 'TypeScript'), ('', 'Hydrogen'), ('  ', 'WebGL2'))):
            x = 3.55 + i * 2.74
            container(c, x, 2.42, .02, lo_)
            container(c, x, 2.42, .02 + H, hi)
        for i, nm in enumerate(('Rust', 'Python', 'SQL')):
            container(c, 3.55 + i * 2.74, 1.28, .02, nm)
    c.done(.006, 1)

    # ship
    p = Build('ship')
    x0, x1, y0, y1, deck = (.7, 12.9, .62, 3.08, .0) if not narrow else (.25, 8.35, .35, 1.65, .0)
    mid, hw = (y0 + y1) / 2, (y1 - y0) / 2
    bow = 1.7 if not narrow else 1.0
    def hull(z, grow): k = 14; side = lambda s: [(x0 + bow * i / k - grow, mid + s * hw * sin(pi / 2 * i / k))
                                                 for i in range(k + 1)]; return side(-1) + [(x1 - .25, y0), (x1, y0 + .35), (x1, y1 - .35), (x1 - .25, y1)] + side(1)[:0:-1]
    if narrow:
        h0 = hull
        hull = lambda z, grow: [(x0 + x1 - a, b_) for a, b_ in h0(z, grow)][::-1]
    p.shape([hull(0, 0)], -1.1, -.62, red, 'xy')
    p.shape([hull(0, .0)], -.62, -.02, paint('#1f3a5f', .4, coat=.4), 'xy')
    p.shape([hull(0, .02)], -.1, -.02, white, 'xy')
    p.shape([hull(0, -.06)], -.02, .02, paint('#7f4a34', .8), 'xy')
    text('PÉREZ LINES', .42 if not narrow else .34, .01, white, Matrix.Translation(((6.3, y0 - .012, -.52) if not narrow else (3.9, y0 - .012, -.5))))
    bx = x1 - 1.35 if not narrow else 1.45
    p.box(bx, mid, .02, 1.5, hw * 1.7, .95, white)
    p.box(bx + .05, mid, .97, 1.3, hw * 1.55, .8, white)
    p.box(bx, mid, 1.77, 1.1, hw * 1.9, .62, white)
    p.box(bx, mid, 2.39, 1.25, hw * 2.0, .07, red)
    lit = mat('ship window', '#ffd58a' if night else '#33475c', .15, vary=0, emit='#ffb74f', power=6 if night else .08, coat=1)
    for i in range(4):
        p.box(bx - .54 + .15 + i * .26, mid - hw * .95 - .005, 1.95, .19, .02, .3, lit)
        p.box(bx + .556, mid - hw * .7 + i * hw * .47, 1.95, .02, hw * .36, .3, lit)
    for z in (.32, 1.2):
        for i in range(3):
            p.cyl(bx - .4 + i * .4, mid - hw * (.85 if z < 1 else .775) + .002, z + .12, .085, .02, lit, 14, rx=pi / 2)
            p.cyl(bx + (.75 if z < 1 else .7) - .012, mid - hw * .5 + i * hw * .5, z + .12, .085, .02, lit, 14, ry=pi / 2)
    p.cyl(bx - .2, mid + .2, 2.46, .2, .62, paint('#1f3a5f', .4), 18, .17)
    p.cyl(bx - .2, mid + .2, 2.72, .195, .14, yel, 18, .185)
    p.tube([(bx + .35, mid - .3, 2.46), (bx + .35, mid - .3, 3.35)], .02, iron, 6)
    p.box(bx + .35, mid - .3, 3.1, .5, .04, .06, white)
    p.ball(bx + .35, mid - .3, 3.36, .04, mat('mast light', '#ff5a4a', emit='#ff4a3a', power=30 if night else 2, vary=0), n=8)
    ra, rb = (x0 + bow, bx - .8) if not narrow else (bx + .9, x1 - bow)
    for i in range(16):
        t = i / 15
        x = ra + .1 + t * (rb - ra - .2)
        p.tube([(x, y0 + .05, .02), (x, y0 + .05, .3)], .01, white, 5)
    p.tube([(ra, y0 + .05, .3), (rb, y0 + .05, .3)], .01, white, 5)
    p.box(x0 + bow * .9 if not narrow else x1 - bow * .7, mid, .02, .3, .5, .2, iron)
    p.done(.01, 1)
    for x, yy in ((x0 + bow + .1, q0 + .5), (x1 - .3, q0 + .5)):
        d.tube([(x, y1, .05), (x + (.6 if x < 5 else .35), (y1 + yy) / 2, -.1), ((1.2 if x < 5 else 12.9)
               if not narrow else (.6 if x < 5 else 8.0), yy, .2)], .022, paint('#d8c49a', .9), 6)

    # crane: yellow, with its arm over the ship
    k = Build('crane')
    steel = yel
    if not narrow:
        lx, ly, top = (cx - 2.75, cx - .55), (q0 + .45, q0 + 2.0), 5.9
        [k.box(x, y, 0, .24, .24, top, steel, top=.8) for x in lx for y in ly]
        [k.box(x, sum(ly) / 2, 0, .4, ly[1] - ly[0] + .7, .28, iron) for x in lx]
        for z in (2.6, top - .25):
            [k.box(sum(lx) / 2, y, z, lx[1] - lx[0], .18, .22, steel) for y in ly]
            [k.box(x, sum(ly) / 2, z, .18, ly[1] - ly[0], .22, steel) for x in lx]
        [k.tube([(x, ly[0], 2.8), (x, ly[1], top - .2)], .05, steel, 8) for x in lx]
        a0, a1 = -.35, ly[1] + 1.0
        for x in (cx - 1.28, cx - .72):
            k.box(x, (a0 + a1) / 2, top, .13, a1 - a0, .26, steel)
            k.box(x, (a0 + a1) / 2, top + .62, .07, (a1 - a0) * .9, .07, steel)
            [k.tube([(x, a0 + .3 + i * .62, top + .26), (x, a0 + .61 + i * .62, top + .64), (x, a0 + .92 + i * .62, top + .26)], .024, steel, 5)
             for i in range(int((a1 - a0 - .6) / .62))]
        for y in ly:
            k.box(sum(lx) / 2, y, top - .06, lx[1] - lx[0] + .24, .2, .24, steel)
        k.box(cx - 1.0, cy - 1.3, top - .16, .86, .7, .18, iron)
        k.box(cx - 1.0, cy - .55, top - .62, .5, .46, .5, white)
        k.box(cx - 1.0, cy - .79, top - .52, .42, .02, .3, lit)
        k.box(sum(lx) / 2 - .45, ly[1] - .1, top + .2, .9, 1.0, .62, white)
        k.box(sum(lx) / 2 - .45, ly[1] - .1, top + .82, 1.0, 1.1, .07, red)
        hx, hy = cx - 1.0, cy - 1.3
    else:
        hx, hy = 0, 0
    k.done(.012, 1)

    # people and vehicles
    v = Build('people')
    if not narrow:
        worker(v, 4.95, 4.45, 0, pi / 2 + .5, ((-.3 + .1 * beat(), .1, 1.6), (.34 + .1 * beat(), .1, 1.5)))
        worker(v, 11.95, 6.1, 0, -pi / 2, ((-.18, .4, .95), (.2, .4, 1.0)), '#e8832a', .1)
        M = worker(v, 12.75, 6.1, 0, pi / 2, ((-.3, .05, .62), (.2, .36, 1.05)))
        worker(v, 10.4, 1.35, .02, pi + .4, ((-.3, .05, .62), (.36, .12, 1.52)))
        fx, fy, ft = 12.5, 4.2, pi + .08
        T = Matrix.Translation((fx, fy, 0)) @ Matrix.Rotation(ft, 4, 'Z')
        bx_ = lambda a, mm: v.shape([rrect(a[0], a[4], a[1], a[5], .05, n=3)], a[2], a[3], mm, 'xz', T)
        bx_((-.75, .55, -.36, .36, .22, .72), yel)
        bx_((-.85, -.55, -.34, .34, .3, .95), iron)
        [bx_((u, u + .06, e, e + .06, .7, 1.75), iron) for u in (-.5, .42) for e in (-.34, .28)]
        bx_((-.55, .52, -.38, .38, 1.74, 1.82), yel)
        [bx_((.62, .7, e, e + .08, .1, 2.0), iron) for e in (-.3, .22)]
        [bx_((.68, 1.5, e, e + .1, .16, .21), iron) for e in (-.26, .16)]
        [v.cyl(*(T @ Vector((u, e, .22))), .22, .16, paint('#17191d', .9), 18, rx=-pi / 2, rz=ft) for u in (-.5, .35) for e in (-.42, .26)]
        figure(v, *(T @ Vector((-.1, 0, .2))), ft - pi / 2, '#e8832a', '#2b3a55', '#4a3222', arms=((-.12, .36, .95), (.12, .36, .95)), sit=True, hat='#f0b429')
        for z in range(2):
            bx_((.72, 1.42, -.32, .32, .22 + z * .4, .6 + z * .4), wood('#c39a68'))
    else:
        worker(v, 6.95, 2.8, 0, pi - .5, ((-.3 + .1 * beat(), .1, 1.6), (.34 + .1 * beat(), .1, 1.5)))
        worker(v, 7.75, 2.85, 0, pi / 2, ((-.18, .4, .95), (.2, .4, 1.0)))
    v.done(.006, 1)
    # lighthouse at the end of the quay, lamps, boat, gulls, snow
    o = Build('port')
    gx, gy = 12.85, 8.05
    if not narrow:
        lighthouse(o, gx, gy, conc, red, white, iron, night)
    for x, y in (((6.55, 5.6), (13.2, 5.9)) if not narrow else ()):
        o.cyl(x, y, 0, .09, .16, iron, 12)
        o.cyl(x, y, 0, .036, 3.0, iron, 8)
        o.tube([(x, y, 2.98), (x + .25, y - .12, 3.06), (x + .42, y - .2, 3.02)], .026, iron, 6)
        o.box(x + .46, y - .22, 2.95, .3, .15, .06, iron, -.45)
        o.box(x + .46, y - .22, 2.925, .24, .11, .025, mat('quay lamp', '#fff0d2', emit='#ffcb85', power=30 if night else .8, vary=0), -.45)
        night and lamp(x + .5, y - .25, 2.75, '#ffb765', 85, .12)
    o.done(.008, 2)
    sw = Build('snow')
    for x, y, z, q_ in ([(.4, 6.4, 0, .34), (.3, 7.2, 0, .3), (2.6, 6.6, 0, .3), (12.7, 6.7, 0, .42), (12.1, 7.0, 0, .26),
                        (13.2, 7.2, 0, .3)] if not narrow else [(7.9, 5.6, 0, .36), (7.4, 5.3, 0, .24)]):
        sw.ball(x, y, z - .01, q_, snow, 1.35, .95, .24, 12)
    sw.done(0, melt=.05)
    lights(night, X, Y)
    d.done(.01, 2)
    return dict(load=[(hx, hy, hang + H)], light=[(gx, gy, 3.08)], funnel=[(bx - .2, mid + .2, 3.1)], quay=[(0, q0, 0)], mast=[(bx + .35, mid - .3, 3.36)])


def lights(night, X, Y):
    if night:
        sky('#1b3266', .42, '#0b1428')
        sun(-110, 42, '#8fb4ff', 1.15, 6)
        sun(40, 30, '#6f8fd6', .5, 25)
        lamp(X * .45, 4.4, 6.5, '#ffd6a3', 420, 4, 'AREA', aim=(X * .42, 5.0, 0))
        lamp(X * .4, -1.5, 3.6, '#ffc98a', 200, 3, 'AREA', aim=(X * .42, 2.0, .6))
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.7, 2.2)


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out, *more = sys.argv[sys.argv.index('--') + 1:]
    part, narrow = (more + ['all'])[0], 'narrow' in more
    A = build(mode == 'night', part, narrow)
    w = (1692 if not narrow else 1000) * float(k)
    if narrow:
        camera((4.25, 3.6, 1.55), 11.9, 30, 45)
        hh = 1.04
    else:
        camera((6.8, 4.4, 1.85), 16.6, 30, 45)
        hh = .9
    picture(out, int(w), int(w * hh), int(samples), .45 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A or None)
