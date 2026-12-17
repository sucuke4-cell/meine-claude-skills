// lies1 "In This Town, Every Lie Leaves a Glowing Footprint" — mystery, humor: none (user's choice 2026-12-17). New town Ashbrook, new cast.
// Visual rule: a lie = glowing ORANGE footprints under the liar's feet (they stay for a day). The mayor's old lie-trail runs up the bell tower stairs.
// Clues (fair play, all on screen before the reveal): Abel's "I didn't STEAL anything", his bandaged rope-burned hands, rust flakes under the empty hook.
// Sets: Ashbrook square (bell tower with outside stairs, town hall, houses, makeWorld town, grass to Abel's shed), the shed inside (x = +400).
// Skill pass: background → makeWorld + horizonRing + cumulus, golden/night skies (big-worlds, mood-skies); life → birds, flag, bunting, motes,
//   fireflies at night (living-worlds); props → bell (lathe), electric box, easel poster, broom, notebook, badge (object-craft, hand-props);
//   people → bodyLife, lookAt, GO() distance-synced walks; shots → 3–6 per scene, wide/aerial/OTS/low/insert/CU (user 2026-12-14);
//   mystery → clue inserts + a 3-flash clue montage on the reveal (mystery-twist), flash/whip/dip cuts (cuts-and-camera).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex, ground } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { room } from '../../shared/interior_kit.js';
import { rbox, lantern, cumulus, bench, barrel, crate, sack, TEX } from '../../shared/prop_kit.js';
import { motes, birds, bunting, flag, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { E, clamp, lerp, walk, run, travel } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id); const s = id => SCN(id).start, e = id => SCN(id).end;
const stage = await setupStage(TL, { far: 4000, mood: 'bright' }); const { scene, camera } = stage;
const cv = stage.renderer.domElement, wrap = document.createElement('div'); cv.parentNode.insertBefore(wrap, cv); wrap.appendChild(cv);
const SKY = makeSky(0x4a9af2, 0xe6f2fc, 3000); scene.add(SKY); stage.sky = SKY;
const NSKY = nightSky({ seed: 11 }); NSKY.visible = false; scene.add(NSKY);
const sunG = sunGlowSprite(0xfff0c8, 50); scene.add(sunG);
scene.fog = new THREE.Fog(0xe0ecf6, 80, 420);
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; (p || scene).add(b); return b; };
const cyl = (rt, rb, h, m, x, y, z, p, seg = 20) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.position.set(x, y, z); c.castShadow = c.receiveShadow = true; (p || scene).add(c); return c; };
const label = (w, h, text, bg, fg, font = 'bold 90px Arial', p) => { const R = Math.max(200, 256 / w); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ transparent: !bg, map: canvasTex(Math.round(w * R), Math.round(h * R), (g, W, H) => {
  if (bg) { g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 24); g.fill(); } g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H / 2 + 4, W * 0.92); }) })); (p || scene).add(m); return m; };

// ================= ASHBROOK SQUARE =================
const town = makeWorld({ center: v3(0, 0, -10), radius: 170, style: 'town', seed: 31, clear: [{ x: 0, z: -10, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -10), radius: 330, kind: 'hills', color: 0x6a9a6a, fogColor: 0xe0ecf6, seed: 9 }));
const CUMS = []; for (let i = 0; i < 7; i++) { const c = cumulus(60 + i, 14 + hash(i) * 10); c.position.set(-220 + i * 75, 90 + hash(i + 2) * 30, -320 - hash(i + 5) * 80); scene.add(c); CUMS.push(c); }
const cobT = TEX.cobble ? TEX.cobble(0x9a968e, 10, 8) : canvasTex(256, 256, (g, W, H) => { g.fillStyle = '#9a968e'; g.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 32) for (let x = (y / 32) % 2 * 16; x < W; x += 32) { g.fillStyle = `rgb(${140 + hash(x + y) * 30},${138 + hash(x * 2 + y) * 28},${132 + hash(x + y * 3) * 26})`; g.beginPath(); g.roundRect(x + 2, y + 2, 28, 28, 7); g.fill(); } });
cobT.wrapS = cobT.wrapT = THREE.RepeatWrapping; cobT.repeat.set(9, 12);
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(26, 34), new THREE.MeshStandardMaterial({ map: cobT, roughness: 0.9 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(-7, 0.015, -9); plaza.receiveShadow = true; plaza.name = 'ok:plaza'; scene.add(plaza);
const grass = ground(22, 34, 'grass', 0x5a8a3a, 0x48782e, 10); grass.position.set(17, 0.012, -9); grass.name = 'ok:grass'; scene.add(grass);
// --- the bell tower (TW): stone base, open belfry on top, stairs outside ---
const TW = v3(0, 0, -18), TOP = 7.2;
const stoneM = new THREE.MeshStandardMaterial({ map: TEX.stoneWall ? TEX.stoneWall(0xc8bca8, 7, 1, 2) : null, color: 0xc8bca8, roughness: 0.92 });
box(3, TOP, 3, stoneM, TW.x, TOP / 2, TW.z); box(3.5, 0.25, 3.5, mat(0x8a7a6a), TW.x, TOP + 0.12, TW.z);
const woodM = new THREE.MeshStandardMaterial({ map: TEX.planks ? TEX.planks(0x7a5230, 4) : null, color: 0x8a5a32, roughness: 0.8 });
const platM = new THREE.MeshStandardMaterial({ map: TEX.planks ? TEX.planks(0x9a7048, 6) : null, color: 0x9a7048, roughness: 0.85 });
const plat = box(3.4, 0.06, 3.4, platM, TW.x, TOP + 0.27, TW.z); plat.name = 'ok:platform'; const PY = TOP + 0.3;
for (const [x, z] of [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]]) box(0.22, 2.5, 0.22, woodM, TW.x + x, PY + 1.25, TW.z + z);
const roofT = new THREE.Mesh(new THREE.ConeGeometry(2.8, 1.8, 4), mat(0x6a2a24, { roughness: 0.8 })); roofT.rotation.y = Math.PI / 4; roofT.position.set(TW.x, PY + 3.4, TW.z); roofT.castShadow = true; scene.add(roofT);
box(3.5, 0.18, 3.5, woodM, TW.x, PY + 2.5, TW.z);
for (const sx of [-1, 1]) { box(3.18, 0.06, 0.06, woodM, TW.x, PY + 0.85, TW.z + sx * 1.62); box(0.06, 0.06, 3.18, woodM, TW.x - sx * 1.62, PY + 0.85, TW.z); }   // railing
const beam = box(3.2, 0.2, 0.22, woodM, TW.x, PY + 2.25, TW.z); const hookM = mat(0x2a2624, { metalness: 0.7, roughness: 0.4 });
const hook = new THREE.Group(); { const r = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.03, 8, 16, Math.PI * 1.4), hookM); r.rotation.z = Math.PI * 0.8; r.position.y = -0.22; hook.add(r); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.2, 8), hookM); c.position.y = -0.08; hook.add(c); } hook.position.set(TW.x, PY + 2.15, TW.z); scene.add(hook);
const clock = new THREE.Group(); { const f = new THREE.Mesh(new THREE.CircleGeometry(0.75, 32), mat(0xf4ecd8)); clock.add(f); const rimC = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.06, 8, 32), mat(0x2a2624, { metalness: 0.6 })); clock.add(rimC); for (const [l, r] of [[0.5, 0.4], [0.62, 1.9]]) { const h = new THREE.Mesh(new THREE.BoxGeometry(0.05, l, 0.02), mat(0x1a1a1a)); h.geometry.translate(0, l / 2, 0); h.rotation.z = r; h.position.z = 0.02; clock.add(h); } } clock.position.set(TW.x, 5.4, TW.z + 1.52); scene.add(clock);
// stairs: flight 1 along the front face (+x), flight 2 along the right face (−z) up to the belfry
const STEPS = []; const stepPos = i => i < 12 ? v3(TW.x - 2.05 + i * 0.34, (i + 1) * 0.3, TW.z + 1.95) : v3(TW.x + 1.95, (i + 1) * 0.3, TW.z + 1.95 - (i - 11) * 0.33);
for (let i = 0; i < 22; i++) { const p = stepPos(i); const st = box(i < 12 ? 0.36 : 0.8, 0.08, i < 12 ? 0.8 : 0.35, platM, p.x, p.y - 0.04, p.z); st.name = 'ok:step'; STEPS.push(p);
  if (i % 3 === 0) box(0.07, p.y - 0.1, 0.07, woodM, p.x + (i < 12 ? 0 : 0.38), (p.y - 0.1) / 2, p.z + (i < 12 ? 0.38 : 0)); }
