"""Core Code 101: the day of the photos for a clothing brand from Reykjavik, and the shop in the phone."""
from props import *

X, Y = 7.4, 6.4


def build(night=False):
    r = random.Random(8)
    slab = mat('slab', '#a9adb3', .55, vary=.05, vscale=1.1, bump=.12, bscale=18, coat=.12)
    dark, black, white, iron, gold = paint(
        '#1b1d22', .45), mat(
        'ink cloth', '#17181c', .9, vary=.03, bump=.12, bscale=60), paint(
            '#f2f1ee', .6), paint(
                '#24272d', .4, metal=.6), paint(
                    '#d9a63f', .28, metal=.95)
    g = Build('floor')
    g.box(X / 2, Y / 2, -.3, X, Y, .3, slab)
    g.box(X / 2, Y / 2, -.5, X - .1, Y - .1, .2, dark)
    g.done(.03)
    j = Build('joints')
    [j.box(X * i / 4, Y / 2, -.004, .014, Y - .06, .006, paint('#7d8188', .8)) for i in (1, 2, 3)]
    [j.box(X / 2, Y * i / 3, -.004, X - .06, .014, .006, paint('#7d8188', .8)) for i in (1, 2)]
    j.done(0)
    cliff((((0, 0), (X, 0)), ((X, 0), (X, Y))), -.42, r, (.45, 1.6), .3, 3, .35)

    # paper sweep
    p = Build('sweep')
    paper = mat('sweep', '#e8e3d8', .85, vary=.012)
    x0, x1 = 1.9, 4.6
    prof = [(2.35, .012), (4.3, .014)] + [(4.3 + .9 * sin(a), .014 + .9 * (1 - cos(a))) for a in [i * pi / 24 for i in range(1, 13)]] + [(5.2, 3.45)]
    p.add([(x, y, z) for y, z in prof for x in (x0, x1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], paper)
    p.done(0, angle=60)
    h = Build('stands')
    h.cyl(x0 - .25, 5.2, 3.5, .075, x1 - x0 + .5, paper, 16, ry=pi / 2)
    h.cyl(x0 - .4, 5.2, 3.5, .03, x1 - x0 + .8, iron, 10, ry=pi / 2)
    for x in (x0 - .32, x1 + .32):
        h.tube([(x, 5.2, .3), (x, 5.2, 3.52)], .028, iron, 8)
        [h.tube([(x, 5.2, .55), (x + .42 * cos(a), 5.2 + .42 * sin(a), .02)], .018, iron, 6) for a in (.5, 2.6, 4.7)]
    # soft boxes
    glow = mat('soft light', '#ffffff', .5, vary=0, emit='#fff6e8', power=9 if night else 2.4)

    def soft(x, y, z, aim, w, hh, pw):
        d = (Vector(aim) - Vector((x, y, z))).normalized()
        T = Matrix.Translation((x, y, z)) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        a, c = w / 2, hh / 2
        V = [(-a, 0, -c), (a, 0, -c), (a, 0, c), (-a, 0, c), (-.1, -.42, -.1), (.1, -.42, -.1), (.1, -.42, .1), (-.1, -.42, .1)]
        h.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], dark, T)
        h.add([(-a + .03, .005, -c + .03), (a - .03, .005, -c + .03), (a - .03, .005, c - .03), (-a + .03, .005, c - .03)], [(3, 2, 1, 0)], glow, T)
        h.shape([rrect(-a - .02, -c - .02, a + .02, c + .02, .02), rrect(-a + .03, -c + .03, a - .03, c - .03, .01)], -.03, .02, dark, 'xz', T)
        q = T @ Vector((0, -.45, 0))
        h.cyl(*(T @ Vector((0, -.7, 0))), .1, .3, iron, 14, rx=-pi / 2, rz=atan2(d.y, d.x) - pi / 2)
        h.tube([(q.x, q.y, .28), tuple(q)], .026, iron, 8)
        [h.tube([(q.x, q.y, .5), (q.x + .4 * cos(b), q.y + .4 * sin(b), .02)], .017, iron, 6) for b in (.3, 2.4, 4.5)]
        lamp(*(T @ Vector((0, .08, 0))), '#fff2df', pw, w, 'AREA', aim=aim)
    soft(1.25, 2.75, 2.35, (3.0, 4.2, .9), 1.0, 1.25, 120 if night else 45)
    soft(5.0, 4.45, 3.05, (3.3, 4.2, .8), .95, .95, 85 if night else 30)
    h.done(.006, 1)

    # models, photographer
    m = Build('people')
    grey, blk = '#8f949b', '#1d1f24'
    M = figure(m, 2.85, 4.05, .014, pi + .45, blk, '#2b2e35', '#2b211c', arms=((-.2, .2, .66), (.2, .2, .66)), step=.07, hood=True, shoes='#f2f1ee', logo='#f2f1ee')
    m.cyl(3.72, 4.3, .014, .33, .56, white, 32)
    figure(m, 3.72, 4.32, .1, pi + .15, grey, '#1d1f24', '#d9b26a', arms=((-.22, .32, .78), (.2, .34, .8)), sit=True, long=True, shoes='#f2f1ee', logo='#1d1f24')
    M = figure(m, 3.55, 1.55, 0, .12, '#efe8da', '#39465c', '#5b3a24', arms=((-.13, .33, 1.26), (.13, .33, 1.28)), step=.14, beard=True, shoes='#7a4a2a')
    m.shape([rrect(-.13, 1.25, .13, 1.43, .03)], .22, .34, dark, 'xz', M)
    m.shape([rrect(-.05, 1.42, .05, 1.48, .015)], .23, .33, dark, 'xz', M)
    m.cyl(*(M @ Vector((0, .34, 1.34))), .075, .17, iron, 16, rx=-pi / 2, rz=.12)
    m.cyl(*(M @ Vector((0, .505, 1.34))), .062, .012, mat('lens', '#3a6fa8', .05, coat=1, vary=0), 16, rx=-pi / 2, rz=.12)
    M = figure(m, 5.35, 1.25, 0, 1.15, '#1d1f24', '#6b7280', '#1f1a18', skin='#d99f78', arms=((-.2, .4, .96), (.24, .3, 1.12)), long=True, shoes='#f2f1ee')
    m.shape([rrect(-.12, 0, .12, .34, .02)], -.01, .01, white, 'xz', M @ Matrix.Translation((.05, .42, .95)) @ Matrix.Rotation(-.5, 4, 'X'))
    m.done(.006, 1)

    # the rail with the garments, folded ones below
    c = Build('rail')
    y0, y1, rx = .62, 3.55, .78
    c.tube([(rx, y0, 1.98), (rx, y1, 1.98)], .026, iron, 10)
    for y in (y0, y1):
        c.tube([(rx, y, .1), (rx, y, 1.99)], .026, iron, 10)
        c.tube([(rx - .34, y, .12), (rx + .34, y, .12)], .026, iron, 10)
        [c.ball(rx + a, y, .055, .055, dark, n=10) for a in (-.32, .32)]
    c.tube([(rx, y0, .12), (rx, y1, .12)], .02, iron, 8)
    inks = [(blk, blk, blk), (blk, blk, blk), ('#8f949b', '#7f848b', '#7f848b'), ('#8f949b', '#7f848b', '#7f848b'),
            (blk, blk, blk), ('#e9e6df', '#dcd8cf', '#dcd8cf'), ('#c9ccd1', '#b9bcc2', '#b9bcc2'), (blk, blk, blk)]
    for i, k in enumerate(inks):
        T = Matrix.Translation((rx, y0 + .28 + i * .335, .99)) @ Matrix.Rotation(.5, 4, 'Z')
        jumper(c, T, k, 1.22, plain=True, hood=i not in (5, 6), mark='#f2f1ee' if k[0] == blk else '#1d1f24')
        hanger(c, T, 1.22)

    def fold(x, y, z, col, mk): c.ball(0, 0, 0, .5, cloth(col), .56, .44, .13, 18, Matrix.Translation((x, y, z + .06))
                                       ); c.box(x, y, z + .005, .52, .4, .11, cloth(col)); c.box(x, y - .205, z + .035, .09, .012, .045, paint(mk, .6))
    c.box(2.0, 1.35, 0, 1.0, .74, .62, white)
    for i in range(4):
        fold(1.76, 1.35, .62 + i * .115, (blk, '#8f949b', blk, '#8f949b')[i], ('#f2f1ee', blk)[i % 2])
    for i in range(3):
        fold(2.28, 1.35, .62 + i * .115, ('#e9e6df', '#c9ccd1', blk)[i], (blk, blk, '#f2f1ee')[i])
    c.done(.008, 2)

    # boxes ready to go, bags, the case with the laptop
    b = Build('boxes')
    card, tape = paint('#c39a68', .8), paint('#1b1d22', .5)
    for x, y, z, w, d, hh, t in ((6.55, 2.35, 0, .82, .7, .5, .1), (6.5, 2.38, .5, .66, .56, .42, -.12),
                                 (6.62, 3.15, 0, .62, .6, .46, -.08), (6.58, 2.36, .92, .46, .42, .28, .25)):
        b.box(x, y, z, w, d, hh, card, t)
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(t, 4, 'Z')
        b.shape([rrect(-w / 2 - .004, 0, w / 2 + .004, hh + .004, 0)], -.045, .045, tape, 'xz', T)
        text('CORE CODE 101', hh * .2, .004, tape, T @ Matrix.Translation((0, -d / 2 - .004, hh * .62)))
        text('101', hh * .42, .004, tape, T @ Matrix.Translation((w / 2 + .006, .0, hh * .3)) @ Matrix.Rotation(pi / 2, 4, 'Z'))
    for x, y, t, col, ink in ((5.95, .62, .3, '#1b1d22', '#f2f1ee'), (6.5, .72, -.2, '#f2f1ee', '#1b1d22')):
        b.box(x, y, 0, .46, .22, .56, paint(col, .6), t)
        T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(t, 4, 'Z')
        [b.tube([T @ Vector((-.1, s * .1, .54)), T @ Vector((-.09, s * .09, .72)), T @ Vector((.09, s * .09, .72)), T @ Vector((.1, s * .1, .54))], .011, tape, 6) for s in (-1, 1)]
        text('101', .2, .004, paint(ink, .6), T @ Matrix.Translation((0, -.115, .22)))
    b.box(4.62, .85, .05, .9, .56, .6, dark)
    [b.box(4.62 + a, .85, .05, .03, .58, .62, iron) for a in (-.43, .43)]
    b.box(4.62, .85, .65, .92, .58, .03, iron)
    T = Matrix.Translation((4.6, .88, .68)) @ Matrix.Rotation(-.15, 4, 'Z')
    b.shape([rrect(-.27, -.18, .27, .18, .02)], 0, .02, paint('#b9bec6', .3, metal=.8), 'xy', T)
    L = T @ Matrix.Translation((0, .18, .02)) @ Matrix.Rotation(-.25, 4, 'X')
    b.shape([rrect(-.27, 0, .27, .36, .02)], -.012, .012, paint('#b9bec6', .3, metal=.8), 'xz', L)
    b.shape([rrect(-.25, .02, .25, .34, .01)], -.02, -.012, mat('laptop', '#dfe8f2', .3, vary=0, emit='#cfe0f5', power=3 if night else .8), 'xz', L)
    lathe(b, 4.98, .75, .68, [(.04, 0), (.055, .13), (.05, .13)], white, 14)
    b.tube([(1.25, 2.4, .02), (1.6, 1.95, .02), (2.6, 2.1, .02), (3.0, 1.0, .02), (4.2, .7, .02)], .016, dark, 6)
    for x, y in ((3.55, 1.12), (2.85, 3.55)):
        [b.box(x, y, .016, .26, .035, .004, paint('#e2951c', .7), a) for a in (.8, -.77)]
    b.done(.01, 2)

    # 101 in white and gold
    for i, ch in enumerate('101'):
        T = Matrix.Translation((.42, 4.1 + i * .72, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z')
        text(ch, 1.75, .42, gold, T, bevel=.012)
        text(ch, 1.75, .02, paint('#fbfaf6', .35), T @ Matrix.Translation((0, -.225, 0)), bevel=.004)

    # the shop, in a phone as tall as a door
    f = Build('phone')
    a, q, py, hh, tilt = 5.05, 6.85, 5.2, 3.75, .0
    T = Matrix.Translation((0, py, .05))
    case = paint('#2a2d33', .25, metal=.85)
    f.shape([rrect(a, 0, q, hh, .24, n=12)], -.02, .2, case, 'xz', T)
    f.shape([rrect(a + .03, .03, q - .03, hh - .03, .215, n=12)], -.03, 0, mat('glass', '#0b0c0f', .08, coat=1, vary=0), 'xz', T)
    f.shape([rrect(a + .075, .075, q - .075, hh - .075, .175, n=12)], -.034, -.03,
            mat('phone screen', '#f6f6f4', .3, vary=0, emit='#ffffff', power=1.5 if night else .5), 'xz', T)
    f.box((a + q) / 2, py + .1, -.0, 1.2, .5, .06, dark)
    f.box(q + .005, py + .09, 2.3, .02, .08, .5, case)
    f.done(.018, 3)
    if FRAME:
        lamp(3.62, 2.0, 1.55, '#ffffff', 900 if night else 420, .12, 'SPOT', spot_size=radians(75), spot_blend=.9, aim=(3.3, 4.6, 1.1))  # the flash
    if night:
        sky('#1b3266', .36, '#0b1428')
        sun(-110, 42, '#8fb4ff', .8, 6)
        sun(40, 30, '#6f8fd6', .35, 25)
        lamp(6, 3.6, 2.2, '#eef4ff', 26, 1.4, 'AREA', aim=(6, 2, 0))
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.4, 2.2)
    z0, z1, u0, u1 = .125, .05 + hh - .075, a + .075, q - .075
    yy = py - .034
    return dict(screen=[(u0, yy, z1), (u1, yy, z1), (u1, yy, z0), (u0, yy, z0)], flash=[tuple(M @ Vector((0, 0, 0)))], camera=[(3.6, 1.9, 1.42)])


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out = sys.argv[sys.argv.index('--') + 1:][:4]
    A = build(mode == 'night')
    w = 1000 * float(k)
    camera((3.7, 3.2, .55), 10.6, 30, 45)
    picture(out, int(w), int(w * .94), int(samples), .35 if mode == 'day' else .2, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A)
