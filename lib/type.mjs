// Text as outlines, read straight from the TrueType files of art/fonts, so that it looks the same on every screen.
import fs from 'node:fs';

const cache = {};
export function font(weight = 'Regular') {
  return (cache[weight] ??= new Font(fs.readFileSync(new URL(`../art/fonts/Inter-${weight}.ttf`, import.meta.url))));
}

class Font {
  constructor(b) {
    this.b = b;
    this.t = {};
    for (let i = 0; i < b.readUInt16BE(4); i++) {
      const o = 12 + 16 * i;
      this.t[b.toString('latin1', o, o + 4)] = b.readUInt32BE(o + 8);
    }
    this.em = b.readUInt16BE(this.t.head + 18);
    this.long = b.readInt16BE(this.t.head + 50);
    this.metrics = b.readUInt16BE(this.t.hhea + 34);
    this.paths = {};
    this.chars = {};
    const n = b.readUInt16BE(this.t.cmap + 2);
    let at;
    for (let i = 0; i < n; i++) {
      const o = this.t.cmap + 4 + 8 * i,
        q = this.t.cmap + b.readUInt32BE(o + 4);
      if (b.readUInt16BE(q) === 4) at = q;
    }
    this.cmap = at;
    this.pairs = this.kerning();
  }
  glyph(ch) {
    if (ch in this.chars) return this.chars[ch];
    const { b, cmap: q } = this,
      c = ch.codePointAt(0),
      n = b.readUInt16BE(q + 6) / 2;
    let id = 0;
    for (let i = 0; i < n; i++) {
      if (b.readUInt16BE(q + 14 + 2 * i) < c) continue;
      const start = b.readUInt16BE(q + 16 + 2 * n + 2 * i);
      if (start > c) break;
      const delta = b.readInt16BE(q + 16 + 4 * n + 2 * i),
        po = q + 16 + 6 * n + 2 * i,
        range = b.readUInt16BE(po);
      id = range ? b.readUInt16BE(po + range + 2 * (c - start)) : c;
      if (id) id = (id + delta) & 0xffff;
      break;
    }
    if (!id) throw new Error(`The font has no "${ch}"`);
    return (this.chars[ch] = id);
  }
  advance(id) {
    return this.b.readUInt16BE(this.t.hmtx + 4 * Math.min(id, this.metrics - 1));
  }
  outline(id) {
    const { b, t } = this,
      at = (i) => (this.long ? b.readUInt32BE(t.loca + 4 * i) : 2 * b.readUInt16BE(t.loca + 2 * i));
    if (at(id) === at(id + 1)) return [];
    let o = t.glyf + at(id);
    const n = b.readInt16BE(o);
    o += 10;
    if (n < 0) {
      // made of other glyphs, like the accented letters
      const all = [];
      let flags;
      do {
        flags = b.readUInt16BE(o);
        const g = b.readUInt16BE(o + 2);
        o += 4;
        let dx,
          dy,
          m = [1, 0, 0, 1];
        if (flags & 1) {
          dx = b.readInt16BE(o);
          dy = b.readInt16BE(o + 2);
          o += 4;
        } else {
          dx = b.readInt8(o);
          dy = b.readInt8(o + 1);
          o += 2;
        }
        const f = () => {
          const v = b.readInt16BE(o) / 16384;
          o += 2;
          return v;
        };
        if (flags & 8) {
          const s = f();
          m = [s, 0, 0, s];
        } else if (flags & 64) m = [f(), 0, 0, f()];
        else if (flags & 128) m = [f(), f(), f(), f()];
        for (const c of this.outline(g))
          all.push(c.map(([x, y, on]) => [Math.round(m[0] * x + m[2] * y) + dx, Math.round(m[1] * x + m[3] * y) + dy, on]));
      } while (flags & 32);
      return all;
    }
    const ends = Array.from({ length: n }, (_, i) => b.readUInt16BE(o + 2 * i)),
      count = ends.at(-1) + 1;
    o += 2 * n;
    o += 2 + b.readUInt16BE(o);
    const flags = [];
    while (flags.length < count) {
      const f = b[o++];
      flags.push(f);
      if (f & 8) for (let k = b[o++]; k > 0; k--) flags.push(f);
    }
    const axis = (short, same) => {
      let v = 0;
      return flags.map((f) => {
        if (f & short) v += f & same ? b[o++] : -b[o++];
        else if (!(f & same)) {
          v += b.readInt16BE(o);
          o += 2;
        }
        return v;
      });
    };
    const xs = axis(2, 16),
      ys = axis(4, 32);
    let from = 0;
    return ends.map((e) => {
      const c = [];
      for (let i = from; i <= e; i++) c.push([xs[i], ys[i], flags[i] & 1]);
      from = e + 1;
      return c;
    });
  }
  path(id) {
    if (id in this.paths) return this.paths[id];
    let d = '';
    for (const c of this.outline(id)) {
      const n = c.length,
        mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2],
        put = ([x, y]) => `${Math.round(x)} ${Math.round(-y)}`;
      let k = c.findIndex((p) => p[2]);
      const start = k < 0 ? mid(c[0], c[n - 1]) : c[k];
      if (k < 0) k = -1;
      d += `M${put(start)}`;
      for (let i = 1; i <= n; i++) {
        const p = c[(k + i + n) % n],
          q = c[(k + i + 1 + n) % n];
        if (p[2]) {
          if (i < n) d += `L${put(p)}`;
        } else {
          const to = i === n || (k < 0 && i === n) ? start : q[2] ? q : mid(p, q);
          d += `Q${put(p)} ${put(to)}`;
          if (q[2]) i++;
        }
      }
      d += 'Z';
    }
    return (this.paths[id] = d);
  }
  kerning() {
    const { b, t } = this,
      g = t.GPOS,
      u = (o) => b.readUInt16BE(o),
      feats = g + u(g + 6),
      looks = g + u(g + 8),
      wanted = new Set(),
      tables = [];
    for (let i = 0; i < u(feats); i++) {
      const o = feats + 2 + 6 * i;
      if (b.toString('latin1', o, o + 4) === 'kern') {
        const f = feats + u(o + 4);
        for (let k = 0; k < u(f + 2); k++) wanted.add(u(f + 4 + 2 * k));
      }
    }
    for (const w of wanted) {
      const l = looks + u(looks + 2 + 2 * w);
      for (let i = 0; i < u(l + 4); i++) {
        let s = l + u(l + 6 + 2 * i),
          type = u(l);
        if (type === 9) {
          type = u(s + 2);
          s += b.readUInt32BE(s + 4);
        }
        if (type === 2) tables.push(s);
      }
    }
    const covered = (o, id) => {
      if (u(o) === 1) {
        for (let i = 0; i < u(o + 2); i++) if (u(o + 4 + 2 * i) === id) return i;
      } else
        for (let i = 0; i < u(o + 2); i++) {
          const r = o + 4 + 6 * i;
          if (id >= u(r) && id <= u(r + 2)) return u(r + 4) + id - u(r);
        }
      return -1;
    };
    const classOf = (o, id) => {
      if (u(o) === 1) {
        const i = id - u(o + 2);
        return i >= 0 && i < u(o + 4) ? u(o + 6 + 2 * i) : 0;
      }
      for (let i = 0; i < u(o + 2); i++) {
        const r = o + 4 + 6 * i;
        if (id >= u(r) && id <= u(r + 2)) return u(r + 4);
      }
      return 0;
    };
    const bits = (v) => {
        let n = 0;
        for (; v; v &= v - 1) n++;
        return n;
      },
      memo = new Map();
    return (l, r) => {
      const key = l * 65536 + r;
      if (memo.has(key)) return memo.get(key);
      let out = 0;
      for (const s of tables) {
        const i = covered(s + u(s + 2), l);
        if (i < 0) continue;
        const f1 = u(s + 4),
          f2 = u(s + 6),
          n1 = bits(f1),
          size = 2 * (n1 + bits(f2)),
          adv = f1 & 4 ? 2 * bits(f1 & 3) : -1;
        let hit = -1;
        if (u(s) === 1) {
          const p = s + u(s + 10 + 2 * i);
          for (let k = 0; k < u(p); k++)
            if (u(p + 2 + k * (2 + size)) === r) {
              hit = p + 4 + k * (2 + size);
              break;
            }
          if (hit < 0) continue;
        } else hit = s + 16 + size * (classOf(s + u(s + 8), l) * u(s + 14) + classOf(s + u(s + 10), r));
        if (adv >= 0) out = b.readInt16BE(hit + adv);
        break;
      }
      memo.set(key, out);
      return out;
    };
  }
  /** Where every letter goes, in units of the font. track: extra space between letters, in ems. */
  lay(text, track = 0) {
    let x = 0,
      last = 0;
    const out = [];
    for (const ch of text) {
      const id = this.glyph(ch);
      if (last) x += this.pairs(last, id) + track * this.em;
      out.push([id, Math.round(x)]);
      x += this.advance(id);
      last = id;
    }
    return { out, w: x };
  }
  width(text, size, track = 0) {
    return (this.lay(text, track).w * size) / this.em;
  }
}