const landing = box(0.8, 0.08, 0.86, platM, TW.x + 1.95, 3.6 - 0.05, TW.z + 1.95); landing.name = 'ok:step';
const topStep = stepPos(21); box(0.8, 0.08, Math.abs(topStep.z - (TW.z - 1.7)) + 0.4, platM, TW.x + 1.95, topStep.y + 0.3 - 0.04 > PY ? PY - 0.04 : topStep.y - 0.04, (topStep.z + TW.z - 1.7) / 2).name = 'ok:step';
const stairRail = (a, b) => { const d = b.clone().sub(a), L = d.length(); const r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, L, 6), woodM); r.position.copy(a).add(b).multiplyScalar(0.5); r.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize()); scene.add(r); };
stairRail(stepPos(0).add(v3(0, 0.85, 0.38)), stepPos(11).add(v3(0, 0.85, 0.38))); stairRail(stepPos(12).add(v3(0.38, 0.85, 0)), stepPos(21).add(v3(0.38, 0.85, 0)));
// --- town hall (west side, faces +x) ---
const TH = v3(-11.5, 0, -12);
const hall = building({ w: 8, h: 6.4, d: 5, wallColor: 0xe8dcc0, roofColor: 0x4a3a5a, wall: 'plaster', windowRows: 2, windowCols: 3, lit: 0.25, seed: 71 }); hall.position.copy(TH); hall.rotation.y = Math.PI / 2; scene.add(hall);
const MY = v3(TH.x + 3.4, 0.42, TH.z); box(1.4, 0.21, 4.64, stoneM, TH.x + 2.85, 0.105, TH.z); box(1.0, 0.21, 4.2, stoneM, TH.x + 2.75, 0.315, TH.z);
for (const dz of [-1.7, 1.7]) cyl(0.18, 0.2, 4.2, mat(0xf4f0e8, { roughness: 0.5 }), TH.x + 2.75, 2.5, TH.z + dz);
const hallSign = label(3.2, 0.6, 'TOWN HALL', '#3a2a4a', '#f4e4b0', 'bold 70px Georgia'); hallSign.position.set(TH.x + 2.56, 4.9, TH.z); hallSign.rotation.y = Math.PI / 2;
const hallFlag = flag({ pole: 3.2, color: 0x3a6ab8 }); hallFlag.position.set(TH.x + 0.5, 6.4, TH.z); scene.add(hallFlag);
// houses around, trees, lamps
const HOUSES = [[-12, -24, 0xf2c89a, 0x7a3a2a, 81], [-14, -2, 0xa8d0e8, 0x3a4a6a, 82], [8, -27, 0xf0e0a0, 0x6a4a2a, 83], [-5, -27, 0xe8b0b0, 0x5a2a3a, 84], [-4, 5, 0xc8e0b0, 0x4a5a3a, 85], [6, 6, 0xd8c8f0, 0x4a3a5a, 86]];
for (const [x, z, wc, rc, sd] of HOUSES) { const b = building({ w: 6, h: 5 + hash(sd) * 2, d: 5, wallColor: wc, roofColor: rc, wall: sd % 2 ? 'siding' : 'brick', windowRows: 2, windowCols: 2, lit: 0.3, seed: sd, chimney: sd % 2 === 0 }); b.position.set(x, 0, z); b.rotation.y = Math.atan2(-2 - x, -10 - z); scene.add(b); }
for (const [x, z, sd] of [[-7, -21, 1], [5, -22, 2], [-15, -18, 3], [4, 2, 5], [20, -20, 6], [22, -4, 7], [16, -24, 8], [-16, 4, 9]]) { const t = treeRound(sd * 17, 1.4 + (sd % 3) * 0.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z] of [[-5, -2], [3.5, -2.5], [-5, -14], [4, -12]]) { const l = lantern({ h: 3.0 }); l.position.set(x, 0, z); scene.add(l); }
for (const [x, z, r] of [[-7.5, -4, 0.3], [-1.5, 0.5, 0]]) { const b = bench(1.8); b.position.set(x, 0, z); b.rotation.y = r; scene.add(b); }
const bunt = bunting(v3(-5, 3.0, -2), v3(3.5, 3.0, -2.5), { count: 16 }); scene.add(bunt);
const flock = birds(6, v3(0, 16, -20), 14, 5); scene.add(flock);
const dust = motes(50, { x0: -8, x1: 6, y0: 0.4, y1: 3, z0: -16, z1: 0 }, 0xfff0c8, 0.03, 4); scene.add(dust);
for (const [x, z, sd] of [[-8.2, -16.5, 1], [6.5, -9, 2]]) { const b = barrel({ seed: sd }); b.position.set(x, 0, z); scene.add(b); }
{ const c = crate(0.7, 4); c.position.set(-8.25, 0, -7.4); scene.add(c); }
// --- Abel's shed (east, on the grass), door on its −x side ---
const SHX = v3(12, 0, -14);
const shedM = new THREE.MeshStandardMaterial({ map: TEX.planks ? TEX.planks(0x8a6a44, 5) : null, color: 0x8a6a44, roughness: 0.9 });
box(3, 2.6, 3.2, shedM, SHX.x, 1.3, SHX.z); { const r = new THREE.Mesh(new THREE.ConeGeometry(2.5, 1.3, 4), mat(0x5a3a2a, { roughness: 0.9 })); r.rotation.y = Math.PI / 4; r.position.set(SHX.x, 3.25, SHX.z); r.castShadow = true; scene.add(r); }
const shedDoor = new THREE.Group(); box(0.08, 2.0, 1.0, mat(0x5a3a22, { roughness: 0.8 }), 0, 1.0, 0.5, shedDoor); shedDoor.position.set(SHX.x - 1.54, 0, SHX.z - 0.5); scene.add(shedDoor);
box(0.04, 2.0, 1.0, mat(0x1a1208), SHX.x - 1.51, 1.0, SHX.z);   // dark doorway behind the door
const shedLamp = new THREE.PointLight(0xffc070, 0, 4, 1.6); shedLamp.position.set(SHX.x - 1.2, 1.6, SHX.z); scene.add(shedLamp);
// rust: flakes under the empty hook (clue 3) + a thin trail from the tower to the shed door (S6)
const rustM = mat(0xb8561c, { roughness: 1 }), rustM2 = mat(0x7a3a1a, { roughness: 1 });
const RUSTP = new THREE.Group(); for (let i = 0; i < 26; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.03 + hash(i) * 0.04, 0.008, 0.02 + hash(i + 3) * 0.03), i % 3 ? rustM : rustM2); const a = hash(i + 7) * 6.28, r = Math.sqrt(hash(i + 9)) * 0.45; f.position.set(TW.x + Math.cos(a) * r, PY + 0.035, TW.z + Math.sin(a) * r); f.rotation.y = hash(i + 11) * 3; RUSTP.add(f); } scene.add(RUSTP);
const RUSTT = new THREE.Group(); const R0 = v3(TW.x + 2.6, 0, TW.z + 1.3), R1 = v3(SHX.x - 1.75, 0, SHX.z);
for (let i = 0; i < 70; i++) { const u = i / 69; const p = R0.clone().lerp(R1, u); p.z += Math.sin(u * 7) * 0.5; const f = new THREE.Mesh(new THREE.BoxGeometry(0.06 + hash(i) * 0.05, 0.014, 0.05), i % 3 ? rustM : rustM2); f.position.set(p.x + (hash(i + 2) - 0.5) * 0.2, 0.03, p.z + (hash(i + 4) - 0.5) * 0.2); f.rotation.y = hash(i + 6) * 3; RUSTT.add(f); } scene.add(RUSTT);
const THREADS = new THREE.Group(); for (let i = 0; i < 8; i++) { const u = (i + 0.5) / 8; const p = R0.clone().lerp(R1, u); const th = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.006, 0.008), mat(0xd8c08a)); th.position.set(p.x, 0.035, p.z + Math.sin(u * 7) * 0.5); th.rotation.y = hash(i) * 3; THREADS.add(th); } scene.add(THREADS);

// ================= THE BELL, THE ELECTRIC BOX, PROPS =================
const bronze = new THREE.MeshStandardMaterial({ color: 0xb07a3a, metalness: 0.85, roughness: 0.32 });
function mkBell(k = 1) { const g = new THREE.Group(); const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; const r = 0.12 + 0.18 * Math.pow(u, 0.6) + 0.2 * Math.pow(u, 6); pts.push(new THREE.Vector2(r * k * 1.25, (0.9 - u * 0.9) * k)); }
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), bronze); b.material.side = THREE.DoubleSide; b.castShadow = true; g.add(b);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.62 * k, 0.04 * k, 8, 40), bronze); lip.rotation.x = Math.PI / 2; lip.position.y = 0.02 * k; g.add(lip);
  const crown = new THREE.Mesh(new THREE.TorusGeometry(0.1 * k, 0.035 * k, 8, 16), bronze); crown.position.y = 0.98 * k; g.add(crown);
  const clap = new THREE.Mesh(new THREE.SphereGeometry(0.08 * k, 12, 10), mat(0x3a3028, { metalness: 0.6 })); clap.position.y = 0.08 * k; g.add(clap);
  const eng = label(0.5 * k, 0.12 * k, 'ABEL · 1976', null, '#3a2010', 'bold italic 46px Georgia', g); eng.position.set(0, 0.45 * k, 0.335 * k); eng.rotation.x = -0.35; g.userData.eng = eng;
  g.traverse(o => { o.userData.noBlock = true; }); scene.add(g); return g; }
