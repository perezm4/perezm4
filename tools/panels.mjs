// Writes panels/ (title, panels and buttons, by day and by night, moving and still) and README.md, from profile.json.
//   node tools/panels.mjs
import fs from 'node:fs';
import * as draw from '../lib/panels.mjs';

const file = (p) => new URL(`../${p}`, import.meta.url),
  p = JSON.parse(fs.readFileSync(file('profile.json'), 'utf8'));
const WIDE = ['title', 'pos', 'bar', 'stack'],
  SMALL = ['rpg', 'survival', 'brand', 'degrees'];
// Windows where GitHub leaves too little room for the wide pictures: phones, and also the ones from 768 on, where the sidebar takes its part.
const NARROW = {
  title: ['(max-width: 561px)', '(min-width: 768px) and (max-width: 849px)'],
  panel: ['(max-width: 720px)', '(min-width: 768px) and (max-width: 1070px)'],
};
fs.mkdirSync(file('panels/'), { recursive: true });
for (const old of fs.readdirSync(file('panels/'))) if (old.endsWith('.svg')) fs.rmSync(file(`panels/${old}`));
let total = 0,
  count = 0;
const sizes = {};
const write = (name, panel) => {
  const s = panel.toString();
  fs.writeFileSync(file(`panels/${name}.svg`), s);
  total += Buffer.byteLength(s);
  count++;
  sizes[name] = [panel.w, Math.round(panel.h), Buffer.byteLength(s)];
};
const names = {
  rpg: draw.rpg,
  survival: draw.survival,
  brand: draw.shop,
  degrees: draw.degrees,
  title: draw.title,
  pos: draw.pos,
  bar: draw.bar,
  stack: draw.stack,
};
for (const night of [false, true]) {
  const mode = night ? 'night' : 'day';
  for (const still of [false, true]) {
    for (const id of [...WIDE, ...SMALL]) write(`${id}-${mode}${still ? '-still' : ''}`, names[id](p, { night, still }, false));
    for (const id of WIDE) write(`${id}-phone-${mode}${still ? '-still' : ''}`, names[id](p, { night, still }, true));
  }
  for (const l of p.links) write(`button-${l.id}-${mode}`, draw.button(l, { night }));
}

// ---- the README
const esc = (s) => s.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;');
/** One picture for every case: narrow or wide, dark or light, moving or still. Each one is shown at its own size. */
function picture(url, { alt, narrow: rooms, still = true, indent = '  ' }) {
  const list = [];
  for (const narrow of rooms ? [true, false] : [false])
    for (const calm of still ? [true, false] : [false])
      for (const dark of [true, false]) {
        if (!narrow && !calm && !dark) continue; // that one is the <img>
        list.push(
          `<source media="${(narrow ? rooms : ['']).map((room) => [room, calm && '(prefers-reduced-motion: reduce)', dark && '(prefers-color-scheme: dark)'].filter(Boolean).join(' and ')).join(', ')}" srcset="${url(narrow, dark, calm)}">`,
        );
      }
  return [`<picture>`, ...list.map((l) => `  ${l}`), `  <img src="${url(false, false, false)}" alt="${esc(alt)}"></picture>`]
    .map((l) => indent + l)
    .join('\n');
}
const RAW = 'https://raw.githubusercontent.com/perezm4/perezm4/';
const panel = (id) => (narrow, dark, calm) => `${RAW}main/panels/${id}${narrow ? '-phone' : ''}-${dark ? 'night' : 'day'}${calm ? '-still' : ''}.svg`;
const map = (_, dark, calm) => `${RAW}pictures/archipelago-${dark ? 'night' : 'day'}${calm ? '-still' : ''}.svg`;
const alt = (o) => `${o.title}. ${o.text}${o.made ? ` Made with ${o.made.join(', ')}.` : ''} Picture: ${o.scene[0].toLowerCase()}${o.scene.slice(1)}`;
const paragraph = (...s) => `<p align="center">\n${s.join('\n')}\n</p>`,
  link = (href, s) => (href ? `  <a href="${href}">${s.trimStart()}</a>` : s); // no spaces inside a link: they would be underlined
const wide = (id) => paragraph(link(p[id].href, picture(panel(id), { alt: alt(p[id]), narrow: NARROW.panel }))),
  pair = (...ids) => paragraph(...ids.map((id) => link(p[id].href, picture(panel(id), { alt: alt(p[id]) }))));
fs.writeFileSync(
  file('README.md'),
  [
    '<!-- Written by tools/panels.mjs from profile.json: change the words there and run it again. The map redraws itself (.github/workflows/archipelago.yml). -->',
    paragraph(picture(panel('title'), { alt: p.title.alt, narrow: NARROW.title })),
    paragraph(
      ...p.links.map((l) =>
        link(
          l.href,
          picture((_, dark) => `${RAW}main/panels/button-${l.id}-${dark ? 'night' : 'day'}.svg`, { alt: l.alt, still: false }),
        ),
      ),
    ),
    paragraph(`${picture(map, { alt: p.map.alt })}<br>`, `  <sub>${p.map.note}</sub>`),
    wide('pos'),
    pair('rpg', 'survival'),
    wide('bar'),
    pair('brand', 'degrees'),
    wide('stack'),
    paragraph(`  <sub>${p.note.join('<br>')}</sub>`),
  ].join('\n\n') + '\n',
);
for (const [k, [w, h, b]] of Object.entries(sizes)) if (/day$/.test(k)) console.log(`${k.padEnd(20)} ${w} x ${h}  ${(b / 1024).toFixed(0)} KB`);
console.log(`${count} pictures, ${(total / 1048576).toFixed(1)} MB in all`);
