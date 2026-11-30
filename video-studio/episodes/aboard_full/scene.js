// 41 Aboard — the whole story in ONE video (~74 s). Original story, cast and ship (series bible: series/forty-one-aboard).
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
import { Reflector } from 'three/addons/objects/Reflector.js';
import { dog } from '../../shared/life_kit.js';
import { splash } from '../../shared/water_kit.js';
import { smokeColumn, magicBurst } from '../../shared/fx_kit.js';
import { building, pier } from '../../shared/world_kit.js';
import { lantern } from '../../shared/prop_kit.js';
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
const setLayer = (o, n) => o.traverse(c => c.layers.set(n));     // layer 1 = seen by the camera, NOT by the window mirror (Reflector)
camera.layers.enable(1);

// ================= CABIN INTERIOR (own set far away; 40 seats: 10 rows × 4) =================
const IN = v3(3000, 0, 0), cabinSet = new THREE.Group(); cabinSet.position.copy(IN); scene.add(cabinSet);
const RW = 5.6, RL = 13, RH = 4.4, cad = (m, x, y, z) => { m.position.set(x, y, z); m.receiveShadow = true; cabinSet.add(m); return m; };
{ const carpet = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#5a1e24'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(240,200,120,.25)'; c.lineWidth = 3; for (let i = 0; i < 8; i++) { c.beginPath(); c.arc(i % 2 ? 64 : 192, 32 + i * 32, 18, 0, 7); c.stroke(); } });
  carpet.wrapS = carpet.wrapT = THREE.RepeatWrapping; carpet.repeat.set(2, 5);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(RW * 2, RL * 2), new THREE.MeshStandardMaterial({ map: carpet, roughness: 1 })); fl.rotation.x = -Math.PI / 2; cad(fl, 0, 0, 0);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(RW * 2, RL * 2), mat(0xe8e4da)); ceil.rotation.x = Math.PI / 2; cad(ceil, 0, RH, 0);
  const wallM = mat(0xd8cfbe, { roughness: 0.8 }), woodM = mat(0x6a4a30, { roughness: 0.7 });
  for (const s of [-1, 1]) { const lower = new THREE.Mesh(new THREE.BoxGeometry(0.2, 1.9, RL * 2), woodM); cad(lower, s * RW, 0.95, 0); const upper = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.8, RL * 2), wallM); cad(upper, s * RW, RH - 0.4, 0); }
  for (const z of [-RL, RL]) { const w = new THREE.Mesh(new THREE.BoxGeometry(RW * 2 - 0.24, RH - 0.02, 0.2), wallM); cad(w, 0, RH / 2 - 0.01, z); }
  const backDoor = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 3.2), new THREE.MeshStandardMaterial({ color: 0x2a2018, emissive: 0x101820, emissiveIntensity: 0.5 })); cad(backDoor, 0, 1.6, -RL + 0.12);
  // ceiling light strips + warm lights
  const stripM = new THREE.MeshBasicMaterial({ color: 0xfff0d0 }); for (const x of [-2.6, 2.6]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.06, RL * 1.8), stripM); cad(st, x, RH - 0.05, 0); }
  for (const z of [-8, 0, 8]) { const l = new THREE.PointLight(0xffe0b0, 22, 16, 1.3); l.position.set(0, RH - 0.6, z); cabinSet.add(l); }
  // right wall: night windows (dark sea + moon glints); left wall: real mirror glass (Reflector) between frame bars
  const nightWin = canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#0a1426'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(200,220,255,.5)'; for (let i = 0; i < 30; i++) c.fillRect((i * 97) % w, 40 + (i * 13) % 20, 6, 1.5); });
  const nw = new THREE.Mesh(new THREE.PlaneGeometry(RL * 2 - 1, 1.5), new THREE.MeshBasicMaterial({ map: nightWin })); nw.rotation.y = -Math.PI / 2; cad(nw, RW - 0.11, 2.7, 0); }
const mirror = new Reflector(new THREE.PlaneGeometry(RL * 2 - 1, 1.5), { textureWidth: 1280, textureHeight: 192, color: 0x8a92a0, clipBias: 0.003 });
mirror.rotation.y = Math.PI / 2; mirror.position.set(-RW + 0.11, 2.7, 0); cabinSet.add(mirror); mirror.userData.noBlock = true;
{ const fm = mat(0x3a2a20, { roughness: 0.6 }); for (const s of [-1, 1]) { for (let z = -RL + 0.5; z <= RL - 0.5; z += 2.3) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.7, 0.18), fm); cad(b, s * (RW - 0.08), 2.7, z); }
  for (const y of [1.92, 3.48]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.12, RL * 2 - 0.1), fm); cad(b, s * (RW - 0.08), y, 0); } } }
