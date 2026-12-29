// The title, the panels and the buttons of the profile. Each project is a miniature (tools/scenes) with its words beside it.
import fs from 'node:fs';
import { Type, font } from './type.mjs';

const art = (f) => new URL(`../art/scenes/${f}`, import.meta.url),
  n = (v) => +(+v).toFixed(2);
const SCENES = JSON.parse(fs.readFileSync(art('index.json'), 'utf8')),
  files = {};
const data = (f) => (files[f] ??= `data:image/webp;base64,${fs.readFileSync(art(`${f}.webp`)).toString('base64')}`);
export const INK = {
  day: { ink: '#1f2328', soft: '#59636e', line: '#d1d9e0', bg: '#ffffff' },
  night: { ink: '#f0f6fc', soft: '#9198a1', line: '#3d444d', bg: '#0d1117' },
};

class Panel {
  constructor(w, h, { night = false, still = false } = {}) {
    Object.assign(this, { w, h, night, still, c: INK[night ? 'night' : 'day'], type: new Type(), out: [], css: new Set(), defs: '' });
  }
  add(...s) {
    this.out.push(...s.filter(Boolean));
    return this;
  }
  text(t, x, y, o = {}) {
    return this.add(this.type.line(t, x, y, { fill: this.c.ink, ...o }));
  }
  /** A style that moves. In the still pictures nothing is written. */
  move(cls, css) {
    if (!this.still) this.css.add(css);
    return this.still ? '' : ` class="${cls}"`;
  }
  /** The miniature, w wide, with its corner at x, y. The steps of its movement are laid over it. */
  scene(name, x, y, w, { beat = 1.2, before = '' } = {}) {
    const mode = this.night ? 'night' : 'day',
      e = SCENES[name][mode],
      k = w / e.w,
      img = (f, q, cls = '') =>
        `<image${cls} x="${n(x + q.x * k)}" y="${n(y + q.y * k)}" width="${n(q.w * k)}" height="${n(q.h * k)}" href="${data(f)}"/>`;
    this.add(before, img(`${name}-${mode}`, { x: 0, y: 0, w: e.w, h: e.h }));
    const m = Math.max(...e.steps.map((q) => q.step), 0) + 1;
    for (const q of e.steps) {
      if (this.still && q.step) continue; // the still picture is the first step
      const a = n((100 * q.step) / m),
        b = n((100 * (q.step + 1)) / m),
        cls = `${name[0]}${q.step}`;
      this.add(
        img(
          `${name}-${mode}-${q.step}`,
          q,
          this.move(
            cls,
            `.${cls}{opacity:0;animation:${cls} ${beat}s step-end infinite}@keyframes ${cls}{0%{opacity:${a ? 0 : 1}}${a ? `${a}%{opacity:1}` : ''}${b < 100 ? `${b}%{opacity:0}` : ''}}`,
          ),
        ),
      );
    }
    return {
      e,
      x,
      y,
      k,
      h: e.h * k,
      w,
      at: (p, i = 0) => {
        const q = e.points[p][i];
        return [x + q[0] * k, y + q[1] * k];
      },
      part: (p, cls = '') => img(`${name}-${mode}-${p}`, e.parts[p], cls),
    };
  }
  /** Name, a couple of lines and what it is made with. Returns where it ends. */
  words({ title, text, made }, x, y, w, { size = 26, anchor = 'start' } = {}) {
    const a = this.type.block(title, x, y, w, { size, weight: 'SemiBold', fill: this.c.ink, lead: 1.2, anchor }),
      b = this.type.block(text, x, a.y + 32, w, { size: 16, fill: this.c.soft, lead: 1.5, anchor });
    this.add(a.svg, b.svg);
    let end = b.y;
    if (made) {
      const m = this.type.block(made.join(', '), x, b.y + 32, w, { size: 14, weight: 'Medium', fill: this.c.ink, lead: 1.5, anchor });
      this.add(m.svg);
      end = m.y;
    }
    return end;
  }
  smoke(x, y, { count = 4, size = 5, rise = 46, drift = 14, time = 5, color = this.night ? '#8b98ab' : '#aeb7c2', top = 0.5 } = {}) {
    const id = `k${Math.round(x)}`;
    for (let i = 0; i < count; i++) {
      const t = (i + 0.5) / count;
      if (this.still) {
        this.add(
          `<circle cx="${n(x + drift * t)}" cy="${n(y - rise * t)}" r="${n(size * (0.5 + t))}" fill="${color}" opacity="${n(top * (1 - t))}"/>`,
        );
        continue;
      }
      this.add(
        `<g transform="translate(${n(x)} ${n(y)})"><circle r="${size}" fill="${color}"${this.move(id, `.${id}{opacity:0;animation:${id} ${time}s steps(12) infinite}@keyframes ${id}{0%{transform:scale(.4);opacity:0}18%{transform:translate(${n(drift * 0.1)}px,${n(-rise * 0.18)}px) scale(.65);opacity:${top}}100%{transform:translate(${drift}px,${-rise}px) scale(1.6);opacity:0}}`)} style="animation-delay:${n((-time * i) / count)}s"/></g>`,
      );
    }
    return this;
  }
  gulls(list, color = this.night ? '#9198a1' : '#6b7683') {
    list.forEach(([x, y, s, dx, dy, time], i) => {
      const wing = `<path d="M-8 -1Q-4 -6 0 0Q4 -6 8 -1" fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"${this.move('w', '.w{animation:w .9s step-end infinite}@keyframes w{0%{transform:scaleY(1)}35%{transform:scaleY(.35)}65%{transform:scaleY(-.5)}85%{transform:scaleY(.4)}}')}/>`;
      this.add(
        `<g transform="translate(${x} ${y})scale(${s})"><g${this.move(`g${i}`, `.g${i}{animation:g${i} ${time}s steps(${time * 8}) infinite alternate}@keyframes g${i}{to{transform:translate(${dx}px,${dy}px)}}`)}>${wing}</g></g>`,
      );
    });
    return this;
  }
  toString() {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${this.w}" height="${n(this.h)}" viewBox="0 0 ${this.w} ${n(this.h)}">${this.css.size ? `<style>${[...this.css].join('')}</style>` : ''}<defs>${this.defs}${this.type.defs()}</defs>${this.out.join('')}</svg>\n`;
  }
}
/** Puts a flat drawing of w x h on a tilted screen, given its corners: top left, top right, and bottom left. */
const onto = ([a, b, d], w, h) =>
  `matrix(${[(b[0] - a[0]) / w, (b[1] - a[1]) / w, (d[0] - a[0]) / h, (d[1] - a[1]) / h, a[0], a[1]].map((v) => +v.toFixed(5)).join(' ')})`;
