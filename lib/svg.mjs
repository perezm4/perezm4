// Assembles the animated SVG: raster layers and sprite strips in <image>s, moved by CSS alone (a README shows SVGs as
// images: no scripts, no outside files, no pointer events).
import { encodePNG, quantize } from './png.mjs';
import { Type } from './type.mjs';
import { hash, noise, rnd } from './world.mjs';
import {
  KIND,
  VIEW,
  castShadows,
  hiddenBy,
  lightsOf,
  objectStrip,
  paintTerrain,
  placeOf,
  shadeTerrain,
  slantImage,
  sprite,
  textImage,
} from './render.mjs';

const INTRO = 0.4; //      seconds before the first island rises
const PER_DAY = 0.0088; // and between one day and the next
const DONE = 372; //       the day number by which everything stands
const ALTITUDE = 124; //   of the wyvern, art px

const f2 = (v) => String(Math.round(v * 100) / 100);
const ch = (c) => [(c >> 16) & 255, (c >> 8) & 255, c & 255];
const dim = (c, k) => {
  const v = ch(c).map((q, i) => Math.max(0, Math.min(255, Math.round(q * k[i]))));
  return (v[0] << 16) | (v[1] << 8) | v[2];
};

export function buildSVG(world, { night = false, user = '', still = false } = {}) {
  const { W, H, cells } = world,
    { w, h } = VIEW;
  const lights = night ? lightsOf(world.objects) : null;
  const at = (x, y) => [Math.round(VIEW.x0 + (x - y) * 16), Math.round(VIEW.y0 + (x + y) * 8)];

  // ---------------------------------------------------------------- pictures, each stored once
  const ids = new Map();
  const image = (img) => {
    const data = encodePNG(quantize(img)).toString('base64');
    if (!ids.has(data)) ids.set(data, { id: `i${ids.size.toString(36)}`, w: img.w, h: img.h });
    return ids.get(data).id;
  };
  const raster = (x0, y0, x1, y1, color) => {
    const px = new Uint8ClampedArray((x1 - x0) * (y1 - y0) * 4);
    for (let y = y0; y < y1; y++)
      for (let x = x0; x < x1; x++) {
        const c = color(y * w + x);
        if (c >= 0) px.set([(c >> 16) & 255, (c >> 8) & 255, c & 255, 255], ((y - y0) * (x1 - x0) + x - x0) * 4);
      }
    return { w: x1 - x0, h: y1 - y0, px };
  };
  const use = (id, x, y, extra = '') => `<use href="#${id}" x="${x}" y="${y}"${extra}/>`;
  /** A window as wide as one frame, with the strip of frames sliding behind it. */
  const film = (id, st, x, y, seconds, delay = 0) =>
    `<svg x="${x}" y="${y}" width="${st.w}" height="${st.h}"><use href="#${id}" class="f f${st.n}" style="--t:${-st.w * st.n}px;animation-duration:${f2(seconds)}s${delay ? `;animation-delay:${f2(delay)}s` : ''}"/></svg>`;

  // ---------------------------------------------------------------- the land, with everything that keeps still baked into it
  const step = night ? 8 : 4;
  const sea = paintTerrain(world, world.bed, new Array(W * H).fill('bed'));
  const all = paintTerrain(world, world.top, world.ground);
  const shadow = castShadows(all, world, world.top, world.objects);
  const seaCol = shadeTerrain(sea, world, new Int16Array(w * h), night ? [] : null);
  const allCol = shadeTerrain(all, world, shadow, lights);
  const depth = new Float32Array(w * h).fill(-1),
    byDay = new Int16Array(w * h).fill(-1);
  const cellOf = new Map(cells.map((c, j) => [c.i, j]));
  const order = [...world.objects].sort((a, b) => a.s - b.s || a.x - b.x);
  const rank = (o) => o.s + o.x / 1000;
  const live = (o) => (o.frames > 1 ? !o.wet || rnd(o.seed, 87) < 0.36 : o.sway && rnd(o.seed, 88) < 0.3);
  for (const o of order) {
    if (live(o)) continue;
    const covered = hiddenBy(all, world, o);
    for (const [cols, hidden, land] of o.i < 0
      ? [
          [seaCol, () => false, false],
          [allCol, covered, true],
        ]
      : [[allCol, covered, true]]) {
      const st = objectStrip(o, land ? lights : night && [], hidden, true),
        [x, y] = placeOf(o);
      for (let j = 0; j < st.h; j++)
        for (let i = 0; i < st.w; i++) {
          const a = (j * st.w + i) * 4,
            q = (y + st.dy + j) * w + x + st.dx + i;
          if (st.img.px[a + 3] < 128 || q < 0 || q >= cols.length) continue;
          const c = (st.img.px[a] << 16) | (st.img.px[a + 1] << 8) | st.img.px[a + 2];
          cols[q] = land && o.i < 0 && shadow[q] ? dim(c, night ? [0.86, 0.86, 0.86] : [0.67, 0.67, 0.79]) : c;
          if (land) {
            depth[q] = rank(o);
            if (o.i >= 0) byDay[q] = cellOf.get(o.i);
          }
        }
    }
  }
  posterize(seaCol, step);
  posterize(allCol, step);
  const base = image(raster(0, 0, w, h, (i) => seaCol[i]));

  // one slice per week, so that the year can rise from the sea in order
  const slices = new Map();
  for (let i = 0; cells.length && i < allCol.length; i++) {
    if (allCol[i] === seaCol[i]) continue;
    const k = all.cell[i],
      j =
        byDay[i] >= 0
          ? byDay[i]
          : world.land[k]
            ? world.owner[k]
            : shadow[i]
              ? shadow[i] - 1
              : nearest(cells, (k % W) + 0.5, Math.floor(k / W) + 0.5);
    const c = cells[j];
    if (!slices.has(c.week)) slices.set(c.week, { n: c.i, own: new Set() });
    const s = slices.get(c.week);
    s.n = Math.min(s.n, c.i);
    s.own.add(i);
  }
  const terrain = [...slices.values()]
    .sort((a, b) => a.n - b.n)
    .map(({ n, own }) => {
      const full = new Set(own); // two spare px all round hide the seams when the picture is shown scaled down
      for (let pass = 0, edge = own; pass < 2; pass++) {
        const more = new Set();
        for (const i of edge)
          for (const j of [i - 1, i + 1, i - w, i + w])
            if (allCol[j] >= 0 && !full.has(j)) {
              full.add(j);
              more.add(j);
            }
        edge = more;
      }
      let x0 = w,
        y0 = h,
        x1 = 0,
        y1 = 0;
      for (const i of full) {
        const x = i % w,
          y = (i - x) / w;
        x0 = Math.min(x0, x);
        x1 = Math.max(x1, x + 1);
        y0 = Math.min(y0, y);
        y1 = Math.max(y1, y + 1);
      }
      x0 &= ~1;
      y0 &= ~1; // on whole px at half size
      return `<g class="r" style="--n:${n}">${use(image(raster(x0, y0, x1, y1, (i) => (full.has(i) ? allCol[i] : -1))), x0, y0)}</g>`;
    });

  // ---------------------------------------------------------------- what moves, back to front
  const things = [],
    smoke = [];
  const cover = new Uint8Array(w * h); // what lettering should step aside from
  for (let i = 0; i < cover.length; i++) cover[i] = all.col[i] >= 0 || depth[i] >= 0 ? 1 : 0;
  for (const o of order) {
    const [x, y] = placeOf(o);
    const flue = { 'cottage/1': [1, -29], 'cottage/2': [0, -53], 'obj/house/0': [5, -49], 'obj/camp_fire/0': [0, -12] }[o.key];
    if (flue) smoke.push({ x: x + flue[0], y: y + flue[1], seed: o.seed });
    if (!live(o)) continue;
    let cut = false;
    const covered = hiddenBy(all, world, o),
      mine = rank(o);
    const st = objectStrip(o, lights, (a, b) => {
      const c = covered(a, b) || (a >= 0 && b >= 0 && a < w && b < h && depth[b * w + a] > mine);
      cut ||= c;
      return c;
    });
    if (cut && o.i < 0) continue; // it would show a hole until the land in front rises
    const id = image(st.img),
      X = x + st.dx,
      Y = y + st.dy;
    for (let j = 0; j < st.h; j++)
      for (let i = 0; i < st.img.w; i++) if (st.img.px[(j * st.img.w + i) * 4 + 3]) cover[(Y + j) * w + X + (i % st.w)] = 1;
    const el = o.sway
      ? `<svg x="${X}" y="${Y}" width="${st.w}" height="${st.h}"><use href="#${id}" class="s" style="--w:${-st.w}px;animation-delay:${f2(-((o.x * 0.16 + o.y * 0.09) % 5) - 1)}s"/></svg>`
      : film(id, st, X, Y, st.n / o.fps, -rnd(o.seed, 77) * 3);
    things.push(o.i < 0 ? el : `<g class="o" style="--n:${o.i}">${el}</g>`);
  }

  // ---------------------------------------------------------------- water: surf closing in on the shores, and glints
  const surf = surfStrips(world, all, night)
    .map((s) => film(image(s.img), s, s.x, s.y, 3))
    .join('');
  const glint = image({
    w: 6,
    h: 6,
    px: Uint8ClampedArray.from([...'..OO....OO..O####OO####O..OO....OO..'].flatMap((c) => [255, 255, 255, { '.': 0, O: 150, '#': 255 }[c]])),
  });
  const glints = world.sea
    .filter((p) => p.d > 1.6)
    .sort((a, b) => hash(a.x, a.y, 61) - hash(b.x, b.y, 61))
    .slice(0, 38)
    .map((p) => {
      const r = (k) => rnd(p.x, p.y, k),
        [x, y] = at(p.x + 0.5, p.y + 0.5);
      return use(
        glint,
        Math.round(x + (r(62) - 0.5) * 18) & ~1,
        Math.round(y + (r(63) - 0.5) * 6) & ~1,
        ` class="g" style="animation-duration:${f2(3.6 + r(64) * 4)}s;animation-delay:${f2(-r(65) * 8)}s"`,
      );
    });

  // ---------------------------------------------------------------- a shark in the longest stretch of open sea, and fish behind the glass
  const lane = openWater(world),
    run = lane ? (lane.x1 - lane.x0) * 16 : 0;
  let shark = '';
  if (run >= 96) {
    const st = strip(['mob/shark/swim/0', 'mob/shark/swim/1'], (c) => (night ? dim(c, [0.42, 0.5, 0.78]) : c));
    const [x, y] = at(lane.x0 + 0.5, lane.y + 0.5),
      time = `animation-duration:${f2(run / 9)}s`;
    shark = `<g transform="translate(${x} ${y})"><g class="k" style="--x:${run}px;--y:${run / 2}px;animation-timing-function:steps(${run / 2});${time}"><g class="kt" style="${time}">${film(image(st.img), st, st.dx, st.dy, 0.8)}</g></g></g>`;
  }
  const fin = strip(['mob/fish/swim/0', 'mob/fish/swim/1'], (c) => dim(c, night ? [0.4, 0.52, 0.8] : [0.8, 0.95, 0.95])),
    finId = image(fin.img);
  const fish = [
    [0, 0, 0],
    [0.5, 6, -1.2],
    [-0.3, 3, -2.3],
    [0.2, 9, -3.6],
    [-0.2, 11, -21],
  ]
    .map(([dx, dy, delay]) => {
      const [x, y] = at(W - 0.9 + dx * 0.4, 4),
        reach = (H - 9) * 16,
        time = `animation-duration:52s;animation-delay:${delay}s`;
      return `<g transform="translate(${x} ${y + 14 + dy})"><g class="k" style="--x:${-reach}px;--y:${reach / 2}px;animation-timing-function:steps(${reach / 2});${time}"><g class="kt" style="--a:-1;--b:1;${time}">${film(finId, fin, fin.dx, fin.dy, 0.6)}</g></g></g>`;
    })
    .join('');

  // ---------------------------------------------------------------- weather: snow where it is cold, a vulture where it is hot
  const flake = image({ w: 4, h: 4, px: Uint8ClampedArray.from([...'.##.########.##.'].flatMap((c) => [255, 255, 255, c === '#' ? 235 : 0])) });
  const cold = [],
    hot = [];
  for (let y = 2; y < H - 1; y++)
    for (let x = 2; x < W - 1; x++) {
      const k = y * W + x;
      if (world.temp[k] < -0.62) cold.push([x, y, world.land[k] ? world.top[k] : 0]);
      else if (world.temp[k] > 0.66 && world.land[k]) hot.push([x, y]);
    }
  const snow = cold
    .sort((a, b) => hash(a[0], a[1], 111) - hash(b[0], b[1], 111))
    .slice(0, Math.min(34, cold.length >> 3))
    .map(([x, y, z], q) => {
      const [a, b] = at(x + 0.5, y + 0.5);
      return use(
        flake,
        a & ~1,
        (b - z) & ~1,
        ` class="n" style="animation-duration:${f2(4.2 + rnd(q, 112) * 3)}s;animation-delay:${f2(-rnd(q, 113) * 7)}s"`,
      );
    })
    .join('');
  let vulture = '';
  if (hot.length > 24) {
    const west = hot.filter(([x, y]) => y > H / 2 === hot.filter((q) => q[1] > H / 2).length > hot.length / 2),
      mid = (i) => west.reduce((a, q) => a + q[i], 0) / west.length;
    const [x, y] = at(mid(0), mid(1)),
      st = strip(['mob/vulture/fly/0', 'mob/vulture/fly/1'], (c) => (night ? dim(c, [0.45, 0.5, 0.78]) : c));
    vulture = `<g class="w"><g transform="translate(${x} ${y - 112})"><g class="u"><g class="ut">${film(image(st.img), st, st.dx, st.dy, 0.9)}</g></g></g></g>`;
  }

  // ---------------------------------------------------------------- smoke, fireflies, stars, clouds and crumbs of island
  const puffs = [0, 1, 2].map((k) => image(strip([`fx/smoke@${k}`], (c) => dim(c, night ? [0.55, 0.6, 0.85] : [1.1, 1.1, 1.12])).img));
  const smokes = smoke
    .map(
      (s) =>
        `<g class="w">${[0, 1, 2].map((k) => `<g class="m" style="animation-delay:${f2(-k * 1.4 - (s.seed % 10) / 10)}s">${use(puffs[k], s.x - 6, s.y - 11)}</g>`).join('')}</g>`,
    )
    .join('');
  const sparks = !night
    ? ''
    : (() => {
        const id = image({
          w: 4,
          h: 4,
          px: Uint8ClampedArray.from([...'.oo.o##oo##o.oo.'].flatMap((c) => [214, 255, 120, { '.': 0, o: 120, '#': 255 }[c]])),
        });
        const spots = [];
        for (let k = 0; k < W * H; k++) if (world.land[k] && Math.abs(world.temp[k]) < 0.6) spots.push(k);
        return spots
          .sort((a, b) => hash(a, 91) - hash(b, 91))
          .slice(0, 26)
          .map((k) => {
            const [x, y] = at((k % W) + 0.5, Math.floor(k / W) + 0.5);
            return `<g class="w"><g class="y" style="animation-duration:${f2(5 + rnd(k, 92) * 4)}s;animation-delay:${f2(-rnd(k, 93) * 9)}s">${use(id, Math.round(x + (rnd(k, 94) - 0.5) * 30) & ~1, Math.round(y - world.top[k] - 10 - rnd(k, 95) * 30) & ~1)}</g></g>`;
          })
          .join('');
      })();
  const stars = !night
    ? ''
    : (() => {
        const kinds = [
          '####',
          '..oo....oo..oo##oooo##oo..oo....oo..',
          '....oo........oo........OO....ooOO##OOooooOO##OOoo....OO........oo........oo....',
        ].map((s, q) => {
          const [a, b] = [
            [2, 2],
            [6, 6],
            [10, 8],
          ][q];
          return image({ w: a, h: b, px: Uint8ClampedArray.from([...s].flatMap((c) => [226, 236, 255, { '.': 0, o: 90, O: 170, '#': 255 }[c]])) });
        });
        const out = [];
        for (let k = 0; out.length < 54 && k < 900; k++) {
          const x = (Math.floor(rnd(k, 101) * (w - 16)) + 8) & ~1,
            y = (Math.floor(rnd(k, 102) * (h - 16)) + 8) & ~1,
            i = y * w + x;
          if ([0, -26, 26, -26 * w, 26 * w].some((d) => all.col[i + d] >= 0) || (x < 440 && y < 150)) continue;
          out.push(
            use(
              kinds[rnd(k, 103) < 0.66 ? 0 : rnd(k, 104) < 0.8 ? 1 : 2],
              x,
              y,
              ` class="z" style="animation-duration:${f2(2.4 + rnd(k, 105) * 4)}s;animation-delay:${f2(-rnd(k, 106) * 6)}s"`,
            ),
          );
        }
        return out.join('');
      })();
  const drift = (cls, inner, seconds, delay) =>
    `<g class="${cls}" style="animation-duration:${f2(seconds)}s;animation-delay:${f2(delay)}s">${inner}</g>`;
  const clouds = [
    [40, 736, 236, 21],
    [196, 926, 164, 12],
    [1392, 846, 264, 23],
    [1228, 992, 156, 14],
    [1440, 196, 200, 25],
  ]
    .map(([x, y, size, seed], k) => drift('c', use(image(cloud(size, seed, night)), x, y), 26 + k * 7, -k * 9))
    .join('');
  const crumbs = [
    [404, 846, 26, 3],
    [566, 968, 15, 4],
    [852, 980, 17, 5],
    [1254, 912, 22, 6],
    [1548, 768, 14, 7],
    [246, 690, 14, 8],
  ]
    .map(([x, y, size, seed], k) => {
      const plant = { 3: 'obj/birch/0', 5: 'obj/flower_sunn/0', 6: 'obj/stump/0' }[seed],
        st = plant && objectStrip({ key: plant, x: 0, y: 0, z: 0 }, night && [], undefined, true);
      return drift(
        'q',
        use(image(crumb(size, seed, night)), x, y) + (st ? use(image(st.img), x + size * 2 + st.dx, y + size + st.dy) : ''),
        4 + k * 0.7,
        -k * 1.3,
      );
    })
    .join('');

  // ---------------------------------------------------------------- the wyvern and its shadow
  const flap = [0, 1, 2, 3].map((k) => `mob/gloamwing/fly/${k}`),
    FLAP = 0.8;
  const fly = strip(flap, (c, glows) => (night && !glows ? dim(c, [0.74, 0.76, 1.04]) : c)),
    flyId = image(fly.img);
  const cast = squash(strip(flap), night ? [8, 14, 34, 104] : [18, 50, 78, 84]),
    castId = image(cast.img);
  const wyvern = [1, 2].map((k) => `<g class="v${k}"><g class="b">${film(flyId, fly, -(fly.w >> 1), -(fly.h >> 1), FLAP)}</g></g>`).join('');
  const under = [1, 2]
    .map(
      (k) =>
        `<g class="v${k}"><g transform="translate(${k === 1 ? 104 : -104} ${ALTITUDE + 16})">${film(castId, cast, -(cast.w >> 1), -(cast.h >> 1), FLAP)}</g></g>`,
    )
    .join('');

  // ---------------------------------------------------------------- lettering
  const label = (text, cx, y, opts, n) => {
    const t = textImage(text, { scale: 2, ...opts });
    return `<g class="l" style="--n:${n}">${use(image(t), Math.round(cx - t.w / 2) & ~1, y & ~1)}</g>`;
  };
  const months = world.labels.map((m) => {
    // the far row is named above the rim, the near one on the glass
    const far = !m.row,
      [x0, y0] = at(m.x, far ? 0 : H);
    const t = slantImage(m.text, {
      scale: 2,
      ...(far
        ? { ink: night ? 0x9fb0c3 : 0x59636e, outline: -1 }
        : night
          ? { ink: 0xc6e4ff, outline: 0x12294a }
          : { ink: 0xffffff, outline: 0x2f6470 }),
    });
    let x = x0 + 4,
      y = far ? y0 - 22 : y0 + 8;
    const hits = (X, Y) => {
      let c = 0;
      for (let j = 0; j < t.h; j++) for (let i = 0; i < t.w; i++) if (t.px[(j * t.w + i) * 4 + 3] && cover[(Y + j) * w + X + i]) c++;
      return c;
    };
    if (far)
      for (let d = 0, least = 1e9; d <= 48 && least; d += 2)
        for (const q of [d, -d]) {
          const c = hits(x0 + 4 + q * 2, y0 - 22 + q);
          if (c < least) {
            least = c;
            x = x0 + 4 + q * 2;
            y = y0 - 22 + q;
          }
        }
    return `<g class="l" style="--n:${m.n}">${use(image(t), x, y)}</g>`;
  });
  const tags = [],
    gold = { ink: 0xffe08a };
  const pillar = world.objects.find((o) => o.key === 'obj/main_pillar/0');
  if (pillar) {
    const [x, y] = placeOf(pillar);
    tags.push(label(world.best.count.toLocaleString('en-US'), x, y - 96, gold, DONE));
  }
  if (world.you) {
    const [x, y] = placeOf(world.you);
    tags.push(label(user || 'LATEST', x, y - 42, gold, DONE));
  }
  const type = new Type(),
    ink = night ? '#f0f6fc' : '#1f2328',
    soft = night ? '#9198a1' : '#59636e';
  const day = world.best && new Date(`${world.best.date}T00:00:00Z`).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
  const hud = [
    type.line(world.total.toLocaleString('en-US'), 8, 64, { size: 80, weight: 'SemiBold', fill: ink, track: -0.03 }),
    type.line('contributions in the last year', 12, 106, { size: 30, weight: 'Medium', fill: ink, track: 0 }),
    type.line(
      day
        ? `${cells.length} active day${cells.length === 1 ? '' : 's'}, best one ${world.best.count.toLocaleString('en-US')} on ${day}`
        : 'a calm sea, for now',
      12,
      142,
      { size: 26, fill: soft, track: 0 },
    ),
  ].join('');

  const P = (x, y) => at(x, y).join(' ');
  const defs = [...ids].map(([data, i]) => `<image id="${i.id}" width="${i.w}" height="${i.h}" href="data:image/png;base64,${data}"/>`).join('');
  const title = `${user ? `${user}'s year on GitHub` : 'A year on GitHub'} as an archipelago: ${world.total.toLocaleString('en-US')} contributions. Active days are land, higher with more commits, and quiet days are open sea; winter is snow and ice, summer is desert`;
  return [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w / 2}" height="${h / 2}" role="img" aria-labelledby="t"><title id="t">${title}</title><style>${css(still)}</style>`,
    `<defs>${defs}${type.defs()}<clipPath id="c"><path d="M${P(0, 0)}L${P(W, 0)}L${P(W, H)}L${P(0, H)}Z"/></clipPath>`,
    '<linearGradient id="e"><stop offset="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1"/></linearGradient>',
    '<linearGradient id="e2" x2="0" y2="1"><stop offset="0"/><stop offset=".08" stop-opacity="0"/><stop offset=".9" stop-opacity="0"/><stop offset="1"/></linearGradient>',
    `<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="${w}" height="${h}"><path fill="url(#e)" d="M0 0h${w}v${h}H0z"/><path fill="url(#e2)" d="M0 0h${w}v${h}H0z"/></mask></defs>`,
    stars,
    clouds,
    crumbs,
    use(base, 0, 0),
    glints.join(''),
    fish,
    shark,
    terrain.join(''),
    `<g class="w">${surf}</g>`,
    things.join(''),
    months.join(''),
    smokes,
    sparks,
    snow,
    `<g clip-path="url(#c)">${under}</g>`,
    vulture,
    tags.join(''),
    hud,
    `<g mask="url(#m)">${wyvern}</g></svg>`,
  ].join('');
}