// seats
const SEATX = [-4.2, -2.4, 2.4, 4.2], rowZ = r => -10 + r * 2.3, SEAT_Y = 1.25, seatM = mat(0x2a4a7a, { roughness: 0.8 }), seatFrame = mat(0x9a9aa0, { metalness: 0.5, roughness: 0.4 });
for (let r = 0; r < 10; r++) for (let c = 0; c < 4; c++) { const x = SEATX[c], z = rowZ(r);
  cad(rbox(1.5, 0.28, 1.3, 0.1, seatM), x, SEAT_Y - 0.14, z); cad(rbox(1.44, 1.6, 0.25, 0.1, seatM), x, SEAT_Y + 0.7, z - 0.66); cad(new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, SEAT_Y - 0.28, 8), seatFrame), x, (SEAT_Y - 0.28) / 2, z);
  if (c === 1 || c === 2) { const no = canvasTex(64, 32, (g, w, h) => { g.fillStyle = '#f2ead8'; g.fillRect(0, 0, w, h); g.fillStyle = '#222'; g.font = 'bold 22px Arial'; g.textAlign = 'center'; g.fillText(String(r * 4 + c + 1), w / 2, 24); });
    const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.2), new THREE.MeshBasicMaterial({ map: no })); tag.rotation.y = Math.PI; cad(tag, x, SEAT_Y + 1.3, z - 0.79); } }
const inP = (x, y, z) => IN.clone().add(v3(x, y, z));
// seated passengers: 4 from the boarding (mother seat 22, girl seat 21, old man, nurse) + extras; seat 40 is the twin's (empty), seat 22 empties
const PAL = [0x7a3a2a, 0x3a5a8a, 0x5a7a3a, 0x8a6a2a, 0x6a3a7a, 0x2a6a6a, 0xa84a3a, 0x4a4a5a, 0xc8a050, 0x3a3a3a], SKN = [0xf0c8a8, 0xc8946a, 0x8a5a3a, 0xe0b090, 0xf2d6c0], HS = ['slick', 'bob', 'bun', 'curly', 'pixie', 'swoop', 'long'];
const SEATED = []; const seatOf = n => ({ x: SEATX[(n - 1) % 4], z: rowZ(Math.floor((n - 1) / 4)) });
const mother = PAX[0], girl = PAX[1];
const seatMap = { 22: mother, 21: girl, 14: PAX[2], 31: PAX[3] };
for (let n = 1; n <= 40; n++) { if (n === 40) continue; let a = seatMap[n];
  if (!a) { const i = n * 7; a = mk({ seed: 100 + n, scale: 0.46 + (i % 5) * 0.015, skin: SKN[i % 5], shirt: ['tee', 'jacket', 'coat', 'puffer'][n % 4], color: PAL[i % 10], sleeve: PAL[i % 10], pants: PAL[(i + 3) % 10], hair: { style: HS[n % 7], color: [0x2a1a10, 0x8a5a2a, 0xd8c090, 0x1a1010, 0xc8c8c8][n % 5] }, face: { lashes: n % 2 === 0 } }); }
  SEATED.push([a, n]); }