const rect = (x, y, w, h, fill, r = 0, more = '') =>
  `<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}"${r ? ` rx="${r}"` : ''} fill="${fill}"${more}/>`;
const logo = (x, y, s) =>
  `<g transform="translate(${x} ${y})scale(${n((s / 1024) * 1000) / 1000})">${fs
    .readFileSync(new URL('../art/vatnsbol.svg', import.meta.url), 'utf8')
    .match(/<path[^>]*>/g)
    .join('')}</g>`;
/** The swallow I drew, which is the mark of my portfolio: h tall, with its middle at x, y. */
const swallow = (x, y, h, fill) => {
  const [svg, left, top, w, tall] = fs.readFileSync(new URL('../art/swallow.svg', import.meta.url), 'utf8').match(/viewBox="(\S+) (\S+) (\S+) (\S+)"[^]*/);
  return `<g fill="${fill}" transform="translate(${x} ${y})scale(${+(h / tall).toFixed(5)})translate(${-left - w / 2} ${-top - tall / 2})">${svg.match(/<path[^>]*>/)[0]}</g>`;
};

// ---------------------------------------------------------------- title
/** By night a few windows go on and off, each one in its own time. */
function windows(q, s) {
  if (!q.night || q.still) return;
  s.e.windows.forEach((o, i) =>
    q.add(
      `<image x="${n(s.x + o.x * s.k)}" y="${n(s.y + o.y * s.k)}" width="${n(o.w * s.k)}" height="${n(o.h * s.k)}" href="${data(`title-night-w${i}`)}"${q.move('q', '.q{opacity:0;animation:q 20s step-end infinite}@keyframes q{0%{opacity:0}40%{opacity:1}85%{opacity:0}}')} style="animation-duration:${14 + ((i * 7) % 13)}s;animation-delay:${-((i * 11) % 17)}s"/>`,
    ),
  );
}
/** Three cars go along the street: the blue one on the far side, the other way. They come and go through a mist at both ends. */
function traffic(q, s) {
  const [[x0], [x1]] = [s.at('road', 0), s.at('road', 1)],
    g = [],
    glow = q.night
      ? '<radialGradient id="beam"><stop stop-color="#ffe9b8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9b8" stop-opacity="0"/></radialGradient>'
      : '';
  for (const [name, way, time, start] of [
    ['car2', -1, 19, 0.34],
    ['car1', 1, 16, 0.12],
    ['car3', 1, 16, 0.62],
  ]) {
    const o = s.e.parts[name],
      left = s.x + o.x * s.k,
      wide = o.w * s.k,
      from = way > 0 ? x0 - wide - left : x1 - left,
      to = way > 0 ? x1 - left : x0 - wide - left,
      nose = way > 0 ? left + wide * 0.98 : left + wide * 0.02;
    const light = q.night
      ? `<ellipse cx="${n(nose + way * wide * 0.28)}" cy="${n(s.y + (o.y + o.h * 0.8) * s.k)}" rx="${n(wide * 0.42)}" ry="${n(wide * 0.1)}" fill="url(#beam)"/>`
      : '';
    g.push(
      `<g${q.move(name, `.${name}{animation:${name} ${time}s steps(${time * 12}) infinite}@keyframes ${name}{from{transform:translateX(${n(from)}px)}to{transform:translateX(${n(to)}px)}}`)}${q.still ? '' : ` style="animation-delay:${n(-time * start)}s"`}>${s.part(name)}${light}</g>`,
    );
  }
  const fade = 34 * (q.w / 846),
    span = x1 - x0;
  q.defs += `${glow}<linearGradient id="way" gradientUnits="userSpaceOnUse" x1="${n(x0)}" x2="${n(x1)}"><stop/><stop offset="${n(fade / span)}" stop-color="#fff"/><stop offset="${n(1 - fade / span)}" stop-color="#fff"/><stop offset="1"/></linearGradient><mask id="road" maskUnits="userSpaceOnUse" x="${n(x0)}" y="${n(s.at('road', 0)[1] - 60 * s.k)}" width="${n(span)}" height="${n(100 * s.k)}"><rect x="${n(x0)}" y="${n(s.at('road', 0)[1] - 60 * s.k)}" width="${n(span)}" height="${n(100 * s.k)}" fill="url(#way)"/></mask>`;
  q.add(`<g mask="url(#road)">${g.join('')}</g>`);
}
export function title(p, o, phone) {
  const w = phone ? 418 : 846,
    k = w / SCENES.title[o.night ? 'night' : 'day'].w,
    high = SCENES.title[o.night ? 'night' : 'day'].h * k,
    up = phone ? 26 : 46,
    size = phone ? 18 : 21,
    q = new Panel(w, up + high + (phone ? 40 : 50), o);
  if (o.night) {
    const s = w / 846;
    q.add(
      `<image x="0" y="0" width="${w}" height="${n(190 * s)}" preserveAspectRatio="none" href="${data('aurora-1')}"${q.move('u', '.u{animation:u 14s steps(56) infinite alternate}@keyframes u{from{opacity:1}to{opacity:.25}}')}/>`,
      `<image x="0" y="0" width="${w}" height="${n(190 * s)}" preserveAspectRatio="none" href="${data('aurora-2')}"${o.still ? ' opacity=".35"' : q.move('v', '.v{animation:v 14s steps(56) infinite alternate}@keyframes v{from{opacity:.15}to{opacity:1}}')}/>`,
    );
  }
  const s = q.scene('title', 0, up, w),
    pots = SCENES.title.day.points.pots;
  windows(q, s);
  traffic(q, s);
  pots.forEach((_, i) => {
    if (i !== 2) {
      const [x, y] = s.at('pots', i); // the third is the accent of the E, not a chimney
      q.smoke(x, y, { size: phone ? 2.4 : 4, rise: phone ? 18 : 34, drift: phone ? 7 : 13, time: 5 + (i % 3), count: 3 });
    }
  });
  if (!o.night)
    q.gulls(
      phone
        ? [
            [250, 20, 0.6, 60, 10, 9],
            [120, 14, 0.5, 46, 8, 11],
          ]
        : [
            [300, 30, 1, 90, 14, 10],
            [335, 18, 0.75, 96, 18, 11],
            [640, 36, 0.85, -80, -12, 12],
          ],
    );
  return q.text(p.role, w / 2, q.h - (phone ? 10 : 13), { size, weight: 'Medium', fill: q.c.ink, anchor: 'middle' });
}

