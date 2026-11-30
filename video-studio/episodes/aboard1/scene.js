// 41 Aboard — Part 1 "Forty Seats" (series-engine: series/forty-one-aboard). Original story, cast and ship.
// Night ferry Marrow Belle from Gullreach Island. Tamsin (cast/tamsin.json), Uncle Odell, the two Yellow Coats, 4 passengers.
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
import { cuts } from '../../shared/cut_kit.js';
import { E, clamp, lerp, walk, camBreath } from '../../shared/motion_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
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
  for (const s of [-1, 1]) { const n = new THREE.Mesh(new THREE.PlaneGeometry(8, 1), new THREE.MeshBasicMaterial({ map: nt, transparent: true, depthWrite: false, color: 0xb8b8b0 })); n.rotation.y = s * Math.PI / 2; add(n, s * 4.27, 1.2, 6); } }
// main cabin with a long strip of warm windows
const winTex = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = '#e8e6de'; c.fillRect(0, 0, w, h); for (let i = 0; i < 14; i++) { const x = 14 + i * 72; c.fillStyle = '#ffcf7a'; c.fillRect(x, 30, 56, 64);
  c.fillStyle = 'rgba(40,24,14,.85)'; for (const [dx, hh] of [[16, 1], [40, 0.8]]) { if ((i * 7 + dx) % 5 === 0) continue; c.beginPath(); c.arc(x + dx, 94 - 30 * hh, 9, 0, 7); c.fill(); c.fillRect(x + dx - 12, 94 - 22 * hh, 24, 22 * hh); }
  c.fillStyle = 'rgba(0,0,0,.25)'; c.fillRect(x + 26, 30, 4, 64); } });
const cabin = rbox(6, 2.7, 18, 0.15, white); add(cabin, 0, 3.56, -1);
for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(17.4, 2.2), new THREE.MeshStandardMaterial({ map: winTex, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.9 })); w.rotation.y = s * Math.PI / 2; add(w, s * 3.13, 3.6, -1); }
// portholes on the hull + 2 orange lifeboats on the upper deck
const phM = new THREE.MeshBasicMaterial({ color: 0xffd890 }); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const ph = new THREE.Mesh(new THREE.CircleGeometry(0.22, 14), phM); ph.rotation.y = s * Math.PI / 2; add(ph, s * 4.28, 0.9, -11 + i * 2.2); }
for (const s of [-1, 1]) { const lb = rbox(1.3, 0.8, 4.2, 0.3, mat(0xe8642a, { roughness: 0.6 })); add(lb, s * 3.2, 5.6, -3.5); const cv = rbox(1.32, 0.12, 3.6, 0.05, mat(0xd8d8d0)); add(cv, s * 3.2, 6.05, -3.5); }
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
railing(-3.9, -13.9, 3.9, -13.9); railing(-3.9, -13.9, -3.9, -10.2); railing(3.9, -13.9, 3.9, -10.2); railing(-3.9, -10.2, -3.9, 8); railing(3.9, -10.2, 3.9, 8); railing(-3.9, 8, -2, 13.5); railing(3.9, 8, 2, 13.5);
{ const dm = new THREE.MeshStandardMaterial({ color: 0x3a2a1a, emissive: 0xffb860, emissiveIntensity: 0.55 }); const door = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.1), dm); door.rotation.y = Math.PI; add(door, -2.1, 3.27, -10.1); const fr = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.3), mat(0x2a2a2a)); fr.rotation.y = Math.PI; add(fr, -2.1, 3.3, -10.09); }
// deck lamps (warm, a bit sickly) — aft deck is where the series happens
const lampM = new THREE.MeshBasicMaterial({ color: 0xffe2a0 }); const LAMPS = [];
for (const [x, z] of [[-2.8, -10.4], [2.8, -10.4]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), lampM); add(b, x, 4.6, z); const l = new THREE.PointLight(0xffd8a0, 26, 16, 1.5); l.position.set(x * 1.6, 4.4 * 1.6, z * 1.6); ferry.add(l); LAMPS.push(l); }
const life = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.13, 10, 24), mat(0xe8642a)); add(life, 0, 3.75, -10.12); // lifebuoy on the cabin's back wall
const benchM = mat(0x6a4a30); for (const x of [-2.2, 2.2]) { const b = rbox(1.6, 0.12, 0.5, 0.03, benchM); add(b, x, 2.65, -12.6); }
ferry.position.set(0, 0, 0); ferry.rotation.y = 0.35; scene.add(ferry);
const deckY = 2.21 * 1.6, AFT = (x, z) => new THREE.Vector3(x * 1.6, deckY, z * 1.6).applyAxisAngle(v3(0, 1, 0), ferry.rotation.y);

