// Writes preview.html: the README as GitHub shows it, with the pictures of panels/ and out/ and switches for theme and width.
//   node tools/preview.mjs
import fs from 'node:fs';

const file = (p) => new URL(`../${p}`, import.meta.url);
const readme = fs
  .readFileSync(file('README.md'), 'utf8')
  .replace(/<!--[\s\S]*?-->/g, '')
  .replaceAll(/https:\/\/raw\.githubusercontent\.com\/[^/]+\/[^/]+\/(pictures|main)\//g, (_, branch) => (branch === 'main' ? '' : 'out/'));
fs.writeFileSync(
  file('preview.html'),
  `<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vista previa del perfil</title>
<style>
  html { --bg: #fff; --ink: #1f2328; --soft: #59636e; --line: #d1d9e0; --bar: #f6f8fa; background: var(--bg); color-scheme: light; }
  html[data-theme=dark] { --bg: #0d1117; --ink: #f0f6fc; --soft: #9198a1; --line: #3d444d; --bar: #151b23; color-scheme: dark; }
  body { margin: 0; color: var(--ink); font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
  nav { position: sticky; top: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; padding: 10px; background: var(--bar); border-bottom: 1px solid var(--line); }
  button { font: inherit; font-size: 14px; color: inherit; background: var(--bg); border: 1px solid var(--line); border-radius: 6px; padding: 4px 12px; cursor: pointer; }
  button:hover { border-color: var(--soft); }
  button:focus-visible { outline: 2px solid #1f6feb; outline-offset: 1px; }
  button[aria-pressed=true] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
  article { box-sizing: border-box; max-width: 896px; margin: 24px auto; padding: 24px; border: 1px solid var(--line); border-radius: 6px; overflow-wrap: break-word; }
  html[data-width=phone] article { max-width: 358px; }
  .path { font: 12px ui-monospace, SFMono-Regular, Menlo, monospace; margin: 0 0 16px; } .path span { color: var(--soft); }
  article p { margin: 0 0 16px; } article p:last-child { margin: 0; }
  article img { max-width: 100%; height: auto; } article sub { font-size: 75%; line-height: 1.5; vertical-align: baseline; }
</style>
<nav>
  <button type="button" data-set="theme" data-to="light">Claro</button><button type="button" data-set="theme" data-to="dark">Oscuro</button>
  <button type="button" data-set="width" data-to="desktop">Ordenador</button><button type="button" data-set="width" data-to="phone">Móvil</button>
  <button type="button" id="again">Repetir la entrada</button>
</nav>
<article><p class="path">perezm4<span> / </span>README<span>.md</span></p>
${readme.trim()}
</article>
<script>
  const root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)'), article = document.querySelector('article');
  const pictures = [...document.querySelectorAll('article picture')].map((p) => ({ img: p.querySelector('img'), day: p.querySelector('img').getAttribute('src'), list: [...p.querySelectorAll('source')].map((s) => { const o = { media: s.media, src: s.getAttribute('srcset') }; s.remove(); return o; }) }));
  // The window that would leave this column on GitHub, to choose the same picture that GitHub would.
  const wide = () => { const column = article.clientWidth - 48; return column > 640 ? 1280 : column + 82; };
  const fits = (media, w) => media.split(',').some((m) => (!m.includes('reduce') || still.matches) && (!m.includes('dark') || root.dataset.theme === 'dark') && [...m.matchAll(/(min|max)-width: (\\d+)px/g)].every(([, side, px]) => (side === 'min' ? w >= +px : w <= +px)));
  function show(fresh) {
    const w = wide();
    for (const p of pictures) {
      const hit = p.list.find((s) => fits(s.media, w));
      const src = hit ? hit.src : p.day;
      if (fresh || p.now !== src) p.img.src = src + (fresh ? '?' + Date.now() : '');
      p.now = src;
    }
    for (const b of document.querySelectorAll('[data-set]')) b.setAttribute('aria-pressed', root.dataset[b.dataset.set] === b.dataset.to);
  }
  root.dataset.theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  root.dataset.width = 'desktop';
  for (const b of document.querySelectorAll('[data-set]')) b.onclick = () => { root.dataset[b.dataset.set] = b.dataset.to; show(); };
  document.getElementById('again').onclick = () => show(true);
  still.onchange = window.onresize = () => show();
  show();
</script>
</html>
`,
);
console.log('preview.html');
