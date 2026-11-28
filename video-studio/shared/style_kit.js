// ===== Style kit: switchable visual styles for story videos (from a "20 animation styles" study) =====
// Screen styles are ShaderPasses added to the composer and switched on per shot with setStyle(name, amount, t).
// Overlay styles are HTML/CSS elements (sharp text, cheap). Everything is a pure function of t.
import * as THREE from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const FS = `
uniform sampler2D tDiffuse; uniform float mode; uniform float amt; uniform float time; uniform vec2 res; varying vec2 vUv;
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
float lum(vec3 c){ return dot(c, vec3(0.299,0.587,0.114)); }
vec3 sobel(vec2 uv){ vec2 px = 1.5 / res; float tl=lum(texture2D(tDiffuse,uv+px*vec2(-1,1)).rgb), t=lum(texture2D(tDiffuse,uv+px*vec2(0,1)).rgb), tr=lum(texture2D(tDiffuse,uv+px*vec2(1,1)).rgb);
  float l=lum(texture2D(tDiffuse,uv+px*vec2(-1,0)).rgb), r=lum(texture2D(tDiffuse,uv+px*vec2(1,0)).rgb);
  float bl=lum(texture2D(tDiffuse,uv+px*vec2(-1,-1)).rgb), b=lum(texture2D(tDiffuse,uv+px*vec2(0,-1)).rgb), br=lum(texture2D(tDiffuse,uv+px*vec2(1,-1)).rgb);
  float gx = -tl-2.0*l-bl+tr+2.0*r+br, gy = -tl-2.0*t-tr+bl+2.0*b+br; return vec3(sqrt(gx*gx+gy*gy)); }
void main(){
  vec2 uv = vUv; vec4 src = texture2D(tDiffuse, uv); vec3 c = src.rgb; vec3 o = c;
  if (mode < 0.5) { o = c; }
  else if (mode < 1.5) { // 1 RETRO VHS: wobble, chroma split, scanlines, noise, faded colours
    float wob = sin(uv.y * 40.0 + time * 6.0) * 0.0015 + (hash(vec2(floor(uv.y*240.0), floor(time*24.0))) - 0.5) * 0.002;
    vec2 u2 = uv + vec2(wob, 0.0);
    o = vec3(texture2D(tDiffuse, u2 + vec2(0.004,0)).r, texture2D(tDiffuse, u2).g, texture2D(tDiffuse, u2 - vec2(0.004,0)).b);
    o *= 0.9 + 0.1 * sin(uv.y * res.y * 1.2); o += (hash(uv * res + time) - 0.5) * 0.12;
    o = mix(vec3(lum(o)), o, 0.7) * vec3(1.05, 0.98, 0.9) + 0.03;
    float band = smoothstep(0.0, 0.02, abs(fract(uv.y * 0.6 - time * 0.15) - 0.5)); o *= 0.92 + 0.08 * band; }
  else if (mode < 2.5) { // 2 HALFTONE / COMIC: dot screen + posterize + ink edges
    float s = 7.0; vec2 p = uv * res / s; vec2 cell = (floor(p) + 0.5) * s / res; vec3 cc = texture2D(tDiffuse, cell).rgb;
    float r = (1.0 - lum(cc)) * 0.72; float dist = length(fract(p) - 0.5); float dotv = step(dist, r);
    vec3 post = floor(c * 4.0 + 0.5) / 4.0; o = mix(post, post * 0.55, dotv * 0.6);
    float e = sobel(uv).r; o = mix(o, vec3(0.05), smoothstep(0.25, 0.55, e)); }
  else if (mode < 3.5) { // 3 PIXEL ART: chunky pixels + limited palette
    float s = 10.0; vec2 cell = (floor(uv * res / s) + 0.5) * s / res; vec3 cc = texture2D(tDiffuse, cell).rgb; o = floor(cc * 6.0 + 0.5) / 6.0; }
  else if (mode < 4.5) { // 4 BLUEPRINT: white edges + grid on blue paper
    float e = sobel(uv).r; vec2 g = fract(uv * res / 40.0); float grid = step(0.96, max(g.x, g.y)); vec3 paper = vec3(0.10, 0.27, 0.55);
    o = paper + grid * 0.12 + smoothstep(0.12, 0.4, e) * vec3(0.85, 0.92, 1.0); }
  else if (mode < 5.5) { // 5 HOLOGRAPHIC: cyan tint, scan lines, flicker, rainbow edge
    float l = lum(c); float scan = 0.75 + 0.25 * sin(uv.y * res.y * 0.5 - time * 30.0); float fl = 0.9 + 0.1 * hash(vec2(floor(time * 15.0)));
    vec3 rain = 0.5 + 0.5 * cos(6.2831 * (uv.y * 2.0 + time * 0.3 + vec3(0.0, 0.33, 0.67)));
    o = (vec3(0.3, 0.9, 1.0) * l * 1.3 + rain * sobel(uv).r * 0.8) * scan * fl; }
  else if (mode < 6.5) { // 6 NEON NIGHT: dark grade, saturated glow on bright parts, magenta/cyan split
    float l = lum(c); o = c * 0.55 + pow(max(c - 0.55, 0.0), vec3(1.2)) * 2.2; o = mix(o, o * vec3(1.15, 0.8, 1.3), 0.5);
    o += sobel(uv).r * vec3(1.0, 0.2, 0.9) * 0.35; }
  else if (mode < 7.5) { // 7 ASCII / TERMINAL: luminance to glyph-like patterns in green
    float s = 10.0; vec2 p = uv * res / s; vec2 f = fract(p); vec3 cc = texture2D(tDiffuse, (floor(p) + 0.5) * s / res).rgb; float l = lum(cc);
    float g = l > 0.75 ? step(0.2, f.x) * step(f.x, 0.8) + step(0.4, f.y) * step(f.y, 0.6) : l > 0.5 ? step(abs(f.x - f.y), 0.12) + step(abs(f.x + f.y - 1.0), 0.12) : l > 0.25 ? step(abs(f.y - 0.5), 0.1) : step(length(f - 0.5), 0.12);
    o = vec3(0.2, 1.0, 0.45) * clamp(g, 0.0, 1.0) * (0.5 + l); }
  else if (mode < 8.5) { // 8 CLAY: soft posterize, warm, slightly blurred specular
    vec3 b = (texture2D(tDiffuse, uv + vec2(1.5,0)/res).rgb + texture2D(tDiffuse, uv - vec2(1.5,0)/res).rgb + texture2D(tDiffuse, uv + vec2(0,1.5)/res).rgb + texture2D(tDiffuse, uv - vec2(0,1.5)/res).rgb) * 0.25;
    o = floor(b * 7.0 + 0.5) / 7.0 * vec3(1.05, 0.98, 0.92); }
  else { // 9 SEPIA MEMORY: warm brown, soft vignette, film grain
    float l = lum(c); o = vec3(l * 1.07, l * 0.9, l * 0.68); o += (hash(uv * res + time) - 0.5) * 0.06; vec2 d = uv - 0.5; o *= 1.0 - dot(d, d) * 1.4; }
  gl_FragColor = vec4(mix(c, o, amt), src.a);
}`;
export const STYLE = { none: 0, vhs: 1, halftone: 2, comic: 2, pixel: 3, blueprint: 4, hologram: 5, neon: 6, ascii: 7, clay: 8, sepia: 9 };

