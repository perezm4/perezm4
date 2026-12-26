// Turns a year of contributions into an isometric archipelago. Every day owns a plot of SUB x SUB blocks: a day with
// commits raises a hill over its plot (the more commits, the higher and wider) and neighbouring hills flow into each
// other; quiet days stay open sea. The date sets the temperature: cold in winter, hot in summer, mild in between.
// Grid: x runs down-right (weeks), y down-left (weekdays), and the year is folded into two rows of 27 weeks.
// Heights are art px over the water line; negative ones are the sea bed.
export const SUB = 2;
export const MARGIN = 4;
export const GAP = 4;
export const ROW_WEEKS = 27;
const WEEK = SUB * 7;
const DAY = 864e5;

export function hash(...values) {
  let h = 0x9e3779b9;
  for (const v of values) {
    h = Math.imul(h ^ ((v + 0x632be5ab) | 0), 0x85ebca6b);
    h ^= h >>> 13;
    h = Math.imul(h, 0xc2b2ae35);
    h ^= h >>> 16;
  }
  return h >>> 0;
}
export const rnd = (...values) => hash(...values) / 4294967296;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = (t) => t * t * (3 - 2 * t);
export function noise(x, y, seed) {
  const a = Math.floor(x),
    b = Math.floor(y),
    u = smooth(x - a),
    v = smooth(y - b);
  const far = rnd(a, b, seed) * (1 - u) + rnd(a + 1, b, seed) * u,
    near = rnd(a, b + 1, seed) * (1 - u) + rnd(a + 1, b + 1, seed) * u;
  return far * (1 - v) + near * v;
}
const fbm = (x, y, seed) => noise(x, y, seed) * 0.66 + noise(x * 2.3 + 7, y * 2.3 + 3, seed + 1) * 0.34;

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
/** Temperature of a date: -1 in mid January, 1 in mid July (the other way round south of the equator). */
const warmth = (ms, south) => {
  const t = -Math.cos((((ms - Date.UTC(new Date(ms).getUTCFullYear(), 0, 1)) / DAY - 14) / 365.25) * 2 * Math.PI);
  return south ? -t : t;
};

/** The season of a date, for the clothes of the player. */
export function seasonOf(date, south = false) {
  return ['winter', 'spring', 'summer', 'autumn'][(Math.floor((Number(date.slice(5, 7)) % 12) / 3) + (south ? 2 : 0)) % 4];
}

