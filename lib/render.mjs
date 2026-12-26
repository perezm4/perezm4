// Paints the archipelago at art resolution with the colour rules of the game: terrain with lips and strata, the sea
// bed seen through the water, sun shadows by day and banded pools of light by night. Pure JS on typed arrays.
import fs from 'node:fs';
import { decodePNG } from './png.mjs';
import { hash, rnd } from './world.mjs';

const ART = new URL('../art/', import.meta.url);
const { sprites: INDEX, faces: FACES, glyphs: GLYPHS, caps, digits } = JSON.parse(fs.readFileSync(new URL('pack.json', ART), 'utf8'));
/** The game's letters as rows of '#': plain, small capitals and the 3 x 5 digits. */
export const FONT = { glyphs: GLYPHS, caps, digits };
const PACK = decodePNG(fs.readFileSync(new URL('pack.png', ART)));
const GLOW = decodePNG(fs.readFileSync(new URL('glow.png', ART)));

/** The canvas in art px. It is shown at half size, so that an art px is one device px on a high density screen. */
export const VIEW = { w: 1692, h: 1070, x0: 670, y0: 96 };

// ---------------------------------------------------------------- colour helpers (0xRRGGBB)
const ch = (c) => [(c >> 16) & 255, (c >> 8) & 255, c & 255];
const rgb = (r, g, b) =>
  (Math.max(0, Math.min(255, Math.round(r))) << 16) | (Math.max(0, Math.min(255, Math.round(g))) << 8) | Math.max(0, Math.min(255, Math.round(b)));
export const mix = (a, b, t) => {
  const [r, g, l] = ch(a),
    [R, G, L] = ch(b);
  return rgb(r + (R - r) * t, g + (G - g) * t, l + (L - l) * t);
};
const shade = (c, f) => {
  const [r, g, b] = ch(c);
  return rgb(r * f, g * f, b * f);
};
const lum = (c) => {
  const [r, g, b] = ch(c);
  return (r * 0.3 + g * 0.59 + b * 0.11) / 255;
};
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16);
const bayer = (x, y) => BAYER[(y & 3) * 4 + (x & 3)];

// ---------------------------------------------------------------- sprites
export function sprite(key) {
  const s = INDEX[key];
  if (!s) throw new Error(`No sprite ${key}`);
  const [sx, sy, w, h, ax, ay] = s;
  return {
    key,
    w,
    h,
    ax,
    ay,
    at: (x, y) => {
      const i = ((sy + y) * PACK.w + sx + x) * 4;
      return PACK.px[i + 3] ? (PACK.px[i] << 16) | (PACK.px[i + 1] << 8) | PACK.px[i + 2] : -1;
    },
    alpha: (x, y) => (x < 0 || y < 0 || x >= w || y >= h ? 0 : PACK.px[((sy + y) * PACK.w + sx + x) * 4 + 3]),
    glow: (x, y) => GLOW.px[((sy + y) * GLOW.w + sx + x) * 4],
  };
}
export const hasSprite = (key) => key in INDEX;

const tiles = new Map();
/** The 32x16 top of a ground kind; dry grass is the green one, bleached by the sun. */
function tile(kind, v) {
  const id = `${kind}${v % 72}`;
  if (tiles.has(id)) return tiles.get(id);
  const n = { grass: 8, sand: 7, desert: 7, snow: 9, rock: 3, dirt: 3, soil: 2, ice: 4 };
  const base = kind === 'dry' ? 'grass' : kind === 'peak' ? 'snow' : kind === 'bed' ? 'sand' : kind;
  const s = sprite(`tile/${base}/${v % n[base]}`);
  const px = new Int32Array(512);
  for (let i = 0; i < 512; i++) {
    const c = s.at(i % 32, i >> 5);
    px[i] = c < 0 || kind !== 'dry' ? c : parched(c);
  }
  tiles.set(id, px);
  return px;
}
function parched(c) {
  const [r, g, b] = ch(c);
  return g > r && g > b ? rgb(r + (g - r) * 0.86, g * 0.93, b * 0.92) : c;
}
const styles = { ...FACES, bed: FACES.sand };
styles.dry = { ...FACES.grass, highlight: [0xd9cf6c, 0x968a46], lip: [0x9c9440, 0x6f6832], seam: [0x5a4a30, 0x42351f] };
styles.desert = { ...FACES.desert, lipRows: 2 }; // so that low steps show their strata too
styles.snow = { ...FACES.snow, lipRows: 5 };
styles.rock = { ...FACES.rock, stone: true };
styles.peak = {
  ...FACES.rock,
  stone: true,
  snowy: true,
  highlight: FACES.snow.highlight,
  lip: FACES.snow.lip,
  lipRows: 7,
  seam: [0x8b8fa6, 0x666a80],
};