const bellTop = mkBell(1), bellShed = mkBell(1);
const ropeM = mat(0xc8a870, { roughness: 1 }); const rope = cyl(0.02, 0.02, 1, ropeM, 0, 0, 0); const rope2 = cyl(0.02, 0.02, 1, ropeM, 0, 0, 0);
const setRope = (r, a, b) => { const d = b.clone().sub(a); r.visible = true; r.position.copy(a).add(b).multiplyScalar(0.5); r.scale.set(1, d.length(), 1); r.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize()); };
function mkEBox() { const g = new THREE.Group(); box(0.75, 0.95, 0.5, mat(0x8a929a, { metalness: 0.6, roughness: 0.35 }), 0, 0.475, 0, g);
  const gr = new THREE.Mesh(new THREE.CircleGeometry(0.22, 28), mat(0x2a2e34, { metalness: 0.4 })); gr.position.set(0, 0.55, 0.252); g.add(gr); for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.05 + i * 0.045, 0.008, 6, 28), mat(0x5a626a, { metalness: 0.6 })); r.position.set(0, 0.55, 0.255); g.add(r); }
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xff2a2a })); led.position.set(0.28, 0.85, 0.25); g.add(led);
  const lb = label(0.6, 0.12, 'ELECTRO-BELL 3000', '#e8e8e0', '#1a1a1a', 'bold 56px Arial', g); lb.position.set(0, 0.2, 0.253); scene.add(g); return g; }
const ebox = mkEBox(); const tarp = new THREE.Mesh(new THREE.BoxGeometry(0.85, 1.0, 0.6), mat(0x5a6a3a, { roughness: 1 })); scene.add(tarp);
// easel poster for the electric bell (S2)
const easel = new THREE.Group(); { for (const s of [-1, 1]) { const l = box(0.05, 1.9, 0.05, woodM, s * 0.4, 0.9, 0, easel); l.rotation.z = -s * 0.08; } const back = box(0.05, 1.7, 0.05, woodM, 0, 0.85, -0.35, easel); back.rotation.x = 0.2;
  const pt = canvasTex(400, 520, (g, W, H) => { g.fillStyle = '#f8f0dc'; g.fillRect(0, 0, W, H); g.fillStyle = '#c82a2a'; g.font = 'bold 54px Arial'; g.textAlign = 'center'; g.fillText('COMING SOON!', W / 2, 70);
    g.fillStyle = '#8a929a'; g.fillRect(120, 120, 160, 200); g.fillStyle = '#2a2e34'; g.beginPath(); g.arc(200, 210, 50, 0, 6.28); g.fill(); g.fillStyle = '#ff2a2a'; g.beginPath(); g.arc(255, 145, 8, 0, 6.28); g.fill();
    g.fillStyle = '#1a1a1a'; g.font = 'bold 44px Arial'; g.fillText('ELECTRO-BELL', W / 2, 390); g.fillText('3000', W / 2, 440); g.font = '28px Arial'; g.fillText('no ringer needed', W / 2, 490); });
  const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 1.24), new THREE.MeshStandardMaterial({ map: pt, roughness: 0.8 })); pm.position.set(0, 1.25, 0.05); easel.add(pm); scene.add(easel); }
easel.position.set(MY.x + 0.4, 0.42, MY.z + 2.4); easel.rotation.y = Math.PI / 2 - 0.3;
const goldM = new THREE.MeshStandardMaterial({ color: 0xe8b830, metalness: 0.9, roughness: 0.25, emissive: 0x5a3a00, emissiveIntensity: 0.3 });
const badge = new THREE.Group(); { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 32), goldM); d.rotation.x = Math.PI / 2; badge.add(d); const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + Math.PI / 2, r = i % 2 ? 0.14 : 0.32; (i ? sh.lineTo : sh.moveTo).call(sh, Math.cos(a) * r, Math.sin(a) * r); } const st = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.04, bevelEnabled: false }), mat(0xfff0a0, { metalness: 0.8, roughness: 0.2 })); st.position.z = 0.03; badge.add(st); } scene.add(badge);
const notebook = new THREE.Group(); box(0.5, 0.06, 0.7, mat(0x2a4a8a), 0, 0, 0, notebook); box(0.46, 0.065, 0.66, mat(0xf8f4e8), 0.01, 0.004, 0, notebook); scene.add(notebook);
const broom = new THREE.Group(); cyl(0.04, 0.04, 3.6, woodM, 0, 0, 0, broom, 8); const brs = cyl(0.12, 0.34, 0.8, mat(0xd8b860, { roughness: 1 }), 0, -2.1, 0, broom, 12); scene.add(broom);
const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 0.4), mat(0xe8e0d0, { roughness: 1 })); scene.add(cloth);
// Abel's bandages (rope burns): white wraps on both hands, always on
const bandM = mat(0xf4f0e6, { roughness: 1 }); const BAND = [0, 1].map(() => { const b = new THREE.Group(); box(0.95, 0.5, 0.95, bandM, 0, 0.1, 0, b); box(1.0, 0.08, 1.0, mat(0xd8c8b0), 0, 0.3, 0, b); scene.add(b); return b; });