// ---------------------------------------------------------------- motion
/** Everything rests visible and in place: a still is the same picture without the second half of this sheet. */
function css(still) {
  const rise = (extra = 0) => `calc(${f2(INTRO + extra)}s + var(--n)*${PER_DAY * 1000}ms)`;
  const circle = [...Array(16).keys()]
    .map((k) => {
      const a = (k / 16) * 2 * Math.PI;
      return `${f2(k * 6.25)}%{transform:translate(${Math.round(Math.cos(a) * 84)}px,${Math.round(Math.sin(a) * 42)}px)}`;
    })
    .join('');
  const rest = `@media (min-width:${VIEW.w}px){image{image-rendering:pixelated}}.v1{transform:translate(1290px,300px)}.v2{display:none}.z{opacity:.8}.g,.y,.m,.n{opacity:0}`;
  return still
    ? rest
    : `${rest}
@media (prefers-reduced-motion:no-preference){
.v2{display:inline}
.f{animation:f 1s infinite}.f2{animation-timing-function:steps(2)}.f4{animation-timing-function:steps(4)}.f6{animation-timing-function:steps(6)}.f12{animation-timing-function:steps(12)}
.s{transform:translateX(var(--w));animation:s 5s steps(1) infinite}
.r{animation:r .7s cubic-bezier(.2,.8,.3,1) ${rise()} backwards}
.o{transform-box:fill-box;transform-origin:50% 100%;animation:o .5s cubic-bezier(.3,1.7,.5,1) ${rise(0.4)} backwards}
.l{animation:l .5s ${rise(0.3)} backwards}
.w{animation:l 1.2s ${f2(INTRO + DONE * PER_DAY + 0.2)}s backwards}
.g{animation:g 5s infinite}.z{animation:z 4s infinite}.y{animation:y 7s infinite}.n{animation:n 5s linear infinite}
.m{animation:m 4.2s linear infinite}
.c{animation:c 30s ease-in-out infinite alternate}.q{animation:q 5s ease-in-out infinite alternate}
.k{animation:k 40s infinite}.kt{transform:scaleX(var(--a,1));animation:kt 40s steps(1) infinite}
.u{animation:u 15s linear infinite}.ut{animation:ut 15s steps(1) infinite}
.b{animation:b .8s steps(4) infinite}
.v1{animation:v1 46s steps(1) 2.4s infinite both}.v2{animation:v2 46s steps(1) 2.4s infinite both}
}
@keyframes f{to{transform:translateX(var(--t))}}
@keyframes s{8%{transform:translateX(calc(var(--w)*2))}26%{transform:translateX(var(--w))}34%{transform:none}46%{transform:translateX(var(--w))}54%{transform:translateX(calc(var(--w)*2))}66%{transform:translateX(var(--w))}}
@keyframes r{0%{transform:translateY(56px);opacity:0}55%{opacity:1}70%{transform:translateY(-6px)}}
@keyframes o{0%{transform:scaleY(0)}}
@keyframes l{0%{opacity:0}}
@keyframes g{0%,72%,100%{opacity:0}82%{opacity:1}}
@keyframes z{50%{opacity:.15}}
@keyframes y{0%,100%{opacity:0;transform:none}20%{opacity:1}45%{opacity:.25;transform:translate(16px,-12px)}65%{opacity:1}85%{opacity:0;transform:translate(-10px,-24px)}}
@keyframes n{0%{opacity:0;transform:translate(-26px,-170px)}12%,88%{opacity:1}100%{opacity:0;transform:translate(8px,0)}}
@keyframes m{0%{opacity:0;transform:translate(0,3px)}14%{opacity:.8}100%{opacity:0;transform:translate(14px,-34px)}}
@keyframes c{0%{transform:translateX(-20px)}100%{transform:translateX(24px)}}
@keyframes q{0%{transform:translateY(-6px)}100%{transform:translateY(8px)}}
@keyframes k{50%{transform:translate(var(--x),var(--y))}}
@keyframes kt{50%{transform:scaleX(var(--b,-1))}}
@keyframes u{${circle}}
@keyframes ut{0%{transform:scaleX(-1)}50%{transform:none}}
@keyframes b{50%{transform:translateY(-8px)}}
@keyframes v1{0%{transform:translate(-180px,1000px);animation-timing-function:steps(1030)}36%,100%{transform:translate(1880px,-30px)}}
@keyframes v2{0%,50%{transform:translate(1880px,-170px) scaleX(-1);animation-timing-function:steps(1030)}86%,100%{transform:translate(-180px,860px) scaleX(-1)}}
`.replace(/\n/g, '');
}