function facePixel(st, side, dz, faceH, wx, wy) {
  if (dz === 0) return st.highlight[side];
  if (dz === faceH - 1 && faceH > 3) return st.bottom[side];
  const lip = st.lipRows + (st.lipRows > 5 ? (hash(wx >> 1, side) & 3) - 1 : 0); // snow hangs unevenly
  if (dz <= lip) return st.lip[side];
  if (dz === lip + 1 && st.lipRows > 0) return st.seam[side];
  if (st.stone) return stone(st, side, wx, wy);
  const band = st.body[Math.floor((dz - lip - 2) / 16) % st.body.length];
  const h = hash(wx, wy, side) & 255;
  return h < 14 ? shade(band[side], 0.88) : h > 246 ? shade(band[side], 1.08) : band[side];
}

/** Mountain rock: uneven courses with joints, worn ledges and a little snow caught on them. */
function stone(st, side, wx, wy) {
  const bend = Math.floor(rnd(wx >> 3, side, 51) * 4);
  const course = Math.floor((wy + bend) / 8),
    r = wy + bend - course * 8;
  const shift = hash(course, side, 52) % 13,
    slab = Math.floor((wx + shift) / 13),
    q = wx + shift - slab * 13;
  const tone = 0.9 + rnd(course, slab, side) * 0.2;
  if (r === 0) return rnd(course, wx >> 2, 53) < (st.snowy ? 0.3 : 0.08) ? (side ? 0xb4bfd2 : 0xeaf0f6) : shade(st.body[0][side], tone * 1.16);
  if (r === 7 || (q === 0 && rnd(course, slab, 54) < 0.7)) return shade(st.body[0][side], 0.72);
  return shade(st.body[0][side], tone);
}

// ---------------------------------------------------------------- water
const UW = [
  [0x8fc7b4, 0x4f8f95],
  [0x74a9a2, 0x447f88],
  [0x5c979a, 0x376d79],
]; // top, lit face, shaded face: shallow, deep
const FOAM = 0xd9f5ee;
const TROPIC = [0x9fe0c4, 0x3f9c9c],
  POLAR = [0x86b4cf, 0x3c6a93];
/** The sea bed through the water; `t` is the temperature in five steps, -2 to 2. */
const underwater = (plane, depth, c = -1, t = 0) => {
  const deep = Math.max(0, Math.min(1, (depth - 5) / 41));
  let out = mix(UW[plane][0], UW[plane][1], deep);
  if (t) out = mix(out, shade(mix(...(t > 0 ? TROPIC : POLAR), deep), [1, 0.82, 0.66][plane]), Math.abs(t) * 0.36);
  return c < 0 ? out : shade(out, 1 + (lum(c) / 0.88 - 1) * 0.3);
};

// ---------------------------------------------------------------- terrain
export const KIND = { none: 0, top: 1, left: 2, right: 3, glass: 4, cut: 5 };
const HALF = [2, 4, 6, 8, 10, 12, 14, 16, 16, 14, 12, 10, 8, 6, 4, 2];