// ---------------------------------------------------------------- the point of sale
const SALE = [
    ['Lopapeysa', '24.900'],
    ['Puffin mug', '2.490'],
    ['Rhubarb jam', '1.290'],
  ],
  SUM = ['0', '24.900', '27.390', '28.680'];
/** On from a % to b % of a sale of ten seconds. */
const during = (q, a, b) => {
  const c = `t${a}-${b}`;
  return q.move(
    c,
    `.${c}{opacity:0;animation:${c} 10s step-end infinite}@keyframes ${c}{0%{opacity:${a === 0 ? 1 : 0}}${a ? `${a}%{opacity:1}` : ''}${b < 100 ? `${b}%{opacity:0}` : ''}}`,
  );
};
function till(q, x, y, w, h) {
  const c = q.night
      ? {
          bg: '#0f141b',
          line: '#3d444d',
          ink: '#f0f6fc',
          soft: '#9198a1',
          main: '#f0f6fc',
          on: '#0d1117',
          field: '#1b222c',
          ok: '#238636',
          warn: '#e3b341',
          good: '#3fb950',
        }
      : {
          bg: '#ffffff',
          line: '#d1d9e0',
          ink: '#111418',
          soft: '#636c76',
          main: '#111418',
          on: '#ffffff',
          field: '#f1f3f5',
          ok: '#1a7f37',
          warn: '#9a6700',
          good: '#1a7f37',
        },
    T = (t, a, b, o) => q.type.line(t, x + a, y + b, { size: 12, fill: c.ink, ...o }),
    L = 48,
    R = w - 14,
    show = (a, b, svg) => (q.still ? '' : `<g${during(q, a, b)}>${svg}</g>`);
  q.add(
    rect(x + 0.5, y + 0.5, w - 1, h - 1, c.bg, 11, ` stroke="${c.line}"`),
    `<path d="M${x + 34.5} ${y + 1}V${y + h - 1}" stroke="${c.line}"/>`,
    logo(x + 8, y + 10, 19),
  );
  [44, 66, 88, 110].forEach((v, i) => q.add(rect(x + 11, y + v, 13, 13, i ? c.line : c.main, 3.5)));
  q.add(rect(x + L, y + 11, R - L - 72, 23, c.field, 6), T('Scan or search', L + 9, 26.5, { size: 11, fill: c.soft }));
  const chip = (t, col) => {
    const tw = font('Medium').width(t, 11);
    return `<circle cx="${n(x + R - tw - 8)}" cy="${y + 22.6}" r="3" fill="${col}"/>${T(t, R, 26.5, { size: 11, weight: 'Medium', fill: col, anchor: 'end' })}`;
  };
  q.add(
    q.still ? chip('Offline', c.warn) : '',
    show(0, 68, chip('Offline', c.warn)),
    show(68, 95, chip('Synced', c.good)),
    show(95, 100, chip('Offline', c.warn)),
  );
  SALE.forEach(([a, b], i) => {
    const s = T(a, L, 57 + i * 20) + T(`${b} kr.`, R, 57 + i * 20, { weight: 'Medium', anchor: 'end' });
    q.add(q.still ? s : show([8, 20, 32][i], 95, s));
  });
  q.add(`<path d="M${x + L} ${y + 109.5}H${x + R}" stroke="${c.line}"/>`, T('Total', L, 130, { fill: c.soft }));
  const sum = (i) => T(`${SUM[i]} kr.`, R, 131, { size: 17, weight: 'SemiBold', anchor: 'end' });
  q.add(q.still ? sum(3) : show(0, 8, sum(0)) + show(8, 20, sum(1)) + show(20, 32, sum(2)) + show(32, 95, sum(3)) + show(95, 100, sum(0)));
  const key = (t, bg, ink) =>
    rect(x + L, y + 143, R - L, 29, bg, 7) + T(t, (L + R) / 2, 162, { size: 13, weight: 'Medium', fill: ink, anchor: 'middle' });
  q.add(
    key('Charge', c.main, c.on),
    show(
      47,
      95,
      key('Paid', c.ok, '#ffffff') +
        `<path d="M${n(x + (L + R) / 2 - 31)} ${y + 157.5}l3.6 3.6 6.6 -7" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>`,
    ),
  );
}
function tillInScene(q, s) {
  const c = q.night ? ['#10151c', '#f0f6fc', '#5b6673'] : ['#ffffff', '#111418', '#aab2bb'],
    g = [rect(0, 0, 100, 61.5, c[0]), rect(0, 0, 9, 61.5, c[1])];
  for (let i = 0; i < 8; i++) g.push(rect(13 + (i % 2) * 21, 5 + (i >> 1) * 13.6, 19, 11.8, c[1], 1.6));
  q.add(`<g transform="${onto([s.at('screen', 0), s.at('screen', 1), s.at('screen', 3)], 100, 61.5)}">${g.join('')}`);
  [
    [8, 8],
    [20, 16],
    [32, 24],
  ].forEach(([t, y]) => {
    const l = rect(59, y, 20, 3, c[2], 1) + rect(86, y, 9, 3, c[1], 1);
    q.add(q.still ? l : `<g${during(q, t, 95)}>${l}</g>`);
  });
  q.add(
    rect(59, 34, 36, 0.8, c[2]),
    rect(78, 38.5, 17, 4.6, c[1], 1),
    rect(59, 47, 36, 9.5, c[1], 2),
    q.still ? '' : `<g${during(q, 47, 95)}>${rect(59, 47, 36, 9.5, '#1f9d47', 2)}</g>`,
    '</g>',
  );
}
export function pos(p, o, phone) {
  if (phone) {
    const h = (SCENES.shop.day.h / SCENES.shop.day.w) * 418,
      q = new Panel(418, h, o),
      s = q.scene('shop', 0, 0, 418, { beat: 2 });
    tillInScene(q, s);
    q.h = q.words(p.pos, 4, h + 34, 410, { size: 24 }) + 18;
    return q;
  }
  const W = 556,
    h = (SCENES.shop.day.h / SCENES.shop.day.w) * W,
    q = new Panel(846, h + 14, o),
    s = q.scene('shop', 0, 10, W, { beat: 2 });
  tillInScene(q, s);
  till(q, 574, 12, 268, 184);
  q.words(p.pos, 574, 236, 268, { size: 25 });
  return q;
}