// add once after setupComposer(): const style = addStylePass(composer, W, H);  then each frame: style.set('vhs', 1, t)
export function addStylePass(composer, W, H) {
  const pass = new ShaderPass({ uniforms: { tDiffuse: { value: null }, mode: { value: 0 }, amt: { value: 0 }, time: { value: 0 }, res: { value: new THREE.Vector2(W, H) } }, vertexShader: VS, fragmentShader: FS });
  composer.addPass(pass);
  return { pass, set(name, amount = 1, t = 0) { pass.uniforms.mode.value = STYLE[name] ?? 0; pass.uniforms.amt.value = amount; pass.uniforms.time.value = t; pass.enabled = amount > 0.001 && name !== 'none'; } };
}

// WIREFRAME 3D reveal: swap an object to glowing wireframe (k=1) and back (k=0) — "scan"/"hologram build" moments
const WIRE = new THREE.MeshBasicMaterial({ color: 0x5ae0ff, wireframe: true, toneMapped: false });
export function wireReveal(obj, k) { obj.traverse(m => { if (!m.isMesh) return; if (!m.userData.solid) m.userData.solid = m.material; m.material = k > 0.5 ? WIRE : m.userData.solid; }); }

// ---------- HTML overlay styles ----------
let css = false;
function ensureCSS() {
  if (css) return; css = true; const s = document.createElement('style');
  s.textContent = `
  .sk { position:absolute; pointer-events:none; font-family:'Lilita','Inter',sans-serif; }
  .flap { display:flex; gap:10px; justify-content:center; }
  .flap b { position:relative; width:96px; height:140px; background:#1c1c22; color:#fff4d0; font-size:112px; line-height:140px; text-align:center; border-radius:12px; box-shadow:0 8px 0 #0a0a0e, inset 0 -70px 0 rgba(255,255,255,0.04); overflow:hidden; font-weight:400; }
  .flap b::after { content:''; position:absolute; left:0; right:0; top:69px; height:3px; background:#000; }
  .kin span { display:inline-block; margin:0 12px; color:#fff; -webkit-text-stroke:16px #000; paint-order:stroke fill; text-shadow:0 10px 0 rgba(0,0,0,.5); }
  .bubble { background:#fff; color:#111; border:7px solid #111; border-radius:46px; padding:22px 34px; font-size:64px; box-shadow:10px 10px 0 #111; }
  .bubble::after { content:''; position:absolute; left:80px; bottom:-48px; border:24px solid transparent; border-top:30px solid #111; }
  .panel { border:10px solid #111; box-shadow:14px 14px 0 #111; background:radial-gradient(circle, rgba(0,0,0,.18) 2px, transparent 2.5px) 0 0/14px 14px, #ffe14d; color:#111; padding:24px 30px; font-size:70px; transform:rotate(-3deg); }
  .glass { background:rgba(255,255,255,0.18); backdrop-filter:blur(18px) saturate(1.4); -webkit-backdrop-filter:blur(18px) saturate(1.4); border:2px solid rgba(255,255,255,0.45); border-radius:36px; color:#fff; padding:30px 40px; font-size:58px; box-shadow:0 20px 60px rgba(0,0,0,.25); }
  .brutal { background:#ff7ab6; border:8px solid #111; box-shadow:16px 16px 0 #111; color:#111; padding:26px 34px; font-size:72px; }
  .deco { color:#f2d38a; font-size:96px; letter-spacing:10px; text-align:center; border-top:6px double #f2d38a; border-bottom:6px double #f2d38a; padding:20px 0; text-shadow:0 0 30px rgba(242,211,138,.5); font-family:Georgia,serif; font-weight:700; }`;
  document.head.appendChild(s);
}
const els = {};
function el(id, cls) { ensureCSS(); if (!els[id]) { const d = document.createElement('div'); d.className = 'sk ' + cls; document.body.appendChild(d); els[id] = d; } return els[id]; }
export function hideOverlays(except = []) { for (const k in els) if (!except.includes(k)) els[k].style.opacity = 0; }

