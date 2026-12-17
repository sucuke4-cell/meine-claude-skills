// ===== Anime face decals for the block avatars (2026-12-17, user reference: viral anime-Roblox story) =====
// Big eyes with iris gradient, pupil, 2 highlights, thick upper lash line + outer flick, lid crease, lower lash;
// shaped brows, tiny nose shadow, small mouth; soft skin shading; options: age (wrinkles), tears, glow (glowing iris), lashes (female), stubble.
// Used by avatars_block.faceTex when face.anime is set: makeBlockAvatar({ face: { anime: true, iris: 0x6a4a2a, age: 0.8, lashes: true } }).
// Expressions reuse the block names (smile, flat, sad, cry, worried, scared, angry, determined, surprise, stern, grin, beam, laugh,
// suspicious, smug, sleep, evil, sideeye, bored, confused, love) plus new ones: shout, tearful, hurt, focus, awe.
const hex = c => `#${(c >>> 0).toString(16).padStart(6, '0')}`;
const sh = (c, k) => { const r = Math.min(255, ((c >> 16) & 255) * k) | 0, g = Math.min(255, ((c >> 8) & 255) * k) | 0, b = Math.min(255, (c & 255) * k) | 0; return (r << 16) | (g << 8) | b; };
const rgba = (c, a) => `rgba(${(c >> 16) & 255},${(c >> 8) & 255},${c & 255},${a})`;

// per expression: eye open (0..1.3), look (x,y pupil shift), brow inner/outer height offsets (+ = up), brow tilt, mouth kind, extras
const EX = {
  smile:      { open: 0.95, bi: 0, bo: 0, mouth: 'smile' },
  default:    { open: 1, bi: 0, bo: 0, mouth: 'smile' },
  flat:       { open: 0.85, bi: -2, bo: 0, mouth: 'line' },
  sad:        { open: 0.85, bi: 10, bo: -6, mouth: 'frown', look: [0, 4] },
  cry:        { open: 0.75, bi: 12, bo: -8, mouth: 'frownOpen', tears: 1, wet: 1 },
  tearful:    { open: 0.9, bi: 10, bo: -6, mouth: 'line', tears: 0.6, wet: 1 },
  hurt:       { open: 0.55, bi: 12, bo: -4, mouth: 'grit' },
  worried:    { open: 1.0, bi: 12, bo: -5, mouth: 'wavy' },
  scared:     { open: 1.25, bi: 14, bo: 2, mouth: 'o', small: 0.6 },
  angry:      { open: 0.7, bi: -14, bo: 6, mouth: 'frown' },
  shout:      { open: 0.9, bi: -10, bo: 6, mouth: 'shout' },
  determined: { open: 0.78, bi: -10, bo: 4, mouth: 'line' },
  focus:      { open: 0.7, bi: -8, bo: 2, mouth: 'line' },
  surprise:   { open: 1.25, bi: 12, bo: 10, mouth: 'o' },
  awe:        { open: 1.2, bi: 8, bo: 8, mouth: 'oSmall', wet: 0.6 },
  stern:      { open: 0.75, bi: -8, bo: 2, mouth: 'line' },
  grin:       { open: 0.55, bi: 2, bo: 2, mouth: 'grin' },
  beam:       { open: 1.05, bi: 6, bo: 4, mouth: 'openSmile' },
  laugh:      { open: 0, bi: 6, bo: 4, mouth: 'openSmile' },
  suspicious: { open: 0.6, bi: -6, bo: 0, mouth: 'side', look: [8, 0], uneven: 1 },
  smug:       { open: 0.6, bi: 2, bo: 4, mouth: 'smirk', look: [4, 0] },
  sideeye:    { open: 0.7, bi: -2, bo: 0, mouth: 'line', look: [14, 0] },
  bored:      { open: 0.45, bi: 0, bo: 0, mouth: 'line' },
  sleep:      { open: 0, bi: 0, bo: 0, mouth: 'line' },
  sleepy:     { open: 0.15, bi: 0, bo: 0, mouth: 'oSmall' },
  evil:       { open: 0.6, bi: -16, bo: 8, mouth: 'grin' },
  confused:   { open: 1.0, bi: 6, bo: 0, mouth: 'wavy', uneven: 1 },
  love:       { open: 1.0, bi: 6, bo: 4, mouth: 'smile', wet: 0.6 },
  blank:      { none: 1 },
};