const W = (x, y, z) => new THREE.Vector3(x * 1.6, y * 1.6, z * 1.6).applyAxisAngle(v3(0, 1, 0), ferry.rotation.y).add(ferry.position);
const R = ferry.rotation.y, FWD = v3(Math.sin(R), 0, Math.cos(R)), SIDE = v3(Math.cos(R), 0, -Math.sin(R));

// ---------- cast ----------
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const tamsin = mk({ seed: 7, scale: 0.44, skin: 0xf0c8a8, shirt: 'puffer', color: 0x2a7a8a, sleeve: 0x2a7a8a, pants: 0x2a2a36, boots: true, shoes: 0x3a2a20, hair: { style: 'ponytail', color: 0x8a3418 }, hat: 'beanie', hatColor: 0xe0b030, scarf: 0x7a2a3a, face: { freckles: true, lashes: true } });
const odell = mk({ seed: 31, scale: 0.55, skin: 0xe0b090, shirt: 'uniform', color: 0x1e2a44, sleeve: 0x1e2a44, pants: 0x1e2a44, boots: true, shoes: 0x111111, hair: { style: 'slick', color: 0xc8c8c8 }, hat: 'cap', hatColor: 0x1e2a44, face: { beard: 0xd0d0d0, mustache: 0xd0d0d0 } });
const twin = () => mk({ seed: 21, scale: 0.52, skin: 0xd8c0a8, shirt: 'coat', color: 0xe8c22a, sleeve: 0xe8c22a, pants: 0x3a3a3a, boots: true, shoes: 0x1a1a1a, hair: { style: 'slick', color: 0x2a2420 }, hat: 'cap', hatColor: 0x2a2a2a, face: { mustache: 0x2a2420 } });
const twinA = twin(), twinB = twin();
const PAX = [
  mk({ seed: 41, scale: 0.5, skin: 0xc8946a, shirt: 'coat', color: 0x7a3a5a, sleeve: 0x7a3a5a, pants: 0x2a2a2a, hair: { style: 'bun', color: 0x2a1a10 }, face: { lashes: true } }),          // the mother (seat 22)
  mk({ seed: 42, scale: 0.36, skin: 0xc8946a, shirt: 'puffer', color: 0xe86a8a, sleeve: 0xe86a8a, pants: 0x3a3a5a, hair: { style: 'bob', color: 0x2a1a10 }, face: { lashes: true } }),      // her sleepy girl
  mk({ seed: 43, scale: 0.5, skin: 0xf0d0b8, shirt: 'jacket', color: 0x5a6a3a, sleeve: 0x5a6a3a, pants: 0x3a3028, hair: { style: 'slick', color: 0xe8e8e8 }, face: { beard: 0xe8e8e8 }, glasses: 'round' }), // old man
  mk({ seed: 44, scale: 0.5, skin: 0x8a5a3a, shirt: 'tee', color: 0x5ab0c8, sleeve: 0x5ab0c8, pants: 0x5ab0c8, hair: { style: 'pixie', color: 0x1a1010 }, face: { lashes: true } }),     // night-shift nurse
];
const ALL = [tamsin, odell, twinA, twinB, ...PAX];

// ---------- props: the tally counter (display shows the live number) and two walkie-talkies ----------
const dispTex = {}; const digits = n => dispTex[n] ??= canvasTex(128, 64, (c, w, h) => { c.fillStyle = '#100808'; c.fillRect(0, 0, w, h); c.fillStyle = n >= 41 ? '#ff3a2a' : '#ff8a4a'; c.font = 'bold 50px monospace'; c.textAlign = 'center'; c.fillText(String(n).padStart(4, '0'), w / 2, 50); });
const clicker = new THREE.Group(); const dispM = new THREE.MeshBasicMaterial({ map: digits(40) });
{ clicker.add(rbox(0.06, 0.075, 0.03, 0.01, mat(0xb8bcc4, { metalness: 0.7, roughness: 0.3 })));
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.02, 10), mat(0x9aa0a8, { metalness: 0.7 })); btn.position.y = 0.045; clicker.add(btn); clicker.userData.btn = btn;
  const d = new THREE.Mesh(new THREE.PlaneGeometry(0.045, 0.02), dispM); d.position.set(0, 0.008, 0.0155); clicker.add(d); }