/** Paints every column back to front. `top` are the column heights (px over the water; the bed is negative). */
export function paintTerrain(world, top, ground) {
  const { W, H, variant } = world;
  const { w, h, x0, y0 } = VIEW;
  const n = w * h;
  const L = {
    w,
    h,
    col: new Int32Array(n).fill(-1),
    kind: new Uint8Array(n),
    wet: new Uint8Array(n),
    cell: new Int32Array(n).fill(-1),
    z: new Float32Array(n),
  };
  const put = (px, py, c, kind, cell, z, wet) => {
    if (px < 0 || py < 0 || px >= w || py >= h) return;
    const i = py * w + px;
    L.col[i] = c;
    L.kind[i] = kind;
    L.cell[i] = cell;
    L.z[i] = z;
    L.wet[i] = wet ? 1 : 0;
  };
  /** Temperature step of a block of sea, dithered so that one colour fades into the next. */
  const warm = (k, px, py) => {
    const v = world.temp[k] * 2.4;
    return Math.max(-2, Math.min(2, Math.floor(v + bayer(px, py))));
  };
  const hAt = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? -999 : top[y * W + x]);

  // the far walls of the water, seen through it
  for (let side = 0; side < 2; side++)
    for (let u = 0; u < (side ? W : H); u++) {
      const x = side ? u : 0,
        y = side ? 0 : u,
        k = y * W + x,
        deep = -top[k];
      for (let c = 0; c < 16; c++) {
        const px = side ? x0 + x * 16 + c : x0 - y * 16 - 16 + c;
        const from = y0 + (x + y) * 8 + 7 - ((side ? 15 - c : c) >> 1);
        for (let d = 0; d < deep; d++)
          put(
            px,
            from + d,
            d === 0 ? mix(UW[0][0], FOAM, 0.75) : mix(underwater(side ? 1 : 2, d + 8, -1, warm(k, px, from + d)), 0x2f6470, 0.12),
            KIND.glass,
            k,
            -d,
            true,
          );
      }
    }

  for (let s = 0; s <= W + H - 2; s++)
    for (let x = Math.max(0, s - H + 1); x <= Math.min(W - 1, s); x++) {
      const y = s - x,
        k = y * W + x,
        z = top[k],
        kind = ground[k],
        wet = z < 0;
      const cx = x0 + (x - y) * 16,
        ty = y0 + (x + y) * 8 - z;
      const tex = tile(kind, variant[k]);
      const hL = hAt(x, y + 1),
        hR = hAt(x + 1, y);
      const rimL = hAt(x - 1, y) < z,
        rimR = hAt(x, y - 1) < z;
      // --- top
      for (let r = 0; r < 16; r++)
        for (let c = 16 - HALF[r]; c < 16 + HALF[r]; c++) {
          let col = tex[r * 32 + c];
          if (wet) col = underwater(0, -z, col, warm(k, cx - 16 + c, ty + r));
          const edge = c - (16 - HALF[r]) < 2 ? 1 : 16 + HALF[r] - 1 - c < 2 ? 2 : 0;
          if (r < 8 && edge)
            col = shade(col, (edge === 1 ? rimL : rimR) && !wet ? 0.9 : wet ? 0.955 : kind === 'sand' || kind === 'desert' ? 0.955 : 0.925);
          else if (r >= 8 && edge === 1 && hL < z && !wet) col = mix(col, 0xffffff, 0.14);
          else if (r >= 8 && edge === 2 && hR < z && !wet) col = mix(col, 0xffffff, 0.06);
          put(cx - 16 + c, ty + r, col, KIND.top, k, z, wet);
        }
      // --- the two visible faces
      for (let side = 0; side < 2; side++) {
        const hn = side ? hR : hL;
        if (hn >= z || hn === -999) continue;
        const faceH = z - hn;
        for (let c = 0; c < 16; c++) {
          const px = side ? cx + c : cx - 16 + c;
          const from = ty + 9 + ((side ? 15 - c : c) >> 1);
          for (let dz = 0; dz < faceH; dz++) {
            const zz = z - dz - 0.5;
            let col = facePixel(styles[kind], side, dz, faceH, px, from + dz);
            if (zz < 0) col = zz > -2 && !wet ? FOAM : underwater(side + 1, -zz, wet ? -1 : col, warm(k, px, from + dz));
            put(px, from + dz, col, side ? KIND.right : KIND.left, k, zz, zz < 0);
          }
        }
      }
      if (wet && world.ice[k]) floe(x, y, k, cx, y0 + (x + y) * 8 - 2);
    }
  /** A plate of ice afloat: two px over the water and five under it. */
  function floe(x, y, k, cx, ty) {
    const tex = tile('ice', variant[k] % 4),
      open = (a, b) => !world.ice[b * W + a];
    for (let r = 0; r < 16; r++)
      for (let c = 16 - HALF[r]; c < 16 + HALF[r]; c++) {
        const near = c < 16 ? 16 - HALF[r] + 1 >= c : c >= 16 + HALF[r] - 2;
        let col = mix(tex[r * 32 + c] < 0 ? 0xdff1fb : tex[r * 32 + c], 0xeef8ff, 0.5);
        if (near && (r < 8 ? (c < 16 ? open(x - 1, y) : open(x, y - 1)) : c < 16 ? open(x, y + 1) : open(x + 1, y))) col = 0xffffff;
        put(cx - 16 + c, ty + r, col, KIND.top, k, 2, false);
      }
    for (let side = 0; side < 2; side++) {
      const q = side ? k + 1 : k + W;
      if (world.ice[q] || top[q] > 2) continue;
      for (let c = 0; c < 16; c++) {
        const px = side ? cx + c : cx - 16 + c,
          from = ty + 9 + ((side ? 15 - c : c) >> 1);
        for (let d = 0; d < 7; d++)
          put(
            px,
            from + d,
            d < 2 ? [0xc4e2f4, 0x9cc4e0][side] : d === 2 ? FOAM : mix([0x9fd3e8, 0x78b0cf][side], 0x4f86a6, (d - 2) / 6),
            side ? KIND.right : KIND.left,
            k,
            2 - d,
            d >= 2,
          );
      }
    }
  }

  // --- the cut sides of the diorama: water like glass, then sand, earth and rock down to a ragged underside
  const depthAt = (t, side, along) => {
    const u = along + (side ? 4096 : 0);
    const wave = (step, seed) => {
      const a = Math.floor(u / step),
        f = u / step - a,
        q = f * f * (3 - 2 * f);
      return rnd(a, seed) * (1 - q) + rnd(a + 1, seed) * q - 0.5;
    };
    const v = 34 + 74 * Math.pow(t, 0.9) + wave(112, 31) * 56 + wave(41, 32) * 30 + wave(15, 36) * 12 + (rnd(u >> 2, 33) - 0.5) * 6;
    return Math.round(v / 2) * 2;
  };
  for (let side = 0; side < 2; side++)
    for (let u = 0; u < (side ? H : W); u++) {
      const x = side ? W - 1 : u,
        y = side ? u : H - 1,
        k = y * W + x,
        bed = -top[k];
      const cx = x0 + (x - y) * 16,
        ty = y0 + (x + y) * 8;
      for (let c = 0; c < 16; c++) {
        const px = side ? cx + c : cx - 16 + c;
        const from = ty + 9 + ((side ? 15 - c : c) >> 1);
        const along = side ? (H - 1 - u) * 16 + c : u * 16 + c; // from the front corner (right side) or the left one
        const t = side ? 1 - along / (H * 16) : along / (W * 16);
        const bottom = Math.max(bed + 16, bed * 0.5 + depthAt(t, side, along & ~3));
        const corner = side ? c < 1 && u === H - 1 : c > 14 && u === W - 1;
        for (let d = 0; d < bottom; d++) {
          const i = (from + d) * w + px;
          let col;
          if (d < bed) {
            const seen = L.col[i] < 0 ? underwater(0, bed, -1, warm(k, px, from + d)) : L.col[i];
            col = d === 0 ? mix(FOAM, 0xffffff, 0.4) : d === 1 ? mix(seen, FOAM, 0.55) : side ? mix(seen, 0x2f6674, 0.42) : mix(seen, 0x9fd8cc, 0.2);
            if (d > 1 && (hash(px >> 1, (from + d) >> 1, 3) & 255) < 3) col = mix(col, FOAM, 0.5);
            if (corner) col = mix(col, 0xffffff, 0.35);
          } else {
            const e = d - bed,
              wob = Math.floor(rnd(along >> 2, side, 35) * 3);
            const band = e < 6 + wob ? [0xe9d592, 0xb9a26c] : e < 28 + wob * 2 ? [0x875145, 0x633f33] : [0x5e5c6c, 0x444252];
            col = band[side];
            if (e === 0) col = side ? 0xd6c184 : 0xfff0ad;
            const g = hash(px >> 1, (from + d) >> 1, 41) & 255;
            if (g < 26) col = shade(col, 0.86);
            else if (g > 236) col = shade(col, 1.12);
            if (d >= bottom - 2) col = shade(band[side], 0.6);
          }
          put(px, from + d, col, d < bed ? KIND.glass : KIND.cut, k, -d, d < bed);
        }
      }
    }
  return L;
}