// ================= props for the deck story =================
const biscuit = dog(0xc89a5a, 3, { collar: 0x2a6ad8 }); biscuit.scale.setScalar(1.25); scene.add(biscuit);
const bucket = new THREE.Group(); { const bm = mat(0x8a9098, { metalness: 0.6, roughness: 0.4, side: THREE.DoubleSide }); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.3, 18, 1, true), bm); body.position.y = 0.15; bucket.add(body);
  const bot = new THREE.Mesh(new THREE.CircleGeometry(0.12, 18), bm); bot.rotation.x = -Math.PI / 2; bot.position.y = 0.005; bucket.add(bot);
  const wat = new THREE.Mesh(new THREE.CircleGeometry(0.15, 18), new THREE.MeshStandardMaterial({ color: 0x1a4a6a, roughness: 0.1, metalness: 0.2 })); wat.rotation.x = -Math.PI / 2; wat.position.y = 0.25; bucket.add(wat); bucket.userData.water = wat;
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.008, 6, 20, Math.PI), mat(0x444444, { metalness: 0.7 })); h.position.y = 0.3; bucket.add(h); }
scene.add(bucket);
const WATER = Array.from({ length: 26 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), new THREE.MeshStandardMaterial({ color: 0x9ad0f0, transparent: true, opacity: 0.75, roughness: 0.05, depthWrite: false })); m.userData.noBlock = true; scene.add(m); return m; });
const scarf = new THREE.Group(); { const sm = mat(0xd84a6a, { roughness: 0.9 }); const a = rbox(1.1, 0.08, 0.5, 0.03, sm); scarf.add(a); const b = rbox(0.45, 0.08, 0.9, 0.03, sm); b.position.set(0.35, 0.02, 0.3); b.rotation.y = 0.4; scarf.add(b);
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.02, 0.16), sm); f.position.set(0.5 + i * 0.05, 0.02, 0.78); scarf.add(f); } }
scarf.position.copy(inP(-2.4, SEAT_Y + 0.05, 1.7)); scene.add(scarf);
const T = storyTools(stage, TL, { N: [], T: [tamsin], O: [odell], X: [twinA, twinB] }); const { put, act, cu, headP, push, glide } = T;
const SPRAY1 = splash({ position: W(3.7, 2.21 + 0.5, -11.6), t0: vs('wave') + 0.35, power: 2.4, count: 120, seed: 5 }); scene.add(SPRAY1);
const SPRAY2 = splash({ position: W(3.7, 2.21 + 0.5, -12.6), t0: vs('wave') + 0.5, power: 1.8, count: 90, seed: 6 }); scene.add(SPRAY2);
const PA0 = W(-0.68, 2.21, -10.75), PA1 = W(-1.45, 2.21, -10.45), PB = W(0.68, 2.21, -10.75);
const HIT = W(-1.45, 2.21 + 1.0, -10.45);
const SPLASH_A = splash({ position: HIT.clone(), t0: vs('sorry') + 0.85, power: 1.2, count: 80, seed: 8 }); scene.add(SPLASH_A);
const FOG = smokeColumn({ size: 0.8, color: 0x9aa4b0, count: 16, position: W(-1.45, 2.21, -10.45), wind: 0.2 }); scene.add(FOG);
const BURST = magicBurst({ t0: vs('fog') + 0.15, color: 0xc8d4e0, size: 0.8, position: HIT.clone() }); BURST.position.copy(HIT); scene.add(BURST);
// harbour ahead of the bow (only at the end)
const harbour = new THREE.Group(); { const hp = pier(30, 6, 3); hp.scale.setScalar(1.6); harbour.add(hp);
  for (let i = 0; i < 7; i++) { const b = building({ w: 7, h: 6 + (i % 3) * 3, d: 6, wallColor: [0xc8b8a0, 0x8a9aa8, 0xb89a80][i % 3], roofColor: 0x4a3a3a, roofKind: 'hip', wall: 'plaster', windowRows: 2 + (i % 2), windowCols: 3, lit: 0.9, seed: 300 + i }); b.scale.setScalar(1.4); b.position.set(-48 + i * 15, 0, 60); harbour.add(b); }
  for (let i = 0; i < 6; i++) { const l = lantern({ h: 4, glow: 2.2 }); l.scale.setScalar(1.6); l.position.set(-30 + i * 12, 0, 50); harbour.add(l); } }
harbour.position.copy(W(0, 0, 34)).setY(0); harbour.rotation.y = R; scene.add(harbour);

// ================= cards, cuts, captions =================
const cardDay = counterCard({ t0: 0.25, dur: 3.1, text: 'MINUTE 0 · 41 ABOARD', size: 54, top: 6 });
const card19 = counterCard({ t0: vs('gone') + 1.0, dur: 2.6, text: 'MINUTE 19 · 40 ABOARD', size: 50, top: 6 });
const card47 = counterCard({ t0: vs('dock') + 0.1, dur: 2.0, text: 'MINUTE 47 · DOCKED', size: 52, top: 6 });
const cut = cuts(stage.renderer.domElement, [['flash', 6.95, { half: 0.12 }], ['dip', vs('radio') - 0.25, { half: 0.25 }], ['whip', vs('cabin') - 0.15, { dir: 1 }],
  ['zoomBlur', vs('gone') + 0.1], ['dip', vs('coats') - 0.2, { half: 0.25 }], ['zoomBlur', vs('coats') + 1.15], ['zoomBlur', vs('same') + 0.05], ['flash', vs('wave') + 0.35, { half: 0.1 }],
  ['flash', vs('fog') + 0.15, { half: 0.15 }], ['whip', vs('back') - 0.1, { dir: -1 }], ['dip', vs('dock') - 0.15, { half: 0.25 }], ['zoomBlur', vs('reflect') + 0.3], ['dip', TL.duration - 0.35, { half: 0.35 }]]);