const walkie = () => { const g = new THREE.Group(); g.add(rbox(0.06, 0.13, 0.035, 0.01, mat(0x1a1a1a, { roughness: 0.5 }))); const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.08, 6), mat(0x111111)); ant.position.set(0.018, 0.1, 0); g.add(ant);
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), new THREE.MeshBasicMaterial({ color: 0x40ff60 })); led.position.set(-0.018, 0.06, 0.018); g.add(led); return g; };
const walkieT = walkie(), walkieO = walkie(); scene.add(walkieT, walkieO);
const dispGlow = new THREE.PointLight(0xff4a3a, 0, 3, 2); scene.add(dispGlow);
const T = storyTools(stage, TL, { N: [], T: [tamsin], O: [odell] }); const { put, act, cu, headP, shots, push, glide } = T;
const cardDay = counterCard({ t0: 0.25, dur: 3.1, text: 'MINUTE 0 · 41 ABOARD', size: 54, top: 6 });
const cardMap = infoCard({ t0: vs('again') + 0.2, dur: 2.2, theme: 'paper', pos: 'corner', top: 12, width: 46, title: 'MARROW BELLE', sub: '40 SEATS · 2 LIFEBOATS · 47 MIN', h: 70,
  boxes: [{ x: 22, y: 6, w: 50, h: 14, label: 'BRIDGE' }, { x: 12, y: 26, w: 70, h: 16, label: 'CABIN · 40', slots: 10, hot: true }, { x: 12, y: 48, w: 70, h: 16, label: 'CAR DECK' }], big: '40 SEATED' });
const cut = cuts(stage.renderer.domElement, [['flash', 6.95, { half: 0.12 }], ['dip', VO.radio.start - 0.25, { half: 0.25 }], ['zoomBlur', vs('coats') + 1.15], ['zoomBlur', vs('same') + 0.05], ['dip', 39.0, { half: 0.4 }]]);
const HL = w => /forty-one|41/i.test(w) ? '#ff4a3a' : /yellow/i.test(w) ? '#ffd24a' : /YOU/.test(w) ? '#ffd24a' : null;

// clicker count over time: boarding clicks 37→40, then it clicks by itself at "By itself."
const T41 = vs('ramp') + 2.75;
const BOARD = [0, 1, 2, 3].map(i => VO.count.start - 0.3 + i * 0.85);       // arrival time at the door per passenger
function countAt(t) { if (t >= T41) return 41; if (t < BOARD[0] + 0.75) return t < 3.55 ? 41 : 36; return 36 + BOARD.filter(b => t >= b + 0.75).length; }

