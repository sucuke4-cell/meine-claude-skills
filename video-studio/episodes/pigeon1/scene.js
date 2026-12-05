// pigeon1 — 1:1 remake of the "Mommy" pigeon meme in our style. NO SOUND in the file (the user adds the original TikTok sound).
// Reference (analysed 2026-12-02): a pigeon with human lips sings to its mom: "Mommy! Mommy! Mommy! Close your eyes. I got you something…
//   …It's permission to go poop. You're welcome, mommy. Go poop now." (then an ad for an AI app "Cantina" + TikTok outro → NOT copied; video ends at 30.0 s).
// Look: bathroom tiles, camera creeps closer every ~5 s, word-by-word captions, a pink glowing heart over the mouth every 5 s (1.25, 6.25 … 26.25),
//   a pink sparkle flash after each heart (3.2, 8.2 … 28.2), glitter bursts on the mouth, floating hearts + sparkles all the time, lashes appear at the end.
// Skills: creature-craft (pigeon_kit.js + human lips), lip-sync (mouth from the voice loudness of the reference), dance-rig workflow (timestamp sheet).
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { pigeon } from '../../shared/pigeon_kit.js';
import { addLens } from '../../shared/lens_kit.js';

const VOICE = await (await fetch('./voice.json')).json();
const DUR = 30.0;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 40, mood: 'bright', shadowSize: 3, vibrance: 0.2, contrast: 0.14 });
const { scene, camera, composer, rig } = stage; camera.near = 0.01; if (stage.bloom) { stage.bloom.strength = 0.3; stage.bloom.threshold = 0.85; }
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); }, lerp = (a, b, k) => a + (b - a) * k;
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function tex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }

// ---------- bathroom: beige wall tiles + floor tiles ----------
const tile = (base, grout, n) => tex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(n); const s = w / 4;
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = `rgba(255,255,255,${0.04 + r() * 0.06})`; g.fillRect(i * s + 3, j * s + 3, s - 6, s - 6); }
  g.strokeStyle = grout; g.lineWidth = 5; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); } }, [6, 4]);
const wallM = new THREE.MeshStandardMaterial({ map: tile('#d8ccb8', '#b8ab96', 2), roughness: 0.25, metalness: 0.05 });
const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), wallM); wall.position.set(0, 2, -1.2); scene.add(wall);
const side = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), wallM); side.rotation.y = Math.PI / 2; side.position.set(-1.6, 2, 1); scene.add(side);
const floorM = new THREE.MeshStandardMaterial({ map: tile('#e8e2d8', '#c8c0b2', 5), roughness: 0.3 }); floorM.map.repeat.set(8, 8);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), floorM); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const soft = new THREE.PointLight(0xfff2e0, 6, 8, 1.4); soft.position.set(0.6, 2.2, 2.0); scene.add(soft);
const rim = new THREE.PointLight(0xffd8f0, 3, 6, 1.4); rim.position.set(-1, 1.6, -0.6); scene.add(rim);

const P = pigeon({ seed: 3 }); scene.add(P);

// ---------- voice → mouth (loudness of the reference audio at 30 fps, only while a word is sung) ----------
const W = VOICE.words.filter(w => w[0] < 30.0);                   // drop "Find me in Cantina" (ad)
const RMS = VOICE.rms30; const rmsMax = Math.max(...RMS.slice(0, 900));
const inWord = t => W.find(([a, b]) => t >= a - 0.03 && t <= b + 0.05);
const mouthAt = t => { const w = inWord(t); if (!w) return 0; const i = Math.round(t * 30); let v = 0; for (let k = -1; k <= 1; k++) v += (RMS[i + k] || 0); return clamp(Math.pow(v / 3 / rmsMax, 0.7) * 1.25); };
const vowel = t => { const w = inWord(t); if (!w) return 0; const s = w[2].toLowerCase(); return /o|u/.test(s) ? -0.7 : /e|i/.test(s) ? 0.6 : 0; };