/** World point (cells, and px of height) of a painted pixel; under the water, of the surface above it. */
function worldOf(L, W, i, surface) {
  const sx = (i % L.w) + 0.5 - VIEW.x0,
    sy = Math.floor(i / L.w) + 0.5 - VIEW.y0;
  const a = sx / 16,
    k = L.cell[i],
    kind = L.kind[i];
  if (surface && L.wet[i]) {
    const b = sy / 8;
    return [(a + b) / 2, (b - a) / 2, 0];
  }
  if (kind === KIND.left) {
    const y = Math.floor(k / W) + 1;
    return [a + y, y + 0.01, (a + y + y) * 8 - sy];
  }
  if (kind === KIND.right) {
    const x = (k % W) + 1;
    return [x + 0.01, x - a, (x + x - a) * 8 - sy];
  }
  const b = (sy + L.z[i]) / 8;
  return [(a + b) / 2, (b - a) / 2, L.z[i]];
}

// ---------------------------------------------------------------- sun
const PHI = (18 * Math.PI) / 180,
  LEN = 0.95;
const S = [Math.cos(PHI) * LEN, Math.sin(PHI) * LEN * 0.5]; // screen px of shadow per px of height
const U = [-Math.sin(PHI) * 1.3, Math.cos(PHI) * 0.65]; //     and per px of width
const TINT = [0.67, 0.67, 0.79];