// ---------------------------------------------------------------- what grows where
const FLORA = {
  cold: {
    tree: ['obj/snow_pine/0', 'obj/snow_pine/1', 'obj/snow_pine/0', 'obj/snow_pine/1', 'obj/snow_pine/0', 'obj/grove_frostcap/0'],
    low: ['obj/ice_spike/0', 'obj/stone_rock/0', 'obj/stump/0', 'obj/mush_frostcap/0', 'obj/rimeglass_cluster/0', 'obj/ice_spike/1'],
    wild: ['mob/snow_hare/idle', 'mob/snow_fox/idle', 'mob/ptarmigan/idle', 'mob/woolly_yak/idle', 'mob/frost_elk/idle'],
  },
  spring: {
    tree: ['obj/oak/0', 'obj/birch/0', 'obj/birch/1', 'obj/oak/1', 'obj/birch/0'],
    low: [
      'obj/flower_spiral/0',
      'obj/flower_trumpet/0',
      'obj/tall_grass/0',
      'obj/berry_bush/0',
      'obj/flower_glow/0',
      'obj/tall_grass/1',
      'obj/flower_sunn/0',
    ],
    wild: ['mob/wild_sheep/graze', 'mob/hare/idle', 'mob/deer/idle', 'mob/wild_goose/idle'],
  },
  autumn: {
    tree: ['obj/maple/0', 'obj/oak/0', 'obj/maple/1', 'obj/maple/0', 'obj/pine/0', 'obj/maple/1'],
    low: ['obj/mush_toadstool/0', 'obj/tall_grass/2', 'obj/stump/0', 'obj/berry_bush/0', 'obj/crop_pumpkin/4', 'obj/stone_rock/0'],
    wild: ['mob/fox/idle', 'mob/squirrel/idle', 'mob/hedgehog/idle', 'mob/deer/idle', 'mob/pheasant/idle'],
  },
  dry: {
    tree: ['obj/oak/1', 'obj/palm/1', 'obj/oak/0'],
    low: ['obj/flower_sunn/0', 'obj/tall_grass/1', 'obj/crop_wheat/3', 'obj/stone_rock/1', 'obj/tall_grass/2'],
    wild: ['mob/hare/idle', 'mob/armadillo/idle'],
  },
  hot: {
    tree: ['obj/cactus/0', 'obj/palm/0', 'obj/cactus/1', 'obj/oasis_tree/0', 'obj/cactus/0', 'obj/palm/3'],
    low: ['obj/dead_plant/0', 'obj/chili_plant/0', 'obj/stone_rock/1', 'obj/dead_plant/0', 'obj/pebbles/0', 'obj/cactus/1'],
    wild: ['mob/fennec/idle', 'mob/dune_tortoise/idle', 'mob/armadillo/idle', 'mob/sun_lizard/idle'],
  },
};
/** Chance of a tree in the woods and out of them, and of something low, by climate. */
const DENSITY = { cold: [0.56, 0.16, 0.2], spring: [0.6, 0.14, 0.28], autumn: [0.6, 0.16, 0.24], dry: [0.26, 0.1, 0.32], hot: [0.36, 0.06, 0.17] };
const LIMIT = { 'obj/grove_frostcap/0': 3, 'obj/oasis_tree/0': 7, 'obj/flower_glow/0': 4, 'obj/ice_spike/1': 3, 'obj/rimeglass_cluster/0': 3 };
/** One landmark per busy day, by climate (the busiest day of all gets the crystal pillar). */
const LANDMARKS = {
  cold: ['obj/ruins/statue/0', 'obj/frost_lamp/0', 'obj/ruins/arch/0', 'obj/festival_post/0', 'obj/ruins/pillar/0', 'obj/ice_column/0'],
  mild: ['obj/well/0', 'obj/festival_post/0', 'obj/bee_hive/0', 'obj/wood_lantern/0', 'obj/sign_post/0'],
  hot: ['obj/teleport_pillar/0', 'obj/great_telescope/0', 'obj/festival_post/0', 'obj/camp_tent/0', 'obj/torch/0', 'obj/barrel/0'],
};

const SWAY = /^obj\/(oak|birch|pine|snow_pine|maple|palm|oasis_tree|tall_grass|flower_\w+|berry_bush|crop_\w+|cattails|dead_plant|chili_plant)\//;
const FRAMES = {
  'obj/camp_fire/0': [4, 8],
  'obj/torch/0': [4, 8],
  'obj/festival_post/0': [4, 5],
  'obj/wood_lantern/0': [2, 1.6],
  'obj/windmill/0': [4, 5],
  'obj/main_pillar/0': [12, 8],
  'obj/teleport_pillar/0': [12, 8],
  'obj/sea_weed/0': [4, 2.4],
  'obj/tall_sea_weed/0': [4, 2.4],
  'obj/sea_grass/0': [4, 2.4],
};
const LIGHTS = {
  'obj/camp_fire/0': { r: 96, color: [255, 150, 70], z: 8, k: 1.15 },
  'obj/wood_lantern/0': { r: 78, color: [255, 200, 107], z: 22, k: 0.95 },
  'obj/festival_post/0': { r: 88, color: [255, 176, 84], z: 34, k: 1 },
  'obj/torch/0': { r: 74, color: [255, 153, 69], z: 18, k: 1 },
  'obj/frost_lamp/0': { r: 84, color: [150, 214, 255], z: 34, k: 0.95 },
  'obj/main_pillar/0': { r: 112, color: [255, 182, 60], z: 28, k: 1.05 },
  'obj/teleport_pillar/0': { r: 88, color: [255, 100, 240], z: 40, k: 0.95 },
  'obj/flower_glow/0': { r: 28, color: [130, 220, 255], z: 6, k: 0.7 },
  'obj/grove_frostcap/0': { r: 52, color: [120, 226, 255], z: 26, k: 0.75 },
  'cottage/1': { r: 54, color: [255, 190, 96], z: 6, k: 0.85, dx: 0.6, dy: 0 },
  'cottage/2': { r: 78, color: [255, 190, 96], z: 10, k: 0.95, dx: 1.1, dy: 0.1 },
  'obj/house/0': { r: 92, color: [255, 190, 96], z: 14, k: 1, dx: 1.6, dy: 0.1 },
};