// ================= FOOTPRINTS (the rule) =================
const footTex = (pointed) => canvasTex(64, 128, (g, W, H) => { g.fillStyle = '#ffffff'; g.beginPath(); if (pointed) { g.moveTo(W / 2, 2); g.quadraticCurveTo(W - 6, 40, W - 10, 76); g.quadraticCurveTo(W - 8, 96, W / 2 + 6, 100); g.quadraticCurveTo(10, 100, 10, 76); g.quadraticCurveTo(8, 40, W / 2, 2); }
  else { g.moveTo(W / 2, 4); g.bezierCurveTo(W - 4, 6, W - 6, 56, W - 14, 70); g.bezierCurveTo(W - 20, 82, W - 12, 96, W - 14, 110); g.bezierCurveTo(W - 16, 126, 16, 126, 14, 110); g.bezierCurveTo(12, 92, 18, 80, 14, 66); g.bezierCurveTo(6, 50, 4, 6, W / 2, 4); }
  g.fill(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,0.45)'; for (let y = 16; y < 120; y += 12) g.fillRect(14, y, W - 28, 4); });
const FT = [footTex(false), footTex(true)];
const FPM = [0, 1].map(i => new THREE.MeshBasicMaterial({ map: FT[i], color: 0xffb43a, transparent: true, depthWrite: false, toneMapped: false, alphaTest: 0.3 }));
const FPG = new THREE.PlaneGeometry(1, 1); const FP = []; let fpI = 0;
for (let i = 0; i < 140; i++) { const m = new THREE.Mesh(FPG, FPM[0].clone()); m.rotation.order = 'YXZ'; m.userData.noGuard = true; m.userData.noBlock = true; m.renderOrder = 3; scene.add(m); FP.push(m); }
const FPL = new THREE.PointLight(0xff9a2a, 0, 1.6, 1.5); scene.add(FPL);
// one print: (x, y, z) on the ground, ry = walking direction, side ±1 = left/right foot, k = avatar scale/0.3, glow 0..1
function print(x, y, z, ry, side, k = 1, glow = 1, pointed = false) { const m = FP[fpI++]; if (!m) return; m.visible = glow > 0.01; const l = 0.12 * k;
  m.position.set(x + Math.cos(ry) * side * l, y + 0.022, z - Math.sin(ry) * side * l); m.rotation.set(-Math.PI / 2, ry + Math.PI, 0, 'YXZ');
  m.scale.set((pointed ? 0.19 : 0.18) * k, 0.36 * k, 1); m.material.map = FT[pointed ? 1 : 0]; m.material.opacity = glow * (0.85 + Math.sin(x * 9 + z * 7) * 0.1); return m; }
// prints along a path a → b, stride st, from u0 to u1 (0..1)
function trail(a, b, k, glow, pointed, u1 = 1, st = 0.32) { const d = b.clone().sub(a); const L = Math.hypot(d.x, d.z), ry = Math.atan2(d.x, d.z); const n = Math.floor(L * u1 / st);
  for (let i = 0; i <= n; i++) { const p = a.clone().lerp(b, Math.min(1, i * st / L)); print(p.x, p.y, p.z, ry, i % 2 ? 1 : -1, k, glow, pointed); } }
// the mayor's old lie-trail: town hall steps → stairs → belfry (yesterday's lie, still glowing)
function mayorTrail(glow, upto = 99) { const k = 0.35 / 0.3; trail(v3(MY.x + 0.4, 0, MY.z + 0.2), v3(TW.x - 2.4, 0, TW.z + 1.95), k, glow, true);
  for (let i = 0; i < Math.min(22, upto); i++) { const p = stepPos(i); print(p.x, p.y, p.z, i < 12 ? Math.PI / 2 : Math.PI, i % 2 ? 1 : -1, k, glow, true); }
  if (upto > 22) trail(v3(TW.x + 1.95, PY - 0.02, TW.z - 1.3), v3(TW.x + 0.4, PY - 0.02, TW.z - 0.2), k, glow, true, 1, 0.3); }

// ================= THE SHED INSIDE (x = +400) =================
const SD = v3(400, 0, 0), SW = 5.6, SDD = 5, SHH = 3.0;
const shedR = room({ w: SW, d: SDD, h: SHH, wall: 0x9a7a52, stripe: 0x6a4a2a, floorColor: 0x8a6a44, windowWall: 'left', windows: 1 }); shedR.position.copy(SD); scene.add(shedR);
const bench1 = rbox(2.4, 0.9, 0.7, 0.03, woodM); bench1.position.set(SD.x + 0.9, 0.45, SD.z - SDD / 2 + 0.4); scene.add(bench1);
for (let i = 0; i < 6; i++) { const tl = box(0.05, 0.5 + hash(i) * 0.3, 0.05, mat(i % 2 ? 0x5a5a62 : 0x7a5230, { metalness: i % 2 ? 0.6 : 0 }), SD.x - 0.2 + i * 0.35, 1.9, SD.z - SDD / 2 + 0.05); tl.rotation.z = (hash(i + 3) - 0.5) * 0.3; }
box(2.6, 0.05, 0.3, woodM, SD.x + 0.9, 1.5, SD.z - SDD / 2 + 0.18);
for (let i = 0; i < 5; i++) cyl(0.08, 0.08, 0.18, mat([0x6a8aa8, 0xc8a050, 0x8a3a2a, 0x5a7a4a, 0xd8d0c0][i]), SD.x + 0.1 + i * 0.4, 1.62, SD.z - SDD / 2 + 0.18, scene, 10);
{ const c = crate(0.6, 7); c.position.set(SD.x - 2.2, 0, SD.z - 1.6); scene.add(c); const s2 = sack(0xb89868); s2.position.set(SD.x - 1.6, 0, SD.z - 1.9); scene.add(s2); }
const stand = new THREE.Group(); for (const sx of [-1, 1]) box(0.14, 1.9, 0.14, woodM, sx * 0.85, 0.95, 0, stand); box(1.9, 0.16, 0.18, woodM, 0, 1.9, 0, stand); box(1.9, 0.1, 0.5, woodM, 0, 0.05, 0, stand); stand.position.set(SD.x, 0, SD.z - 0.6); scene.add(stand);
const shedBulb = new THREE.PointLight(0xffc880, 3.5, 7, 1.6); shedBulb.position.set(SD.x + 0.5, 2.6, SD.z + 0.3); scene.add(shedBulb);
{ const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); b.position.copy(shedBulb.position); scene.add(b); cyl(0.008, 0.008, 0.4, mat(0x222222), SD.x + 0.5, 2.85, SD.z + 0.3); }
const shedFront = new THREE.Group(); { const fm = mat(0x9a7a52, { roughness: 0.9 }); box(SW / 2 - 0.6, SHH, 0.1, fm, -SW / 4 - 0.3, SHH / 2, 0, shedFront); box(SW / 2 - 0.6, SHH, 0.1, fm, SW / 4 + 0.3, SHH / 2, 0, shedFront); box(1.2, SHH - 2.1, 0.1, fm, 0, 2.1 + (SHH - 2.1) / 2, 0, shedFront); }
shedFront.position.set(SD.x, 0, SD.z + SDD / 2); scene.add(shedFront);
const outsideG = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), new THREE.MeshStandardMaterial({ color: 0x2a3a24, roughness: 1 })); outsideG.rotation.x = -Math.PI / 2; outsideG.position.set(SD.x, 0.005, SD.z + SDD / 2 + 4); scene.add(outsideG);
const FF = []; for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.025, 6, 4), new THREE.MeshBasicMaterial({ color: 0xe8ff8a, toneMapped: false })); f.userData.noGuard = true; scene.add(f); FF.push(f); }   // fireflies outside the door at night

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const nico = mk('Nico', { seed: 901, scale: 0.3, skin: 0xe8c0a0, shirt: 'coat', color: 0xc8a060, sleeve: 0xc8a060, pants: 0x3a3a4a, shoes: 0x5a3a22, hair: { style: 'swoop', color: 0x5a3a22 }, face: { freckles: true } });
const abel = mk('Grandpa Abel', { seed: 902, scale: 0.33, skin: 0xe0b898, shirt: 'jacket', color: 0x6a5a3a, sleeve: 0x6a5a3a, pants: 0x4a4a52, shoes: 0x3a2a1a, hair: { style: 'slick', color: 0xe8e8e8 }, glasses: 'round', face: { beard: 0xdcdcdc } });
const mayor = mk('Mayor Pell', { seed: 903, scale: 0.35, skin: 0xf0c8b0, shirt: 'coat', color: 0xa82a2a, sleeve: 0xa82a2a, pants: 0x2a2a3a, shoes: 0xc8202a, hair: { style: 'slick', color: 0x6a6a6a }, face: { mustache: 0x5a5a5a } });
{ const ch = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.06, 8, 28, Math.PI), goldM); ch.rotation.z = Math.PI; ch.position.set(0, 1.75, 0.42); mayor.userData.P.body.add(ch); const md = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 20), goldM); md.rotation.x = Math.PI / 2; md.position.set(0, 1.18, 0.47); mayor.userData.P.body.add(md); }
const tom = mk('Tommy', { seed: 904, scale: 0.25, skin: 0xf0c8a8, shirt: 'puffer', color: 0x3aa0e8, sleeve: 0x3aa0e8, pants: 0x3a4a6a, shoes: 0xe84a4a, hair: { style: 'curly', color: 0xd8902a }, face: { freckles: true } });
const mom = mk('Mom', { seed: 905, scale: 0.31, skin: 0xf0d0b8, shirt: 'jacket', color: 0x3aa08a, sleeve: 0x3aa08a, pants: 0x4a3a5a, hair: { style: 'bob', color: 0x6a3a22 }, face: { lashes: true } });
const baker = mk('Baker', { seed: 906, scale: 0.31, skin: 0x8a5a3a, shirt: 'tee', color: 0xf4f0e8, sleeve: 0xf4f0e8, pants: 0x4a3a2a, hat: 'chef', hatColor: 0xffffff, hair: { style: 'bun', color: 0x1a1210 }, face: { lashes: true } });
const man = mk('Man', { seed: 907, scale: 0.32, skin: 0xd8a888, shirt: 'tee', color: 0xd87a2a, sleeve: 0xd87a2a, pants: 0x2a2a30, hair: { style: 'swoop', color: 0x2a2a2a }, face: {} });
const ex1 = mk('Lady', { seed: 908, scale: 0.3, skin: 0xc8946a, shirt: 'jacket', color: 0x7a5cc8, sleeve: 0x7a5cc8, pants: 0x3a3a44, hair: { style: 'long', color: 0x2a1a10 }, face: { lashes: true } });
const ex2 = mk('Old man', { seed: 909, scale: 0.32, skin: 0xecc6a8, shirt: 'coat', color: 0x4a6a8a, sleeve: 0x4a6a8a, pants: 0x3a3a3a, hair: { style: 'buzz', color: 0xbababa }, glasses: 'square', face: {} });
const CAST = [nico, abel, mayor, tom, mom, baker, man, ex1, ex2];
const T = storyTools(stage, TL, {}); const { put, act, headP } = T;
const HL = roleHL({ gold: /nico|abel|mayor|you/i, key: /bell|footprints?|rust|badge|shoes/i, red: /lie|lies|lied|gone|steal|thief|no\b/i, green: /truth|yours|regret/i });
const lens = addLens(stage);
const end = endCard({ t0: vs('q') + 0.2, teaser: 'Would YOU have lied for Grandpa Abel? 👇', cta: 'FOLLOW', share: 'Send this to someone who never lies 👣' });
const CUTS = [['whip', 1.45], ['flash', ST.TEETH1, { half: 0.12 }], ['dip', ST.EMPTY1, { half: 0.18, max: 0.7 }], ['dip', s(2), { half: 0.25 }], ['dip', vs('promise') - 0.05, { half: 0.2 }],
  ['dip', s(3), { half: 0.2 }], ['whip', s(4) - 0.05], ['whip', ST.SHOES4], ['flash', 46.0, { half: 0.12 }], ['flash', 48.6, { half: 0.12 }], ['dip', s(6), { half: 0.25 }], ['whip', ST.FOLLOW6[0]],
  ['dip', s(7), { half: 0.2 }], ['flash', ST.MONT7[0], { half: 0.1 }], ['flash', ST.MONT7[1], { half: 0.1 }], ['flash', ST.MONT7[2], { half: 0.1 }], ['flash', ST.MONT7[2] + 0.75, { half: 0.1 }],
  ['dip', s(8), { half: 0.25 }], ['dip', s(9), { half: 0.35, max: 0.85 }]];
const cut = cuts(cv, CUTS);
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const K = (cam, look, fov = 46) => ({ cam, look, fov, raw: true });
const KM = (t, t0, t1, c0, c1, l0, l1, fov = 46) => { const u = E.inOut(clamp((t - t0) / Math.max(0.01, t1 - t0))); return { cam: c0.clone().lerp(c1, u), look: l0.clone().lerp(l1, u), fov, raw: true }; };
const CU = (av, ang, d = 1.5, o = {}) => { const h = headP(av), k = av.scale.x / 0.3; return K(h.clone().add(v3(Math.sin(ang) * d * k, (o.h ?? 0.05) * k, Math.cos(ang) * d * k)), h.clone().add(v3(o.lx ?? 0, (o.ly ?? -0.14) * k, 0)), o.fov ?? 36); };
const CUM = (t, t0, t1, av, ang, d0, d1, o = {}) => { const a = CU(av, ang, d0, o), b = CU(av, ang, d1, o); return KM(t, t0, t1, a.cam, b.cam, a.look, b.look, a.fov); };
const turn = (a, b, u) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * E.inOut(clamp(u)); };
const GO = (av, t, t0, dur, a, b, endRy, turnAt, strideK = 2.4, y = 0) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), d = travel(t, t0, dur, L), u = L ? d / L : 1, ry0 = Math.atan2(dx, dz);
  const ry = endRy == null ? ry0 : turn(ry0, endRy, (t - (turnAt ?? t0 + dur)) / 0.45); put(av, a[0] + dx * u, a[1] + dz * u, ry, y);
  const moving = t > t0 && t < t0 + dur, amt = moving ? clamp(Math.min(t - t0, t0 + dur - t) / 0.25) : 0; return { pose: walk(d, strideK * av.scale.x, amt), moving, done: t >= t0 + dur, d }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.4, size: o.size ?? 84, color: o.color ?? '#ffd24a', rot: o.rot ?? -4, anim: 'auto' });