// ---------- 2D overlay: captions, heart, sparkles, flashes ----------
const fx = document.getElementById('fx'); fx.style.zIndex = 10; const g = fx.getContext('2d');
await document.fonts.load('120px Lilita');
const HEARTS = [1.25, 6.25, 11.25, 16.25, 21.25, 26.25], FLASH = [3.2, 8.2, 13.2, 18.2, 23.2, 28.2], BURST = [4.7, 10.7, 14.0, 16.7, 20.0, 22.7, 25.7, 28.75];
function heartPath(cx, cy, s) { g.beginPath(); g.moveTo(cx, cy + s * 0.9); g.bezierCurveTo(cx - s * 1.6, cy - s * 0.1, cx - s * 0.9, cy - s * 1.25, cx, cy - s * 0.45); g.bezierCurveTo(cx + s * 0.9, cy - s * 1.25, cx + s * 1.6, cy - s * 0.1, cx, cy + s * 0.9); g.closePath(); }
const SP = (() => { const r = rng(11); return Array.from({ length: 140 }, () => ({ x: r(), y: r(), s: 2 + r() * 6, o: r(), sp: 0.3 + r() * 0.8, heart: r() < 0.25 })); })();
function sparkle(x, y, s, a) { g.save(); g.globalAlpha = a; g.translate(x, y); const gr = g.createRadialGradient(0, 0, 0, 0, 0, s * 3); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,210,240,.6)'); gr.addColorStop(1, 'rgba(255,180,230,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, s * 3, 0, 7); g.fill();
  g.fillStyle = '#fff'; for (const r2 of [0, Math.PI / 2]) { g.save(); g.rotate(r2); g.beginPath(); g.ellipse(0, 0, s * 2.6, s * 0.35, 0, 0, 7); g.fill(); g.restore(); } g.restore(); }
