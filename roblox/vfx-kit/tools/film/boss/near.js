const L = [], add = (t, n, d) => { const p = L.find(q => q.n === n && t - q.b < .11); if (p) { p.b = t; p.d = Math.min(p.d, d); } else L.push({ n, a: t, b: t, d }); };
/* THINGS(t) in the scene gives [[name, place, smallest allowed distance], ..]: hero, head, belly, hand tips, props */
for (let t = FROM; t < TO; t += .05) { const c = CAM.find(q => t >= q[0] && t < q[1]); if (!c) continue; const p = c[2](t), f = c[3](t).clone().sub(p).normalize(); for (const [n, q, r] of THINGS(t)) { const w = q.clone().sub(p), d = w.length(); if (d < r && w.dot(f) > .45 * d) add(t, n, d); } }
console.log(L.length ? L.map(q => q.n + ' ' + q.a.toFixed(2) + '-' + q.b.toFixed(2) + ' distance ' + q.d.toFixed(1)).join('\n') : 'lens free');
