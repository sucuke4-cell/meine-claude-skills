// LOOK PREVIEW (stills only) for the horror series "41 Aboard" — the night ferry Marrow Belle, Gullreach Island.
// t 0–1 key art (ferry at night) · 1–2 Tamsin + clicker · 2–3 the two identical passengers · 3–4 key art + counter + deck plan · 4–5 thumbnail
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, lighthouse, canvasTex } from '../../shared/world_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { ocean } from '../../shared/water_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { infoCard, counterCard } from '../../shared/info_card.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0x070c22, 0x26345a, 2600); scene.add(sky); stage.sky = sky;
scene.fog = new THREE.Fog(0x2a3450, 60, 420);
const ns = nightSky({ seed: 41, moonAz: -0.35, moonEl: 0.22, moonSize: 1.5, shooting: 0 }); scene.add(ns);
const sea = ocean({ size: 1400, segments: 280, deep: 0x06182c, shallow: 0x123a52, sky: 0x4a5a88, seed: 41 }); sea.position.set(0, 0, 0); scene.add(sea);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 520, kind: 'hills', fogColor: 0x2a3450 }));

// ---------- the island behind (lighthouse + a few lit windows) ----------
const island = new THREE.Group(); { const rock = new THREE.Mesh(new THREE.SphereGeometry(60, 24, 12, 0, 6.3, 0, 1.2), mat(0x1a2026, { roughness: 1 })); rock.scale.set(1.6, 0.35, 1); island.add(rock);
  const lh = lighthouse(14, 1.4, 0.9); lh.scale.setScalar(2.2); lh.position.set(-30, 18, 10); island.add(lh);
  const beam = new THREE.PointLight(0xffe8b0, 400, 300, 1.4); beam.position.set(-30, 50, 14); island.add(beam);
  const wm = new THREE.MeshBasicMaterial({ color: 0xffc870 }); for (let i = 0; i < 14; i++) { const w = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.2, 0.3), wm); w.position.set(-10 + i * 5.3, 14 + (i % 3) * 2.5, 52); island.add(w); } }
island.position.set(60, -4, -330); scene.add(island);

// ---------- the ferry MARROW BELLE (built in real metres, then ×1.6 to match the block characters) ----------
const ferry = new THREE.Group(), F = new THREE.Group(); ferry.add(F); F.scale.setScalar(1.6);
const navy = mat(0x1c2a44, { roughness: 0.55 }), white = mat(0xe8e6de, { roughness: 0.5 }), red = mat(0xb02a26, { roughness: 0.5 }), deckM = mat(0x5a4a3a, { roughness: 0.9 }), rail = mat(0xd8d8d0, { metalness: 0.4, roughness: 0.4 });
const add = (m, x, y, z, p = F) => { m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
{ // hull with a pointed bow (+z) and red waterline
  const sh = new THREE.Shape(); sh.moveTo(-4, 14); sh.lineTo(4, 14); sh.lineTo(4, -8); sh.quadraticCurveTo(3.6, -13, 0, -16); sh.quadraticCurveTo(-3.6, -13, -4, -8); sh.lineTo(-4, 14); // shape y = -z after the -90° x rotation → bow at +z
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 3.4, bevelEnabled: true, bevelSize: 0.25, bevelThickness: 0.25, bevelSegments: 2 }), navy); hull.rotation.x = -Math.PI / 2; add(hull, 0, -1.2, 0);
  const wl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.35, bevelEnabled: true, bevelSize: 0.3, bevelThickness: 0.05 }), red); wl.rotation.x = -Math.PI / 2; add(wl, 0, -0.9, 0);
  const deck = new THREE.Mesh(new THREE.ShapeGeometry(sh), deckM); deck.rotation.x = -Math.PI / 2; add(deck, 0, 2.21, 0);
  // name on the hull
  const nt = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = '#e8e6de'; c.font = 'bold 84px Arial'; c.textAlign = 'center'; c.fillText('MARROW BELLE', w / 2, 96); });
  for (const s of [-1, 1]) { const n = new THREE.Mesh(new THREE.PlaneGeometry(8, 1), new THREE.MeshBasicMaterial({ map: nt, transparent: true, color: 0xb8b8b0 })); n.rotation.y = s * Math.PI / 2; add(n, s * 4.27, 1.2, 6); } }