function miniHeart(x, y, s, a) { g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(255,190,230,.9)'; g.shadowColor = 'rgba(255,120,210,.9)'; g.shadowBlur = s; heartPath(x, y, s); g.fill(); g.restore(); }
function caption(word, x, y, size) { g.save(); g.font = `${size}px Lilita, 'Arial Black', sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 14; g.shadowOffsetY = 6; g.lineWidth = size * 0.16; g.strokeStyle = '#111'; g.strokeText(word, x, y); g.shadowColor = 'transparent'; g.fillStyle = '#fff'; g.fillText(word, x, y); g.restore(); }

// camera keys: [time, distance to the mouth, height offset, fov] — creeps closer like the reference
const CAM = [[0, 2.35, -0.25, 40], [4.9, 2.2, -0.22, 40], [5.25, 1.45, -0.12, 38], [10.0, 1.35, -0.1, 38], [10.3, 0.95, -0.06, 36], [13.2, 0.9, -0.05, 36], [14.2, 0.85, -0.04, 34], [20.0, 0.8, -0.03, 34], [20.2, 0.8, -0.03, 34], [25.0, 0.8, -0.04, 34], [29.9, 0.68, -0.04, 34]];   // last close-up keeps the eyes in frame (v1 at 0.42 cut them off)
const camAt = t => { let i = 0; while (i < CAM.length - 2 && t > CAM[i + 1][0]) i++; const [t0, d0, h0, f0] = CAM[i], [t1, d1, h1, f1] = CAM[i + 1]; const k = sm(t0, t1, t); return [lerp(d0, d1, k), lerp(h0, h1, k), lerp(f0, f1, k)]; };

window.renderAt = (t) => {
  const open = mouthAt(t), lashK = sm(24.6, 25.4, t);
  const blink = [2.4, 7.0, 12.9, 19.6, 24.0, 29.3].some(b => Math.abs(t - b) < 0.07) ? 1 : 0;
  P.userData.pose({ open, wide: vowel(t), smile: 0.3 + sm(20, 21, t) * 0.5, lashes: lashK, blink, headTilt: Math.sin(t * 1.3) * 0.04 + (open > 0.3 ? Math.sin(t * 9) * 0.02 : 0), headNod: -open * 0.05, bob: Math.sin(t * 2) * 0.004 }, t);
  scene.updateMatrixWorld(true); const mouthW = P.userData.mouth.getWorldPosition(V(0, 0, 0));
  const [dist, hOff, fov] = camAt(t); const sway = V(Math.sin(t * 0.7) * 0.012, Math.sin(t * 0.9) * 0.008, 0);
  camera.position.copy(mouthW).add(V(0, -hOff * -1 + 0.04, dist)).add(sway); camera.lookAt(mouthW.clone().add(V(0, hOff * -0.6, 0))); camera.fov = fov; camera.updateProjectionMatrix();
  rig.update(camera, mouthW, 'bright');
  lens.set({ focusOn: mouthW, aperture: 0.0015, maxblur: 0.006, grain: 0.02, ca: 0.15, t });
  composer.render();
  // ---------- overlay ----------
  g.clearRect(0, 0, 1080, 1920);
  const m = mouthW.clone().project(camera); const mx = (m.x + 1) / 2 * 1080, my = (1 - m.y) / 2 * 1920;
  // floating sparkles + mini hearts everywhere
  SP.forEach((p, i) => { const k = (t * p.sp * 0.12 + p.o) % 1, x = p.x * 1080 + Math.sin(t * 0.8 + i) * 12, y = 1920 - k * 2100 + 100, a = Math.sin(k * Math.PI) * (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 6 + i)));
    if (p.heart) miniHeart(x, y, p.s * 3.2, a * 0.8); else sparkle(x, y, p.s * 0.55, a * 0.85); });
  // intro puff (0–0.6 s): white fluffy burst on the mouth
  if (t < 0.9) { const k = t / 0.9; for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, r = 60 + k * 420 * (0.6 + (i % 5) * 0.12); g.save(); g.globalAlpha = (1 - k) * 0.85; const gr = g.createRadialGradient(mx + Math.cos(a) * r * 0.5, my + Math.sin(a) * r * 0.5, 0, mx + Math.cos(a) * r * 0.5, my + Math.sin(a) * r * 0.5, 140); gr.addColorStop(0, '#fff'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920); g.restore(); } }
  // glitter bursts on the mouth
  BURST.forEach(b0 => { const k = (t - b0) / 0.5; if (k < 0 || k > 1) return; const r = rng(Math.round(b0 * 100)); for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = (30 + r() * 260) * Math.pow(k, 0.6); sparkle(mx + Math.cos(a) * d, my + Math.sin(a) * d * 0.8, 2 + r() * 5, (1 - k) * 0.95); if (i % 4 === 0) miniHeart(mx + Math.cos(a) * d * 1.1, my + Math.sin(a) * d, 10 + r() * 12, (1 - k) * 0.8); } });
  // heart over the mouth: lip-outline swoosh → glowing pink heart that pulses (1.85 s), white core flash on its first beat
  const hs = 280 * (dist < 1 ? 1.25 : 1);
  if (!window.NOHUD) HEARTS.forEach(h0 => { const k = t - h0; if (k < 0 || k > 1.9) return; const grow = sm(0, 0.35, k), fade = 1 - sm(1.6, 1.9, k), pulse = 1 + 0.05 * Math.sin(k * 14);
    if (k < 0.3) { g.save(); g.strokeStyle = 'rgba(255,240,250,.95)'; g.lineWidth = 10; g.shadowColor = '#ff9ae0'; g.shadowBlur = 25; for (const s2 of [-1, 1]) { g.beginPath(); g.moveTo(mx, my + 10); g.quadraticCurveTo(mx + s2 * hs * 0.5 * (k / 0.3 + 0.3), my - 40, mx + s2 * hs * 0.75 * (k / 0.3 + 0.2), my - 70 * (k / 0.3)); g.stroke(); } g.restore(); }
    const s = hs * (0.4 + 0.6 * grow) * pulse; g.save(); g.globalAlpha = fade * grow; const cy = my + s * 0.15;
    g.shadowColor = 'rgba(255,90,220,1)'; g.shadowBlur = 60; const gr = g.createRadialGradient(mx, cy, s * 0.1, mx, cy, s * 1.3); const core = clamp(1 - Math.abs(k - 0.75) * 2.5);
    gr.addColorStop(0, `rgba(255,${235 + core * 20},255,${0.65 + core * 0.35})`); gr.addColorStop(0.6, 'rgba(255,150,235,.55)'); gr.addColorStop(1, 'rgba(230,90,220,.35)'); g.fillStyle = gr; heartPath(mx, cy, s); g.fill();
    g.lineWidth = 10; g.strokeStyle = 'rgba(255,220,250,.95)'; g.stroke(); g.restore(); });
  // caption: current word (word-by-word like the reference), held until the next word
  let cw = null; for (let i = 0; i < W.length; i++) { const [a, , w] = W[i]; const nx = W[i + 1] ? W[i + 1][0] : a + 1.2; if (t >= a && t < Math.min(nx, a + 1.6)) cw = w; }
  if (cw && !window.NOHUD) { const word = cw.replace(/[^A-Za-z']/g, '').toUpperCase(); const pop = 1; caption(word, 540, Math.min(1500, Math.max(700, my + (dist < 1 ? 230 : 330))), (word.length > 8 ? 96 : 118) * pop); }
  // pink sparkle flash after each heart (whole frame washes pink + white glitter)
  if (!window.NOHUD) FLASH.forEach(f0 => { const k = (t - f0) / 0.6; if (k < 0 || k > 1) return; const a = Math.sin(k * Math.PI); g.save(); g.globalAlpha = a * 0.78; const gr = g.createRadialGradient(540, 960, 50, 540, 960, 1200); gr.addColorStop(0, '#fff4fc'); gr.addColorStop(0.5, '#f8b8ea'); gr.addColorStop(1, '#e890d8'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920); g.restore();
    const r = rng(Math.round(f0 * 10)); for (let i = 0; i < 60; i++) sparkle(r() * 1080, r() * 1920, 3 + r() * 6, a); });
};
window.DURATION = DUR; window.READY = true;