// ---------------------------------------------------------------- the bar
const NOTE = [
  'M0 0a3.4 2.6 -20 1 0 6.2 -2.2V-13.5l6.5 2.4v-3.6L4.6 -18V-3.6A3.4 2.6 -20 0 0 0 0Z',
  'M0 0a3.2 2.5 -20 1 0 5.9 -2V-12l8.6 -2.4V-4.8a3.2 2.5 -20 1 0 1.6 2.2V-19.4L4.3 -15.8V-3.4A3.2 2.5 -20 0 0 0 0Z',
];
function music(q, s, k) {
  const list = [
    ['singer', -20, -14, '#f2b632', 0],
    ['singer', 26, -20, '#ff7a59', 1],
    ['piano', -8, -16, '#7ec8ff', 1],
    ['piano', 34, -30, '#c9a6ff', 0],
  ];
  list.forEach(([a, dx, dy, color, i], j) => {
    const [x, y] = s.at(a),
      c = q.night ? color : ['#d9820f', '#d9432a', '#2a6fc4', '#7a56b5'][j];
    q.add(
      `<g transform="translate(${n(x + dx * k)} ${n(y + dy * k)})scale(${n(0.95 * k)})"><path d="${NOTE[i]}" fill="${c}"${q.still ? ' opacity=".9"' : `${q.move('n', '.n{opacity:0;animation:n 6s steps(10) infinite}@keyframes n{0%{transform:translate(0,14px) scale(.6);opacity:0}15%{opacity:1}70%{opacity:1}100%{transform:translate(12px,-52px) rotate(14deg);opacity:0}}')} style="animation-delay:${-1.5 * j}s"`}/></g>`,
    );
  });
}
function beams(q, s) {
  if (!q.night) return;
  const cols = ['#ff4f8b', '#4fb4ff', '#ffb347', '#8d6bff', '#ff4f8b', '#4fb4ff'];
  cols.forEach((c, i) => {
    q.defs += `<linearGradient id="b${i}" gradientUnits="userSpaceOnUse" x1="${n(s.at('spots', i)[0])}" y1="${n(s.at('spots', i)[1])}" x2="${n(s.at('floor', i % 4)[0])}" y2="${n(s.at('floor', i % 4)[1])}"><stop stop-color="${c}" stop-opacity=".42"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></linearGradient>`;
    const [a, b] = s.at('spots', i),
      [x, y] = s.at('floor', i % 4),
      r = 26 * s.k * 2;
    q.add(
      `<path d="M${n(a - 2)} ${n(b)}L${n(a + 2)} ${n(b)}L${n(x + r)} ${n(y)}L${n(x - r)} ${n(y)}Z" fill="url(#b${i})"${q.still ? ' opacity=".7"' : `${q.move('b', '.b{animation:b 6s steps(24) infinite}@keyframes b{0%,100%{opacity:.25}50%{opacity:1}}')} style="animation-delay:${-i}s"`}/>`,
    );
  });
}
export function bar(p, o, phone) {
  if (phone) {
    const h = (SCENES.bar.day.h / SCENES.bar.day.w) * 418,
      q = new Panel(418, h, o),
      s = q.scene('bar', 0, 0, 418, { beat: 1.1 });
    beams(q, s);
    music(q, s, 0.8);
    q.h = q.words(p.bar, 4, h + 30, 410, { size: 24 }) + 18;
    return q;
  }
  const W = 556,
    h = (SCENES.bar.day.h / SCENES.bar.day.w) * W,
    q = new Panel(846, h + 8, o),
    s = q.scene('bar', 846 - W, 4, W, { beat: 1.1 });
  beams(q, s);
  music(q, s, 1);
  q.words(p.bar, 4, h / 2 - 92, 262, { size: 25 });
  return q;
}