// ---------------------------------------------------------------- pieces
function posterize(cols, step) {
  const r = (v) => Math.min(255, Math.round(v / step) * step);
  for (let i = 0; i < cols.length; i++) if (cols[i] >= 0) cols[i] = (r(cols[i] >> 16) << 16) | (r((cols[i] >> 8) & 255) << 8) | r(cols[i] & 255);
}

function nearest(cells, x, y) {
  let best = 0,
    d = 1e9;
  cells.forEach((c, j) => {
    const q = (c.cx - x) ** 2 + (c.cy - y) ** 2;
    if (q < d) {
      d = q;
      best = j;
    }
  });
  return best;
}

/** Frames of a sprite side by side, trimmed to the box they share; dx, dy lead from the anchor to its corner. */
function strip(keys, paint = (c) => c) {
  const list = keys.map(sprite);
  let l = 1e3,
    t = 1e3,
    r = -1e3,
    b = -1e3;
  for (const s of list)
    for (let y = 0; y < s.h; y++)
      for (let x = 0; x < s.w; x++)
        if (s.alpha(x, y)) {
          l = Math.min(l, x - s.ax);
          r = Math.max(r, x - s.ax);
          t = Math.min(t, y - s.ay);
          b = Math.max(b, y - s.ay);
        }
  const w = r - l + 1,
    h = b - t + 1,
    n = list.length,
    px = new Uint8ClampedArray(w * n * h * 4);
  list.forEach((s, f) => {
    for (let y = 0; y < s.h; y++)
      for (let x = 0; x < s.w; x++) {
        const a = s.alpha(x, y);
        if (!a) continue;
        const c = paint(s.at(x, y), s.glow(x, y) > 0);
        px.set([(c >> 16) & 255, (c >> 8) & 255, c & 255, a], ((y - s.ay - t) * w * n + f * w + x - s.ax - l) * 4);
      }
  });
  return { img: { w: w * n, h, px }, w, h, dx: l, dy: t, n };
}