window.renderAt = function (t) {
  T.begin(t); sea.userData.update(t, { storm: 0.14 }); ns.userData.update(t, camera);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  ALL.forEach(a => a.visible = false); walkieT.visible = walkieO.visible = false; clicker.visible = true;
  const bob = sea.userData.heightAt(0, 0, t) * 0.35; ferry.position.y = bob; ferry.rotation.z = Math.sin(t * 0.7) * 0.012;
  // departure: before the ramp line the island is close behind, then it slides away
  const away = clamp((t - vs('ramp')) / 4); island.position.set(60, -4, lerp(-150, -330, E.inOut(away))); island.visible = true;
  const n = countAt(t); dispM.map = digits(n); clicker.userData.btn.position.y = 0.045 - (t >= T41 && t < T41 + 0.12 ? 0.008 : 0);
  // lamps: steady, a sick flicker from "knows", and both die at the very end
  const flick = t > vs('knows') ? (Math.sin(t * 37) > 0.6 || Math.sin(t * 13.3) > 0.85 ? 0.25 : 1) : 1; LAMPS.forEach(l => l.intensity = (t > 38.4 ? 0 : 26 * flick));
  let C, fill = 5, mood = 'night', kin = null; const bodyY = deckY + bob;
  const tamsinAt = (x, z, ry, face, pose = {}, e = 0.4) => { const p = W(x, 2.21, z); put(tamsin, p.x, p.z, R + ry, p.y); act(tamsin, face, pose, e); grip(tamsin, clicker, { kind: 'palm', size: 1.8 }); };
  const HOLD = { armRx: -1.25, armRz: -0.35, armLx: -0.7, armLz: 0.15 };
  const clickCU = (face, t0 = sc.start) => { const dk = 1.45 - 0.35 * E.inOut(clamp((t - t0) / 2.2)); tamsin.updateMatrixWorld(true); const p = new THREE.Vector3(); clicker.getWorldPosition(p); const f = v3(Math.sin(tamsin.rotation.y), 0, Math.cos(tamsin.rotation.y));
    dispGlow.position.copy(p).add(v3(0, 0.2, 0)).addScaledVector(f, 0.3); dispGlow.intensity = 0.35; return { cam: p.clone().addScaledVector(f, dk).add(v3(0.25 + 0.12 * Math.sin(t * 0.9), 0.2, 0)).add(camBreath(t, 0.01)), look: p.clone().add(v3(0, -0.07, 0)), fov: 36, raw: true }; };
  const twinsAt = (face = 'smug', turn = 0) => { const pa = W(-0.68, 2.21, -10.75), pb = W(0.68, 2.21, -10.75); put(twinA, pa.x, pa.z, R + Math.PI + 0.12, pa.y); put(twinB, pb.x, pb.z, R + Math.PI - 0.12, pb.y);
    act(twinA, face, { headY: turn }, 0.08); act(twinB, face, { headY: turn }, 0.08); };
  dispGlow.intensity = 0;
  switch (sc.id) {
    case 1: { // hook: the ferry at night → the counter reads 0041
      tamsinAt(0.2, -12.6, Math.PI + 0.1, 'worried', HOLD);
      C = t < 1.9 ? { ...glide(v3(-70, 6, 52), v3(-58, 6.5, 44), v3(2, 7, -6), v3(1, 6, -8), 36)(t / 1.9), raw: true } : clickCU(null, 1.9); fill = 0; break; }
    case 2: { // boarding: four passengers walk past Tamsin into the cabin door; she clicks each one
      tamsinAt(-3.0, -10.9, Math.PI * 0.75, 'flat', HOLD);
      PAX.forEach((a, i) => { const t0 = BOARD[i] - 1.6, u = clamp((t - t0) / 1.6); if (t < t0 || u >= 1) return; const from = W(2.6 - i * 0.2, 2.21, -13.6), to = W(-2.1, 2.21, -10.3);
        const p = from.clone().lerp(to, u); const ry = Math.atan2(to.x - from.x, to.z - from.z); put(a, p.x, p.z, ry, p.y); act(a, i === 1 ? 'sleepy' : 'flat', walk(u * from.distanceTo(to), 2.4 * a.scale.x), 0.6); });
      C = { cam: W(4.6, 6.4, -16.4).add(camBreath(t, 0.02)), look: W(-0.6, 2.9, -11.4), fov: 54, raw: true }; break; }
    case 3: { // the ramp goes up / the ferry leaves / the counter clicks by itself / "Forty-one?"
      tamsinAt(0.2, -12.6, Math.PI + 0.1, t > vs('what') - 0.2 ? 'scared' : 'worried', HOLD);
      if (t < vs('ramp') + 2.1) { C = { cam: v3(-22, 9, 62).add(camBreath(t, 0.03)), look: v3(14, 3, -50), fov: 44, raw: true }; fill = 0; }
      else if (t < vs('what') - 0.1) C = clickCU(null, vs('ramp') + 2.1);
      else { C = cu(tamsin, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 40, zoom: 0.2 })((t - vs('what') + 0.1) / 1.2); C.raw = true; fill = 3; }
      break; }
    case 4: { // she walks the side deck counting the windows → deck plan card → the counter still says 41
      if (t < vs('still')) { const u = clamp((t - sc.start) / (vs('still') - sc.start)); const z = lerp(-9.2, -2.2, u), p = W(3.5, 2.21, z);
        put(tamsin, p.x, p.z, R, p.y); act(tamsin, 'worried', { ...walk(u * 7 * 1.6, 2.4 * tamsin.scale.x), armRx: -1.0, armRz: -0.3, headY: 0.9 }, 0.5); grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
        C = u < 0.5 ? { cam: W(9.5, 4.2, z + 0.6).add(camBreath(t, 0.02)), look: W(3.4, 3.6, z + 0.4), fov: 46, raw: true } : { cam: W(5.6, 3.3, z + 3.6).add(camBreath(t, 0.02)), look: W(3.5, 3.55, z), fov: 50, raw: true }; }
      else { tamsinAt(3.5, -2.2, 0, 'scared', HOLD); C = clickCU(null, vs('still')); }
      break; }
    case 5: { // the walkie call with Uncle Odell on the bow deck
      tamsinAt(0.2, -12.6, Math.PI + 0.1, t > vs('yes') ? 'scared' : 'worried', { armLx: -1.45, armLz: 0.75, armRx: -0.3 }); walkieT.visible = true; grip(tamsin, walkieT, { kind: 'palm', size: 1.6, hand: 'L' });
      const po = W(0.6, 2.21, 10.2); put(odell, po.x, po.z, R + Math.PI + 0.2, po.y); act(odell, t > vs('knows') ? 'scared' : 'stern', { armLx: -1.45, armLz: 0.75 }, 0.5); walkieO.visible = true; grip(odell, walkieO, { kind: 'palm', size: 1.6, hand: 'L' });
      clicker.visible = false;
      if (t < vs('yes') - 0.15) { C = cu(odell, { ang: -0.15, d: 5.8, ly: -0.7, up: 0.1, fov: 42, zoom: 0.15 })((t - sc.start) / 3.5); }
      else if (t < vs('knows') - 0.1) { C = cu(tamsin, { ang: -0.15, d: 5.4, ly: -0.7, up: 0.05, fov: 42, zoom: 0.1 })(0.5); fill = 3; }
      else { C = cu(odell, { ang: -0.2, d: 5.6, ly: -0.7, up: 0.05, fov: 40, zoom: 0.35 })((t - vs('knows')) / 3.3); }
      C.raw = true; break; }
    case 6: { // "On the back deck stood two men in yellow coats. Same coat. Same face. Same smile."
      twinsAt('smug', 0);
      if (t < vs('coats') + 1.15) { tamsinAt(0.2, -13.3, 0.1, 'worried', { ...HOLD, headY: lerp(0, 0.9, E.inOut(clamp((t - sc.start) / 1.2))) }); C = cu(tamsin, { ang: 0.0, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.1 })(0.5); C.raw = true; fill = 3; }
      else { const h = W(0.2, 2.21 + 1.3, -13.8); const look = W(0, 2.21 + 1.2, -10.75);
        if (t < vs('same') + 0.05) C = { ...push(h, look, 70, 0.05)((t - vs('coats') - 1.15) / 1.5), raw: true };
        else if (t < vs('same') + 0.95) C = { cam: W(-0.68, 2.21 + 0.95, -12.3), look: W(-0.68, 2.21 + 0.75, -10.75), fov: 46, raw: true };           // same coat
        else if (t < vs('same') + 1.9) C = { cam: W(-0.68, 2.21 + 1.4, -11.95), look: W(-0.68, 2.21 + 1.32, -10.75), fov: 40, raw: true };          // same face
        else { twinsAt('smug', 0.18); C = { cam: W(0.68, 2.21 + 1.4, -11.95), look: W(0.68, 2.21 + 1.32, -10.75), fov: 40, raw: true }; }       // same smile (both heads tilt together)
        fill = 2; }
      break; }
    case 7: { // "One of them is a passenger…" / "Who do I trust now?" / question
      twinsAt('smug', 0.18 * Math.sin(Math.min(1, (t - sc.start) / 2) * Math.PI));
      tamsinAt(0.2, -13.0, 0.1, 'scared', HOLD);
      if (t < vs('trust') - 0.1) C = { cam: W(0, 2.21 + 1.55, -10.4).add(camBreath(t, 0.02)), look: W(0.2, 2.21 + 0.9, -13.0), fov: 56, raw: true };   // over the twins' shoulders onto Tamsin
      else if (t < vs('question') - 0.1) { C = cu(tamsin, { ang: 0.05, d: 4.8, ly: -0.6, up: 0.05, fov: 40, zoom: 0.25 })((t - vs('trust')) / 1.5); C.raw = true; fill = 3; }
      else { C = { ...glide(W(-6, 9, -26), W(-14, 14, -40), W(0, 3, -10), W(0, 3, -6), 46)(clamp((t - vs('question')) / 3)), raw: true }; fill = 0;
        kin = ['Which', 'one', 'would', 'YOU', 'point', 'at?']; T.S('p2', 'PART 2 →', null, vs('question') + 1.4, { x: 540, y: 1500, size: 84, color: '#ff4a3a', banner: true, dur: 3 }); }
      break; }
  }
  cardDay.update(t); cardMap.update(t);
  const r = T.finish(t, C, { mood, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, kinColors: ['#fff', '#fff', '#fff', '#ffd24a', '#fff', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