// main cabin with a long strip of warm windows
const winTex = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = '#e8e6de'; c.fillRect(0, 0, w, h); for (let i = 0; i < 14; i++) { const x = 14 + i * 72; c.fillStyle = i === 9 ? '#3a3a40' : '#ffcf7a'; c.fillRect(x, 30, 56, 64); c.fillStyle = 'rgba(0,0,0,.25)'; c.fillRect(x + 26, 30, 4, 64); } });
const cabin = rbox(7, 2.7, 18, 0.15, white); add(cabin, 0, 3.56, -1);
for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(17.4, 2.2), new THREE.MeshStandardMaterial({ map: winTex, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.9 })); w.rotation.y = s * Math.PI / 2; add(w, s * 3.66, 3.6, -1); }
// portholes on the hull + 2 orange lifeboats on the upper deck
const phM = new THREE.MeshBasicMaterial({ color: 0xffd890 }); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const ph = new THREE.Mesh(new THREE.CircleGeometry(0.22, 14), phM); ph.rotation.y = s * Math.PI / 2; add(ph, s * 4.28, 0.9, -11 + i * 2.2); }
for (const s of [-1, 1]) { const lb = rbox(1.3, 0.8, 4.2, 0.3, mat(0xe8642a, { roughness: 0.6 })); add(lb, s * 3.4, 5.6, -3.5); const cv = rbox(1.32, 0.12, 3.6, 0.05, mat(0xd8d8d0)); add(cv, s * 3.4, 6.05, -3.5); }
// upper deck + bridge + funnel
const up = rbox(5.6, 2.2, 7, 0.15, white); add(up, 0, 6.0, 2.5);
const bridgeW = new THREE.Mesh(new THREE.PlaneGeometry(5, 0.9), new THREE.MeshStandardMaterial({ color: 0x1a2a3a, emissive: 0x5a8ab0, emissiveIntensity: 0.6 })); add(bridgeW, 0, 6.4, 6.02);
const funnel = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 3.2, 20), red); add(funnel, 0, 8.4, -1.5); const fTop = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.6, 20), mat(0x111111)); add(fTop, 0, 10.1, -1.5);
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 4, 8), rail); add(mast, 0, 9, 4.5);
const topLamp = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff })); add(topLamp, 0, 11.1, 4.5);
const portL = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff3030 })); add(portL, -2.9, 6.9, 5.5);
const stbL = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 8), new THREE.MeshBasicMaterial({ color: 0x30ff60 })); add(stbL, 2.9, 6.9, 5.5);
// railings round the open aft deck and the bow
function railing(x0, z0, x1, z1) { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(2, Math.round(L / 1.1)), g = new THREE.Group();
  for (let i = 0; i <= n; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.1, 6), rail); p.position.set(x0 + (x1 - x0) * i / n, 2.76, z0 + (z1 - z0) * i / n); g.add(p); }
  for (const y of [3.3, 2.85]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, L, 6), rail); r.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); r.rotation.z = Math.PI / 2; r.rotation.y = -Math.atan2(z1 - z0, x1 - x0); g.add(r); } F.add(g); }
railing(-3.9, -13.9, 3.9, -13.9); railing(-3.9, -13.9, -3.9, -10.2); railing(3.9, -13.9, 3.9, -10.2); railing(-3.9, 8, -3.9, 12); railing(3.9, 8, 3.9, 12);
// deck lamps (warm, a bit sickly) — aft deck is where the series happens
const lampM = new THREE.MeshBasicMaterial({ color: 0xffe2a0 }); const LAMPS = [];
for (const [x, z] of [[-3.3, -10.4], [3.3, -10.4]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), lampM); add(b, x, 4.6, z); const l = new THREE.PointLight(0xffd8a0, 26, 16, 1.5); l.position.set(x * 1.6, 4.4 * 1.6, z * 1.6); ferry.add(l); LAMPS.push(l); }
const life = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.13, 10, 24), mat(0xe8642a)); add(life, 0, 3.75, -10.12); // lifebuoy on the cabin's back wall
const benchM = mat(0x6a4a30); for (const x of [-2.2, 2.2]) { const b = rbox(1.6, 0.12, 0.5, 0.03, benchM); add(b, x, 2.65, -12.6); }
ferry.position.set(0, 0, 0); ferry.rotation.y = 0.35; scene.add(ferry);
const deckY = 2.21 * 1.6, AFT = (x, z) => new THREE.Vector3(x * 1.6, deckY, z * 1.6).applyAxisAngle(v3(0, 1, 0), ferry.rotation.y);