/** Marks the shaded pixels: 0 lit, else 1 + the index of the day (contribution cell) that casts the shadow. */
export function castShadows(L, world, top, objects) {
  const { W, H } = world;
  const out = new Int16Array(L.col.length);
  const dx = (S[0] / 16 + S[1] / 8) / 2,
    dy = (S[1] / 8 - S[0] / 16) / 2;
  const max = Math.max(...top);
  for (let i = 0; i < out.length; i++) {
    const kind = L.kind[i];
    if (kind !== KIND.top && kind !== KIND.left) continue;
    const [x, y, z] = worldOf(L, W, i, true);
    for (let t = 2; z + t < max; t += 2) {
      const X = Math.floor(x - dx * t),
        Y = Math.floor(y - dy * t);
      if (X < 0 || Y < 0 || X >= W || Y >= H) break;
      if (top[Y * W + X] > z + t) {
        out[i] = world.land[Y * W + X] ? world.owner[Y * W + X] + 1 : 1;
        break;
      }
    }
  }
  const det = U[0] * S[1] - U[1] * S[0];
  for (const o of objects) {
    if (!o.cast) continue;
    const f = frameKeys(o, false)[0],
      sp = sprite(f),
      own = 1 + world.cells.findIndex((c) => c.i === o.i);
    const bx = VIEW.x0 + (o.x - o.y) * 16,
      by0 = VIEW.y0 + (o.x + o.y) * 8;
    const reach = sp.h + 40;
    for (let py = Math.max(0, Math.floor(by0 - o.z - 60)); py < Math.min(L.h, by0 + reach * 0.4 + 30); py++)
      for (let px = Math.max(0, Math.floor(bx - 40)); px < Math.min(L.w, bx + reach + 30); px++) {
        const i = py * L.w + px;
        if (out[i] || (L.kind[i] !== KIND.top && L.kind[i] !== KIND.left)) continue;
        const z = L.wet[i] ? 0 : L.kind[i] === KIND.top ? L.z[i] : worldOf(L, W, i, true)[2];
        const ex = px + 0.5 - bx,
          ey = py + 0.5 - (by0 - z);
        const u = (ex * S[1] - ey * S[0]) / det,
          t = (U[0] * ey - U[1] * ex) / det;
        if (t < 0) continue;
        if (sp.alpha(Math.floor(sp.ax + 0.5 + u), Math.floor(sp.ay - (t + z - o.z))) > 128) out[i] = own || 1;
      }
  }
  return out;
}

