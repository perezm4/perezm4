// A year of GitHub contributions, one entry per day: { date: 'YYYY-MM-DD', count, level: 0..4 }.
// Reads the public contributions page, so it needs no token.
export async function fetchContributions(user, { tries = 4, wait = 5000 } = {}) {
  for (let k = 1; ; k++) {
    try {
      const res = await fetch(`https://github.com/users/${encodeURIComponent(user)}/contributions`, {
        headers: { 'user-agent': 'contribution-archipelago' },
      });
      if (!res.ok) throw new Error(`GitHub answered ${res.status} for ${user}`);
      return parseContributions(await res.text());
    } catch (error) {
      if (k >= tries) throw error;
      await new Promise((ok) => setTimeout(ok, k * wait));
    }
  }
}

export function parseContributions(html) {
  const byId = new Map();
  for (const [tag] of html.matchAll(/<td[^>]*data-date="[^>]*>/g)) {
    const id = /id="([^"]+)"/.exec(tag)?.[1];
    byId.set(id, { date: /data-date="([^"]+)"/.exec(tag)[1], count: 0, level: Number(/data-level="(\d)"/.exec(tag)?.[1] ?? 0) });
  }
  for (const [, id, text] of html.matchAll(/<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</g)) {
    const n = /^\s*([\d,]+) contribution/.exec(text);
    if (n && byId.has(id)) byId.get(id).count = Number(n[1].replaceAll(',', ''));
  }
  const days = [...byId.values()].sort((a, b) => (a.date < b.date ? -1 : 1));
  if (days.length < 300) throw new Error(`Expected a year of days, got ${days.length}: GitHub's markup may have changed`);
  if (days.some((d) => d.level && !d.count)) throw new Error("Days with colour but no number: GitHub's markup may have changed"); // better no map than an empty one
  return days;
}
