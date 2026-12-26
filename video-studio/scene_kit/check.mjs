// node check.mjs scene.js|scene.json [aspect] [unit]   lists camera and rhythm mistakes. scene.js exports "scene" (a Scene). unit = size of one metre in your world
import { readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { pathToFileURL } from 'node:url'; import { Scene, mix, sat } from './clock.js';
export function fromJson(j) {
  const pick = (A, u) => { const x = sat(u) * (A.length - 1), i = Math.min(Math.floor(x), A.length - 2), f = x - i; return Array.isArray(A[0]) ? mix(A[i], A[i + 1], f) : Object.fromEntries(Object.keys(A[0]).map(k => [k, mix(A[i][k], A[i + 1][k], f)])); };
  return new Scene({ ...j, shots: j.shots.map(s => ({ ...s, view: u => pick(s.cam, u), subject: s.subject && (t => pick(s.subject, (t - s.from) / (s.to - s.from))) })) });
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const f = resolve(process.argv[2]), s = f.endsWith('.json') ? fromJson(JSON.parse(readFileSync(f, 'utf8'))) : (await import(pathToFileURL(f))).scene, [a, b] = (process.argv[3] ?? '9:16').split(':').map(Number);
  const L = s.check({ aspect: b ? a / b : a, unit: Number(process.argv[4] ?? 1) }); for (const l of L) console.log(`[${l.level.toUpperCase()}] ${l.at.toFixed(2)} s  ${l.text}`);
  const bad = L.filter(l => l.level === 'error').length; console.log(`${s.name}: ${bad} error(s), ${L.length - bad} warning(s)`); process.exit(bad ? 1 : 0);
}