// SPLIT-FLAP counter (airport board): digits flip with a little vertical squash when they change
export function splitFlap(id, value, t, t0, { x = 540, y = 300, digits = 5, dur = 1.2 } = {}) {
  const d = el(id, 'flap'); d.style.left = '0'; d.style.right = '0'; d.style.top = y + 'px'; d.style.opacity = 1;
  const k = Math.min(1, Math.max(0, (t - t0) / dur)); const shown = String(Math.round(value * (k < 1 ? k : 1))).padStart(digits, ' ');
  d.innerHTML = [...shown].map((ch, i) => { const flip = k < 1 ? Math.abs(Math.sin((t * 18 + i) * 1.3)) : 1; return `<b style="transform:scaleY(${0.75 + 0.25 * flip})">${ch === ' ' ? '' : ch}</b>`; }).join('');
}
// KINETIC TYPE: words land one after another (drop + overshoot + tilt), keyed to t0
export function kineticTitle(id, words, t, t0, { y = 600, size = 120, gap = 0.18, colors = [] } = {}) {
  const d = el(id, 'kin'); Object.assign(d.style, { left: '50px', right: '50px', top: y + 'px', textAlign: 'center', fontSize: size + 'px', lineHeight: '1.1', opacity: 1 });
  d.innerHTML = words.map((w, i) => { const u = Math.min(1, Math.max(0, (t - t0 - i * gap) / 0.35)); const ob = u <= 0 ? 0 : 1 + 2.4 * Math.pow(u - 1, 3) + 1.4 * Math.pow(u - 1, 2); const s = 0.3 + 0.7 * ob;
    return `<span style="opacity:${u > 0 ? 1 : 0};transform:translateY(${(1 - ob) * -120}px) scale(${s}) rotate(${(1 - ob) * (i % 2 ? 8 : -8)}deg);color:${colors[i] || '#fff'}">${w}</span>`; }).join(' ');
}
// COMIC speech bubble / panel caption, GLASS card, NEO-BRUTAL sticker, ART-DECO title — pop in with overshoot
export function card(id, kind, html, t, t0, { x = 120, y = 300, w = null, dur = 99 } = {}) {
  const d = el(id, { bubble: 'bubble', panel: 'panel', glass: 'glass', brutal: 'brutal', deco: 'deco' }[kind]); const u = (t - t0); const show = u >= 0 && u < dur;
  const k = Math.min(1, Math.max(0, u / 0.3)); const ob = 1 + 2.6 * Math.pow(k - 1, 3) + 1.6 * Math.pow(k - 1, 2);
  Object.assign(d.style, { left: x + 'px', top: y + 'px', width: w ? w + 'px' : 'auto', opacity: show ? Math.min(1, k * 2) : 0, transform: `scale(${show ? ob : 0})${kind === 'panel' ? ' rotate(-3deg)' : ''}`, transformOrigin: '20% 100%' });
  if (d.innerHTML !== html) d.innerHTML = html;
}
// GRADIENT MESH background (for title cards / end screens): returns CSS for a moving multi-blob gradient
export function gradientMesh(id, t, colors = ['#ff7ab6', '#7a5cff', '#3fd0ff', '#ffd24a']) {
  const d = el(id, ''); Object.assign(d.style, { inset: '0', opacity: 1, zIndex: -1 });
  const p = (i, a) => `${50 + 35 * Math.sin(t * 0.4 + i * 1.7 + a)}% ${50 + 35 * Math.cos(t * 0.33 + i * 2.3)}%`;
  d.style.background = colors.map((c, i) => `radial-gradient(circle at ${p(i, 0)}, ${c} 0%, transparent 55%)`).join(',') + ', #1a1030';
}