/** The flat shadow of a strip of frames on the ground. */
function squash(st, color) {
  const h = Math.ceil(st.h * 0.46),
    px = new Uint8ClampedArray(st.img.w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < st.img.w; x++)
      if (st.img.px[(Math.min(st.h - 1, Math.floor((y + 0.5) / 0.46)) * st.img.w + x) * 4 + 3] > 128) px.set(color, (y * st.img.w + x) * 4);
  return { ...st, h, img: { w: st.img.w, h, px } };
}

/** Six frames of surf for every island: broken lines of foam that close in on the shores. */
function surfStrips(world, L, night) {
  const { W, H, land } = world,
    n = 6,
    island = new Int16Array(W * H).fill(-1);
  let count = 0;
  for (let k = 0; k < W * H; k++) {
    if (!land[k] || island[k] >= 0) continue;
    for (const queue = [k], id = (island[k] = count++); queue.length; ) {
      const q = queue.pop(),
        x = q % W;
      for (const d of [-1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1])
        if (land[q + d] && island[q + d] < 0 && Math.abs(((q + d) % W) - x) < 2) {
          island[q + d] = id;
          queue.push(q + d);
        }
    }
  }
  const hits = Array.from({ length: count }, () => []);
  for (let i = 0; i < L.col.length; i++) {
    if (!L.wet[i] || L.kind[i] < KIND.top || L.kind[i] > KIND.right) continue;
    const px = i % L.w,
      py = Math.floor(i / L.w),
      a = (px + 0.5 - VIEW.x0) / 16,
      b = (py + 0.5 - VIEW.y0) / 8,
      X = (a + b) / 2,
      Y = (b - a) / 2;
    if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
    let d = 99,
      id = -1;
    for (let cy = Math.floor(Y) - 1; cy <= Math.floor(Y) + 1; cy++)
      for (let cx = Math.floor(X) - 1; cx <= Math.floor(X) + 1; cx++) {
        if (cx < 0 || cy < 0 || cx >= W || cy >= H || !land[cy * W + cx]) continue;
        const q = Math.hypot(Math.max(cx - X, 0, X - cx - 1), Math.max(cy - Y, 0, Y - cy - 1)) * 16;
        if (q < d) {
          d = q;
          id = island[cy * W + cx];
        }
      }
    if (d > 9.6 || d < 0.9 || world.ice[Math.floor(Y) * W + Math.floor(X)]) continue;
    const phase = noise(X * 0.6, Y * 0.6, 71) * 1.8;
    for (let k = 0; k < n; k++) {
      const p = (k / n + phase) % 1,
        R = 0.6 + 8.6 * (1 - p);
      if (Math.abs(d - R) < 0.8 && rnd(px >> 1, py >> 1, 72) < 0.34 + p * 0.75) hits[id].push([px, py, k, p < 0.35 ? 80 : p < 0.7 ? 140 : 210]);
    }
  }
  return hits
    .filter((list) => list.length > 20)
    .map((list) => {
      let x = 1e9,
        y = 1e9,
        x1 = 0,
        y1 = 0;
      for (const [a, b] of list) {
        x = Math.min(x, a);
        y = Math.min(y, b);
        x1 = Math.max(x1, a);
        y1 = Math.max(y1, b);
      }
      x &= ~1;
      y &= ~1;
      const w = (x1 - x + 2) & ~1,
        h = (y1 - y + 2) & ~1,
        px = new Uint8ClampedArray(w * n * h * 4);
      for (const [a, b, k, alpha] of list)
        px.set(night ? [150, 196, 236, Math.round(alpha * 0.7)] : [236, 252, 248, alpha], ((b - y) * w * n + k * w + a - x) * 4);
      return { img: { w: w * n, h, px }, x, y, w, h, n };
    });
}