// ---------------------------------------------------------------- night
const AMBIENT = [0.34, 0.41, 0.66];
const band4 = (v, d) => Math.min(1, Math.floor(v * 5 + d) / 5);
/** Light (rgb gain) at a world point; `n` is the axis a face looks along ('x', 'y') or null, `soak` how much of the
 * lamplight the surface takes. Lamps pull the ambient toward their own colour, so nothing burns out. */
function lightAt(lights, x, y, z, n, dither, soak = 1) {
  let dark = 1,
    sum = 0;
  const c = [0, 0, 0];
  for (const l of lights) {
    const ex = (l.x - x) * 16,
      ey = (l.y - y) * 16,
      ez = l.z - z;
    const d2 = ex * ex + ey * ey + ez * ez * 0.6;
    if (d2 >= l.r * l.r) continue;
    let f = (1 - d2 / (l.r * l.r)) ** 2;
    if (n === 'x') f *= ex > 0 ? 1 : 0.15;
    else if (n === 'y') f *= ey > 0 ? 1 : 0.15;
    f = band4(f, dither) * l.k * soak;
    dark *= 1 - Math.min(0.94, f);
    sum += f;
    for (let k = 0; k < 3; k++) c[k] += (l.color[k] / 255) * f;
  }
  return sum ? AMBIENT.map((v, k) => v * dark + Math.min(1, (c[k] / sum) * 1.06 + 0.06) * (1 - dark)) : [...AMBIENT];
}
export const lightsOf = (objects) =>
  objects.filter((o) => o.light).map((o) => ({ ...o.light, x: o.x + (o.light.dx ?? 0), y: o.y + (o.light.dy ?? 0), z: o.z + o.light.z }));

/** Final colours of a terrain layer: sunlit with shadows, or moonlit with the lamps on. */
export function shadeTerrain(L, world, shadow, lights) {
  const out = new Int32Array(L.col.length).fill(-1);
  for (let i = 0; i < out.length; i++) {
    const c = L.col[i];
    if (c < 0) continue;
    if (!lights) {
      const [r, g, b] = ch(c);
      out[i] = shadow[i] ? rgb(r * TINT[0], g * TINT[1], b * TINT[2]) : c;
      continue;
    }
    const [x, y, z] = worldOf(L, world.W, i, true),
      kind = L.kind[i];
    const g = lightAt(
      lights,
      x,
      y,
      z,
      kind === KIND.right ? 'x' : kind === KIND.left ? 'y' : null,
      bayer(i % L.w, Math.floor(i / L.w)),
      L.wet[i] ? 0.55 : 1,
    );
    const [r, gg, b] = ch(c);
    const m = shadow[i] && kind === KIND.top ? 0.86 : 1;
    out[i] = rgb(r * g[0] * m, gg * g[1] * m, b * g[2] * m);
  }
  return out;
}

// ---------------------------------------------------------------- objects
/** Sprite keys of an object's animation frames. */
export function frameKeys(o, night) {
  if (night && hasSprite(`${o.key}@lit`)) return [`${o.key}@lit`];
  if (o.sway) return [`${o.key}~1`, o.key, `${o.key}~3`].filter(hasSprite);
  if (o.frames > 1) return [...Array(o.frames).keys()].map((f) => (hasSprite(`${o.key}@${f}`) ? `${o.key}@${f}` : `${o.key}/${f}`));
  return [hasSprite(o.key) ? o.key : `${o.key}/0`];
}

