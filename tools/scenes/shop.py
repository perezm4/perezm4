"""The point of sale: a shop in Iceland with its till, and a receipt that never breaks its chain."""
from props import *

X, Y, HW = 8.6, 6.6, 3.45  # floor and height of the walls
ICELAND = [  # its coast, in degrees
    (-22.7, 63.8), (-22.7, 64.08), (-22, 64.17), (-21.6, 64.35), (-21.95, 64.53), (-22.3, 64.6), (-23.1, 64.8), (-24.05, 64.85), (-23.7, 64.93),
    (-22.7, 65.08), (-21.85, 65.05), (-22.3, 65.28), (-21.95, 65.47), (-22.6, 65.55), (-23.3, 65.5), (-24.5, 65.5), (-23.8, 65.68),
    (-24.1, 65.83), (-23.5, 65.95), (-23.75, 66.1), (-23.2, 66.2), (-22.5, 65.87), (-22.7, 66.2), (-23.1, 66.35), (-22.4, 66.46), (-21.7, 66.2),
    (-21.4, 65.95), (-21.6, 65.7), (-21.15, 65.25), (-20.9, 65.65), (-20.3, 65.62), (-20.4, 66.05), (-20, 66.1), (-19.55, 65.75),
    (-19.35, 66.05), (-18.8, 66.18), (-18.1, 65.7), (-18.05, 66.15), (-17.5, 65.98), (-17.1, 66.2), (-16.6, 66.12), (-16.2, 66.52),
    (-15.6, 66.2), (-14.6, 66.38), (-15.1, 66.0), (-14.8, 65.75), (-13.7, 65.5), (-13.5, 65.08), (-14, 64.85), (-14.6, 64.4), (-15.1, 64.25),
    (-16, 64.1), (-16.8, 63.85), (-17.8, 63.72), (-18.7, 63.45), (-19.1, 63.4), (-20, 63.55), (-20.7, 63.78), (-21.3, 63.87), (-22, 63.83)
]