/** The longest run of cells along the weeks with nothing but deep, open water around. */
function openWater({ W, H, dist, ice }) {
  let best = null;
  const clear = (x, y) => dist[y * W + x] >= 2.2 && ![-1, 0, 1].some((b) => [-1, 0, 1].some((a) => ice[(y + b) * W + x + a]));
  for (let y = 2; y < H - 2; y++)
    for (let x = 2, from = 2; x < W - 1; x++) {
      if (x < W - 2 && clear(x, y)) continue;
      if (x - 1 - from > (best ? best.x1 - best.x0 : 0)) best = { x0: from, x1: x - 1, y };
      from = x + 1;
    }
  return best;
}

/** Lobes on a flat belly, lit from above. */
function cloud(size, seed, night) {
  const w = size,
    h = Math.round(size * 0.46),
    j = (k) => (rnd(seed, k) - 0.5) * 0.06,
    r0 = w * 0.095;
  const flip = rnd(seed, 9) < 0.5,
    lobes = [
      [0.2, 0.12, 0.13],
      [0.4, 0.19, 0.2],
      [0.62, 0.15, 0.15],
      [0.8, 0.1, 0.1],
    ].map(([u, r, up], k) => [(flip ? 1 - u - j(k) : u + j(k)) * w, h - 1 - (up + j(k + 4) * 0.5) * w, (r + j(k + 8) * 0.4) * w]);
  const inside = (x, y) =>
    y < h - 1 &&
    ((y >= h - 1 - r0 * 2 && Math.hypot(Math.max(r0 - x, 0, x - (w - r0)), y - (h - 1 - r0)) < r0) ||
      lobes.some(([a, b, r]) => Math.hypot(x + 0.5 - a, y + 0.5 - b) < r));
  const [lit, body, low] = night
    ? [
        [50, 65, 94],
        [35, 47, 71],
        [25, 34, 54],
      ]
    : [
        [250, 252, 254],
        [230, 239, 247],
        [207, 221, 234],
      ];
  const px = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (!inside(x, y)) continue;
      const bright = lobes.some(([a, b, r]) => Math.hypot(x + 0.5 - a + r * 0.18, y + 0.5 - b + r * 0.24) < r * 0.74);
      px.set(
        [...(!inside(x - 2, y - 3) || (bright && y < h * 0.55) ? lit : y > h - 2 - r0 * 0.8 || !inside(x + 3, y + 3) ? low : body), 255],
        (y * w + x) * 4,
      );
    }
  return { w, h, px };
}