// ---------------------------------------------------------------- the small ones
const SMALL = 418,
  FEET = { games: 374, others: 332 };
/** The miniature stands on the same line in both panels of a row, and the words start on the same line too. */
function small(name, words, o, { w = 410, beat, feet = FEET.games, over = () => {} } = {}) {
  const e = SCENES[name][o.night ? 'night' : 'day'],
    h = (e.h / e.w) * w,
    q = new Panel(SMALL, feet, o),
    s = q.scene(name, (SMALL - w) / 2, feet - h, w, { beat });
  over(q, s);
  q.h = feet + 172;
  q.words(words, 6, feet + 36, 404, { size: 24 });
  return q;
}
export const rpg = (p, o) =>
  small('arena', p.rpg, o, {
    beat: 0.8,
    over(q, s) {
      const [x, y] = s.at('foe'),
        line = ` stroke="#0d1117" stroke-width="420" stroke-linejoin="round" paint-order="stroke"`,
        w = 92,
        hurt = (cls, from, to) => q.move(cls, `.${cls}{animation:${cls} 6s step-end infinite}@keyframes ${cls}{${from}%{transform:scaleX(${to})}}`),
        left = [
          [20, 0.72],
          [50, 0.45],
        ];
      q.add(
        `<g transform="translate(${n(x - w / 2)} ${n(y)})">${rect(-2.5, -2.5, w + 5, 12, '#0d1117', 6)}${rect(0, 0, w, 7, '#4a1c22', 3.5)}<g${q.still ? ' transform="scale(.72 1)"' : q.move('hp', `.hp{animation:hp 6s step-end infinite}@keyframes hp{0%{transform:scaleX(1)}${left.map(([t, v]) => `${t}%{transform:scaleX(${v})}`).join('')}96%{transform:scaleX(1)}}`)}>${rect(0, 0, w, 7, '#f0503c', 3.5)}</g></g>`,
        q.type.line('Lv. 42', x - w / 2, y - 7, { size: 12, weight: 'SemiBold', fill: '#ffffff', extra: line }),
      );
      const pop = (t, at, [a, b], fill, size) => {
        const c = `d${at}`,
          g = q.type.line(t, a, b, { size, weight: 'SemiBold', fill, anchor: 'middle', extra: line });
        q.add(
          q.still
            ? ''
            : `<g${q.move(c, `.${c}{opacity:0;animation:${c} 6s steps(5) infinite}@keyframes ${c}{0%,${at}%{opacity:0;transform:translateY(8px)}${at + 3}%{opacity:1;transform:translateY(0)}${at + 14}%{opacity:1;transform:translateY(-12px)}${at + 20}%,100%{opacity:0;transform:translateY(-18px)}}`)}>${g}</g>`,
        );
      };
      const b = s.at('belly'),
        h = s.at('hero');
      pop('−28', 20, [b[0] - 6, b[1] - 8], '#ffd44d', 20);
      pop('−27', 50, [b[0] + 14, b[1] + 6], '#ffd44d', 20);
      pop('Block', 74, [h[0] - 6, h[1] - 18], '#9be4ff', 17);
    },
  });