export function buildWorld(days, { south = false } = {}) {
  const time = (d) => Date.parse(`${d}T00:00:00Z`);
  const start = time(days[0].date) - new Date(time(days[0].date)).getUTCDay() * DAY;
  const W = MARGIN * 2 + ROW_WEEKS * SUB,
    H = MARGIN * 2 + WEEK * 2 + GAP,
    N = W * H;
  const max = Math.max(1, ...days.map((d) => d.count));
  const rise = Math.min(9, 96 / max ** 0.42);
  const each = (fn) => {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) fn(x, y, y * W + x);
  };
  const inside = (x, y) => x >= 0 && y >= 0 && x < W && y < H;
  const around = (x, y) =>
    [
      [x - 1, y],
      [x + 1, y],
      [x, y - 1],
      [x, y + 1],
    ]
      .filter(([a, b]) => inside(a, b))
      .map(([a, b]) => b * W + a);

  // ---------------------------------------------------------------- the days and their plots
  const cells = [],
    labels = [];
  const mine = new Int16Array(N).fill(-1); // the active day whose plot a block belongs to
  days.forEach((d, i) => {
    const t = new Date(time(d.date)),
      n = Math.round((t - start) / DAY),
      week = Math.floor(n / 7),
      row = Math.min(1, Math.floor(week / ROW_WEEKS));
    const x = MARGIN + (week - row * ROW_WEEKS) * SUB,
      y = MARGIN + row * (WEEK + GAP) + (n % 7) * SUB;
    if (t.getUTCDate() === 1) labels.push({ text: MONTHS[t.getUTCMonth()], x: x + (n % 7 > 3 ? SUB : 0), row, n: i });
    if (!d.count) return;
    const amp = 1 + rise * d.count ** 0.42;
    for (let b = 0; b < SUB; b++) for (let a = 0; a < SUB; a++) mine[(y + b) * W + x + a] = cells.length;
    cells.push({
      ...d,
      i,
      week,
      row,
      x,
      y,
      cx: x + SUB / 2,
      cy: y + SUB / 2,
      month: t.getUTCMonth(),
      amp,
      spread: 1.15 + amp * 0.0085,
      seed: t.getUTCFullYear() * 10000 + t.getUTCMonth() * 100 + t.getUTCDate(),
    });
  });
  const best = cells.reduce((a, b) => (b.count > (a?.count ?? 0) ? b : a), null);

  // ---------------------------------------------------------------- climate: from the date, blended across the gap between the rows
  const temp = new Float32Array(N),
    month = new Uint8Array(N);
  each((x, y, k) => {
    const when = (row) => start + ((x + 0.5 - MARGIN) / SUB + row * ROW_WEEKS) * 7 * DAY;
    const v = smooth(clamp((y + 0.5 - MARGIN - WEEK + 1.5) / (GAP + 3), 0, 1));
    temp[k] = warmth(when(0), south) * (1 - v) + warmth(when(1), south) * v;
    month[k] = (new Date(when(v < 0.5 ? 0 : 1)).getUTCMonth() + (south ? 6 : 0)) % 12;
  });
  /** Climate of a block with patchy borders, so that one season fades into the next. */
  const felt = (x, y) => temp[y * W + x] + (fbm(x * 0.5, y * 0.5, 31) - 0.5) * 0.44;
  const climate = (x, y) => {
    const t = felt(x, y);
    return t < -0.56 ? 'cold' : t > 0.66 ? 'hot' : t > 0.48 ? 'dry' : month[y * W + x] >= 7 ? 'autumn' : 'spring';
  };

  // ---------------------------------------------------------------- hills: every active day is a bump, and bumps add up softly
  const field = new Float32Array(N),
    owner = new Int16Array(N).fill(-1),
    land = new Uint8Array(N);
  each((x, y, k) => {
    let sum = 0,
      top = 0;
    cells.forEach((c, j) => {
      const r2 = (x + 0.5 - c.cx) ** 2 + (y + 0.5 - c.cy) ** 2;
      if (r2 > 60) return;
      const v = c.amp * Math.exp(-r2 / (2 * c.spread ** 2));
      sum += v ** 2.2;
      if (v > top) {
        top = v;
        owner[k] = j;
      }
    });
    field[k] = sum ** (1 / 2.2);
    const rim = x < 1 || y < 1 || x > W - 3 || y > H - 3;
    land[k] = mine[k] >= 0 || (!rim && field[k] + (fbm(x * 0.55, y * 0.55, 3) - 0.5) * 5 > 5.2) ? 1 : 0;
  });
  for (let pass = 0; pass < 3; pass++)
    each((x, y, k) => {
      // no spits one block wide, no holes of one block
      const n = around(x, y).filter((q) => land[q]).length;
      if (land[k] && n <= 1 && mine[k] < 0) land[k] = 0;
      else if (!land[k] && n === 4) land[k] = 1;
    });
  const shore = new Float32Array(N),
    dist = new Float32Array(N); // blocks from the water, and from the land
  const spots = [[], []];
  each((x, y, k) => spots[land[k]].push([x, y]));
  each((x, y, k) => {
    let d = 99;
    for (const [a, b] of spots[1 - land[k]]) d = Math.min(d, Math.hypot(a - x, b - y));
    (land[k] ? shore : dist)[k] = d;
  });

  // ---------------------------------------------------------------- heights in steps of half a block, without spikes, pits or needless cliffs
  const level = new Int8Array(N),
    raw = new Float32Array(N);
  each((x, y, k) => {
    if (!land[k]) return;
    raw[k] = (field[k] + (shore[k] - 1) * 2.6 + (fbm(x * 0.33, y * 0.33, 9) - 0.5) * 9 * Math.min(1, (shore[k] - 0.5) / 2) - 7) / 8;
    level[k] = clamp(Math.round(raw[k]), 0, 12);
  });
  for (let pass = 0; pass < 14; pass++)
    each((x, y, k) => {
      if (!land[k]) return;
      const step = raw[k] > 7 ? 4 : raw[k] > 4 ? 3 : raw[k] > 2.4 ? 2 : 1;
      for (const q of around(x, y)) level[k] = Math.min(level[k], (land[q] ? level[q] : 0) + step);
    });
  for (let pass = 0; pass < 2; pass++)
    each((x, y, k) => {
      if (!land[k]) return;
      const near = around(x, y)
        .filter((q) => land[q])
        .map((q) => level[q]);
      if (near.length < 3) return;
      if (level[k] > Math.max(...near) && cells[mine[k]] !== best) level[k] = Math.max(...near);
      if (level[k] < Math.min(...near)) level[k] = Math.min(...near);
    });

  // ---------------------------------------------------------------- building plots
  const used = new Uint8Array(N),
    objects = [];
  const zOf = (k) => 4 + 8 * level[k];
  const add = (key, x, y, o = {}) => {
    const n = o.size ?? 1,
      k = y * W + x,
      [frames, fps] = FRAMES[key] ?? [1, 0],
      day = cells[owner[k]];
    objects.push({
      key,
      x: x + n / 2,
      y: y + n / 2,
      z: land[k] ? zOf(k) : 0,
      i: land[k] ? day.i : -1,
      s: x + y + (n - 1) * 2,
      frames,
      fps,
      sway: SWAY.test(key),
      cast: true,
      light: LIGHTS[key],
      seed: hash(x, y, 1),
      ...o,
    });
    if (land[k]) for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) used[(y + b) * W + x + a] = 1;
  };
  const plot = (n, spread, score) => {
    // the best free square of n x n blocks
    let win = null;
    for (let y = 1; y < H - n; y++)
      for (let x = 1; x < W - n; x++) {
        const ks = [];
        for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) ks.push((y + b) * W + x + a);
        if (ks.some((k) => !land[k] || used[k])) continue;
        const hs = ks.map((k) => level[k]).sort((a, b) => a - b),
          gap = hs.at(-1) - hs[0];
        if (gap > spread || hs.at(-1) > 5) continue;
        const v = score(x + n / 2, y + n / 2) + gap * 3 + rnd(x, y, n) * 0.8 - Math.min(...ks.map((k) => shore[k])) * 0.6;
        if (!win || v < win.v) win = { v, x, y, ks, h: hs[hs.length >> 1] };
      }
    if (win)
      for (const k of win.ks) {
        level[k] = win.h;
        if (n > 1) used[k] = 2;
      }
    return win;
  };
  const crowd = (x, y) => {
    let n = 0;
    for (let b = -5; b <= 5; b++)
      for (let a = -5; a <= 5; a++) {
        const X = Math.floor(x + a),
          Y = Math.floor(y + b);
        if (inside(X, Y) && land[Y * W + X]) n++;
      }
    return n / 121;
  };
  const mild = (x, y) => Math.abs(temp[Math.floor(y) * W + Math.floor(x)]);
  const homes = [];
  const far = (x, y) => homes.reduce((a, q) => Math.min(a, Math.hypot(q[0] - x, q[1] - y)), 99);
  const build = (key, n, spread, score) => {
    const p = plot(n, spread, (x, y) => (far(x, y) < (n + 3.4) / 2 + 0.6 ? 50 : 0) + score(x, y));
    if (!p || p.v > 45) return null;
    add(key, p.x, p.y, { size: n });
    homes.push([p.x + n / 2, p.y + n / 2]);
    return p;
  };
  if (best) used[best.y * W + best.x] = 1; // kept for the pillar
  const house = build('obj/house/0', 3, 1, (x, y) => mild(x, y) * 5 - crowd(x, y) * 9);
  const near = (x, y) => (house ? Math.hypot(house.x + 1.5 - x, house.y + 1.5 - y) : 0);
  const mill = build('obj/windmill/0', 2, 1, (x, y) => mild(x, y) * 3 - crowd(x, y) * 3 - Math.min(24, near(x, y)) * 0.22);
  build('cottage/2', 2, 1, (x, y) => Math.abs(near(x, y) - 5.5) * 0.7);
  build('cottage/2', 2, 1, (x, y) => mild(x, y) * 2 - Math.min(30, near(x, y)) * 0.2 - crowd(x, y) * 4);
  for (let q = 0; q < 7; q++)
    build(
      'cottage/1',
      1,
      0,
      (x, y) =>
        (q < 4 ? Math.abs(near(x, y) - 4.5 - q) * 0.6 : -Math.min(9, far(x, y)) * 0.6) + Math.abs(rnd(Math.floor(x), Math.floor(y), 60 + q)) * 3,
    );
  // a field beside the mill
  const soil = new Set();
  const field3 = mill && plot(3, 1, (x, y) => Math.abs(Math.hypot(mill.x + 1 - x, mill.y + 1 - y) - 3.2) * 2);
  if (field3)
    for (const k of field3.ks) {
      soil.add(k);
      used[k] = 0;
      add(
        ['obj/crop_wheat/3', 'obj/crop_wheat/3', 'obj/crop_pumpkin/4', 'obj/crop_carrot/3'][Math.floor(((k % W) - field3.x) * 1.4)] ??
          'obj/crop_wheat/3',
        k % W,
        Math.floor(k / W),
      );
    }

  // ---------------------------------------------------------------- the summit, the latest active day and the landmarks
  const highest = (c, ok = () => true) => {
    let top = -1;
    for (let b = 0; b < SUB; b++)
      for (let a = 0; a < SUB; a++) {
        const k = (c.y + b) * W + c.x + a;
        if (!used[k] && ok(k) && (top < 0 || level[k] >= level[top])) top = k;
      }
    return top;
  };
  if (best) {
    used[best.y * W + best.x] = 0;
    const k = highest(best);
    level[k] = Math.max(...[0, 1, W, W + 1].map((d) => level[best.y * W + best.x + d]));
    add('obj/main_pillar/0', k % W, Math.floor(k / W));
  }
  const today = cells.at(-1);
  let you = null;
  if (today) {
    const ks = [0, 1, W, W + 1].map((d) => today.y * W + today.x + d).filter((k) => !used[k]);
    const h = Math.min(...ks.map((k) => level[k]));
    for (const k of ks) level[k] = h;
    if (ks.length > 1) {
      // side by side: the fire on the left, you on the right
      const [fire, spot] = [
        ks.includes(today.y * W + today.x + W) ? today.y * W + today.x + W : ks[0],
        ks.includes(today.y * W + today.x + 1) ? today.y * W + today.x + 1 : ks.at(-1),
      ];
      add('obj/camp_fire/0', fire % W, Math.floor(fire / W));
      add(`hero/${seasonOf(days.at(-1).date, south)}/3`, spot % W, Math.floor(spot / W), { frames: 2, fps: 1.6 });
      you = objects.at(-1);
    }
  }
  const clear = []; // places that nothing tall may hide
  const turn = { cold: 0, mild: 0, hot: 0 };
  for (const c of cells.filter((q) => q.level >= 3 && q !== best && q !== today).sort((a, b) => b.count - a.count)) {
    const k = highest(c);
    if (k < 0) continue;
    const kind = { cold: 'cold', hot: 'hot' }[climate(k % W, Math.floor(k / W))] ?? 'mild';
    const key = LANDMARKS[kind][turn[kind]++];
    if (key) {
      add(key, k % W, Math.floor(k / W));
      clear.push([(k % W) + 0.5, Math.floor(k / W) + 0.5]);
    }
  }
  if (you) clear.push([you.x, you.y], [you.x - 1, you.y + 1]);
  for (const o of objects)
    if (o === you || /main_pillar|camp_fire/.test(o.key))
      for (const [a, b] of [
        [1, 0],
        [0, 1],
        [1, 1],
        [2, 1],
        [1, 2],
      ]) {
        const x = Math.floor(o.x) + a,
          y = Math.floor(o.y) + b;
        if (inside(x, y) && !used[y * W + x]) used[y * W + x] = 3;
      } // bare ground in front of them
  // lamps wherever the night would be dark
  for (let q = 0; q < 12; q++) {
    const lit = objects.filter((o) => o.light),
      p = plot(
        1,
        0,
        (x, y) =>
          -Math.min(
            9,
            lit.reduce((a, o) => Math.min(a, Math.hypot(o.x - x, o.y - y)), 99),
          ) * 1.5,
      );
    if (!p || p.v > -6.2) break;
    const kind = climate(p.x, p.y);
    add(kind === 'hot' || kind === 'dry' ? 'obj/torch/0' : kind === 'cold' ? 'obj/frost_lamp/0' : 'obj/wood_lantern/0', p.x, p.y);
    clear.push([p.x + 0.5, p.y + 0.5]);
  }

  // ---------------------------------------------------------------- ground
  const top = new Float32Array(N),
    bed = new Float32Array(N),
    ground = new Array(N).fill('bed'),
    variant = new Uint8Array(N),
    ice = new Uint8Array(N);
  each((x, y, k) => {
    variant[k] = Math.floor(rnd(x, y, 7) * 40);
    // the sea bed falls away from the coasts; the near rim stays deep enough to carry the names of the months
    bed[k] = -8 * clamp(Math.round(dist[k] * 0.72 + (fbm(x * 0.4, y * 0.4, 13) - 0.5) * 3.2 * Math.min(1, dist[k] / 2.5)), y === H - 1 ? 3 : 1, 6);
    top[k] = bed[k];
    if (!land[k]) {
      ice[k] =
        x > 0 &&
        y > 0 &&
        x < W - 1 &&
        y < H - 1 &&
        fbm(x * 0.36, y * 0.36, 21) + noise(x * 1.4, y * 1.4, 22) * 0.16 > 0.62 + Math.max(0, temp[k] + 0.9) * 1.5
          ? 1
          : 0;
      return;
    }
    top[k] = zOf(k);
    const kind = climate(x, y),
      coast = shore[k] === 1;
    const drop = Math.max(...around(x, y).map((q) => level[k] - (land[q] ? level[q] : -1)));
    const beach = coast && level[k] === 0 && temp[k] > -0.45 && noise(x * 0.6, y * 0.6, 17) > 0.36;
    ground[k] = soil.has(k)
      ? 'soil'
      : kind === 'cold'
        ? level[k] >= 4 && drop >= 2
          ? 'peak'
          : 'snow'
        : beach
          ? 'sand'
          : kind === 'hot'
            ? 'desert'
            : level[k] >= 6 && drop >= 2
              ? temp[k] < -0.2
                ? 'peak'
                : temp[k] < 0.3
                  ? 'rock'
                  : 'dry'
              : kind === 'dry'
                ? 'dry'
                : 'grass';
  });

  // ---------------------------------------------------------------- bridges over straits one block wide
  const spans = [];
  each((x, y, k) => {
    if (land[k] || x < 2 || y < 2 || x > W - 3 || y > H - 3 || spans.length >= 5) return;
    for (const [d, key] of [
      [1, 'obj/bridge/0'],
      [W, 'obj/bridge/1'],
    ]) {
      const a = k - d,
        b = k + d,
        side = d === 1 ? W : 1;
      if (
        !land[a] ||
        !land[b] ||
        level[a] !== level[b] ||
        level[a] > 1 ||
        used[a] ||
        used[b] ||
        land[k - side] + land[k + side] > 0 ||
        spans.some((s) => Math.hypot(s[0] - x, s[1] - y) < 5)
      )
        continue;
      spans.push([x, y]);
      used[a] = used[b] = 1;
      add(key, x, y, { z: zOf(a), i: Math.max(cells[owner[a]].i, cells[owner[b]].i) });
      ice[k] = 0;
      return;
    }
  });

  // ---------------------------------------------------------------- woods, meadows and animals
  const count = {},
    placed = new Map();
  const choose = (list, r, x, y) => {
    // starting at a random one, the first that is neither next door nor used up
    for (let j = 0; j < list.length; j++) {
      const key = list[(Math.floor(r * list.length) + j) % list.length];
      if (
        (count[key] ?? 0) >= (LIMIT[key] ?? 99) ||
        (/low|rock|stump|spike|cluster|frostcap|glow/.test(key) && around(x, y).some((q) => placed.get(q) === key))
      )
        continue;
      count[key] = (count[key] ?? 0) + 1;
      placed.set(y * W + x, key);
      return key;
    }
    return null;
  };
  const herd = {};
  each((x, y, k) => {
    if (!land[k] || used[k]) return;
    const kind = climate(x, y),
      { tree, low, wild } = FLORA[kind],
      r = rnd(x, y, 41),
      wood = fbm(x * 0.3, y * 0.3, 43);
    if (level[k] >= 7 || (level[k] >= 5 && kind === 'cold')) return; // bare summits
    const veil =
      homes.some(([a, b]) => x + 0.5 - a >= -0.5 && y + 0.5 - b >= -0.5 && x + 0.5 - a < 2.6 && y + 0.5 - b < 2.6) ||
      clear.some(([a, b]) => x + 0.5 - a >= -0.1 && y + 0.5 - b >= -0.1 && x + 0.5 - a < 2.4 && y + 0.5 - b < 2.4);
    if (ground[k] === 'sand') {
      if (r < 0.24 && temp[k] > 0.35 && !veil) add(['obj/palm/0', 'obj/palm/2', 'obj/palm/3', 'obj/palm/1'][Math.floor(rnd(x, y, 45) * 4)], x, y);
      else if (r > 0.95) add('obj/sea_star/0', x, y);
      return;
    }
    const [thick, thin, small] = DENSITY[kind],
      p = wood > 0.5 ? thick : thin;
    if (r < p && !veil) {
      const key = choose(tree, rnd(x, y, 42), x, y);
      if (key) add(key, x, y);
    } else if (r < p + small) {
      const key = choose(low, rnd(x, y, 44), x, y);
      if (key) add(key, x, y);
    } else if (r > 0.9 && (herd[kind] ?? 0) < 4) {
      add(wild[((herd[kind] = (herd[kind] ?? 0) + 1), (herd[kind] - 1) % wild.length)], x, y, { frames: 2, fps: 1.2 });
    }
  });

  // ---------------------------------------------------------------- sea life
  const sea = [];
  each((x, y, k) => {
    if (land[k] || ice[k] || spans.some((s) => s[0] === x && s[1] === y)) return;
    const r = rnd(x, y, 11),
      t = temp[k],
      floor = { cast: false, i: -1, wet: true, z: bed[k] };
    if (dist[k] >= 1.4 && r < (t < -0.5 ? 0.05 : 0.13))
      add(
        t > 0.55
          ? ['obj/large_coral/0', 'obj/sea_star/0', 'obj/sea_grass/0'][Math.floor(rnd(x, y, 12) * 3)]
          : ['obj/sea_weed/0', 'obj/tall_sea_weed/0', 'obj/sea_grass/0'][Math.floor(rnd(x, y, 12) * 3)],
        x,
        y,
        floor,
      );
    else if (dist[k] < 1.5 && t > -0.5 && t < 0.62 && r < 0.05)
      add(r < 0.016 ? 'mob/mallard/idle' : 'obj/lilypad/0', x, y, { cast: false, i: -1, ...(r < 0.016 ? { frames: 2, fps: 1.1 } : {}) });
    else if (dist[k] >= 1.5) sea.push({ x, y, d: dist[k] });
  });
  for (const o of objects)
    if (o.i >= 0 && !o.wet && o.z >= 0 && !/bridge/.test(o.key)) o.z = zOf(Math.floor(o.y - 0.01) * W + Math.floor(o.x - 0.01));
  return {
    W,
    H,
    cells,
    land,
    owner,
    top,
    bed,
    ground,
    variant,
    ice,
    temp,
    dist,
    shore,
    level,
    objects,
    labels,
    sea,
    today,
    you,
    best,
    total: days.reduce((a, d) => a + d.count, 0),
  };
}
