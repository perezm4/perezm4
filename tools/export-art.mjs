// Exports from ISO CORE only the art that the archipelago uses (runs locally; the game is never modified).
//   node tools/export-art.mjs path/to/the/game
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { encodePNG } from '../lib/png.mjs';

const game = path.resolve(process.argv[2] ?? '../ISO CORE');
const out = path.join(path.dirname(fileURLToPath(import.meta.url)), '../art');
const { createServer } = await import(pathToFileURL(path.join(game, 'node_modules/vite/dist/node/index.js')).href);
const server = await createServer({
  root: game,
  configFile: false,
  cacheDir: path.join(os.tmpdir(), 'isocore-export'),
  logLevel: 'error',
  appType: 'custom',
  server: { middlewareMode: true, hmr: false, watch: null, ws: false },
  optimizeDeps: { noDiscovery: true, include: [] },
});
const load = (p) => server.ssrLoadModule(p);
const [art, atlas, terrain, blocks, font, iso, house, util, mat] = await Promise.all(
  [
    '/src/art/index.ts',
    '/src/art/atlas.ts',
    '/src/art/terrain.ts',
    '/src/world/blocks.ts',
    '/src/ui/font.ts',
    '/src/art/lib/buildingsIso.ts',
    '/src/art/lib/buildingsHouse.ts',
    '/src/art/lib/buildingsUtil.ts',
    '/src/art/lib/buildingsMat.ts',
  ].map(load),
);
const report = await art.generateArt();
if (report.failed.length)
  console.warn(
    'generators that failed:',
    report.failed.map((f) => f.module),
  );

const range = (n) => [...Array(n).keys()];
const TREES = [
  'oak/0',
  'oak/1',
  'birch/0',
  'birch/1',
  'pine/0',
  'pine/1',
  'snow_pine/0',
  'snow_pine/1',
  'maple/0',
  'maple/1',
  'palm/0',
  'palm/1',
  'palm/2',
  'palm/3',
  'oasis_tree/0',
];
const PLANTS = [
  'tall_grass/0',
  'tall_grass/1',
  'tall_grass/2',
  'flower_sunn/0',
  'flower_spiral/0',
  'flower_trumpet/0',
  'flower_glow/0',
  'berry_bush/0',
  'crop_wheat/3',
  'crop_pumpkin/4',
  'crop_carrot/3',
  'cattails/0',
  'dead_plant/0',
  'chili_plant/0',
  'frogtuft_plant/0',
];
const keys = [
  ...TREES.flatMap((k) => [`obj/${k}`, ...[0, 1, 3, 4].map((i) => `obj/${k}~${i}`)]),
  ...PLANTS.flatMap((k) => [`obj/${k}`, `obj/${k}~1`, `obj/${k}~3`]),
  ...[
    'stone_rock/0',
    'stone_rock/1',
    'pebbles/0',
    'pebbles/1',
    'cairn_stone/0',
    'ice_spike/0',
    'ice_spike/1',
    'rimeglass_cluster/0',
    'grotto_crystal/0',
    'stump/0',
    'mush_toadstool/0',
    'hedge/0',
    'well/0',
    'bee_hive/0',
    'scarecrow/0',
    'great_telescope/0',
    'sign_post/0',
    'camp_tent/0',
    'woodpile/0',
    'large_coral/0',
    'sea_star/0',
    'lilypad/0',
    'bridge/0',
    'bridge/1',
    'cactus/0',
    'cactus/1',
    'house/0',
    'grove_frostcap/0',
    'grove_frostcap/1',
    'mush_frostcap/0',
    'ice_column/0',
    'ice_column/1',
    'frost_lamp/0',
    'barrel/0',
    'crate/0',
    'crate/1',
    'ruins/arch/0',
    'ruins/pillar/0',
    'ruins/pillar/1',
    'ruins/pillar/2',
    'ruins/statue/0',
    'ruins/rubble/0',
    'pine_sapling/1',
    'oak_sapling/1',
    'birch_sapling/1',
    'maple_sapling/1',
    'palm_sapling/1',
  ].map((k) => `obj/${k}`),
  ...range(4).flatMap((i) => [
    `obj/windmill/0@${i}`,
    `obj/camp_fire/0@${i}`,
    `obj/torch/0@${i}`,
    `obj/festival_post/0@${i}`,
    `obj/festival_lantern/0@${i}`,
    `obj/sea_weed/0@${i}`,
    `obj/tall_sea_weed/0@${i}`,
    `obj/sea_grass/0@${i}`,
    `fx/smoke@${i}`,
    `fx/ripple@${i}`,
    `fx/splash@${i}`,
    `mob/gloamwing/fly/${i}`,
  ]),
  ...range(2).flatMap((i) => [
    `obj/wood_lantern/0@${i}`,
    `mob/fish/swim/${i}`,
    `mob/shark/swim/${i}`,
    `mob/mallard/idle/${i}`,
    `mob/mallard/fly/${i}`,
    `mob/wild_sheep/graze/${i}`,
    `mob/fox/idle/${i}`,
    `mob/snow_fox/idle/${i}`,
    `mob/deer/idle/${i}`,
    `mob/butterfly/fly/${i}`,
    `mob/ash_crow/fly/${i}`,
    ...[
      'snow_hare',
      'ptarmigan',
      'woolly_yak',
      'dune_tortoise',
      'fennec',
      'armadillo',
      'hare',
      'hedgehog',
      'squirrel',
      'wild_goose',
      'pheasant',
      'frog',
      'frost_elk',
      'sun_lizard',
    ].map((m) => `mob/${m}/idle/${i}`),
    `mob/icefish/swim/${i}`,
    `mob/vulture/fly/${i}`,
  ]),
  ...range(12).flatMap((i) => [`obj/main_pillar/0@${i}`, `obj/teleport_pillar/0@${i}`]),
  'fx/firefly',
  ...['glyph/quick/character', 'glyph/quick/journal', 'glyph/quick/skills', 'glyph/quick/home', 'ui/page/items', 'ui/pill/kindling'],
  ...['grass_block', 'chest', 'hand_lantern'].map((k) => `item/${k}`),
].filter((k) => atlas.spriteBuffer(k) || (console.warn('missing', k), false));

