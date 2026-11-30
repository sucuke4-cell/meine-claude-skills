// comeback_kit.js — reasons to come back, follow and share (skill: comeback-engine, 2026-11-30)
// YouTube data 2026-11-29: 99.6 % new viewers, 0.4 % returning; TikTok: 2 shares on 8.4K views → the channel needs a recognisable series identity
// and an explicit next step at the end.
//   (NOT USED — user 2026-11-30: no corner badge in videos)  const badge = seriesBadge({ series: 'IN THIS TOWN', ep: 13, color: '#ffd24a' });   badge.update(t)   — small corner badge the whole video (top-left, inside the safe zone)
//   const end = endCard({ t0: TL.duration - 2.6, teaser: "Tomorrow: the town where shadows clock out", cta: 'FOLLOW', share: 'Send this to someone who needs a dragon' });  end.update(t)
// Both are HTML overlays (sharp text, captured by the renderer); they never cover the right-side app buttons or the bottom caption area.
function el(css, html = '') { const d = document.createElement('div'); d.style.cssText = 'position:absolute;pointer-events:none;z-index:7;font-family:Lilita,Inter,sans-serif;' + css; d.innerHTML = html; document.body.appendChild(d); return d; }
export function seriesBadge(o = {}) { const d = el(`left:70px;top:120px;padding:10px 22px 12px;border-radius:16px;background:rgba(0,0,0,.55);color:${o.color ?? '#ffd24a'};font-size:40px;letter-spacing:1px;-webkit-text-stroke:0;opacity:0`,
  `${o.series ?? 'IN THIS TOWN'} <span style="color:#fff">#${o.ep ?? 1}</span>`);
  return { el: d, update(t) { d.style.opacity = t < (o.from ?? 0.2) ? 0 : (o.hideAfter && t > o.hideAfter ? 0 : 0.92); } }; }
export function endCard(o = {}) { const t0 = o.t0 ?? 0;
  const box = el(`left:70px;right:150px;top:1180px;padding:26px 30px 30px;border-radius:26px;background:rgba(10,10,16,.78);box-shadow:0 18px 50px rgba(0,0,0,.5);color:#fff;text-align:center;opacity:0;transform:translateY(40px)`,
    `<div style="font-size:44px;color:${o.color ?? '#ffd24a'};-webkit-text-stroke:0">${o.teaser ?? ''}</div>
     <div style="margin-top:18px;display:inline-block;padding:10px 34px;border-radius:999px;background:#ff3b5c;font-size:52px">${o.cta ?? 'FOLLOW'} ➜</div>
     ${o.share ? `<div style="margin-top:16px;font-size:34px;color:#ddd;-webkit-text-stroke:0">${o.share}</div>` : ''}`);
  return { el: box, update(t) { const u = Math.min(1, Math.max(0, (t - t0) / 0.35)), e = 1 + 2.7 * Math.pow(u - 1, 3) + 1.7 * Math.pow(u - 1, 2); box.style.opacity = u; box.style.transform = `translateY(${(1 - e) * 60}px)`; } }; }