export function drawAnimeFace(g, w, h, skin, exprIn, talk, blink, o = {}) {
  const S = w / 512; g.save(); g.scale(S, S); w = 512; h = 512;
  const e = EX[exprIn] || EX.default; const ink = o.ink ?? 0x241818, iris = o.iris ?? 0x5a3a22, age = o.age ?? 0;
  // --- skin with soft shading (lighter centre, darker edges, chin shadow) ---
  g.fillStyle = hex(skin); g.fillRect(0, 0, w, h);
  let gr = g.createRadialGradient(256, 230, 60, 256, 260, 360); gr.addColorStop(0, rgba(sh(skin, 1.07), 0.9)); gr.addColorStop(1, rgba(sh(skin, 0.86), 0.9)); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  gr = g.createLinearGradient(0, 400, 0, 512); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(40,10,0,0.14)'); g.fillStyle = gr; g.fillRect(0, 400, w, 112);
  if (o.blush !== false) { g.fillStyle = 'rgba(230,110,100,0.07)'; for (const x of [130, 382]) { g.beginPath(); g.ellipse(x, 318, 46, 22, 0, 0, 7); g.fill(); } }
  if (o.stubble) { g.fillStyle = rgba(sh(skin, 0.7), 0.25); for (let i = 0; i < 500; i++) { const a = Math.random() * Math.PI, r = 150 + Math.random() * 60; g.fillRect(256 + Math.cos(a) * r * 0.9, 330 + Math.sin(a) * r * 0.6, 2, 2); } }
  if (e.none) { g.restore(); return; }
  const EY = o.eyeY ?? 238, L = 160, R = 352, EW = o.eyeW ?? 62, EH = o.eyeH ?? 54;   // eye centres, half-width, half-height
  let open = blink ? 0 : (e.open ?? 1); const look = e.look || [0, 0];
  const lineCol = hex(ink);
  // --- eyes ---
  const eye = (cx, side, op) => {
    const ew = EW, eh = EH * Math.max(0.05, Math.min(1.3, op));
    if (op < 0.12) {   // closed: a curved lash line (happy arc for laugh, flat for sleep)
      g.strokeStyle = lineCol; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath();
      if (exprIn === 'laugh') g.arc(cx, EY + 18, ew * 0.85, Math.PI * 1.15, Math.PI * 1.85); else { g.moveTo(cx - ew, EY + 4); g.quadraticCurveTo(cx, EY + 22, cx + ew, EY + 4); }
      g.stroke(); if (o.lashes) { g.lineWidth = 5; g.beginPath(); g.moveTo(cx + side * ew * 0.95, EY + 6); g.lineTo(cx + side * (ew + 14), EY - 2); g.stroke(); } return; }
    // almond outline (sclera)
    const top = EY - eh, bot = EY + eh * 0.82;
    g.save(); g.beginPath(); g.moveTo(cx - ew, EY + 4); g.bezierCurveTo(cx - ew * 0.7, top - 4, cx + ew * 0.7, top - 4, cx + ew, EY + 2 - side * 4); g.bezierCurveTo(cx + ew * 0.7, bot + 4, cx - ew * 0.7, bot + 4, cx - ew, EY + 4); g.closePath();
    g.fillStyle = '#fbf8f4'; g.fill(); g.clip();
    g.fillStyle = 'rgba(80,60,60,0.18)'; g.fillRect(cx - ew, top - 6, ew * 2, eh * 0.55);   // lid shadow on the white
    // iris (vertical oval, gradient dark top → lighter bottom) + glow option
    const ix = cx + look[0], iy = EY + 4 + look[1], ir = (o.irisR ?? 43) * (e.small ?? 1), iry = ir * 1.12;
    const ic = o.glow ?? iris;
    gr = g.createLinearGradient(0, iy - iry, 0, iy + iry); gr.addColorStop(0, hex(sh(ic, 0.45))); gr.addColorStop(0.55, hex(ic)); gr.addColorStop(1, hex(sh(ic, o.glow ? 1.6 : 1.35)));
    g.fillStyle = gr; g.beginPath(); g.ellipse(ix, iy, ir, iry, 0, 0, 7); g.fill();
    g.strokeStyle = hex(sh(ic, 0.35)); g.lineWidth = 4; g.stroke();
    g.fillStyle = hex(sh(ic, 0.18)); g.beginPath(); g.ellipse(ix, iy + 2, ir * 0.42, iry * 0.46, 0, 0, 7); g.fill();               // pupil
    g.fillStyle = rgba(sh(ic, 1.5), 0.35); g.beginPath(); g.ellipse(ix, iy + iry * 0.55, ir * 0.7, iry * 0.28, 0, 0, 7); g.fill();   // lower iris shine
    g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(ix - ir * 0.38, iy - iry * 0.4, ir * 0.3, iry * 0.26, -0.4, 0, 7); g.fill();     // big highlight
    g.beginPath(); g.arc(ix + ir * 0.42, iy + iry * 0.38, ir * 0.12, 0, 7); g.fill();                                                    // small highlight
    if (e.wet) { g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.arc(ix - ir * 0.05, iy - iry * 0.05, ir * 0.1, 0, 7); g.fill(); g.fillStyle = 'rgba(160,210,255,0.35)'; g.fillRect(cx - ew, bot - eh * 0.4, ew * 2, eh * 0.4); }
    g.restore();
    // upper lash line (thick) with outer flick, lower lash line (thin), lid crease
    g.strokeStyle = lineCol; g.lineCap = 'round'; g.lineJoin = 'round';
    g.lineWidth = o.lashes ? 12 : 10; g.beginPath(); g.moveTo(cx - ew - 2, EY + 6); g.bezierCurveTo(cx - ew * 0.7, top - 6, cx + ew * 0.7, top - 6, cx + ew + 2, EY + 2 - side * 4); g.stroke();
    if (o.lashes) { g.lineWidth = 6; const ox = cx + side * ew; g.beginPath(); g.moveTo(ox, EY - side * 2); g.lineTo(ox + side * 18, EY - 12); g.moveTo(ox - side * 6, EY - 10); g.lineTo(ox + side * 10, EY - 24); g.stroke(); }
    else { g.lineWidth = 7; g.beginPath(); g.moveTo(cx + side * ew, EY + 2); g.lineTo(cx + side * (ew + 8), EY - 4); g.stroke(); }
    g.lineWidth = 3.5; g.strokeStyle = rgba(ink, 0.6); g.beginPath(); g.moveTo(cx - ew * 0.75, bot + 2); g.quadraticCurveTo(cx, bot + 8, cx + ew * 0.75, bot + 2); g.stroke();
    g.lineWidth = 3; g.strokeStyle = rgba(sh(skin, 0.55), 0.7); g.beginPath(); g.moveTo(cx - ew * 0.75, top - 14); g.quadraticCurveTo(cx, top - 26, cx + ew * 0.8, top - 12); g.stroke();   // crease
    if (age > 0.3) { g.strokeStyle = rgba(sh(skin, 0.55), 0.55 * age); g.lineWidth = 3; g.beginPath(); g.moveTo(cx - ew * 0.6, bot + 18); g.quadraticCurveTo(cx, bot + 30, cx + ew * 0.6, bot + 18); g.stroke();   // eye bags
      for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(cx + side * (ew + 12), EY - 6 + k * 12); g.lineTo(cx + side * (ew + 30), EY - 12 + k * 16); g.stroke(); } }                                     // crow's feet
  };
  const un = e.uneven ? 0.75 : 1;
  eye(L, -1, open * un); eye(R, 1, open);
  // --- brows (thick tapered strokes) ---
  const bc = hex(o.brow ?? sh(ink, 1.6)), by = EY - EH - 30 - (open > 1.1 ? 8 : 0);
  const brow = (cx, side) => { const inner = by - e.bi, outer = by - e.bo + 6; const xi = cx - side * 50, xo = cx + side * 66;
    g.fillStyle = bc; g.beginPath(); g.moveTo(xi, inner + 8); g.quadraticCurveTo((xi + xo) / 2, Math.min(inner, outer) - 14, xo, outer); g.quadraticCurveTo((xi + xo) / 2, Math.min(inner, outer) + 4, xi, inner + 26); g.closePath(); g.fill(); };
  brow(L, -1); brow(R, 1);
  if (e.bi < -6 || age > 0.5) { g.strokeStyle = rgba(sh(skin, 0.55), 0.5); g.lineWidth = 3; g.beginPath(); g.moveTo(248, by - 2); g.lineTo(252, by + 22); g.moveTo(264, by - 2); g.lineTo(260, by + 22); g.stroke(); }   // frown lines
  if (age > 0.3) { g.strokeStyle = rgba(sh(skin, 0.6), 0.45 * age); g.lineWidth = 3; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(170, 90 + k * 18); g.quadraticCurveTo(256, 80 + k * 18, 342, 90 + k * 18); g.stroke(); }
    g.beginPath(); g.moveTo(206, 312); g.quadraticCurveTo(190, 350, 200, 382); g.moveTo(306, 312); g.quadraticCurveTo(322, 350, 312, 382); g.stroke(); }                                                            // forehead + nasolabial folds
  // --- nose (small shadow) ---
  g.strokeStyle = rgba(sh(skin, 0.6), 0.8); g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(262, 300); g.quadraticCurveTo(270, 316, 254, 320); g.stroke();
  // --- beard / mustache (old men) ---
  if (o.beard) { const bc2 = o.beard; g.fillStyle = hex(bc2); g.beginPath(); g.moveTo(150, 330); g.quadraticCurveTo(160, 486, 256, 500); g.quadraticCurveTo(352, 486, 362, 330); g.quadraticCurveTo(330, 420, 256, 426); g.quadraticCurveTo(182, 420, 150, 330); g.fill();
    g.strokeStyle = rgba(sh(bc2, 0.7), 0.7); g.lineWidth = 2.5; for (let i = 0; i < 70; i++) { const x = 160 + (i * 37 % 190), y = 360 + (i * 53 % 120); g.beginPath(); g.moveTo(x, y); g.lineTo(x + ((i % 5) - 2) * 2, y + 16); g.stroke(); } }
  if (o.mustache || o.beard) { const mc = o.mustache ?? o.beard; g.fillStyle = hex(mc); g.beginPath(); g.moveTo(256, 338); g.bezierCurveTo(222, 322, 192, 344, 204, 362); g.bezierCurveTo(222, 354, 240, 350, 256, 352); g.bezierCurveTo(272, 350, 290, 354, 308, 362); g.bezierCurveTo(320, 344, 290, 322, 256, 338); g.fill(); }
  // --- tears ---
  const tears = o.tears ?? e.tears ?? 0;
  if (tears) { for (const [cx, sd] of [[L, -1], [R, 1]]) { g.strokeStyle = `rgba(120,190,255,${0.8 * tears})`; g.lineWidth = 14; g.beginPath(); g.moveTo(cx + sd * 10, EY + EH * 0.7); g.quadraticCurveTo(cx + sd * 16, EY + 90, cx + sd * 8, EY + 140 * tears); g.stroke();
      g.strokeStyle = `rgba(255,255,255,${0.8 * tears})`; g.lineWidth = 4; g.beginPath(); g.moveTo(cx + sd * 8, EY + EH * 0.8); g.lineTo(cx + sd * 12, EY + 100 * tears); g.stroke(); } }
  // --- mouth ---
  let m = e.mouth; if (talk && !blink) m = talk === 'o' ? 'o' : talk === 'e' ? 'talkE' : 'talkA';
  const MY = o.mouthY ?? 372; g.strokeStyle = lineCol; g.fillStyle = lineCol; g.lineWidth = 7; g.lineCap = 'round';
  const inner = (path) => { g.fillStyle = '#5a1e1e'; path(); g.fill(); g.strokeStyle = lineCol; g.lineWidth = 5; g.stroke(); };
  switch (m) {
    case 'smile': g.beginPath(); g.moveTo(228, MY); g.quadraticCurveTo(256, MY + 16, 284, MY); g.stroke(); break;
    case 'line': g.beginPath(); g.moveTo(236, MY + 4); g.lineTo(276, MY + 4); g.stroke(); break;
    case 'frown': g.beginPath(); g.moveTo(230, MY + 10); g.quadraticCurveTo(256, MY - 6, 282, MY + 10); g.stroke(); break;
    case 'wavy': g.lineWidth = 6; g.beginPath(); g.moveTo(228, MY + 6); g.quadraticCurveTo(242, MY - 4, 256, MY + 6); g.quadraticCurveTo(270, MY + 14, 284, MY + 4); g.stroke(); break;
    case 'side': g.beginPath(); g.moveTo(238, MY + 8); g.lineTo(282, MY); g.stroke(); break;
    case 'smirk': g.beginPath(); g.moveTo(232, MY + 6); g.quadraticCurveTo(262, MY + 12, 286, MY - 6); g.stroke(); break;
    case 'grit': inner(() => { g.beginPath(); g.roundRect(222, MY - 8, 68, 26, 8); }); g.fillStyle = '#f4f0ea'; g.fillRect(226, MY - 4, 60, 9); g.fillRect(226, MY + 6, 60, 7); g.strokeStyle = '#9a8a8a'; g.lineWidth = 2; for (let x = 236; x < 290; x += 12) { g.beginPath(); g.moveTo(x, MY - 4); g.lineTo(x, MY + 13); g.stroke(); } break;
    case 'o': inner(() => { g.beginPath(); g.ellipse(256, MY + 6, 16 * (e.small ?? 1) + 4, 22 * (e.small ?? 1) + 4, 0, 0, 7); }); break;
    case 'oSmall': inner(() => { g.beginPath(); g.ellipse(256, MY + 4, 10, 12, 0, 0, 7); }); break;
    case 'frownOpen': inner(() => { g.beginPath(); g.moveTo(224, MY + 18); g.quadraticCurveTo(256, MY - 12, 288, MY + 18); g.quadraticCurveTo(256, MY + 8, 224, MY + 18); }); break;
    case 'shout': inner(() => { g.beginPath(); g.moveTo(214, MY - 14); g.quadraticCurveTo(256, MY - 22, 298, MY - 14); g.quadraticCurveTo(292, MY + 48, 256, MY + 50); g.quadraticCurveTo(220, MY + 48, 214, MY - 14); }); g.fillStyle = '#f4f0ea'; g.fillRect(222, MY - 14, 68, 12); g.fillStyle = '#c0505a'; g.beginPath(); g.ellipse(256, MY + 34, 22, 10, 0, 0, 7); g.fill(); break;
    case 'grin': inner(() => { g.beginPath(); g.moveTo(218, MY - 6); g.quadraticCurveTo(256, MY + 44, 294, MY - 6); g.closePath(); }); g.fillStyle = '#f4f0ea'; g.fillRect(226, MY - 4, 60, 10); break;
    case 'openSmile': inner(() => { g.beginPath(); g.moveTo(222, MY - 4); g.quadraticCurveTo(256, MY + 46, 290, MY - 4); g.closePath(); }); g.fillStyle = '#f4f0ea'; g.fillRect(230, MY - 3, 52, 8); g.fillStyle = '#d0606a'; g.beginPath(); g.ellipse(256, MY + 26, 16, 7, 0, 0, 7); g.fill(); break;
    case 'talkA': inner(() => { g.beginPath(); g.ellipse(256, MY + 6, 20, 16, 0, 0, 7); }); break;
    case 'talkE': inner(() => { g.beginPath(); g.ellipse(256, MY + 4, 24, 8, 0, 0, 7); }); break;
    default: g.beginPath(); g.moveTo(236, MY + 4); g.lineTo(276, MY + 4); g.stroke();
  }
  if (age > 0.4) { g.strokeStyle = rgba(sh(skin, 0.6), 0.4); g.lineWidth = 2.5; g.beginPath(); g.moveTo(226, MY + 26); g.quadraticCurveTo(256, MY + 34, 286, MY + 26); g.stroke(); }
  // glowing eyes: soft bloom-like halo drawn on the decal (bloom pass adds the rest)
  // glowStyle: 'soft' (old faint halo) | 'halo' (strong glow + light rays) | 'ring' (dark iris with a burning ring) | 'sparks' (halo; 3D sparks come from realism_kit.eyeSparks)
  if (o.glow && open > 0.12) { const st = o.glowStyle ?? 'halo';   // user pick 2026-12-17: the ray aura
    if (st === 'soft' || st === 'sparks') { for (const cx of [L, R]) { const gg = g.createRadialGradient(cx, EY + 4, 10, cx, EY + 4, 90); gg.addColorStop(0, rgba(o.glow, st === 'sparks' ? 0.5 : 0.35)); gg.addColorStop(1, rgba(o.glow, 0)); g.fillStyle = gg; g.fillRect(cx - 90, EY - 86, 180, 180); } }
    if (st === 'halo') { g.save(); g.globalCompositeOperation = 'lighter';
      for (const cx of [L, R]) { const gg = g.createRadialGradient(cx, EY + 4, 30, cx, EY + 4, 110); gg.addColorStop(0, rgba(o.glow, 0.45)); gg.addColorStop(0.5, rgba(o.glow, 0.15)); gg.addColorStop(1, rgba(o.glow, 0)); g.fillStyle = gg; g.fillRect(cx - 110, EY - 106, 220, 220);
        for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2 + 0.2, len = (k % 2 ? 70 : 110); const lg = g.createLinearGradient(cx, EY, cx + Math.cos(a) * len, EY + Math.sin(a) * len * 0.8);
          lg.addColorStop(0, rgba(o.glow, 0)); lg.addColorStop(0.45, rgba(sh(o.glow, 1.5), 0.55)); lg.addColorStop(1, rgba(o.glow, 0)); g.strokeStyle = lg; g.lineWidth = k % 2 ? 2 : 3.5; g.beginPath(); g.moveTo(cx, EY + 4); g.lineTo(cx + Math.cos(a) * len, EY + 4 + Math.sin(a) * len * 0.8); g.stroke(); } }
      g.restore(); }
    if (st === 'ring') { for (const cx of [L, R]) { const ix = cx + look[0], iy = EY + 4 + look[1], ir = (o.irisR ?? 43) * (e.small ?? 1);
        g.save(); g.beginPath(); g.ellipse(ix, iy, ir * 0.98, ir * 1.1, 0, 0, 7); g.clip(); g.fillStyle = '#05060c'; g.fill();
        g.globalCompositeOperation = 'lighter'; for (const [w, a] of [[16, 0.35], [8, 0.8], [3, 1]]) { g.strokeStyle = rgba(a === 1 ? 0xffffff : sh(o.glow, 1.6), a); g.lineWidth = w; g.beginPath(); g.ellipse(ix, iy, ir * 0.62, ir * 0.7, 0, 0, 7); g.stroke(); }
        g.restore(); g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(ix - ir * 0.38, iy - ir * 0.45, ir * 0.22, ir * 0.18, -0.4, 0, 7); g.fill();
        g.save(); g.globalCompositeOperation = 'lighter'; const gg = g.createRadialGradient(cx, EY + 4, 20, cx, EY + 4, 80); gg.addColorStop(0, rgba(o.glow, 0.3)); gg.addColorStop(1, rgba(o.glow, 0)); g.fillStyle = gg; g.fillRect(cx - 80, EY - 76, 160, 160); g.restore(); } } }
  g.restore();
}