const items = keys.map((key) => {
  const buf = atlas.spriteBuffer(key),
    s = atlas.getSprite(key),
    m = atlas.spriteMaterial(key);
  const glow = new Uint8Array(buf.w * buf.h);
  if (m)
    for (let y = 0; y < buf.h; y++) for (let x = 0; x < buf.w; x++) glow[y * buf.w + x] = buf.alphaAt(x, y) ? (buf.matAt(x, y)?.emissive ?? 0) : 0;
  return { key, buf, ax: s.ax, ay: s.ay, glow };
});

// The player, dressed for each season (the game's own wardrobe).
const [{ dressPose }, { poseFor, DIR_VIEW }] = await Promise.all(['/src/art/lib/armourLook.ts', '/src/art/lib/player_poses.ts'].map(load));
const OUTFITS = {
  winter: { head: { shape: 'cap', palette: 'fur' }, body: 'lanternbearer', feet: 'leather' },
  spring: { head: { shape: 'hat', palette: 'gardener_hat' }, body: 'gardener', feet: 'clogs' },
  summer: { head: { shape: 'hat', palette: 'sunweave' }, body: 'sunweave', feet: 'leather' },
  autumn: { head: { shape: 'cap', palette: 'leather' }, body: 'wayfarer', feet: 'leather' },
};
for (const [season, look] of Object.entries(OUTFITS))
  for (const dir of [2, 3])
    for (const f of [0, 1]) {
      const [view, flip] = DIR_VIEW[dir],
        r = dressPose(poseFor('idle', view, f), flip, look);
      items.push({ key: `hero/${season}/${dir}/${f}`, buf: r.buf, ax: r.ax, ay: r.ay, glow: new Uint8Array(r.buf.w * r.buf.h) });
    }

// Small cottages: the house generator of the game, on plots of 1x1 and 2x2 blocks.
const COTTAGES = {
  'cottage/1': {
    cx: 0,
    cy: 0,
    a: 6.6,
    jetty: 0,
    e1: 0,
    plinth: 3,
    e: 12,
    over: 0.6,
    k: 1.35,
    door: { side: 'left', u: 4.6, w: 5, h: 8, arch: false },
    windows: [{ side: 'right', u: 4, v: 5, w: 5, h: 5 }],
    chimney: { d: 2.4, c: 2, rise: 4 },
    seed: 5,
  },
  'cottage/2': {
    cx: 0,
    cy: 0,
    a: 13,
    jetty: 0,
    e1: 0,
    plinth: 7,
    e: 21,
    over: 0.5,
    k: 1.35,
    door: { side: 'left', u: 13, w: 9, h: 14, arch: true },
    windows: [{ side: 'right', u: 8, v: 10, w: 8, h: 8 }],
    chimney: { d: 5.4, c: 3.2, rise: 7 },
    seed: 1,
  },
};
const lit = new Map([
  [mat.GLASS.dark, 0xffbf52],
  [mat.GLASS.mid, 0xffd98a],
  [mat.GLASS.glint, 0xfff3c4],
]);
for (const [key, spec] of Object.entries(COTTAGES)) {
  const sc = new iso.IsoScene(140, 150, 70, 118);
  house.drawCottage(sc, spec);
  const c = util.cropSprite(sc.finish(), 70, 118);
  const warm = c.buf.clone(),
    glow = new Uint8Array(c.buf.w * c.buf.h);
  for (let y = 0; y < c.buf.h; y++)
    for (let x = 0; x < c.buf.w; x++) {
      const w = c.buf.opaque(x, y) ? lit.get(c.buf.get(x, y)) : undefined;
      if (w !== undefined) {
        warm.set(x, y, w);
        glow[y * c.buf.w + x] = 255;
      }
    }
  items.push({ key, buf: c.buf, ax: c.ax, ay: c.ay, glow: new Uint8Array(glow.length) }, { key: `${key}@lit`, buf: warm, ax: c.ax, ay: c.ay, glow });
}