/** Horizontal strip with every frame of an object, lit for where it stands. */
export function objectStrip(o, lights, hidden = () => false, still = false) {
  const keys = frameKeys(o, !!lights),
    list = (still ? [keys[o.sway ? keys.length >> 1 : 0]] : keys).map(sprite);
  let l = 99,
    t = 999,
    r = -99,
    b = -99;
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
    px = new Uint8ClampedArray(w * list.length * h * 4);
  // two samples of the light, left and right of the sprite, rounded so that alike objects share an image
  const side = (d) => lightAt(lights, o.x + d, o.y - d, o.z + h * 0.35, null, 0.5).map((v) => Math.round(v * 9) / 9);
  const gl = lights && side(-0.4),
    gr = lights && side(0.4);
  const [ox, oy] = placeOf(o);
  list.forEach((s, f) => {
    for (let y = 0; y < s.h; y++)
      for (let x = 0; x < s.w; x++) {
        const a = s.alpha(x, y);
        if (!a || hidden(ox + x - s.ax, oy + y - s.ay)) continue;
        let c = s.at(x, y);
        if (o.wet) c = mix(c, 0x67a49f, Math.min(0.78, 0.46 - o.z / 110));
        if (lights) {
          const e = Math.min(1, s.glow(x, y) / 200),
            u = Math.floor(((x - s.ax - l + 0.5) / w) * 4 + bayer(x, y)) / 4,
            q = gl.map((v, k) => v + (gr[k] - v) * u),
            [R, G, B] = ch(c);
          c = rgb(R * Math.max(q[0], e), G * Math.max(q[1], e), B * Math.max(q[2], e));
        }
        const i = ((y - s.ay - t) * w * list.length + f * w + x - s.ax - l) * 4;
        px[i] = c >> 16;
        px[i + 1] = (c >> 8) & 255;
        px[i + 2] = c & 255;
        px[i + 3] = a;
      }
  });
  return { img: { w: w * list.length, h, px }, w, h, dx: l, dy: t, n: list.length };
}
/** Tells whether the terrain in front of an object, higher than its ground, covers a pixel. */
export function hiddenBy(L, world, o) {
  return (px, py) => {
    if (px < 0 || py < 0 || px >= L.w || py >= L.h) return false;
    const i = py * L.w + px,
      k = L.cell[i];
    if (k < 0 || L.wet[i] || L.kind[i] > KIND.right) return false;
    return (k % world.W) + Math.floor(k / world.W) > o.s && L.z[i] > o.z + 2;
  };
}
/** Where an object's ground point lands on the image. */
export const placeOf = (o) => [Math.round(VIEW.x0 + (o.x - o.y) * 16), Math.round(VIEW.y0 + (o.x + o.y) * 8 - o.z)];

// ---------------------------------------------------------------- text (the game's pixel font)
export function textImage(text, { ink = 0xfefefe, outline = 0x1a1418, scale = 1 } = {}) {
  const rows = Array.from({ length: 9 }, () => '');
  for (const [i, c] of [...text].entries()) {
    const g = c === ' ' ? Array(9).fill('...') : (GLYPHS[c] ?? GLYPHS['?']);
    for (let r = 0; r < 9; r++) rows[r] += (i ? '.' : '') + g[r];
  }
  const W = rows[0].length,
    on = (x, y) => rows[y]?.[x] === '#';
  const w = (W + 2) * scale,
    h = 11 * scale,
    px = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const gx = Math.floor(x / scale) - 1,
        gy = Math.floor(y / scale) - 1;
      let c = on(gx, gy) ? ink : -1;
      if (c < 0 && outline >= 0)
        for (let j = -1; j <= 1 && c < 0; j++)
          for (let i = -1; i <= 1; i++)
            if (on(gx + i, gy + j)) {
              c = outline;
              break;
            }
      if (c < 0) continue;
      px.set([c >> 16, (c >> 8) & 255, c & 255, 255], (y * w + x) * 4);
    }
  return { w, h, px };
}

/** Lettering along a rim that runs down-right: one pixel down every two across. */
export function slantImage(text, opts) {
  const t = textImage(text, opts),
    h = t.h + ((t.w - 1) >> 1),
    px = new Uint8ClampedArray(t.w * h * 4);
  for (let y = 0; y < t.h; y++)
    for (let x = 0; x < t.w; x++) px.set(t.px.subarray((y * t.w + x) * 4, (y * t.w + x) * 4 + 4), ((y + (x >> 1)) * t.w + x) * 4);
  return { w: t.w, h, px };
}