// SPLIT-FLAP board above a character's head (x,y = screen px of the head top). On flipT the digits
// rattle through random numbers for 0.45 s before landing. glow = CSS colour for a celebratory glow.
export function flapAt(id, text, x, y, t, flipT = -99, { scale = 0.42, color = '#fff4d0', glow = null, show = 1 } = {}) {
  const d = el(id, 'flap'); const f = t - flipT; const rattling = f >= 0 && f < 0.45;
  const chars = [...String(text)];
  Object.assign(d.style, { left: '0', right: 'auto', top: '0', width: 'auto', opacity: show, transformOrigin: '50% 100%',
    transform: `translate(${x}px, ${y}px) translate(-50%, -100%) scale(${scale * (rattling ? 1.06 : 1)})`, filter: glow ? `drop-shadow(0 0 24px ${glow})` : 'none' });
  d.innerHTML = chars.map((ch, i) => { const r = rattling ? String(Math.floor(Math.abs(Math.sin((t * 40 + i * 7) * 1.7)) * 10)) : ch; const sq = rattling ? 0.6 + 0.4 * Math.abs(Math.sin(t * 60 + i)) : 1; return `<b style="color:${color};transform:scaleY(${sq})">${/[0-9]/.test(ch) ? r : ch}</b>`; }).join('');
}