export const survival = (p, o) =>
  small('camp', p.survival, o, {
    beat: 0.7,
    over(q, s) {
      const [x, y] = s.at('smoke');
      q.smoke(x, y, { size: 5.5, rise: 54, drift: 16, count: 4 });
      const [a, b] = s.at('fire');
      q.smoke(a, b - 26, { size: 2.6, rise: 26, drift: 5, count: 2, time: 4, top: 0.3 });
    },
  });
export const shop = (p, o) =>
  small('brand', p.brand, o, {
    beat: 1,
    feet: FEET.others,
    over(q, s) {
      const H = 218,
        paper = '#f6f6f4',
        ink = '#101113',
        T = (t, x, y, z, fill = ink, more = {}) => q.type.line(t, x, y, { size: z, weight: 'SemiBold', fill, track: -0.01, ...more }),
        hoodie = (x, y, c, d) =>
          `<g transform="translate(${x} ${y})"><path d="M-15 -8L-9 -13Q-5 -17 0 -17Q5 -17 9 -13L15 -8L19 11L13 13L11 3V17H-11V3L-13 13L-19 11Z" fill="${c}"/><path d="M-5 -14Q0 -6 5 -14Q3 -19 0 -19Q-3 -19 -5 -14ZM-6 6H6L8 13H-8Z" fill="${d}"/></g>`;
      const tile = (x, y, c, d, name) =>
          rect(x, y, 42, 48, '#e6e6e2') + hoodie(x + 21, y + 25, c, d) + T(name, x, y + 55, 5.4) + rect(x, y + 57.5, 14, 1.6, '#a7a7a2'),
        page = [
          rect(0, 13, 100, 98, '#17181b'),
          `<path d="M0 111V74L22 60L41 74L63 52L100 80V111Z" fill="#25272b"/>`,
          `<path d="M58 111V72Q58 62 69 62Q80 62 80 72V111Z" fill="#3a3d43"/><circle cx="69" cy="53" r="8" fill="#3a3d43"/>`,
          T('BUILD', 7, 38, 17, '#fff'),
          T('YOUR OWN', 7, 53, 17, '#fff'),
          T('WAY', 7, 68, 17, '#fff'),
          rect(7, 92, 32, 10, '#fff'),
          T('SHOP', 14, 99.4, 6.4),
          T('DROP 01', 6, 125, 9),
          tile(6, 131, '#1b1c20', '#34363c', 'HOODIE BLACK'),
          tile(52, 131, '#9a9ea5', '#7c8087', 'HOODIE GREY'),
          tile(6, 194, '#1b1c20', '#34363c', 'PANTS BLACK'),
          tile(52, 194, '#f8f8f6', '#d6d6d1', 'TEE WHITE'),
          rect(0, 262, 100, 60, '#101113'),
          T('CORE CODE 101', 50, 290, 9, '#fff', { anchor: 'middle' }),
        ].join('');
      q.defs += `<clipPath id="scr"><rect width="100" height="${H}" rx="9"/></clipPath>`;
      q.add(
        `<g transform="${onto([s.at('screen', 0), s.at('screen', 1), s.at('screen', 3)], 100, H)}"><g clip-path="url(#scr)">${rect(0, 0, 100, H, paper)}<g${q.move('pg', '.pg{animation:pg 12s steps(14) infinite}@keyframes pg{0%,22%{transform:translateY(0)}34%,56%{transform:translateY(-104px)}84%,92%{transform:translateY(-104px)}100%{transform:translateY(0)}}')}>${page}</g>${rect(0, 0, 100, 13, paper)}${T('CORE CODE 101', 50, 9, 6.6, ink, { anchor: 'middle' })}<path d="M6 5h7M6 8h7M88 5.4h6l.6 4.6h-7.2z" stroke="${ink}" stroke-width="1" fill="none"/></g></g>`,
      );
    },
  });
