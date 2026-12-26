// Draws the last year of contributions as an archipelago, into out/. The rest of the profile is made once by tools/panels.mjs.
//   node generate.mjs [user]   with a user it downloads the last year first; without one it redraws data/contributions.json
import fs from 'node:fs';
import { fetchContributions } from './lib/contributions.mjs';
import { buildWorld } from './lib/world.mjs';
import { buildSVG } from './lib/svg.mjs';

const file = (p) => new URL(p, import.meta.url),
  read = (p) => JSON.parse(fs.readFileSync(file(p), 'utf8'));
const user = process.argv[2];
if (user) {
  fs.mkdirSync(file('data/'), { recursive: true });
  fs.writeFileSync(file('data/contributions.json'), JSON.stringify({ user, days: await fetchContributions(user) }));
}
const data = read('data/contributions.json');
const world = buildWorld(data.days, { south: false });
const pictures = [];
for (const night of [false, true])
  for (const still of [false, true])
    pictures.push([`archipelago-${night ? 'night' : 'day'}${still ? '-still' : ''}.svg`, buildSVG(world, { night, still, user: data.user })]);

fs.mkdirSync(file('out/'), { recursive: true });
for (const old of fs.readdirSync(file('out/'))) if (old.endsWith('.svg')) fs.rmSync(file(`out/${old}`));
for (const [name, svg] of pictures) fs.writeFileSync(file(`out/${name}`), svg);
console.log(
  `${pictures.length} pictures, ${(pictures.reduce((a, [, svg]) => a + Buffer.byteLength(svg), 0) / 1024).toFixed(0)} KB in all. ${data.days.at(-1).date}: ${world.total} contributions`,
);