const handP = (av, h = 'R') => { const m = new THREE.Object3D(); scene.add(m); grip(av, m, { hand: h, kind: 'fist' }); av.updateMatrixWorld(true); const p = m.getWorldPosition(v3(0, 0, 0)); m.parent.remove(m); return p; };
const free = o => { if (o.parent !== scene) scene.attach(o); };
const at = (o, x, y, z, ry = 0) => { free(o); o.visible = true; o.position.set(x, y, z); o.rotation.set(0, ry, 0); };
const face = (a, b) => Math.atan2(b.position.x - a.position.x, b.position.z - a.position.z);
const hideAll = () => { CAST.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; });
  [bellTop, bellShed, rope, rope2, ebox, tarp, badge, notebook, broom, cloth, RUSTT, THREADS].forEach(o => o.visible = false); [badge, notebook, broom, cloth].forEach(free);
  FP.forEach(m => m.visible = false); fpI = 0; FPL.intensity = 0; FF.forEach(f => f.visible = false); shedLamp.intensity = 0; shedDoor.rotation.y = 0; bellShed.position.set(SD.x, 0.45, SD.z - 0.6); bellShed.rotation.set(0, 0, 0); };
// Abel always wears his bandages (clue 2)
const bandOn = () => { if (!abel.visible) { BAND.forEach(b => b.visible = false); return; } BAND.forEach((b, i) => grip(abel, b, { hand: i ? 'R' : 'L', kind: 'fist', size: 0.1 })); };
const RING = (t, a) => ({ armLx: -2.7 + Math.max(0, Math.sin((t - a) * 4)) * 0.9, armRx: -2.7 + Math.max(0, Math.sin((t - a) * 4)) * 0.9, elbowLx: -0.2, elbowRx: -0.2 });
const WRITE = { armLx: -1.0, elbowLx: -1.2, armRx: -0.9, elbowRx: -1.3, armRz: 0.25, headX: 0.25 };
const holdBook = av => grip(av, notebook, { hand: 'L', kind: 'palm', size: 0.55 });
// day / golden / night look
const SKYC = { day: [0x4a9af2, 0xe6f2fc, 0xe0ecf6], golden: [0x5a5aa8, 0xffa860, 0xf0b888], night: [0x060a1c, 0x1a2244, 0x10162a] };
const setSky = k => { const c = SKYC[k]; SKY.material.uniforms.top.value.setHex(c[0]); SKY.material.uniforms.bot.value.setHex(c[1]); scene.fog.color.setHex(c[2]); NSKY.visible = k === 'night'; CUMS.forEach(m => m.visible = k !== 'night'); };
// --- reusable set-ups (also used by the clue montage in scene 7) ---
const ritual = (t, bellSwing = true) => {   // sunset on the belfry: Abel pulls the rope, Nico counts
  put(abel, TW.x - 0.55, TW.z + 0.55, 0.25, PY); act(abel, 'smile', mix(RING(t, 0), bodyLife(t, 902, { calm: 1 })), 0.3);
  put(nico, TW.x + 0.6, TW.z + 0.75, -0.3, PY); act(nico, 'beam', mix(bodyLife(t, 901), { armRz: 2.2 + Math.sin(t * 8) * 0.2, elbowRz: 0.4 }), 0.4);
  bellTop.visible = true; bellTop.position.set(TW.x, PY + 1.12, TW.z); bellTop.rotation.z = bellSwing ? Math.sin(t * 4) * 0.32 : 0; abel.updateMatrixWorld(true);
  const h = handP(abel, 'L'); setRope(rope, v3(h.x, PY + 2.15, h.z), h.clone().add(v3(0, -0.5, 0))); };
const shrug = (t, u) => {   // Abel sweeping, shrugs: "I didn't steal anything"
  put(abel, 2.6, -3.7, -0.95, 0); const sh = Math.sin(clamp(u) * Math.PI);
  act(abel, 'flat', mix(bodyLife(t, 902, { calm: 1 }), { armLx: -0.9 + Math.sin(t * 5) * 0.25, armRx: -0.7 + Math.sin(t * 5) * 0.25, elbowLx: -0.6, elbowRx: -0.8, bodyX: 0.12, headZ: sh * 0.15, armLz: sh * 0.25, armRz: -sh * 0.25 }), 0.2);
  broom.visible = true; grip(abel, broom, { hand: 'R', kind: 'fist', size: 0.33 }); };