{
  const h = items.find((it) => it.key === 'obj/house/0'),
    warm = h.buf.clone(),
    glow = new Uint8Array(h.buf.w * h.buf.h);
  for (let y = 0; y < warm.h; y++)
    for (let x = 0; x < warm.w; x++) {
      const w = h.buf.opaque(x, y) ? lit.get(h.buf.get(x, y)) : undefined;
      if (w !== undefined) {
        warm.set(x, y, w);
        glow[y * warm.w + x] = 255;
      }
    }
  items.push({ ...h, key: 'obj/house/0@lit', buf: warm, glow });
}

// Ground textures (32x16 diamonds) and the colour rules of the cliffs.
const { B, BIO } = blocks;
const TILES = {
  grass: [B.grass, BIO.forest, 8],
  sand: [B.sand, BIO.forest, 7],
  desert: [B.sand, BIO.desert, 7],
  snow: [B.snow, BIO.snow_forest, 9],
  rock: [B.rock, BIO.forest, 3],
  dirt: [B.dirt, BIO.forest, 3],
  soil: [B.soil, BIO.forest, 2],
};
const { PixelBuffer } = await load('/src/art/pixel.ts');
const faces = {};
for (const [name, [block, biome, n]] of Object.entries(TILES)) {
  for (let v = 0; v < n; v++) {
    const t = terrain.topTile(block, v, biome),
      b = new PixelBuffer(32, 16);
    t.px.forEach((c, i) => c >= 0 && b.set(i % 32, i >> 5, c));
    items.push({ key: `tile/${name}/${v}`, buf: b, ax: 16, ay: 8, glow: new Uint8Array(512) });
  }
  faces[name] = terrain.faceStyle(block, biome);
}

for (let v = 0; v < 4; v++) {
  const b = atlas.spriteBuffer(`obj/ice_floor/${v}`),
    a = atlas.getSprite(`obj/ice_floor/${v}`);
  items.push({ key: `tile/ice/${v}`, buf: b, ax: a.ax, ay: a.ay, glow: new Uint8Array(b.w * b.h) });
}

// Shelf packing.
items.sort((a, b) => b.buf.h - a.buf.h || (a.key < b.key ? -1 : 1));
const W = 1024;
let x = 0,
  y = 0,
  shelf = 0;
const index = {};
for (const it of items) {
  if (x + it.buf.w > W) {
    x = 0;
    y += shelf;
    shelf = 0;
  }
  index[it.key] = [x, y, it.buf.w, it.buf.h, it.ax, it.ay];
  Object.assign(it, { x, y });
  x += it.buf.w;
  shelf = Math.max(shelf, it.buf.h);
}
const H = y + shelf,
  px = new Uint8ClampedArray(W * H * 4),
  gl = new Uint8ClampedArray(W * H * 4);
for (const it of items)
  for (let j = 0; j < it.buf.h; j++)
    for (let i = 0; i < it.buf.w; i++) {
      const s = (j * it.buf.w + i) * 4,
        d = ((it.y + j) * W + it.x + i) * 4;
      for (let k = 0; k < 4; k++) px[d + k] = it.buf.px[s + k];
      const e = it.glow[j * it.buf.w + i];
      if (e) {
        gl[d] = gl[d + 1] = gl[d + 2] = e;
        gl[d + 3] = 255;
      }
    }
const letter = (ch, smallCaps) => {
  const b = font.textImage(ch, { outline: null, smallCaps }),
    w = font.measureText(ch, 1, smallCaps);
  return range(9).map((r) =>
    range(w)
      .map((c) => (b.alphaAt(c + 1, r + 1) ? '#' : '.'))
      .join(''),
  );
};
const glyphs = Object.fromEntries([...font.fontCharset()].map((c) => [c, letter(c, false)]));
const caps = Object.fromEntries([...'abcdefghijklmnopqrstuvwxyz'].map((c) => [c, letter(c, true)]));
const { digitPixels, digitsWidth } = await load('/src/ui/hud/digits.ts');
const digits = Object.fromEntries(
  [...'0123456789/+-%'].map((c) => {
    const on = new Set(digitPixels(c).map(([a, b]) => `${a},${b}`));
    return [
      c,
      range(5).map((r) =>
        range(digitsWidth(c))
          .map((a) => (on.has(`${a},${r}`) ? '#' : '.'))
          .join(''),
      ),
    ];
  }),
);
fs.mkdirSync(out, { recursive: true });
fs.writeFileSync(path.join(out, 'pack.png'), encodePNG({ w: W, h: H, px }));
fs.writeFileSync(path.join(out, 'glow.png'), encodePNG({ w: W, h: H, px: gl }));
fs.writeFileSync(path.join(out, 'pack.json'), JSON.stringify({ sprites: index, faces, glyphs, caps, digits }));
console.log(`${items.length} sprites in ${W}x${H}, ${Object.keys(glyphs).length} glyphs`);
await server.close();