/** The words of one picture: each letter is stored once. */
export class Type {
  constructor() {
    this.used = new Map();
  }
  line(text, x, y, { size = 16, weight = 'Regular', fill, anchor = 'start', track = size >= 20 ? -0.018 : 0, extra = '' } = {}) {
    const f = font(weight),
      { out, w } = f.lay(text, track),
      k = size / f.em;
    x -= anchor === 'middle' ? (w * k) / 2 : anchor === 'end' ? w * k : 0;
    const uses = out
      .filter(([id]) => f.path(id))
      .map(([id, dx]) => {
        const name = `${weight[0]}-${id.toString(36)}`;
        this.used.set(name, f.path(id));
        return `<use href="#${name}"${dx ? ` x="${dx}"` : ''}/>`;
      })
      .join('');
    return `<g transform="translate(${+x.toFixed(2)} ${+y.toFixed(2)})scale(${+k.toFixed(6)})"${fill ? ` fill="${fill}"` : ''}${extra}>${uses}</g>`;
  }
  /** Several lines no wider than w. Returns the drawing and the last baseline. */
  block(text, x, y, w, { lead = 1.5, ...o } = {}) {
    const f = font(o.weight),
      size = o.size ?? 16,
      track = o.track ?? (size >= 20 ? -0.018 : 0),
      long = (s) => f.width(s, size, track);
    const wrap = (max) => {
      const out = [];
      let now = '';
      for (const word of text.split(' ')) {
        const next = now ? `${now} ${word}` : word;
        if (now && long(next) > max) {
          out.push(now);
          now = word;
        } else now = next;
      }
      return [...out, now];
    };
    let lines = wrap(w); // a lone word at the end looks lost: a little narrower, it gets company
    for (let max = w; lines.length > 1 && long(lines.at(-1)) < 0.4 * w && max > 0.72 * w; max -= 2) {
      const l = wrap(max);
      if (l.length > lines.length) break;
      if (long(l.at(-1)) > long(lines.at(-1))) lines = l;
    }
    return {
      svg: lines.map((l, i) => this.line(l, x, y + i * size * lead, o)).join(''),
      y: y + (lines.length - 1) * size * lead,
      lines: lines.length,
    };
  }
  defs() {
    return [...this.used].map(([id, d]) => `<path id="${id}" d="${d}"/>`).join('');
  }
}