export const degrees = (p, o) =>
  small('degrees', p.degrees, o, {
    w: 418,
    feet: FEET.others,
    over(q, s) {
      q.add(
        s.part(
          'caps',
          q.move(
            'cp',
            '.cp{animation:cp 5s steps(20) infinite alternate}@keyframes cp{from{transform:translateY(-5px)}to{transform:translateY(5px)}}',
          ),
        ),
      );
      const [x, y] = s.at('coffee');
      q.smoke(x, y, { size: 2.6, rise: 24, drift: 4, count: 3, time: 4, top: 0.45, color: q.night ? '#c9d1d9' : '#b9b2a6' });
    },
  });

// ---------------------------------------------------------------- the stack
export function stack(p, o, phone) {
  if (phone) {
    const h = (SCENES.harbourn.day.h / SCENES.harbourn.day.w) * 418,
      q = new Panel(418, h, o);
    q.scene('harbourn', 0, 0, 418, { beat: 0.8 });
    q.h = q.words(p.stack, 4, h + 34, 410, { size: 24 }) + 18;
    return q;
  }
  const W = 836,
    h = (SCENES.harbour.day.h / SCENES.harbour.day.w) * W,
    q = new Panel(846, h + 10, o),
    s = q.scene('harbour', 5, 5, W, { beat: 0.8 });
  q.add(
    s.part(
      'load',
      q.move('ld', '.ld{animation:ld 7s steps(28) infinite alternate}@keyframes ld{from{transform:translateY(-7px)}to{transform:translateY(6px)}}'),
    ),
  );
  const [fx, fy] = s.at('funnel');
  q.smoke(fx, fy, { size: 5, rise: 40, drift: 18, count: 3 });
  if (o.night) {
    const [x, y] = s.at('light');
    q.defs += `<linearGradient id="ray"><stop stop-color="#ffe3a0" stop-opacity=".55"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></linearGradient><linearGradient id="end" gradientUnits="userSpaceOnUse" x1="${n(x)}" x2="842"><stop stop-color="#fff"/><stop offset="1"/></linearGradient><mask id="rim" maskUnits="userSpaceOnUse" x="0" y="0" width="846" height="${n(q.h)}"><rect width="846" height="${n(q.h)}" fill="url(#end)"/></mask>`;
    q.add(
      `<g mask="url(#rim)"><g transform="translate(${n(x)} ${n(y)})scale(1 .5)"><g${q.still ? ' transform="rotate(200)"' : q.move('ry', '.ry{animation:ry 9s steps(72) infinite linear}@keyframes ry{to{transform:rotate(360deg)}}')}><path d="M0 -3L210 -30V30L0 3Z" fill="url(#ray)"/></g></g></g>`,
    );
  }
  q.gulls(
    o.night
      ? []
      : [
          [70, 66, 0.9, 74, 22, 11],
          [48, 262, 0.75, 34, -30, 10],
          [712, 214, 0.85, 76, -22, 9],
        ],
  );
  q.words(p.stack, 500, 44, 338, { size: 25 });
  return q;
}

// ---------------------------------------------------------------- buttons
export function button({ label, icon }, o) {
  const c = INK[o.night ? 'night' : 'day'],
    w = Math.ceil(font('Medium').width(label, 13)) + 41,
    q = new Panel(w, 30, { ...o, still: true });
  q.add(
    rect(0.5, 0.5, w - 1, 29, o.night ? '#151b23' : '#f6f8fa', 7, ` stroke="${c.line}"`),
    icon === 'email'
      ? `<g fill="none" stroke="${c.soft}" stroke-width="1.5" stroke-linejoin="round"><rect x="11.5" y="9.5" width="14" height="11" rx="2"/><path d="M12 11l6.5 5 6.5 -5"/></g>`
      : icon === 'swallow'
        ? swallow(18.5, 15, 18, c.ink)
        : logo(10, 7, 16),
  );
  return q.text(label, 32, 19.6, { size: 13, weight: 'Medium' });
}