const rustShot = () => { RUSTP.visible = true; return K(v3(TW.x + 1.35, PY + 1.3, TW.z + 1.35), v3(TW.x, PY + 0.75, TW.z), 50); };
let sat = 1.05;
window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', inside = false, lo = { t, grain: 0.035, ca: 0.15 }, night = 0, sky = 'day'; sat = 1.05; RUSTP.visible = true;
  switch (sc.id) {
    case 1: { // HOOK — "I brushed my teeth" → glowing prints. So nobody lies. The empty belfry.
      const kidP = v3(-2.0, 0, -6.2); put(mom, -1.15, -6.55, -1.15, 0);
      if (t < ST.TEETH1 + 0.9) { const back = E.out(clamp((t - ST.TEETH1 - 0.15) / 0.35)) * 0.45; put(tom, kidP.x - Math.sin(0.35) * back, kidP.z - Math.cos(0.35) * back, 0.35, 0); act(tom, t < ST.TEETH1 ? 'grin' : 'scared', mix(bodyLife(t, 904), t < ST.TEETH1 ? { armLz: -0.3, armRz: 0.3 } : { headX: 0.35, armLx: -0.3, armRx: -0.3 }), 0.5); }
      else { const g = GO(tom, t, ST.TEETH1 + 0.9, 2.0, [kidP.x - 0.15, kidP.z - 0.42], [-4.4, -7.6], null); act(tom, 'worried', g.pose, 0.5); }
      act(mom, t > ST.TEETH1 + 0.3 ? 'smug' : 'flat', mix(bodyLife(t, 905), lookAt(mom, headP(tom)), t > ST.TEETH1 + 0.3 ? { armLx: -1.3, armRx: -1.3, armLz: 0.6, armRz: -0.6, elbowLx: -1.4, elbowRx: -1.4 } : {}), 0.3);
      if (t > ST.TEETH1) { const gl = E.out(clamp((t - ST.TEETH1) / 0.3)); print(kidP.x, 0, kidP.z, 0.35, -1, 0.85, gl); print(kidP.x, 0, kidP.z, 0.35, 1, 0.85, gl);
        if (t > ST.TEETH1 + 0.9) trail(v3(kidP.x, 0, kidP.z), v3(-4.4, 0, -7.6), 0.85, 1, false, clamp((t - ST.TEETH1 - 0.9) / 2.0), 0.26);
        FPL.position.set(kidP.x, 0.3, kidP.z); FPL.intensity = 0.8 * gl; }
      put(baker, -6.5, -9.5, 0.6, 0); act(baker, 'smile', bodyLife(t, 906), 0.3); put(ex2, 1.8, -10.5, -0.4, 0); act(ex2, 'flat', bodyLife(t, 909), 0.3);
      if (t < 1.45) C = KM(t, 0, 1.45, v3(7, 13, 9), v3(5, 9.5, 5), v3(-1, 5, -15), v3(-1, 4.5, -15), 56);                              // aerial: Ashbrook square, the tower
      else if (t < ST.TEETH1 - 0.05) { C = K(v3(-1.15, 1.1, -3.4), v3(-1.6, 0.85, -6.4), 54); lo.focusOn = headP(tom); }                 // Tommy + Mom
      else if (t < 4.6) C = K(v3(-1.55, 1.55, -5.1), v3(-2.05, 0.0, -6.35), 50);                                                         // low: the prints flare up
      else if (t < ST.EMPTY1) C = K(v3(0.6, 1.9, -3.2), v3(-2.8, 0.3, -6.8), 52);                                                          // he walks away, leaving a trail
      else { C = KM(t, ST.EMPTY1, e(1), v3(1.2, 1.6, -5.5), v3(0.9, 2.2, -7.5), v3(0, PY + 1.5, TW.z), v3(0, PY + 1.6, TW.z), 38); }    // low: the empty hook
      if (t > vs('nobody') + 1.6) STICK('gone', 'GONE?!', vs('nobody') + 1.7, { dur: 1.2, y: 470, size: 120, color: '#ff4a3a', rot: -5 });
      break; }
    case 2: { // the ritual (sunset flashback) → the mayor's promise + the electric bell → Abel's face
      if (t < vs('promise') - 0.05) { sky = 'golden'; mood = 'golden'; sat = 0.95; ritual(t);
        if (t < 9.9) C = K(v3(TW.x + 5.8, PY + 1.4, TW.z + 5.2), v3(TW.x, PY + 1.0, TW.z), 48);                                          // wide: the belfry against the sunset
        else { C = K(v3(TW.x + 0.05, PY + 1.25, TW.z + 3.6), v3(TW.x, PY + 1.05, TW.z + 0.4), 46); lo.focusOn = headP(abel); } }         // the two of them, every sunset
      else { put(mayor, MY.x, MY.z, Math.PI / 2, MY.y);
        const up = clamp((t - (ST.BADGE2 - 0.5)) / 0.5); act(mayor, 'grin', mix(bodyLife(t, 903), { armRx: -2.4 * E.out(up), elbowRx: -0.3 * up, armLz: 0.3 }), 0.4); { mayor.updateMatrixWorld(true); const hb = handP(mayor, 'R'); at(badge, hb.x + 0.42, hb.y + 0.12, hb.z, Math.PI / 2); badge.scale.setScalar(0.4); }
        put(ex1, -6.0, -9.3, -2.1, 0); act(ex1, 'surprise', mix(bodyLife(t, 908), lookAt(ex1, headP(mayor))), 0.3); put(man, -5.4, -15.2, -1.0, 0); act(man, 'flat', mix(bodyLife(t, 907), lookAt(man, headP(mayor))), 0.3);
        if (t < ST.BOX2 - 0.4 || t > ST.BOX2 + 1.2) put(baker, -4.9, -10.4, -1.8, 0); act(baker, 'smile', mix(bodyLife(t, 906), lookAt(baker, headP(mayor))), 0.3);
        if (t > ST.BOX2 + 1.2 || t < ST.BOX2 - 1.0) put(abel, -4.6, -14.3, -1.0, 0); act(abel, t > ST.BOX2 + 0.8 ? 'sad' : 'worried', mix(bodyLife(t, 902, { calm: 1 }), { armLx: -0.5, armRx: -0.5, elbowLx: -0.9, elbowRx: -0.9, headX: t > ST.BOX2 + 0.8 ? 0.18 : 0 }), 0.2);
        if (t > ST.BOX2 + 1.2 || t < ST.BOX2 - 1.0) put(nico, -4.0, -13.4, -1.3, 0); act(nico, 'worried', mix(bodyLife(t, 901), lookAt(nico, headP(abel))), 0.3);
        if (t < ST.BADGE2 - 0.1) C = K(v3(-4.6, 0.85, -11.4), v3(MY.x, 2.25, MY.z), 46);                                                    // low angle: the mayor's promise
        else if (t < vs('electric') - 0.1) { const bp = badge.position.clone(); C = K(bp.clone().add(v3(0.8, -0.05, 0.3)), bp, 34); }              // insert: the golden badge
        else if (t < ST.BOX2 + 1.2) { [mayor, ex1, man, baker, abel, nico].forEach(a => a.visible = false); C = K(easel.position.clone().add(v3(Math.sin(easel.rotation.y) * 2.6, 1.3, Math.cos(easel.rotation.y) * 2.6)), easel.position.clone().add(v3(0, 1.2, 0)), 44); }   // the poster: ELECTRO-BELL
        else { C = CUM(t, ST.BOX2 + 1.2, e(2), abel, -0.35, 2.2, 1.7, { ly: -0.35 }); lo.focusOn = headP(abel); } }                        // Abel: no more Abel
      break; }
    case 3: { // the questions — No. No. No. — and Abel's odd answer
      const row = [[baker, -1.2, -6.3], [man, 0, -6.45], [tom, 1.15, -6.15]];
      row.forEach(([a, x, z], i) => { put(a, x, z, 0, 0); const sayNo = t > ST.NO3[i] && t < ST.NO3[i] + 0.7; act(a, sayNo ? 'flat' : 'surprise', mix(bodyLife(t, 906 + i), sayNo ? { headY: Math.sin((t - ST.NO3[i]) * 22) * 0.3 } : lookAt(a, headP(nico))), 0.3); });
      put(ex1, -5.5, -2.5, 0.6, 0); act(ex1, 'smile', bodyLife(t, 908), 0.3); put(ex2, 4.5, -8, -0.8, 0); act(ex2, 'flat', bodyLife(t, 909), 0.3);
      if (t < vs('shrug') - 0.2) { const g = GO(nico, t, s(3), 1.6, [-3.4, -1.4], [0, -4.5], Math.PI); act(nico, 'determined', mix(g.pose, t > s(3) + 1.6 ? WRITE : { armLx: -0.8, elbowLx: -1.0 }), 0.5); holdBook(nico);
        if (t < ST.Q3 - 0.1) C = K(nico.position.clone().add(v3(1.6, 1.25, 2.1)), headP(nico).add(v3(0, -0.3, 0)), 50);                                                   // tracking: Nico with his notebook
        else if (t < ST.NO3[0] - 0.05) { C = K(v3(-1.76, 2.5, -10.2), headP(nico).add(v3(0, -0.25, 0)), 34); lo.focusOn = headP(nico); }                                 // over their shoulders: "Did you take the bell?"
        else if (t < ST.NO3[1] - 0.02) C = CU(baker, 0.15, 1.5); else if (t < ST.NO3[2] - 0.02) C = CU(man, 0.05, 1.5); else if (t < ST.NOTONE3 - 0.4) C = CU(tom, -0.1, 1.5); // No. No. No.
        else C = K(v3(0.0, 0.85, -9.9), v3(0, 0.15, -6.3), 62); }                                                                                                        // their feet: not one footprint
      else { put(nico, 1.35, -2.9, -2.2, 0); act(nico, t > ve('shrug') + 0.3 ? 'suspicious' : 'determined', mix(bodyLife(t, 901), WRITE, t > ve('shrug') + 0.3 ? { headX: -0.2 } : lookAt(nico, headP(abel))), 0.3); holdBook(nico);
        shrug(t, (t - ST.SHRUG3) / 1.1);
        if (t < ve('shrug') + 0.2) { C = K(v3(1.9, 1.45, -0.4), v3(2.2, 1.0, -3.6), 48); lo.focusOn = headP(abel); }                                                    // Abel, sweeping: "I didn't steal anything" (hands in view)
        else C = K(v3(2.9, 1.2, -0.5), v3(0, 6.5, -18), 50); }                                                                                                             // behind Nico: he looks at the tower
      break; }
    case 4: { // the tower: glowing prints up the stairs, rust on the floor, the pointed print → the mayor's red shoes
      mayorTrail(0.8, 30); FPL.position.set(TW.x - 2.2, 0.3, TW.z + 2); FPL.intensity = 1.2;
      if (t < vs('trail') - 0.1) { put(nico, TW.x - 3.0, TW.z + 3.0, 2.6, 0); act(nico, 'surprise', mix(bodyLife(t, 901), { headX: 0.3 }), 0.3);
        C = KM(t, s(4), vs('trail'), v3(TW.x - 5.6, 1.2, TW.z + 7.4), v3(TW.x - 5.2, 1.4, TW.z + 6.8), v3(TW.x - 2.0, 0.8, TW.z + 2.4), v3(TW.x - 1.8, 1.0, TW.z + 2.2), 50); }   // Nico sees the prints
      else if (t < ST.RUST4 + 0.9) { put(nico, TW.x - 2.6, TW.z + 2.5, 2.3, 0); act(nico, 'determined', bodyLife(t, 901), 0.3);
        const u = clamp((t - vs('trail') + 0.1) / (ST.RUST4 + 1.0 - vs('trail'))); const i = Math.floor(u * 21), p = stepPos(Math.min(21, i + 2));
        C = KM(t, vs('trail') - 0.1, ST.RUST4 + 0.9, v3(TW.x - 4.2, 1.3, TW.z + 6.4), v3(TW.x + 5.5, 6.8, TW.z + 6.2), stepPos(1), stepPos(20), 56); }                 // crane up the stairs with the prints
      else if (t < vs('mayor') + 0.3) { C = rustShot(); }                                                                                                                   // the platform: rust under the empty hook (clue)
      else if (t < ST.SHOES4) { C = K(v3(TW.x + 0.9, PY + 0.55, TW.z + 0.55), v3(TW.x + 0.55, PY, TW.z - 0.05), 40); }                                                     // insert: a pointed print
      else { put(mayor, TW.x + 0.95, TW.z - 0.45, -0.7, PY); act(mayor, t > ST.SHOES4 + 1.0 ? 'surprise' : 'flat', mix(bodyLife(t, 903), { headX: 0.15 }), 0.3);
        put(nico, TW.x - 0.9, TW.z + 0.9, 2.2, PY); act(nico, 'surprise', bodyLife(t, 901), 0.3);
        C = KM(t, ST.SHOES4, e(4) - 0.3, v3(TW.x - 0.2, PY + 0.35, TW.z + 1.0), v3(TW.x - 0.35, PY + 0.45, TW.z + 1.25), v3(TW.x + 0.9, PY + 0.15, TW.z - 0.4), headP(mayor), 46); }   // red shoes → tilt up to his face
      break; }
    case 5: { // on the belfry: "Did you steal the bell?" "No." No glow. The other lie + the ELECTRO-BELL under the tarp
      const memory = t > 46.0 && t < 48.6;
      if (!memory) { mayorTrail(0.8, 30);
        put(mayor, TW.x + 0.95, TW.z - 0.45, -0.8, PY); put(nico, TW.x - 0.7, TW.z + 0.95, 2.35, PY);
        act(mayor, t < ST.NO5 ? 'surprise' : t < 48.6 ? 'stern' : 'sideeye', mix(bodyLife(t, 903), t > 48.6 ? { headY: 0.4 } : lookAt(mayor, headP(nico))), 0.3);
        const pull = clamp((t - ST.BOX5 + 0.3) / 0.5); act(nico, t < ST.NO5 ? 'determined' : t > ST.BOX5 ? 'surprise' : 'suspicious', mix(bodyLife(t, 901), t < ST.NO5 + 0.3 ? { armRx: -1.5, armRz: 0.2 } : {}, t > ST.BOX5 - 0.3 && t < ST.BOX5 + 0.6 ? { armLx: -1.3 * (1 - pull * 0.5) } : {}, lookAt(nico, headP(mayor))), 0.3);
        at(ebox, TW.x - 1.15, PY, TW.z - 1.0, 0.6); at(tarp, TW.x - 1.15 + pull * 0.6, PY + 0.5 - pull * 0.45, TW.z - 1.0 + pull * 0.9, 0.6); tarp.rotation.z = pull * 1.2; tarp.visible = pull < 0.98;
        if (t < ST.NO5 - 0.05) { C = CU(nico, 1.9, 1.7); lo.focusOn = headP(nico); }                                     // "Did you steal the bell?"
        else if (t < ST.NOGLOW5) { C = CU(mayor, -1.25, 1.7); lo.focusOn = headP(mayor); }                               // "No."
        else if (t < 46.0) C = K(v3(TW.x + 0.3, PY + 0.55, TW.z + 0.55), v3(TW.x + 0.95, PY + 0.05, TW.z - 0.45), 46);  // his feet: no glow
        else if (t < ve('other') - 0.6) C = K(v3(TW.x + 0.4, PY + 1.3, TW.z + 1.9), v3(TW.x - 1.15, PY + 0.55, TW.z - 1.0), 46);   // the tarp comes off: ELECTRO-BELL
        else { C = CUM(t, ve('other') - 0.6, e(5), mayor, -0.95, 1.8, 1.45); lo.focusOn = headP(mayor); } }              // the mayor looks away
      else { sat = 0.32; put(mayor, MY.x, MY.z, Math.PI / 2, MY.y); put(abel, MY.x + 1.25, MY.z + 0.3, -Math.PI / 2 + 0.3, 0);   // memory: yesterday, "nothing will change"
        const leave = clamp((t - 47.2) / 1.4); if (leave > 0) { const g = GO(mayor, t, 47.2, 1.4, [MY.x, MY.z], [MY.x + 1.2, MY.z - 2.2], null, undefined, 2.4, MY.y * (1 - leave)); act(mayor, 'grin', g.pose, 0.4); trail(v3(MY.x, 0, MY.z), v3(MY.x + 1.2, 0, MY.z - 2.2), 0.35 / 0.3, 1, true, leave); }
        else { act(mayor, 'grin', mix(bodyLife(t, 903), { armRx: -1.4, armRz: -0.6, elbowRx: -0.4 }), 0.4); print(MY.x, MY.y - 0.42 + 0.21, MY.z, Math.PI / 2, -1, 1.17, clamp((t - 46.5) / 0.3), true); print(MY.x, MY.y - 0.2, MY.z, Math.PI / 2, 1, 1.17, clamp((t - 46.5) / 0.3), true); }
        act(abel, 'smile', mix(bodyLife(t, 902, { calm: 1 }), lookAt(abel, headP(mayor))), 0.2);
        C = K(v3(MY.x + 3.6, 1.5, MY.z + 2.6), v3(MY.x + 0.6, 1.25, MY.z - 0.2), 46); }
      break; }
    case 6: { // sunset: Nico stops following footprints — the rust trail (clue) → he runs
      sky = 'golden'; mood = 'golden'; mayorTrail(0.7, 0); RUSTT.visible = true; THREADS.visible = true; FPL.intensity = 0;
      if (t < vs('stop') - 0.1) { put(nico, TW.x - 1.6, TW.z + 4.2, 0.9, 0); act(nico, 'worried', mix(bodyLife(t, 901), { headX: 0.2 }), 0.3);
        C = KM(t, s(6), vs('stop'), v3(9, 2.2, -2.5), v3(8.2, 2.0, -3.4), v3(0, 5.2, -18), v3(0, 5.0, -18), 50); }                                          // wide: the sun goes down behind the tower
      else if (t < ST.CROUCH6) { const g = GO(nico, t, vs('stop') - 0.1, 1.6, [TW.x - 1.6, TW.z + 4.2], [TW.x + 2.3, TW.z + 2.6], 2.6); act(nico, 'suspicious', mix(g.pose, { headX: 0.25 }), 0.4);
        C = K(nico.position.clone().add(v3(2.1, 1.0, 0.9)), headP(nico).add(v3(0, -0.3, 0)), 50); }                                                       // he walks past the glowing prints
      else if (t < vs('rust') - 0.05) { put(nico, TW.x + 2.3, TW.z + 2.6, 2.4, -0.25); act(nico, 'determined', mix(T.SIT, { legL: 0.4, legR: 0.4, bodyX: 0.35, headX: 0.3, armRx: -0.9 }), 0.3);
        C = CU(nico, 1.9, 3.0, { h: 0.15, ly: -0.2, fov: 40 }); lo.focusOn = headP(nico); }                                                                                    // crouched: he looks at what nobody looks at
      else if (t < ST.FOLLOW6[0]) { put(nico, TW.x + 2.3, TW.z + 2.6, 2.4, -0.25); act(nico, 'determined', mix(T.SIT, { legL: 0.4, legR: 0.4, bodyX: 0.4, headX: 0.35, armRx: -1.5, elbowRx: -0.4 }), 0.3);
        const h = handP(nico, 'R'); C = K(v3(3.1, 0.85, -15.3), v3(4.6, 0.0, -16.5), 46); lo.focusOn = v3(4.0, 0.03, -16.5); }                         // insert: a flake of rust between his fingers
      else { const a = [TW.x + 2.6, TW.z + 1.3], b = [SHX.x - 3.2, SHX.z + 0.3]; const g = GO(nico, t, ST.FOLLOW6[0], e(6) - ST.FOLLOW6[0] + 0.6, a, b, null); act(nico, 'determined', mix(run(g.d, 2.2 * 0.3, 1)), 0.6);
        C = K(nico.position.clone().add(v3(0.4, 0.7, 2.4)), nico.position.clone().add(v3(3.0, 0.5, -0.4)), 52); }                                           // running along the rust trail to the shed
      break; }
    case 7: { // the shed: the bell. "You can't steal what's yours." The clue montage.
      const mont = ST.MONT7.findIndex((m, i) => t >= m && t < m + 0.75);
      if (t < ST.BELL7) { sky = 'golden'; mood = 'golden'; RUSTT.visible = true;
        const g = GO(nico, t, s(7) - 0.4, 1.2, [SHX.x - 4.0, SHX.z + 0.6], [SHX.x - 2.2, SHX.z + 0.1], Math.PI / 2); act(nico, 'worried', mix(g.pose, t > ST.CREAK7 - 0.2 ? { armRx: -1.4 } : {}), 0.4);
        shedDoor.rotation.y = -E.inOut(clamp((t - ST.CREAK7) / 0.9)) * 1.6; shedLamp.intensity = 2 * clamp((t - ST.CREAK7) / 0.6);
        C = K(v3(SHX.x - 5.0, 1.2, SHX.z + 3.2), v3(SHX.x - 1.6, 1.0, SHX.z), 48); }                                                                        // the rust trail ends at the shed door
      else if (mont === 0) { sat = 0.45; sky = 'day'; shrug(t, 0.5); put(nico, 1.35, -2.9, -2.2, 0); act(nico, 'determined', WRITE, 0.2); holdBook(nico); C = K(v3(1.9, 1.45, -0.4), v3(2.2, 1.0, -3.6), 44); }   // clue 1: "I didn't STEAL"
      else if (mont === 1) { sat = 0.45; sky = 'golden'; mood = 'golden'; ritual(t); const h = handP(abel, 'L'); C = K(headP(abel).add(v3(0.6, -0.1, 2.4)), h.clone().add(v3(0, -0.2, 0)), 40); }   // clue 2: rope-burned hands
      else if (mont === 2) { sat = 0.45; C = rustShot(); }                                                                                                    // clue 3: rust under the hook
      else { inside = true; mood = 'golden';
        bellShed.visible = true; bellShed.position.set(SD.x, 0.45, SD.z - 0.6);
        const polishing = t < vs('made') - 0.2; put(abel, SD.x - 0.85, SD.z - 0.35, polishing ? Math.PI / 2 - 0.3 : 0.32, 0);
        act(abel, polishing ? 'flat' : 'smile', mix(bodyLife(t, 902, { calm: 1 }), polishing ? { armRx: -1.1 + Math.sin(t * 7) * 0.2, elbowRx: -0.6, armLx: -0.5 } : { armRx: -0.4, armLx: -0.4 }), 0.25);
        cloth.visible = true; grip(abel, cloth, { hand: 'R', kind: 'fist', size: 0.3 });
        put(nico, SD.x + 0.25, SD.z + 1.85, Math.PI - 0.15, 0); act(nico, t > ve('never') ? 'sad' : t > vs('never') - 0.4 ? 'surprise' : 'worried', mix(bodyLife(t, 901), lookAt(nico, headP(abel))), 0.3);
        if (t < vs('made') - 0.1) C = K(v3(SD.x + 1.7, 1.75, SD.z + 3.5), v3(SD.x - 0.1, 0.85, SD.z - 0.6), 48);                                              // over Nico's shoulder: the bell
        else if (t < vs('yours') - 0.05) { C = CU(abel, 0.32, 1.9); lo.focusOn = headP(abel); }                                                               // "I made this bell fifty years ago."
        else if (t < vs('never') - 0.1) C = K(v3(SD.x + 0.1, 0.95, SD.z + 1.25), v3(SD.x, 0.88, SD.z - 0.3), 30);                                            // the engraving: ABEL · 1976
        else if (t < ST.MONT7[0]) { C = CU(nico, Math.PI - 0.25, 1.6); lo.focusOn = headP(nico); }
        else C = K(v3(SD.x + 1.6, 1.5, SD.z + 3.0), v3(SD.x - 0.1, 1.1, SD.z + 0.3), 54); }                                                                  // the two of them, the bell between
      break; }
    case 8: { // sunset, the square: "Did you find the bell?" … "No." — his first footprint
      sky = 'golden'; mood = 'golden';
      put(mayor, MY.x, MY.z, Math.PI / 2, MY.y); const offer = clamp((t - ST.BADGE8 + 0.3) / 0.5); act(mayor, 'smile', mix(bodyLife(t, 903), { armRx: -1.4 * offer, elbowRx: -0.2 }, lookAt(mayor, headP(nico))), 0.3);
      { mayor.updateMatrixWorld(true); const hb = handP(mayor, 'R'); at(badge, hb.x + 0.42, hb.y + 0.12, hb.z, Math.PI / 2); badge.scale.setScalar(0.4); }
      const NP = v3(MY.x + 2.2, 0, MY.z + 0.2); put(nico, NP.x - 0.45 * E.inOut(clamp((t - ST.GLOW8 + 0.45) / 0.4)), NP.z, -Math.PI / 2, 0);
      act(nico, t < ST.NICONO8 ? 'worried' : t < ST.GLOW8 + 1.2 ? 'flat' : 'smile', mix(bodyLife(t, 901), lookAt(nico, t > ST.GLOW8 + 1.4 ? headP(abel) : headP(mayor))), 0.3);
      put(abel, MY.x + 5.4, MY.z + 3.2, -2.2, 0); act(abel, t > ST.GLOW8 + 0.8 ? 'smile' : 'worried', mix(bodyLife(t, 902, { calm: 1 }), lookAt(abel, headP(nico))), 0.2);
      put(ex1, MY.x + 3.2, MY.z - 2.6, -0.9, 0); act(ex1, 'flat', mix(bodyLife(t, 908), lookAt(ex1, headP(mayor))), 0.3); put(baker, MY.x + 3.6, MY.z + 2.4, -2.4, 0); act(baker, 'flat', mix(bodyLife(t, 906), lookAt(baker, headP(mayor))), 0.3);
      if (t > ST.GLOW8) { const gl = E.out(clamp((t - ST.GLOW8) / 0.35)); print(NP.x, 0, NP.z, -Math.PI / 2, 1, 1, gl); FPL.position.set(NP.x, 0.25, NP.z); FPL.intensity = 1.5 * gl; }
      if (t < vs('badge') + 1.5) C = KM(t, s(8), vs('badge') + 1.5, v3(MY.x + 9, 4.6, MY.z + 6), v3(MY.x + 7.5, 3.6, MY.z + 4.6), v3(MY.x + 1, 1.0, MY.z), v3(MY.x + 1, 1.1, MY.z), 52);   // wide: sunset over the square
      else if (t < ve('badge') + 0.2) { C = CU(mayor, 1.25, 2.5, { ly: -0.3 }); lo.focusOn = headP(mayor); }                                                    // "Did you find the bell?"
      else if (t < 79.1) { C = CUM(t, ve('badge') + 0.2, 79.1, nico, -1.2, 1.8, 1.45); lo.focusOn = headP(nico); }                                              // silence: Nico
      else if (t < 79.85) { C = CU(abel, -1.7, 1.9); lo.focusOn = headP(abel); }                                                                                    // Abel watches from the crowd
      else if (t < ST.GLOW8 - 0.1) { C = CU(nico, -1.25, 1.35); lo.focusOn = headP(nico); }                                                                        // "No."
      else if (t < vs('first') + 0.8) C = K(v3(NP.x + 0.75, 0.55, NP.z + 0.75), v3(NP.x, 0.03, NP.z), 48);                                                       // one small glowing footprint
      else C = KM(t, vs('first') + 0.8, e(8), v3(NP.x + 1.6, 1.4, NP.z + 1.8), v3(NP.x + 4.5, 5.0, NP.z + 5.0), v3(NP.x, 0.6, NP.z), v3(NP.x - 0.5, 0.5, NP.z), 50);   // pull back: his first lie
      break; }
    case 9: { // night, the shed: the old bell rings softly. Nico counts. One glowing footprint at the door.
      inside = true; mood = 'night'; night = 1; sky = 'night';
      bellShed.visible = true; bellShed.position.set(SD.x, 0.95, SD.z - 0.6); const sw = [0, 1].reduce((a, i) => a + Math.max(0, Math.sin(Math.min(Math.PI, (t - ST.RING9[i]) * 2.2))) * (t > ST.RING9[i] ? 1 : 0), 0); bellShed.rotation.z = Math.sin((t - s(9)) * 4) * 0.25 * Math.min(1, sw);
      put(abel, SD.x - 0.7, SD.z - 0.15, 0.4, 0); act(abel, 'smile', mix(bodyLife(t, 902, { calm: 1 }), { armLx: -2.5 + sw * 0.6, armRx: -2.5 + sw * 0.6 }), 0.25); abel.updateMatrixWorld(true);
      const h = handP(abel, 'L'); setRope(rope2, v3(h.x, 1.9, h.z), h.clone().add(v3(0, -0.45, 0)));
      put(nico, SD.x + 0.75, SD.z + 0.4, -1.2, 0); act(nico, 'beam', mix(bodyLife(t, 901), { armRz: 2.2 + Math.sin(t * 6) * 0.2, elbowRz: 0.4 }, lookAt(nico, bellShed.position)), 0.3);
      print(SD.x + 1.0, 0, SD.z + 0.95, -1.2, 1, 1.4, 1); FPL.position.set(SD.x + 1.0, 0.25, SD.z + 0.95); FPL.intensity = 1.6;
      FF.forEach((f, i) => { f.visible = true; f.position.set(SD.x - 1.5 + hash(i) * 3 + Math.sin(t * 0.7 + i) * 0.3, 0.4 + hash(i + 3) * 1.4 + Math.sin(t * 1.1 + i * 2) * 0.15, SD.z + SDD / 2 + 1.2 + hash(i + 5) * 2.5); });
      shedBulb.intensity = 2.2;
      C = KM(t, ST.RING9[1] - 0.3, e(9) - 1.5, v3(SD.x + 0.4, 1.5, SD.z + 3.4), v3(SD.x + 0.9, 2.3, SD.z + 6.6), v3(SD.x - 0.1, 1.0, SD.z - 0.3), v3(SD.x + 0.2, 0.55, SD.z + 2.6), 54);
      if (t > vs('q')) { STICK('q1', 'WOULD YOU', vs('q') - 0.05, { dur: 6, y: 300, size: 92, color: '#ffffff', rot: 0 }); STICK('q2', 'HAVE LIED? 👣', vs('q') + 0.15, { dur: 6, y: 410, size: 92, color: '#ffa02a', rot: 0 }); }
      break; }
  }
  // ---------- world state ----------
  setSky(sky); const outdoor = !inside; bandOn();
  flock.visible = dust.visible = bunt.visible = hallFlag.visible = outdoor && sky !== 'night';
  sunG.visible = outdoor; sunG.position.copy(camera.position).add(sky === 'golden' ? v3(-120, 60, -900) : v3(300, 260, -900)); sunG.material.color.setHex(sky === 'golden' ? 0xffa050 : 0xfff0c8);
  shedFront.visible = inside && C && C.look.z > C.cam.z; outsideG.visible = inside;
  updateAll([dust, flock, bunt, hallFlag], t);
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  if (C.raw && !window.COVER) { const off = C.cam.clone().sub(C.look), a = Math.sin(t * 0.55) * 0.04 + Math.sin(t * 0.29 + 1) * 0.025; off.applyAxisAngle(v3(0, 1, 0), a); C = { ...C, cam: C.look.clone().add(off).add(v3(0, Math.sin(t * 0.37) * 0.015, 0)) }; }
  wrap.style.filter = Math.abs(sat - 1) < 0.01 ? 'none' : `saturate(${sat.toFixed(3)})${sat < 0.6 ? ' sepia(0.35)' : ''}`;
  lens.set(lo); const res = T.finish(t, C, { mood, inside, night, HL, bloom: 0.35 }); cut.update(t); return res;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