def build(night=False):
    r = random.Random(4)
    W = lambda c, **k: paint(c, .85, vary=.03, **k)
    oak, oak2, dark, white, iron, snow = wood('#b5834f'), wood('#8f6238'), paint(
        '#262b33', .45), paint(
        '#f2ede3', .6), paint(
            '#23272e', .45, metal=.4), mat(
                'snow', '#eef4fb', .75, vary=.015, sss=.15, bump=.16, bscale=9)
    stone, stone2 = mat('pavers', '#8a8f98', .85, vary=.05, island=.12, bump=.25), mat('underlay', '#5a5048', .95, vary=.1)
    glass = mat('window glass', '#dfeefc', .03, vary=0, glass=1.)
    off = mat('screen off', '#0e1116', .15, vary=0, coat=1)
    glow = mat('screen', '#f4f6f8', .2, vary=0, emit='#eaf1ff', power=2.2 if night else .55)

    # ground: floor boards, pavement with snow, and the cut below
    g = Build('ground')
    g.box(X / 2, Y / 2, -.42, X, Y, .36, mat('slab', '#c9c4ba', .9, bump=.2))
    g.box(X / 2 + .7, Y / 2 - .7, -.62, X + 1.4, Y + 1.4, .24, stone2)
    g.done(.03)
    f = Build('boards')
    n = 22
    for i in range(n):
        w = Y / n
        y = (i + .5) * w
        x = 0.
        while x < X:
            l = min(r.uniform(1.4, 3.2), X - x)
            f.box(x + l / 2, y, -.07, l - .012, w - .012, .07, wood('#c08d57'))
            x += l
    f.done(.008, 1)
    pv = Build('pavers')
    for i in range(24):
        for j in range(18):
            x, y = (i + .5) * .42, -1.4 + (j + .5) * .42 + (0 if i % 2 else .0)
            if x < X + 1.4 and y < Y and (x > X or y < 0):
                pv.box(min(x, X + 1.4 - .2), y, -.4, .4, .4, .24 + r.uniform(-.008, .008), stone)
    pv.done(.015, 2)
    sill = Build('sill')
    sill.box(X + .05, Y / 2, -.2, .1, Y + .1, .26, iron)
    sill.box(X / 2, -.05, -.2, X + .1, .1, .26, iron)
    sill.done(.015)
    sn = Build('snow')
    for i in range(120):
        t = r.random()
        x, y = (X + 1.28 + r.uniform(-.06, .06), -1.35 + t * (Y + 1.3)) if i % 2 else (t * (X + 1.3), -1.28 + r.uniform(-.06, .06))
        if 3.6 < x < 4.75 and y < -1:
            continue
        sn.ball(x, y, -.17, r.uniform(.09, .24), snow, 1.4, 1.2, .75, 12)
    for x, y, q in ((X + 1.0, 6.2, .5), (.35, -1.0, .42), (X + 1.02, -.95, .46), (X + .75, 6.35, .35), (.8, -1.15, .3), (X + .6, -1.15, .32)):
        sn.ball(x, y, -.2, q, snow, 1.2, 1.1, .8, 18)
    sn.done(0, melt=.045)
    cliff((((0, -1.4), (X + 1.4, -1.4)), ((X + 1.4, -1.4), (X + 1.4, Y))), -.5, r, (.55, 1.9), .3, 3)

    # walls
    w = Build('walls')
    wall, low = W('#ece3d3'), W('#2f5f56')
    win, door = (.7, 3.45, 1.0, 2.95), (4.15, 5.35, 0, 2.55)
    w.shape([[(-.25, 0), (X, 0), (X, HW), (-.25, HW)], [(win[0], win[2]), (win[1], win[2]), (win[1], win[3]), (win[0], win[3])],
            [(door[0], .02), (door[1], .02), (door[1], door[3]), (door[0], door[3])]], Y, Y + .25, wall)
    w.shape([[(0, 0), (Y, 0), (Y, HW), (0, HW)]], -.25, 0, wall, 'yz')
    w.done(.02)
    p = Build('panelling')
    for i in range(int(Y / .3)):
        p.box(.02, (i + .5) * .3, 0, .05, .285, .98, low)
    for i in range(int(X / .3)):
        x = (i + .5) * .3
        if not door[0] - .1 < x < door[1] + .1:
            p.box(x, Y - .02, 0, .285, .05, .98, low)
    p.box(.045, Y / 2, .96, .1, Y, .06, white)
    for a, q in ((0, door[0]), (door[1], X)):
        p.box((a + q) / 2, Y - .045, .96, q - a, .1, .06, white)
    p.box(-.125, Y / 2 + .12, HW, .34, Y + .3, .08, white)
    p.box(X / 2 - .1, Y + .125, HW, X + .34, .34, .08, white)
    p.done(.012)

    # window on a snowy street, and the door
    v = Build('window')
    a, q, c, d = win
    cx = (a + q) / 2
    for x in (a, cx, q):
        v.box(x, Y + .06, c, .09, .16, d - c, white)
    for z in (c - .04, c + (d - c) * .68, d - .04):
        v.box(cx, Y + .06, z, q - a + .1, .16, .08, white)
    v.box(cx, Y - .1, c - .1, q - a + .3, .36, .07, white)
    a, q, _, d = door
    dx = (a + q) / 2
    for x in (a + .06, q - .06):
        v.box(x, Y + .08, 0, .13, .16, d, oak2)
    v.box(dx, Y + .08, d - .13, q - a, .16, .14, oak2)
    v.box(dx, Y + .08, 0, q - a, .14, .42, oak2)
    v.box(dx, Y + .08, 1.1, q - a, .12, .09, oak2)
    v.cyl(a + .24, Y - .06, .95, .022, .5, paint('#d8a441', .3, metal=1), 8)
    v.done(.015)
    back = Build('street')
    back.box(.6, Y + 2.7, -1.5, 7.4, .05, 2.5, mat('street sky', '#9fc4ea' if not night else '#132346',
             1, vary=0, emit='#a9cdf2' if not night else '#1d3a72', power=.9 if not night else .8))
    back.box(1.2, Y + 1.5, -.5, 6.6, 2.4, .12, snow)
    for i, col in enumerate(('#c93d34', '#e2951c', '#2a5cb8', '#148a7c', '#c93d34')):
        x = -1.5 + i * 1.22
        m = mat('iron2 ' + col, col, .55, ribs=.12)
        back.box(x, Y + 2.1, -.4, 1.05, .7, 1.0 + (i % 2) * .16, m)
        back.shape([[(x - .58, .56 + (i % 2) * .16), (x + .58, .56 + (i % 2) * .16), (x, 1.05 + (i % 2) * .16)]], Y + 1.72, Y + 2.48, snow)
        for k in (-.26, .26):
            back.box(x + k * .9, Y + 1.74, .02, .24, .04, .34, mat('far window', '#ffb95a' if night else '#33465c', .3, vary=0, emit='#ffab45', power=3 if night else .05))
    back.done(.01, 1)

    # on the left wall: a rail of jumpers over folded ones, the map of Iceland, shelves
    s = Build('left wall')
    T = lambda y, z, x=.42: Matrix.Translation((x, y, z)) @ Matrix.Rotation(pi / 2, 4, 'Z')
    s.tube([(.42, .35, 2.62), (.42, 3.35, 2.62)], .022, iron, 8)
    for y in (.4, 1.85, 3.3):
        s.tube([(0, y, 2.62), (.42, y, 2.62)], .02, iron, 8)
        s.cyl(.0, y, 2.62, .06, .03, iron, 12, ry=pi / 2)
    for i in range(6):
        y = .72 + i * .47
        k = KNIT[i % 7]
        jumper(s, T(y, 1.62, .42) @ Matrix.Rotation(.5, 4, 'Z'), k, 1.2)
        hanger(s, T(y, 1.62, .42) @ Matrix.Rotation(.5, 4, 'Z'), 1.2)
    s.box(.32, 1.85, 0, .62, 3.1, .06, oak)
    s.box(.32, 1.85, .5, .62, 3.1, .05, oak)
    s.box(.32, 1.85, 1.0, .66, 3.2, .06, oak)
    for y in (.32, 1.35, 2.38, 3.38):
        s.box(.32, y, 0, .6, .05, 1.0, oak)
    for lvl, z in enumerate((.06, .55)):
        for i in range(6):
            y = .58 + i * .515 + (.0 if i % 2 else .03)
            for h in range(r.choice([2, 3, 3])):
                jumper_stack(s, .36, y, z + h * .108, KNIT[(i * 2 + lvl * 3 + h) % 7])
    for i in range(5):
        jumper_stack(s, .32, .6 + i * .6, 1.06, KNIT[(i + 2) % 7]) if i % 2 else mug(s, .35, .6 + i * .6, 1.06, r.choice(BOOKS), 1.25)
    s.box(.02, 4.65, 1.72, .05, 1.9, 1.32, oak2)
    s.box(.04, 4.65, 1.79, .05, 1.76, 1.18, W('#a9cbd8'))
    s.shape([[(4.65 + (lon + 19) * .148, 2.38 + (lat - 65) * .345) for lon, lat in ICELAND]], .06, .1, W('#f3ead7'), 'yz')
    s.shape([[(4.65 + (-16.8 + 19) * .148 + .13 * cos(a), 2.38 - .19 + .075 * sin(a)) for a in [i * pi / 7 for i in range(14)]]], .1, .115, white, 'yz')
    s.ball(.13, 4.65 + (-21.9 + 19) * .148, 2.38 + (64.14 - 65) * .345, .035, paint('#d9402f', .4), n=12)
    s.box(.3, 4.65, 0, .56, 1.7, .78, oak)
    s.box(.3, 4.65, .78, .6, 1.76, .05, oak2)
    for k in range(3):
        s.box(.59, 4.1 + k * .55, .1, .02, .5, .3, oak2)
        s.box(.59, 4.1 + k * .55, .45, .02, .5, .28, oak2)
        s.ball(.61, 4.1 + k * .55, .27, .022, iron, n=8)
        s.ball(.61, 4.1 + k * .55, .6, .022, iron, n=8)
    for k in range(4):
        puffin(s, .33, 4.05 + k * .33, .83, [.78, .95, .7, .85][k], -pi / 2 + r.uniform(-.3, .3))
    for k in range(3):
        jar(s, .3, 5.38 + (k - 1) * .16, .83, ('#c65a3a', '#d99a2b', '#6d8a3d')[k], k=1.1)
    shelf(s, .28, 6.0, .52, 1.05, 3.05, 6, oak, r, 'y')
    s.done(.01, 2)

    # on the right wall: books, jars and mugs
    q = Build('right wall')
    shelf(q, 7.05, Y - .26, 2.7, .48, 2.95, 6, oak, r, 'x')
    q.done(.008, 1)

    # a table in the middle
    m = Build('table')
    tx, ty = 2.35, 4.25
    m.cyl(tx, ty, 0, 1.42, .02, cloth('#b9473a'), 48)
    m.cyl(tx, ty, .02, 1.28, .008, cloth('#e7dcc6'), 48)
    m.cyl(tx, ty, .028, 1.18, .008, cloth('#24507f'), 48)
    m.box(tx, ty, .7, 1.75, 1.15, .07, oak)
    for a in (-.76, .76):
        for d in (-.46, .46):
            m.box(tx + a, ty + d, .02, .08, .08, .7, oak2)
    for i in range(3):
        for h in range(4 - i % 2):
            folded(m, tx - .55 + i * .54, ty - .3, .77 + h * .11, KNIT[(i * 3 + h) % 7])
    for i in range(5):
        mug(m, tx - .62 + i * .2, ty + .14 + (i % 2) * .13, .77, ('#24507f', '#a5352f', '#efe8da', '#2c6b55', '#d99a2b')[i], 1.2)
    puffin(m, tx + .52, ty + .28, .77, 1.35, pi - .5)
    puffin(m, tx + .2, ty + .38, .77, .8, pi - .2)
    m.done(.01, 2)

    # the counter and the till
    k = Build('counter')
    a, q, c, d = 4.62, 5.52, .85, 4.35
    cx, cy = (a + q) / 2, (c + d) / 2
    k.box(cx, cy, 0, q - a - .1, d - c - .08, .98, oak)
    k.box(cx, cy, .98, q - a + .06, d - c + .06, .09, dark)
    for i in range(11):
        k.box(a + .1 + i * .077, c + .02, .06, .05, .05, .9, oak2)
    for i in range(3):
        k.box(q - .04, 1.45 + i * 1.12, .08, .03, 1.02, .84, oak2)
        k.box(q - .03, 1.45 + i * 1.12, .14, .04, .9, .34, dark if i == 1 else oak)
        k.box(q - .03, 1.45 + i * 1.12, .54, .04, .9, .32, oak)
    for i in range(3):
        k.tube([(q + .02, 1.25 + i * 1.12, .75), (q + .05, 1.45 + i * 1.12, .75), (q + .02, 1.65 + i * 1.12, .75)], .014, iron, 6)
    sy, sz, tilt, sw, sh = 2.95, 1.42, .26, 2.05, 1.26  # the screen looks at +X
    M = Matrix.Translation((5.18, sy, sz)) @ Matrix.Rotation(-tilt, 4, 'Y')
    at = lambda u, v, o=0.: tuple(M @ Vector((o, u, v)))
    k.box(5.06, sy, 1.07, .5, .66, .05, off)
    k.tube([(4.98, sy, 1.1), (4.96, sy, 1.55), at(0, .5, -.06)], .07, off, 12)
    k.shape([rrect(-sw / 2 - .05, -.05, sw / 2 + .05, sh + .05, .07)], -.09, 0, off, 'yz', M)
    k.shape([rrect(-sw / 2, 0, sw / 2, sh, .03)], 0, .006, glow, 'yz', M)
    # card reader, printer, scanner, tray of coins
    R = Matrix.Translation((5.2, 1.62, 1.07)) @ Matrix.Rotation(-.35, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'Z')
    k.shape([rrect(-.13, 0, .13, .46, .04)], 0, .09, paint('#31363f', .4), 'xy', R @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Translation((0, -.23, .08)))
    k.shape([rrect(-.095, .26, .095, .42, .02)], .09, .096, mat('reader', '#cfe6ff', emit='#bcdcff', power=2.4 if night else .5, vary=0),
            'xy', R @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Translation((0, -.23, .08)))
    for i in range(12):
        k.shape([rrect(-.09 + (i % 3) * .066, .04 + (i // 3) * .05, -.045 + (i % 3) * .066, .075 + (i // 3) * .05, .01, n=3)], .09, .102,
                paint(('#e8eaee' if i > 2 else ('#d9473c', '#efc93f', '#3f9b62')[i]), .5), 'xy', R @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Translation((0, -.23, .08)))
    k.box(5.02, 1.1, 1.07, .52, .42, .3, paint('#2b3038', .4))
    k.box(5.02, 1.06, 1.36, .4, .06, .02, off)
    k.box(5.16, 4.08, 1.07, .16, .2, .06, dark)
    k.tube([(5.16, 4.08, 1.12), (5.16, 4.08, 1.3)], .035, dark, 8)
    k.box(5.2, 4.08, 1.28, .3, .11, .1, paint('#e2951c', .5), ry=.25)
    k.done(.012, 2)
    # the receipt: out of the printer, over the counter, across the floor and off the edge
    pts = [(5.0, 1.06, 1.35), (5.0, 1.05, 1.52), (5.0, .98, 1.64), (4.99, .86, 1.66), (4.98, .77, 1.55),
           (4.97, .74, 1.3), (4.96, .75, .9), (4.95, .74, .5), (4.94, .7, .2), (4.92, .6, .06), (4.88, .42, .025)]
    x, y = 4.86, .3
    for i in range(7):
        pts.append((x - .1 * i + .1 * sin(i * .9), y - .06 * i, .03 + .05 * max(0, sin(i * 1.25)) ** 2))
    pts += [(4.2, -.12, .07), (4.16, -.22, -.02), (4.14, -.32, -.12), (4.12, -.5, -.135)] + [(4.1 + .06 * sin(i), -.5 - .13 * i, -.13 + .06 * max(0, sin(i * 1.1 + .4)) ** 2) for i in range(1, 6)] + \
        [(4.12, -1.35, -.12), (4.12, -1.6, -.13), (4.12, -1.78, -.2), (4.12, -1.86, -.42), (4.12, -1.87, -.8), (4.12, -1.86, -1.2), (4.13, -1.88, -1.55), (4.14, -1.95, -1.8), (4.15, -2.06, -1.92)]
    fine = smooth(pts, 8)
    rp = Build('receipt')
    paper = mat('paper', '#fbfaf5', .8, vary=0)
    ink = mat('ink', '#2a2d33', .9, vary=0)
    strip(rp, fine, .42, paper, (1, 0, 0))
    L = 0
    nxt = .1
    k_ = 0
    for a, q in zip(fine, fine[1:]):
        A, Q = Vector(a), Vector(q)
        L += (Q - A).length
        if L < nxt:
            continue
        nxt += .072
        k_ += 1
        d = (Q - A).normalized()
        nrm = Vector((1, 0, 0)).cross(d)
        nrm = nrm if nrm.z > 0 or (abs(nrm.z) < .3 and nrm.y < 0) else -nrm
        u = k_ % 17
        o = A + nrm * .006
        rows = [(-.17, r.uniform(-.06, .03)), (.09, .17)] if u in (3, 4, 5, 6, 7, 8) else [(-.17, -.02), (.05, .17)] if u in (10, 11) else [(-.1, .1)] if u == 1 else [
            (-.17 + j * .055, -.14 + j * .055) for j in range(7)] if u == 9 else [(-.07 + .05 * j, -.04 + .05 * j) for j in range(3)] if u in (13, 14, 15) else []
        t = .014 if u not in (10, 13, 14, 15) else .024
        for x0, x1 in rows:
            v0 = Vector((1, 0, 0))
            rp.add([o + v0 * x0 - d * t, o + v0 * x1 - d * t, o + v0 * x1 + d * t, o + v0 * x0 + d * t], [(0, 1, 2, 3)], ink)
    rp.done(0)

    # lamps on a rail
    l = Build('lamps')
    l.tube([(5.05, 1.2, HW + .02), (5.05, Y + .1, HW + .02)], .018, white, 8)
    l.tube([(2.35, 4.1, HW + .02), (2.35, Y + .1, HW + .02)], .018, white, 8)
    for y in (1.35, 4.35):
        pendant(l, 5.05, y, 2.72, HW, '#e2951c', night, 1.05, 46)
    pendant(l, 2.35, 4.25, 2.55, HW, '#c93d34', night, 1.3, 70)
    l.done(.004, 1)

    # people
    b = Build('people')
    figure(b, 6.42, 2.95, 0, pi / 2, '#2f5f56', '#2b3040', '#5b3a24', arms=((-.2, .52, .98 + .05 * hop()), (.24, .44 + .07 * beat(.5), .86 + .12 * hop(.5))), apron='#e8dfcd')
    figure(b, 3.72, 2.75, 0, -pi / 2, '#c93d34', '#39465c', '#d9b26a', arms=((-.24, .42, .9), (.3, .06, .62)), hat='#24507f', scarf='#efe8da')
    figure(b, 1.35, 2.15, 0, pi / 2 + .25, '#7a56b5', '#2b2f3a', '#2c2320', arms=((-.2, .4, 1.02 + .06 * beat()), (.22, .38, .92 + .06 * beat(.5))))
    ju = .1 * hop() + .06 * hop(.25)
    figure(b, 3.55, 1.7, ju, -pi / 2 + .5, '#e2951c', '#24507f', '#7a4a2a', tall=.66, arms=((-.14, .25, .74), (.14, .25, .74)))
    puffin(b, 3.72, 1.76, .42 + ju, .72, -pi / 2 + .4)
    figure(b, 6.9, -.72, -.16, -pi / 2 - .15, '#24507f', '#2b2f3a', '#37261c', arms=((-.3, .08, .6), (.34, .1, .66)), hat='#c93d34', step=.16)
    bag = paint('#d9b483', .8)
    b.box(6.98, -1.1, .12, .3, .16, .3, bag)
    b.tube([(6.9, -1.1, .42), (6.92, -1.1, .54), (7.04, -1.1, .54), (7.06, -1.1, .42)], .01, bag, 6)
    b.done(.01, 2)

    # outside: lamp post, bicycle, board, tree
    o = Build('outside')
    lx, ly = X + .95, 5.35
    o.cyl(lx, ly, -.16, .12, .22, iron, 12)
    o.cyl(lx, ly, 0, .045, 3.3, iron, 10)
    o.cyl(lx, ly, 3.28, .08, .08, iron, 10, .2)
    o.cyl(lx, ly, 3.36, .14, .36, mat('street lamp', '#fff0d2', emit='#ffcb85', power=24 if night else .7, vary=0), 10, .2)
    o.cyl(lx, ly, 3.72, .26, .17, iron, 10, .04)
    o.cyl(lx, ly, 3.79, .22, .15, snow, 10, .05)
    if night:
        lamp(lx, ly - .1, 3.2, '#ffb765', 130, .15)
    bx, by = X + .72, 3.1
    red = paint('#c93d34', .35, coat=.6)
    for y in (by - .52, by + .52):
        o.tube([(bx, y + .33 * cos(t), .19 + .33 * sin(t)) for t in [i * pi / 14 for i in range(28)]], .022, paint('#17191d', .8), 6, True)
        [o.tube([(bx, y, .19), (bx, y + .32 * cos(t), .19 + .32 * sin(t))], .005, iron, 4) for t in [i * pi / 5 for i in range(10)]]
    for a, q in (((by - .52, .19), (by - .1, .2)), ((by - .1, .2), (by + .34, .62)), ((by - .52, .19), (by - .2, .64)),
                 ((by - .1, .2), (by - .23, .74)), ((by - .2, .64), (by + .33, .66)), ((by + .52, .19), (by + .31, .82))):
        o.tube([(bx, *a), (bx, *q)], .024, red, 8)
    o.box(bx, by - .25, .74, .12, .28, .06, paint('#4a3222', .6))
    o.tube([(bx - .22, by + .2, .86), (bx, by + .32, .84), (bx + .22, by + .2, .86)], .018, iron, 6)
    o.box(bx, by + .5, .56, .34, .26, .22, wood('#a97c4a'))
    o.ball(bx, by + .5, .8, .14, snow, 1.15, .9, .45, 14)
    o.ball(bx, by - .25, .81, .09, snow, .7, 1.4, .4, 12)
    ax, ay = X + .72, .95
    for sg in (-1, 1):
        o.box(ax + sg * .13, ay, -.16, .05, .62, .92, wood('#a97c4a'), ry=-sg * .16)
    o.box(ax + .158, ay, -.05, .02, .52, .68, paint('#1f2329', .8), ry=-.16)
    o.done(.01, 2)
    lines = Build('chalk')
    for i, (w0, z0) in enumerate(((.34, .5), (.26, .38), (.38, .22), (.3, .13))):
        lines.box(ax + .262 - z0 * .164 - .06 + .012, ay, z0, .012, w0, .05 if i < 2 else .025, paint(('#f3eee4', '#f3eee4', '#e2951c', '#e2951c')[i], .9), ry=-.16)
    lines.done(0)
    t, ts = Build('tree'), Build('tree snow')
    px, py = 1.0, -.72
    t.cyl(px, py, -.16, .22, .34, wood('#8f6238'), 12, .27)
    PP = dict(bark=oak2, pine=mat('pine', '#1f5040', .85, vary=.12, vscale=5, island=.12), snow=snow)
    for i in range(5):
        z = .3 + i * .26
        q = .52 * (1 - i / 5.7)
        t.cyl(px, py, z, q, .46, PP['pine'], 12, q * .12, rz=i)
        ts.cyl(px, py, z + .12, q * .76, .34, snow, 12, q * .06, rz=i + .4)
    for i in range(26):
        a = i * 2.4
        z = .36 + i * .047
        q = .5 * (1 - (z - .3) / 1.5) + .02
        c = ('#ffcf7a', '#ff7a5c', '#7fd6ff', '#9be27a')[i % 4]
        t.ball(px + q * cos(a), py + q * sin(a), z + .06, .028, mat('fairy ' + c, c, emit=c, power=20 if night else .9, vary=0), n=8)
    t.done(.01, 1)
    ts.done(.03, 2)

    # the sign on the roof
    sign('BÚÐIN', 1.15, X / 2 + .1, Y + .1, HW + .13, night)
    if night:
        sky('#1b3266', .42, '#0b1428')
        sun(-110, 42, '#8fb4ff', .9, 6)
        sun(40, 30, '#6f8fd6', .3, 25)
        lamp(4.3, 2.8, 6.5, '#ffd6a3', 260, 3.5, 'AREA', aim=(4.0, 3.2, 0))
        lamp(6.1, 2.95, 1.9, '#dbe8ff', 14, .5)
        lamp(4.75, Y + .9, 2.2, '#8db4ff', 20, .5)
    else:
        sky('#b9d3f2', 1.05, '#e3ebf4')
        sun(-20, 47, '#ffe3c0', 3.7, 2.2)
        lamp(4.2, 3.0, 6.5, '#fff0dc', 120, 3.5, 'AREA', aim=(4.0, 3.2, 0))
    return dict(screen=[at(-sw / 2, sh, .008), at(sw / 2, sh, .008), at(sw / 2, 0, .008), at(-sw / 2, 0, .008)], lamp=[(lx, ly, 3.5)], till=[(5.18, sy, 2.9)])


def smooth(P, n):
    """A soft line through the points (Catmull-Rom)."""
    P = [Vector(p) for p in P]
    Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [i / n for i in range(n)]]
    return out + [P[-1]]


def jumper_stack(b, x, y, z, knit):
    """Folded, seen from the front of the shelf that looks at +X."""
    a, c, e = (cloth(q) for q in knit)
    b.ball(0, 0, 0, .5, a, .46, .47, .118, 16, Matrix.Translation((x, y, z + .052)))
    b.box(x, y, z + .004, .42, .43, .095, a)
    for i in range(6):
        b.box(x + .213, y + (i - 2.5) * .066, z + .034, .012, .03, .036, c)
        b.box(x + .213, y + (i - 2.05) * .066, z + .046, .012, .014, .014, e)


def shelf(b, x, y, w, d, h, n, m, r, axis):
    """A bookcase against a wall, filled with a bit of everything."""
    L = w if axis == 'x' else d
    D = d if axis == 'x' else w
    S = lambda u, v: (x + u, y + v) if axis == 'x' else (x + v, y + u)
    sz = lambda u, v: (u, v) if axis == 'x' else (v, u)
    front = -1 if axis == 'x' else 1
    for u in (-L / 2 + .03, L / 2 - .03):
        b.box(*S(u, 0), 0, *sz(.06, D), h, m)
    b.box(*S(0, -front * (D / 2 - .015)), 0, *sz(L, .03), h, m)
    for i in range(n + 1):
        b.box(*S(0, 0), i * (h - .05) / n, *sz(L, D), .05, m)
    for i in range(n):
        z, u, gap = i * (h - .05) / n + .05, -L / 2 + .1, (h - .05) / n - .06
        while u < L / 2 - .22:
            k = r.choice(['books', 'jars', 'mugs', 'puffin', 'box', 'knit'] if axis == 'x' else ['knit', 'knit', 'box', 'books'])
            q = min(r.uniform(.42, .7), L / 2 - .08 - u)
            if k == 'books':
                c = S(u, front * .06)
                books(b, c[0], c[1], z, q, r, axis, gap * .92, D * .6)
            elif k == 'jars':
                for j in range(int(q / .16)):
                    jar(b, *S(u + .08 + j * .16, front * .1), z, r.choice(['#c65a3a', '#d99a2b', '#6d8a3d', '#7b2f45']), k=1.05)
            elif k == 'mugs':
                for j in range(int(q / .18)):
                    mug(b, *S(u + .08 + j * .18, front * .1), z, r.choice(BOOKS), 1.15)
            elif k == 'puffin':
                puffin(b, *S(u + q / 2, front * .05), z, gap * 1.5, pi if axis == 'x' else -pi / 2)
            elif k == 'box':
                b.box(*S(u + q / 2, front * .03), z, *sz(q * .86, D * .7), gap * r.uniform(.5, .85), paint(r.choice(['#c9a676', '#24507f', '#a5352f', '#e6ddca']), .8))
            else:
                for j in range(2):
                    jumper_stack(b, *S(u + q / 2, 0), z + j * .11, KNIT[r.randrange(7)]) if axis == 'y' else folded(b,
                                                                                                                    *S(u + q / 2, front * .02), z + j * .11, KNIT[r.randrange(7)], min(q * .9, .46), .34)
            u += q + .05


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mode, k, samples, out = sys.argv[sys.argv.index('--') + 1:][:4]
    A = build(mode == 'night')
    w = 1200 * float(k)
    camera((4.7, 2.75, .82), 13.7, 30, 45)
    picture(out, int(w), int(w * .93), int(samples), .5 if mode == 'day' else .15, 'AgX - Punchy' if mode == 'day' else 'AgX - Medium High Contrast', anchors=A)