// ---------- characters (new cast for this series) ----------
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const tamsin = mk({ seed: 7, scale: 0.44, skin: 0xf0c8a8, shirt: 'puffer', color: 0x2a7a8a, sleeve: 0x2a7a8a, pants: 0x2a2a36, boots: true, shoes: 0x3a2a20, hair: { style: 'ponytail', color: 0x8a3418 }, hat: 'beanie', hatColor: 0xe0b030, scarf: 0x7a2a3a, face: { freckles: true, lashes: true } });
const twin = s => mk({ seed: 21, scale: 0.52, skin: 0xd8c0a8, shirt: 'coat', color: 0xe8c22a, sleeve: 0xe8c22a, pants: 0x3a3a3a, boots: true, shoes: 0x1a1a1a, hair: { style: 'slick', color: 0x2a2420 }, hat: 'cap', hatColor: 0x2a2a2a, face: { mustache: 0x2a2420 } });
const twinA = twin(), twinB = twin();
// the hand tally counter (real metres; grip scales it to the hand)
const clicker = new THREE.Group(); { const body = rbox(0.06, 0.075, 0.03, 0.01, mat(0xb8bcc4, { metalness: 0.7, roughness: 0.3 })); clicker.add(body);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.02, 10), mat(0x9aa0a8, { metalness: 0.7 })); btn.position.y = 0.045; clicker.add(btn);
  const dt = canvasTex(128, 64, (c, w, h) => { c.fillStyle = '#111'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff4a3a'; c.font = 'bold 52px monospace'; c.textAlign = 'center'; c.fillText('0041', w / 2, 50); });
  const disp = new THREE.Mesh(new THREE.PlaneGeometry(0.045, 0.02), new THREE.MeshBasicMaterial({ map: dt })); disp.position.set(0, 0.008, 0.0155); clicker.add(disp); }
const hl = new THREE.PointLight(0xff6a50, 0, 3, 2); scene.add(hl); // the red display glows on her face

const T = storyTools(stage, TL, {}); const { put, act, cu, headP } = T;
let cardsMade = null;

window.renderAt = function (t) {
  T.begin(t); const shot = Math.floor(t); sea.userData.update(t, { storm: 0.12 }); ns.userData.update(t, camera);
  const bob = sea.userData.heightAt(0, 0, t) * 0.35; ferry.position.y = bob; ferry.rotation.z = Math.sin(t * 0.7) * 0.015;
  const p1 = AFT(0.2, -13.4), pa = AFT(-0.68, -10.75), pb = AFT(0.68, -10.75), R = ferry.rotation.y;
  put(tamsin, p1.x, p1.z, R + 0.1, p1.y + bob); put(twinA, pa.x, pa.z, R + Math.PI + 0.12, pa.y + bob); put(twinB, pb.x, pb.z, R + Math.PI - 0.12, pb.y + bob);
  [tamsin, twinA, twinB].forEach(a => a.visible = shot !== 0 && shot !== 3);
  let C, face = 'worried', fill = 5;
  const fwd = v3(Math.sin(R), 0, Math.cos(R)), side = v3(Math.cos(R), 0, -Math.sin(R));
  if (shot === 0 || shot === 3) { C = { cam: v3(-62, 7, 48), look: v3(2, 7, -6), fov: 36, raw: true }; fill = 0; }
  else if (shot === 1) { const h = headP(tamsin); C = { cam: h.clone().addScaledVector(fwd, 2.6).addScaledVector(side, 3.4).add(v3(0, -0.4, 0)), look: h.clone().add(v3(0, -0.9, 0)), fov: 40, raw: true }; }
  else if (shot === 4) { face = 'scared'; C = cu(tamsin, { ang: 0.12, d: 4.6, ly: -0.05, up: 0.05, fov: 40, zoom: 0 })(0); C.raw = true; fill = 3; }
  else { const h = headP(tamsin); C = { cam: h.clone().addScaledVector(fwd, -0.2).add(v3(0, -0.2, 0)), look: pa.clone().lerp(pb, 0.5).add(v3(0, 2.1, 0)), fov: 62, raw: true }; tamsin.visible = false; fill = 0; /* her POV */; face = 'scared'; }
  act(tamsin, face, shot === 4 ? { armRx: -1.5, armRz: -0.25, headX: 0.0 } : { armRx: -1.25, armRz: -0.35, armLx: -0.7, armLz: 0.15, headX: shot === 1 ? 0.42 : 0.05 }, 0.4);
  act(twinA, 'smug', { headY: 0.12 }, 0.1); act(twinB, 'smug', { headY: -0.12 }, 0.1); // identical, perfectly still, staring
  grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
  tamsin.updateMatrixWorld(true); clicker.getWorldPosition(hl.position); hl.position.y += 0.4; hl.intensity = shot === 1 || shot === 4 ? 1.2 : 0;
  if (shot >= 3 && !cardsMade) cardsMade = {
    day: counterCard({ t0: 3, dur: 2, text: 'MINUTE 0 · 41 ABOARD', size: 54, top: 5 }),
    map: infoCard({ t0: 3, dur: 2, theme: 'paper', pos: 'corner', top: 13, width: 44, title: 'MARROW BELLE', sub: '3 DECKS · 40 SEATS · 2 LIFEBOATS', h: 70,
      boxes: [{ x: 22, y: 6, w: 50, h: 14, label: 'BRIDGE' }, { x: 12, y: 26, w: 70, h: 16, label: 'CABIN · 40', slots: 10 }, { x: 12, y: 48, w: 70, h: 16, label: 'CAR DECK', hot: true }],
      lines: [[82, 34, 90, 34]], labels: [{ x: 84, y: 31, text: 'AFT', size: 4 }], big: '47 MIN' }) };
  if (cardsMade) { const tt = shot === 3 ? 4.6 : -1; cardsMade.day.update(tt); cardsMade.map.update(tt); }
  return T.finish(t, C, { mood: 'night', camFill: fill });
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
