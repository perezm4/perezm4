// Draws the miniatures of tools/scenes with Blender, day and night, in the few steps in which something moves.
//   node tools/render.mjs [scene ...] [--samples=160]
// The pictures go to renders/, and tools/scenes/export.py turns them into the small files the panels use.
import { spawn } from 'node:child_process';
import { cpus } from 'node:os';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'),
  out = path.join(root, 'renders');
const blender = process.env.BLENDER ?? '/Applications/Blender.app/Contents/MacOS/Blender';
// scale of the picture, steps of the movement, and the pieces that are drawn apart because they move on their own
export const SCENES = {
  title: { scale: 1, steps: 4, parts: ['car1', 'car2', 'car3'], night: ['windows'] },
  shop: { scale: 0.9, steps: 4 },
  bar: { scale: 0.92, steps: 4 },
  arena: { scale: 0.86, steps: 4 },
  camp: { scale: 0.86, steps: 4 },
  brand: { scale: 0.86, steps: 2 },
  degrees: { scale: 0.86, steps: 1, parts: ['caps'] },
  harbour: { scale: 1, steps: 2, parts: ['load'] },
  harbourn: { scale: 1, steps: 2, file: 'harbour', more: ['all', 'narrow'] },
};

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const wanted = process.argv.slice(2).filter((a) => !a.startsWith('--')),
    samples = process.argv.find((a) => a.startsWith('--samples='))?.split('=')[1] ?? '160';
  fs.mkdirSync(out, { recursive: true });
  const jobs = [];
  for (const [name, s] of Object.entries(SCENES)) {
    if (wanted.length && !wanted.includes(name)) continue;
    for (const mode of ['day', 'night']) {
      for (let f = 0; f < s.steps; f++) jobs.push({ s, name, mode, f, more: s.more ?? [], file: `${name}-${mode}${f ? `-${f}` : ''}.png` });
      for (const part of [...(s.parts ?? []), ...((mode === 'night' && s.night) || [])])
        jobs.push({ s, name, mode, f: 0, more: [part], file: `${name}-${mode}-${part}.png` });
    }
  }
  const t0 = Date.now();
  let failed = 0;
  const run = (j) =>
    new Promise((done) => {
      const p = spawn(
        blender,
        [
          '-b',
          '--factory-startup',
          '--python-use-system-env',
          '-P',
          `${j.s.file ?? j.name}.py`,
          '--',
          j.mode,
          String(j.s.scale),
          samples,
          path.join(out, j.file),
          ...j.more,
        ],
        { cwd: path.join(root, 'tools/scenes'), env: { ...process.env, PYTHONPATH: '.', PYTHONDONTWRITEBYTECODE: '1', FRAME: String(j.f) } },
      );
      let log = '';
      for (const s of [p.stdout, p.stderr]) s.on('data', (d) => (log += d));
      p.on('close', () => {
        const bad = /Traceback|Error:/.test(log) || !fs.existsSync(path.join(out, j.file));
        if (bad) failed++;
        console.log(
          `${((Date.now() - t0) / 1000).toFixed(0).padStart(4)} s  ${bad ? 'FAILED' : 'ok    '} ${j.file}${
            bad
              ? '\n' +
                log
                  .split('\n')
                  .filter((l) => /Error|File "/.test(l))
                  .slice(-6)
                  .join('\n')
              : ''
          }`,
        );
        done();
      });
    });
  await Promise.all(
    Array.from({ length: Math.min(2, cpus().length) }, async () => {
      while (jobs.length) await run(jobs.shift());
    }),
  );
  process.exitCode = failed ? 1 : 0;
}