/** A crumb of the island, floating under it. */
function crumb(r, seed, night) {
  const w = r * 4,
    px = [],
    tone = night ? [0.34, 0.41, 0.66] : [1, 1, 1],
    turf = seed % 2;
  const put = (x, y, c) => px.push([x, y, dim(c, tone)]);
  for (let x = 0; x < w; x++) {
    const edge = Math.min(x, w - 1 - x) >> 1,
      side = x < w / 2 ? 0 : 1,
      below = r + edge,
      lip = turf ? 3 + (hash(x >> 1, seed) % 2) : 0;
    for (let y = r - 1 - edge; y <= below; y++)
      put(x, y, turf ? (hash(x, y, seed) % 9 ? 0x64c14b : 0x72cf52) : hash(x, y, seed) % 7 ? 0x9a6354 : 0x8d5a4c);
    const deep = 5 + edge * 1.2 + noise(x / 7, seed, 81) * r * 0.5 + rnd(seed, x >> 1) * 3;
    for (let d = 1; d < deep; d++)
      put(
        x,
        below + d,
        d <= lip
          ? [0x41804f, 0x275c3c][side]
          : d < lip + r * 0.3 + rnd(seed, x >> 2, 2) * 3
            ? [0x875145, 0x633f33][side]
            : d >= deep - 1.5
              ? [0x3a3946, 0x2c2b38][side]
              : hash(x >> 1, d >> 1, seed) % 9
                ? [0x5e5c6c, 0x444252][side]
                : [0x54525f, 0x3c3a49][side],
      );
  }
  const h = Math.max(...px.map((p) => p[1])) + 1,
    out = new Uint8ClampedArray(w * h * 4);
  for (const [x, y, c] of px) out.set([(c >> 16) & 255, (c >> 8) & 255, c & 255, 255], (y * w + x) * 4);
  return { w, h, px: out };
}
