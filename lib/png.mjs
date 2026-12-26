// Minimal PNG without dependencies: writes a palette whenever the colours fit in one, and reads back what it writes.
import zlib from 'node:zlib';

const CRC = new Uint32Array(256).map((_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
const crc = (b) => {
  let c = 0xffffffff;
  for (const x of b) c = CRC[(c ^ x) & 255] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};
const SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
function chunk(type, data) {
  const b = Buffer.alloc(data.length + 12);
  b.writeUInt32BE(data.length, 0);
  b.write(type, 4, 'latin1');
  Buffer.from(data).copy(b, 8);
  b.writeUInt32BE(crc(b.subarray(4, 8 + data.length)), 8 + data.length);
  return b;
}
const deflate = (raw) => zlib.deflateSync(raw, { level: 9, memLevel: 9 });

/** Encodes { w, h, px: RGBA }; with 256 colours or fewer it uses a palette of 1, 2, 4 or 8 bits. */
export function encodePNG({ w, h, px }) {
  const n = w * h;
  const index = new Map();
  const idx = new Uint8Array(n);
  const colors = [];
  let paletted = true;
  for (let i = 0; i < n; i++) {
    const a = px[i * 4 + 3];
    const key = a === 0 ? 0 : ((px[i * 4] << 24) | (px[i * 4 + 1] << 16) | (px[i * 4 + 2] << 8) | a) >>> 0;
    let k = index.get(key);
    if (k === undefined) {
      if (colors.length === 256) {
        paletted = false;
        break;
      }
      k = colors.length;
      index.set(key, k);
      colors.push(key);
    }
    idx[i] = k;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0);
  ihdr.writeUInt32BE(h, 4);
  if (!paletted) {
    ihdr[8] = 8;
    ihdr[9] = 6;
    const raw = Buffer.alloc((w * 4 + 1) * h);
    for (let y = 0; y < h; y++) Buffer.from(px.buffer, px.byteOffset + y * w * 4, w * 4).copy(raw, y * (w * 4 + 1) + 1);
    return Buffer.concat([SIG, chunk('IHDR', ihdr), chunk('IDAT', deflate(raw)), chunk('IEND', [])]);
  }
  // see-through colours go first, to keep tRNS short
  const order = colors.map((c, i) => i).sort((a, b) => (colors[a] & 255) - (colors[b] & 255));
  const pos = new Uint8Array(colors.length);
  order.forEach((c, i) => (pos[c] = i));
  const plte = Buffer.alloc(colors.length * 3);
  const trns = [];
  order.forEach((c, i) => {
    const v = colors[c];
    plte[i * 3] = v >>> 24;
    plte[i * 3 + 1] = (v >>> 16) & 255;
    plte[i * 3 + 2] = (v >>> 8) & 255;
    if ((v & 255) < 255) trns.push(v & 255);
  });
  const bits = colors.length <= 2 ? 1 : colors.length <= 4 ? 2 : colors.length <= 16 ? 4 : 8;
  ihdr[8] = bits;
  ihdr[9] = 3;
  const stride = Math.ceil((w * bits) / 8);
  const raw = Buffer.alloc((stride + 1) * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const at = y * (stride + 1) + 1 + ((x * bits) >> 3);
      raw[at] |= pos[idx[y * w + x]] << (8 - bits - ((x * bits) & 7));
    }
  const parts = [SIG, chunk('IHDR', ihdr), chunk('PLTE', plte)];
  if (trns.length) parts.push(chunk('tRNS', trns));
  parts.push(chunk('IDAT', deflate(raw)), chunk('IEND', []));
  return Buffer.concat(parts);
}

/** Brings { w, h, px } down to `max` colours: keeps the most used ones and moves the rest to the closest. */
export function quantize(img, max = 255) {
  const { px } = img,
    count = new Map();
  for (let i = 0; i < px.length; i += 4) {
    if (!px[i + 3]) continue;
    const k = ((px[i] << 24) | (px[i + 1] << 16) | (px[i + 2] << 8) | px[i + 3]) >>> 0;
    count.set(k, (count.get(k) ?? 0) + 1);
  }
  if (count.size <= max) return img;
  const all = [...count].sort((a, b) => b[1] - a[1]).map(([k]) => [k >>> 24, (k >>> 16) & 255, (k >>> 8) & 255, k & 255, k]);
  const d2 = (a, b) => (a[0] - b[0]) ** 2 * 0.6 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 * 0.4 + (a[3] - b[3]) ** 2;
  let keep = [];
  for (let gap = 220; gap >= 0 && keep.length < max; gap = gap > 4 ? gap * 0.6 : gap - 2) {
    keep = [];
    for (const c of all) if (keep.length < max && keep.every((q) => d2(q, c) >= gap)) keep.push(c);
  }
  const to = new Map(all.map((c) => [c[4], keep.reduce((a, q) => (d2(q, c) < d2(a, c) ? q : a), keep[0])]));
  const out = new Uint8ClampedArray(px.length);
  for (let i = 0; i < px.length; i += 4) {
    if (!px[i + 3]) continue;
    out.set(to.get(((px[i] << 24) | (px[i + 1] << 16) | (px[i + 2] << 8) | px[i + 3]) >>> 0).slice(0, 4), i);
  }
  return { ...img, px: out };
}

/** Decodes a palette or RGBA PNG as written by encodePNG. */
export function decodePNG(buf) {
  let o = 8,
    w = 0,
    h = 0,
    bits = 8,
    type = 6,
    plte = null,
    trns = null;
  const idat = [];
  while (o < buf.length) {
    const len = buf.readUInt32BE(o),
      t = buf.toString('latin1', o + 4, o + 8),
      d = buf.subarray(o + 8, o + 8 + len);
    if (t === 'IHDR') {
      w = d.readUInt32BE(0);
      h = d.readUInt32BE(4);
      bits = d[8];
      type = d[9];
    } else if (t === 'PLTE') plte = d;
    else if (t === 'tRNS') trns = d;
    else if (t === 'IDAT') idat.push(d);
    o += len + 12;
  }
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const px = new Uint8ClampedArray(w * h * 4);
  const stride = type === 6 ? w * 4 : Math.ceil((w * bits) / 8);
  for (let y = 0; y < h; y++) {
    const r = y * (stride + 1);
    if (raw[r] !== 0) throw new Error('unsupported PNG filter');
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      if (type === 6) {
        for (let k = 0; k < 4; k++) px[i + k] = raw[r + 1 + x * 4 + k];
        continue;
      }
      const v = (raw[r + 1 + ((x * bits) >> 3)] >> (8 - bits - ((x * bits) & 7))) & ((1 << bits) - 1);
      px[i] = plte[v * 3];
      px[i + 1] = plte[v * 3 + 1];
      px[i + 2] = plte[v * 3 + 2];
      px[i + 3] = trns && v < trns.length ? trns[v] : 255;
    }
  }
  return { w, h, px };
}