const HL = w => /forty-one|41/i.test(w) ? '#ff4a3a' : /yellow/i.test(w) ? '#ffd24a' : /YOU/.test(w) ? '#ffd24a' : /home/i.test(w) ? '#7dffa8' : /sea|water|wave/i.test(w) ? '#8ad0ff' : null;

// ================= the counter over the whole story =================
const T41 = vs('ramp') + 2.75, BOARD = [0, 1, 2, 3].map(i => vs('count') - 0.3 + i * 0.85);
const TGONE = vs('gone') + 1.0, TDOWN = vs('fog') + 1.7, TUP = vs('fog') + 2.45, TLAST = vs('question') - 0.55;
function countAt(t) { if (t >= TLAST) return 41; if (t >= TUP) return 40; if (t >= TDOWN) return 39; if (t >= TGONE) return 40; if (t >= T41) return 41; return 36 + BOARD.filter(b => t >= b + 0.75).length; }

window.renderAt = function (t) {
  T.begin(t); sea.userData.update(t, { storm: t > vs('wave') - 1 && t < vs('sea') ? 0.45 : 0.14 }); ns.userData.update(t, camera);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  ALL.forEach(a => a.visible = false); SEATED.forEach(([a]) => a.visible = false); walkieT.visible = walkieO.visible = false; clicker.visible = true; biscuit.visible = false; bucket.visible = false; WATER.forEach(w => w.visible = false);
  setLayer(tamsin, 0); setLayer(mother, 0); scarf.visible = t >= vs('gone') && t < vs('back') - 0.2; twinA.scale.setScalar(0.52); FOG.visible = false;
  const bob = sea.userData.heightAt(0, 0, t) * 0.35; ferry.position.y = bob; ferry.rotation.z = Math.sin(t * 0.7) * 0.012;
  const away = clamp((t - vs('ramp')) / 4); island.position.set(60, -4, lerp(-150, -330, E.inOut(away))); island.visible = t < vs('dock');
  harbour.visible = t >= vs('dock') - 0.3; mirror.visible = false;
  const n = countAt(t); dispM.map = digits(n); const clickNow = [T41, TGONE, TDOWN, TUP, TLAST, ...BOARD.map(b => b + 0.75)].some(c => t >= c && t < c + 0.12); clicker.userData.btn.position.y = 0.045 - (clickNow ? 0.008 : 0);
  const flick = t > vs('knows') && t < vs('back') ? (Math.sin(t * 37) > 0.6 || Math.sin(t * 13.3) > 0.85 ? 0.25 : 1) : 1; LAMPS.forEach(l => l.intensity = 26 * flick);
  let C, fill = 5, mood = 'night', kin = null, inside = false;
  const tamsinAt = (x, z, ry, face, pose = {}, e = 0.4) => { const p = W(x, 2.21, z); put(tamsin, p.x, p.z, R + ry, p.y); act(tamsin, face, pose, e); grip(tamsin, clicker, { kind: 'palm', size: 1.8 }); };
  const HOLD = { armRx: -1.25, armRz: -0.35, armLx: -0.7, armLz: 0.15 };
  const clickCU = (t0 = sc.start) => { const dk = 1.45 - 0.35 * E.inOut(clamp((t - t0) / 2.2)); tamsin.updateMatrixWorld(true); const p = new THREE.Vector3(); clicker.getWorldPosition(p); const f = v3(Math.sin(tamsin.rotation.y), 0, Math.cos(tamsin.rotation.y));
    dispGlow.position.copy(p).add(v3(0, 0.2, 0)).addScaledVector(f, 0.3); dispGlow.intensity = 0.35; return { cam: p.clone().addScaledVector(f, dk).add(v3(0.25 + 0.12 * Math.sin(t * 0.9), 0.2, 0)).add(camBreath(t, 0.01)), look: p.clone().add(v3(0, -0.07, 0)), fov: 36, raw: true }; };
  const twinsAt = (fa = 'smug', fb = 'smug', turn = 0, pa = PA0) => { put(twinA, pa.x, pa.z, R + Math.PI + 0.12, pa.y); put(twinB, PB.x, PB.z, R + Math.PI - 0.12, PB.y); act(twinA, fa, { headY: turn }, 0.08); act(twinB, fb, { headY: turn }, 0.08); };
  const cabin = (moth = true) => { inside = true; mirror.visible = true; SEATED.forEach(([a, n]) => { if (n === 22 && !moth) return; const s = seatOf(n); const p = inP(s.x, 0, s.z + 0.15); put(a, p.x, p.z, 0, T.sitY(a, SEAT_Y));
    act(a, n === 21 ? 'sleepy' : (n % 3 ? 'flat' : 'bored'), { ...T.SIT, headX: n === 21 ? 0.35 : 0 }, 0.25); }); };
  const POV = W(0.2, 2.21 + 1.3, -13.8);
  dispGlow.intensity = 0;
  switch (sc.id) {
    case 1: { tamsinAt(0.2, -12.6, Math.PI + 0.1, 'worried', HOLD); C = { ...glide(v3(-70, 6, 52), v3(-56, 6.5, 42), v3(2, 7, -6), v3(1, 6, -8), 36)(t / 3.55), raw: true }; fill = 0; break; }
    case 2: { tamsinAt(-3.0, -10.9, Math.PI * 0.75, 'flat', HOLD);
      PAX.forEach((a, i) => { const t0 = BOARD[i] - 1.6, u = clamp((t - t0) / 1.6); if (t < t0 || u >= 1) return; const from = W(2.6 - i * 0.2, 2.21, -13.6), to = W(-2.1, 2.21, -10.3);
        const p = from.clone().lerp(to, u); put(a, p.x, p.z, Math.atan2(to.x - from.x, to.z - from.z), p.y); act(a, i === 1 ? 'sleepy' : 'flat', walk(u * from.distanceTo(to), 2.4 * a.scale.x), 0.6); });
      C = { cam: W(4.6, 6.4, -16.4).add(camBreath(t, 0.02)), look: W(-0.6, 2.9, -11.4), fov: 54, raw: true }; break; }
    case 3: { tamsinAt(0.2, -12.6, Math.PI + 0.1, t > vs('what') - 0.2 ? 'scared' : 'worried', HOLD);
      if (t < vs('ramp') + 2.1) { C = { cam: v3(-22, 9, 62).add(camBreath(t, 0.03)), look: v3(14, 3, -50), fov: 44, raw: true }; fill = 0; }
      else if (t < vs('what') - 0.1) C = clickCU(vs('ramp') + 2.1);
      else { C = cu(tamsin, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 40, zoom: 0.2 })((t - vs('what') + 0.1) / 1.2); C.raw = true; fill = 3; }
      break; }
    case 4: { tamsinAt(0.2, -12.6, Math.PI + 0.1, t > vs('yes') ? 'scared' : 'worried', { armLx: -1.45, armLz: 0.75, armRx: -0.3 }); walkieT.visible = true; grip(tamsin, walkieT, { kind: 'palm', size: 1.6, hand: 'L' }); clicker.visible = false;
      const po = W(0.6, 2.21, 10.2); put(odell, po.x, po.z, R + Math.PI + 0.2, po.y); act(odell, t > vs('knows') + 1.5 ? 'stern' : t > vs('knows') ? 'scared' : 'stern', { armLx: -1.45, armLz: 0.75 }, 0.5); walkieO.visible = true; grip(odell, walkieO, { kind: 'palm', size: 1.6, hand: 'L' });
      if (t < vs('yes') - 0.15) C = cu(odell, { ang: -0.15, d: 5.8, ly: -0.7, up: 0.1, fov: 42, zoom: 0.15 })((t - sc.start) / 3.5);
      else if (t < vs('knows') - 0.1) { C = cu(tamsin, { ang: -0.15, d: 5.4, ly: -0.7, up: 0.05, fov: 42, zoom: 0.1 })(0.5); fill = 3; }
      else if (t < ve('knows') + 0.1) C = cu(odell, { ang: -0.2, d: 5.6, ly: -0.7, up: 0.05, fov: 40, zoom: 0.35 })((t - vs('knows')) / VO.knows.dur);   // the speaker stays on screen for his whole line
      else { C = { cam: v3(-30, 14, 40).add(camBreath(t, 0.03)), look: v3(0, 5, 0), fov: 40, raw: true }; fill = 0; T.S('47', '47 MIN TO DOCK', null, ve('knows') + 0.1, { x: 540, y: 420, size: 78, color: '#ffd24a', banner: true, dur: 1.9 }); }
      C.raw = true; break; }
    case 5: { cabin(true);
      if (t < vs('glass')) { const u = clamp((t - sc.start) / (vs('glass') - sc.start)); const z = lerp(-11, -6.5, u), p = inP(0, 0, z); put(tamsin, p.x, p.z, 0, 0); act(tamsin, 'worried', { ...walk(u * 4.5, 2.4 * tamsin.scale.x), armRx: -1.0, armRz: -0.3, headY: Math.sin(t * 3) * 0.5 }, 0.5); grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
        C = { cam: inP(0.3, 3.3, 3).add(camBreath(t, 0.02)), look: inP(0, 2.0, -8), fov: 50, raw: true }; }
      else { const p = inP(0.2, 0, 3.2); put(tamsin, p.x, p.z, -Math.PI / 2 + 0.8, 0); act(tamsin, t > vs('where') - 0.2 ? 'scared' : 'worried', { ...HOLD, headY: -0.6 }, 0.4); grip(tamsin, clicker, { kind: 'palm', size: 1.8 }); setLayer(mother, 1);   // the mother has no reflection
        if (t < vs('where') - 0.1) { C = { ...push(inP(-0.6, 4.05, 2.75), inP(-RW, 2.45, 1.0), 50, 0.2)((t - vs('glass')) / 3.3), raw: true }; if (t > vs('glass') + 1.6) T.S('empty', 'EMPTY?', inP(-RW - 3.2, 2.1, 1.5), vs('glass') + 1.6, { size: 70, color: '#ff4a3a', dur: 1.8 }); }
        else { C = cu(tamsin, { ang: 0.0, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.25 })((t - vs('where')) / 1.2); C.raw = true; fill = 3; } }
      break; }
    case 6: { cabin(false); const p = inP(0.9, 0, 0.8); put(tamsin, p.x, p.z, -Math.PI / 2 + 0.3, 0); act(tamsin, 'scared', HOLD, 0.4); grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
      if (t < vs('forty') - 0.1) C = { ...push(inP(0.4, 3.2, 2.85), inP(-3.3, 1.45, 1.6), 60, 0.2)((t - sc.start) / 3), raw: true };
      else C = clickCU(vs('forty') - 0.1);
      break; }
    case 7: { twinsAt('smug', 'smug', 0);
      if (t < vs('coats') + 1.15) { tamsinAt(0.2, -13.3, 0.1, 'worried', { ...HOLD, headY: lerp(0, 0.9, E.inOut(clamp((t - sc.start) / 1.2))) }); C = cu(tamsin, { ang: 0.0, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.1 })(0.5); C.raw = true; fill = 3; }
      else { const look = W(0, 2.21 + 1.2, -10.75);
        if (t < vs('same') + 0.05) C = { ...push(POV, look, 70, 0.05)((t - vs('coats') - 1.15) / 1.5), raw: true };
        else if (t < vs('same') + 0.95) C = { cam: W(-0.68, 2.21 + 0.95, -12.3), look: W(-0.68, 2.21 + 0.75, -10.75), fov: 46, raw: true };
        else if (t < vs('same') + 1.9) C = { cam: W(-0.68, 2.21 + 1.4, -11.95), look: W(-0.68, 2.21 + 1.32, -10.75), fov: 40, raw: true };
        else { twinsAt('smug', 'smug', 0.18); C = { cam: W(0.68, 2.21 + 1.4, -11.95), look: W(0.68, 2.21 + 1.32, -10.75), fov: 40, raw: true }; }
        fill = 2; }
      break; }
    case 8: { twinsAt('smug', 'smug', 0); tamsinAt(0.2, -13.3, 0.1, t > vs('which') - 0.1 ? 'angry' : 'worried', HOLD); biscuit.visible = true;
      const tArr = vs('dog') + 0.9, u = clamp((t - vs('dog') + 0.3) / 1.2), from = W(-3.0, 2.21, -12.9), to = W(0, 2.21, -12.0), dp = from.clone().lerp(to, E.out(u));
      const atB = t > vs('dog') + 1.75, tgt = atB ? PB : PA0, yaw = u < 1 ? Math.atan2(to.x - from.x, to.z - from.z) : Math.atan2(tgt.x - dp.x, tgt.z - dp.z);
      biscuit.userData.update(t, dp, yaw, u * 6, 'trot'); biscuit.rotation.x = u >= 1 ? 0.12 : 0; biscuit.position.y = dp.y + (u >= 1 ? -0.08 : 0);
      if (t < vs('which') - 0.1) { tamsin.visible = false; C = { cam: W(-2.7, 2.21 + 0.9, -13.5).add(camBreath(t, 0.015)), look: W(0, 2.21 + 0.9, -11.4), fov: 58, raw: true }; }
      else if (t < vs('again') - 0.1) { C = cu(tamsin, { ang: 0.0, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.25 })((t - vs('which')) / 1.3); C.raw = true; fill = 3; }
      else { tamsin.visible = false; C = { ...push(POV, W(0, 2.21 + 1.25, -10.75), 62, 0.08)((t - vs('again')) / 1.4), raw: true }; fill = 1; }
      break; }
    case 9: { const stepU = E.inOut(clamp((t - vs('step') - 0.4) / 0.6)); const pa = PA0.clone().lerp(PA1, stepU);
      twinsAt(stepU > 0 && stepU < 1 ? 'angry' : 'smug', 'smug', 0, pa); tamsinAt(0.2, -13.3, 0.1, t > vs('sea') - 0.2 ? 'surprise' : 'scared', HOLD);
      SPRAY1.userData.update(t); SPRAY2.userData.update(t);
      if (t < vs('step')) { C = { cam: W(6.5, 5.6, -16.5).add(camBreath(t, 0.03)), look: W(1.2, 2.6, -11.4), fov: 52, raw: true }; fill = 0; }
      else if (t < vs('step') + 2.3) { tamsin.visible = false; C = { cam: POV.clone().add(camBreath(t, 0.015)), look: W(-0.3, 2.21 + 1.2, -10.7), fov: 62, raw: true }; }
      else if (t < vs('sea') - 0.1) C = { ...push(W(0.68, 2.21 + 1.4, -12.1), W(0.68, 2.21 + 1.32, -10.75), 40, 0.15)((t - vs('step') - 2.3) / 1.6), raw: true };
      else { C = cu(tamsin, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.3 })((t - vs('sea')) / 1.4); C.raw = true; fill = 3; }
      break; }
    case 10: { twinsAt('smug', 'smug', 0, PA1); bucket.visible = true; clicker.visible = false;
      const lift = clamp((t - vs('bucket') - 0.4) / 0.7), throwU = clamp((t - vs('sorry') - 0.1) / 0.35);
      const p = W(0.6, 2.21, -13.0); put(tamsin, p.x, p.z, R - 0.45, p.y);
      act(tamsin, t > vs('sorry') - 0.1 ? 'determined' : 'scared', throwU > 0 ? { armRx: lerp(0.4, -1.9, E.out(throwU)), armLx: lerp(0.4, -1.9, E.out(throwU)), bodyX: lerp(0, 0.25, throwU) } : { armRx: lerp(-0.2, 0.35, lift), armLx: lerp(0, 0.2, lift), bodyX: lerp(0.4, 0, lift) }, 0.6);
      if (lift > 0) grip(tamsin, bucket, { kind: 'hang', size: 1.5 }); else { const bp = W(1.4, 2.21, -12.9); bucket.parent !== scene && scene.add(bucket); bucket.position.copy(bp); bucket.rotation.set(0, 0, 0); bucket.scale.setScalar(1.6 * 1.1); }
      bucket.userData.water.visible = throwU < 0.6;
      if (throwU > 0) { tamsin.updateMatrixWorld(true); const s0 = new THREE.Vector3(); bucket.getWorldPosition(s0); s0.y += 0.6;
        WATER.forEach((w, i) => { const u = clamp((t - vs('sorry') - 0.25 - i * 0.012) / 0.55); if (u <= 0 || u >= 1) return; w.visible = true; const q = s0.clone().lerp(HIT, u); q.y += Math.sin(u * Math.PI) * 1.4 + (i % 5) * 0.03; q.x += Math.sin(i * 2.1) * 0.12; w.position.copy(q); w.scale.setScalar(0.8 + (i % 3) * 0.3); }); }
      SPLASH_A.userData.update(t);
      if (t < vs('sorry') - 0.05) C = { cam: W(2.4, 2.21 + 1.5, -11.3).add(camBreath(t, 0.02)), look: W(0.8, 2.21 + 0.75, -12.9), fov: 50, raw: true };
      else C = { cam: W(-3.2, 2.21 + 1.9, -14.0).add(camBreath(t, 0.02)), look: W(-0.5, 2.21 + 1.1, -11.6), fov: 58, raw: true };
      break; }
    case 11: { const d = t - vs('fog'), melt = E.inOut(clamp(d / 1.3)); twinsAt('scared', 'surprise', 0, PA1); clicker.visible = true;
      twinA.scale.set(0.52 * (1 + melt * 0.3), 0.52 * (1 - melt), 0.52 * (1 + melt * 0.3)); twinA.visible = melt < 0.98;
      FOG.visible = d > 0 && d < 3; FOG.userData.update(t); BURST.userData.update(t, camera); SPLASH_A.userData.update(t);
      tamsinAt(0.6, -13.0, -0.45, 'surprise', HOLD);
      if (d < 1.55) { tamsin.visible = false; C = { cam: POV.clone().add(camBreath(t, 0.02)), look: W(-1.0, 2.21 + 1.1, -10.6), fov: 66, raw: true }; }
      else C = clickCU(vs('fog') + 1.55);
      break; }
    case 12: { if (t < vs('found') - 0.1) { cabin(true); const p = inP(0.9, 0, 0.8); put(tamsin, p.x, p.z, -Math.PI / 2 + 0.3, 0); act(tamsin, 'beam', HOLD, 0.4); grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
          act(mother, 'beam', { ...T.SIT, armLz: 0.9, armLx: -0.6 }, 0.3);
          C = { ...push(inP(0.4, 3.2, 2.85), inP(-3.3, 1.55, 1.6), 60, 0.2)((t - sc.start) / 3), raw: true }; }
      else { tamsinAt(0.2, -13.0, -1.27, t > vs('home') - 0.1 ? 'laugh' : 'beam', HOLD); const po = W(-1.1, 2.21, -12.6); put(odell, po.x, po.z, R + 1.87, po.y); act(odell, 'beam', { armRx: -0.9, armRz: -0.4 }, 0.6);
        if (t < vs('home') - 0.1) { tamsin.visible = t < vs('found') + 0.6 ? true : tamsin.visible; C = cu(odell, { ang: 0.55, d: 5.4, ly: -0.7, up: 0.05, fov: 42, zoom: 0.2 })((t - vs('found') + 0.1) / 1.6); C.raw = true; fill = 3; }   // Odell speaks → his face, 3/4 to camera
        else { odell.visible = false; C = cu(tamsin, { ang: 0.2, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })((t - vs('home')) / 1.4); C.raw = true; fill = 3; } }
      break; }
    case 13: { if (t < vs('reflect') - 0.1) { tamsinAt(0.2, -13.0, Math.PI, 'beam', HOLD); C = { ...glide(v3(-46, 16, -20), v3(-40, 14, -8), v3(14, 5, 40), v3(18, 5, 60), 46)(clamp((t - sc.start) / 2.5)), raw: true }; fill = 0; }
      else { cabin(true); setLayer(tamsin, 1); const u = clamp((t - vs('reflect') + 0.3) / 2.4), p = inP(-3.6, 0, -12.3); put(tamsin, p.x, p.z, -Math.PI / 2, 0); act(tamsin, 'flat', HOLD, 0.3); grip(tamsin, clicker, { kind: 'palm', size: 1.8 });
        const pn = inP(-3.6, 0, -11.3); PAX[3].visible = true; put(PAX[3], pn.x, pn.z, -Math.PI / 2, 0); act(PAX[3], 'flat', {}, 0.3);
        C = { cam: inP(-0.5, 2.8, -12.85).add(camBreath(t, 0.01)), look: inP(-RW, 2.45, -11.5), fov: 52 - 5 * E.inOut(u), raw: true }; if (t > vs('reflect') + 0.6) T.S('noref', '?', inP(-2 * RW + 3.6 + 0.22, 2.1, -12.3), vs('reflect') + 0.6, { size: 120, color: '#ff4a3a', dur: 2 }); }
      break; }
    case 14: { tamsinAt(0.2, -13.0, Math.PI, 'flat', HOLD);
      if (t < vs('question') + 0.1) C = clickCU(sc.start);
      else { C = { ...glide(v3(-30, 12, 10), v3(-48, 18, 0), v3(0, 4, 12), v3(0, 4, 20), 46)(clamp((t - vs('question')) / 3)), raw: true }; fill = 0;
        kin = ['So', 'who', 'do', 'YOU', 'think', 'came', 'home?']; } break; }
  }
  cardDay.update(t); card19.update(t); card47.update(t);
  const r = T.finish(t, C, { mood, inside, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, kinColors: ['#fff', '#fff', '#fff', '#ffd24a', '#fff', '#fff', '#7dffa8'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
