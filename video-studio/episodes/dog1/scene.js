// dog1 "Biscuit Waited at the Gate" - heart / sad (STORY.json + TREATMENT.md). Town Willowmere, golden afternoons.
// Signature: the GATE SHOT - low behind the place where Biscuit waits, the school gate with its clock and the red leash on the hook.
// It returns every day and each day something is missing: Tue late, Wed late, Thu empty, autumn only the leash.
// Skill pass: story-architect/heart-story (beats), film-director (treatment), creature-craft + dog_kit (Biscuit, blocky),
//   acting/body-motion (lookAt, bodyLife, talkBeats), hand-props (grip), cinematic-lens (DOF, grain), cuts-and-camera,
//   big-worlds (makeWorld town + city), mood-skies (golden, sunset, night, autumn, city), living-worlds (birds, leaves, smoke,
//   motes, bunting, ripples), living-water (pond ripples), interiors (night room), fine-details (textures).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, makeSky, contactShadow, treeRound, treePine, building, canvasTex, sunGlowSprite } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { room, rug, nightLamp, shelf, schoolBuilding } from '../../shared/interior_kit.js';
import { signboard, bread, bench } from '../../shared/prop_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { makeDog } from '../../shared/dog_kit.js';
import { motes, smoke, birds, leaves, bunting, car, updateAll } from '../../shared/life_kit.js';
import { ripples } from '../../shared/water_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { bodyLife, talkBeats } from '../../shared/body_kit.js';
import { E, clamp, lerp, walk, run } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id); const s = id => SCN(id).start, e = id => SCN(id).end;
const stage = await setupStage(TL, { far: 4000, mood: 'bright' }); const { scene, camera } = stage;
const SK = { gold: makeSky(0x86b4e0, 0xf8e2c0, 3000), sunset: makeSky(0x3a4a90, 0xff8a50, 3000), night: makeSky(0x0c1632, 0x34466e, 3000), autumn: makeSky(0x8a96a8, 0xe8c8a0, 3000), city: makeSky(0x6a86b0, 0xdde4ec, 3000), morning: makeSky(0x6aa8e8, 0xf4f0e0, 3000) };
Object.values(SK).forEach(k => scene.add(k));
const ns = nightSky({ seed: 41, moonAz: 0.6, moonEl: 0.4, moonSize: 1.0 }); scene.add(ns);
const sunG = sunGlowSprite(0xffd08a, 60); scene.add(sunG);
scene.fog = new THREE.Fog(0xf0c898, 60, 260);
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.9, ...o });
const box = (w, h, d, m, x, y, z, parent = scene) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; b.receiveShadow = true; parent.add(b); return b; };
let _rs = 17; const rr = () => ((_rs = (_rs * 16807) % 2147483647) / 2147483647);
// ================= WILLOWMERE: one street, the school gate, the bakery, the duck pond, Grandpa's house, the friend's house =================
const world = makeWorld({ center: v3(8, 0, 0), radius: 190, seed: 4, clear: [{ x: 8, z: -2, r: 56 }] }); scene.add(world.group);
const grassTex = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#6a8a3e'; c.fillRect(0, 0, W, H); for (let i = 0; i < 2600; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '40,70,20' : '170,190,90'},${0.08 + rr() * 0.15})`; c.fillRect(rr() * W, rr() * H, 1 + rr() * 2, 2 + rr() * 4); } });
grassTex.wrapS = grassTex.wrapT = THREE.RepeatWrapping; grassTex.repeat.set(40, 24);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(116, 70), M(0xffffff, { map: grassTex, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.set(8, 0.004, -2); ground.receiveShadow = true; ground.name = 'ok:ground'; scene.add(ground);
const asphalt = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#4a4a4e'; c.fillRect(0, 0, W, H); for (let i = 0; i < 2000; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '20,20,22' : '140,140,145'},${0.08 + rr() * 0.12})`; c.fillRect(rr() * W, rr() * H, 1 + rr() * 2, 1 + rr() * 2); } c.fillStyle = '#e8e0c8'; for (let x = 0; x < W; x += 64) c.fillRect(x, H / 2 - 3, 34, 6); });
asphalt.wrapS = asphalt.wrapT = THREE.RepeatWrapping; asphalt.repeat.set(18, 1);
const road = new THREE.Mesh(new THREE.PlaneGeometry(116, 7), M(0xffffff, { map: asphalt, roughness: 0.95 })); road.rotation.x = -Math.PI / 2; road.position.set(8, 0.012, 0); road.name = 'ok:road'; scene.add(road);
const paveTex = canvasTex(128, 128, (c, W, H) => { c.fillStyle = '#b8b0a2'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(80,70,60,0.35)'; c.lineWidth = 2; for (let x = 0; x <= W; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y <= H; y += 32) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } });
paveTex.wrapS = paveTex.wrapT = THREE.RepeatWrapping; paveTex.repeat.set(70, 1);
for (const z of [-4.4, 4.4]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(116, 1.8), M(0xffffff, { map: paveTex })); sw.rotation.x = -Math.PI / 2; sw.position.set(8, 0.02, z); sw.name = 'ok:walk'; scene.add(sw); box(116, 0.12, 0.16, M(0x9a968c), 8, 0.06, Math.sign(z) * 3.5).name = 'ok:curb'; }
// set dressing: trees along the street (crowns turn orange in autumn), lamps
const TREES = [];
for (const [x, z, sd] of [[-8, -7.2, 1], [6, -7, 2], [-30, -8, 3], [22, -7.5, 4], [44, -7, 5], [-4, 7.5, 6], [26, 7.4, 7], [40, 7.6, 8], [-26, 7.5, 9], [-40, -7, 10], [52, -6.8, 11], [2, 8, 12]]) {
  const t = treeRound(sd * 17, 1.5 + (sd % 3) * 0.2); t.position.set(x, 0, z); scene.add(t); TREES.push(t); }
for (const [x, z, sd] of [[-46, 9, 21], [56, 9, 22], [-50, -12, 23], [60, -14, 24]]) { const t = treePine(sd, 1.8); t.position.set(x, 0, z); scene.add(t); }
const crownMats = []; TREES.forEach(t => t.traverse(o => { if (o.isMesh && o.material.color && o.material.color.g > o.material.color.r * 1.1) { o.material = o.material.clone(); crownMats.push([o.material, o.material.color.clone()]); } }));
// ---------- the school + the gate (the signature) ----------
const school = schoolBuilding('WILLOWMERE SCHOOL'); school.position.set(0, 0, -21); scene.add(school);
school.children.forEach(c => { if (Math.abs(c.position.y - 7.6) < 0.01) c.visible = false; });   // one clock only - the gate clock is the signature
box(2.2, 2.5, 0.12, M(0x2a4a6a, { roughness: 0.5 }), 0, 1.25, -16.95).name = 'schoolDoor';
const yardTex = canvasTex(128, 128, (c, W, H) => { c.fillStyle = '#7a7670'; c.fillRect(0, 0, W, H); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '40,40,40' : '170,165,150'},${0.1 + rr() * 0.15})`; c.fillRect(rr() * W, rr() * H, 1 + rr() * 2, 1 + rr() * 2); } c.strokeStyle = '#e8e0c8'; c.lineWidth = 3; c.strokeRect(20, 20, 88, 88); }); yardTex.wrapS = yardTex.wrapT = THREE.RepeatWrapping; yardTex.repeat.set(3, 1.3);
const yard = new THREE.Mesh(new THREE.PlaneGeometry(26, 11), M(0xffffff, { map: yardTex })); yard.rotation.x = -Math.PI / 2; yard.position.set(0, 0.015, -11.3); yard.name = 'ok:yard'; scene.add(yard);
const ironM = M(0x1c1c20, { metalness: 0.6, roughness: 0.45 }), brickM = M(0xa4533c, { roughness: 0.85 }), capM = M(0xd8d0c0);
const GZ = -5.6;   // fence + gate line
for (const side of [-1, 1]) { for (let x = 1.9; x < 10.6; x += 0.32) box(0.05, 1.55, 0.05, ironM, side * x, 0.78, GZ, scene).name = 'ok:bar'; box(8.9, 0.07, 0.07, ironM, side * 6.35, 1.4, GZ).name = 'ok:rail'; box(8.9, 0.07, 0.07, ironM, side * 6.35, 0.25, GZ).name = 'ok:rail'; box(0.4, 1.7, 0.4, brickM, side * 10.8, 0.85, GZ).name = 'ok:endpost'; }
const postL = box(0.5, 2.2, 0.5, brickM, -1.55, 1.1, GZ), postR = box(0.5, 2.2, 0.5, brickM, 1.55, 1.1, GZ);
box(0.62, 0.12, 0.62, capM, -1.55, 2.26, GZ); box(0.62, 0.12, 0.62, capM, 1.55, 2.26, GZ);
box(3.6, 0.14, 0.14, ironM, 0, 2.62, GZ).name = 'ok:arch'; for (const x of [-1.2, 1.2]) box(0.08, 0.5, 0.08, ironM, x, 2.4, GZ).name = 'ok:arch';
// the gate clock: face + two hands (time per scene)
const clockFace = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#f4ecd8'; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill(); c.lineWidth = 12; c.strokeStyle = '#1c1c20'; c.stroke(); c.fillStyle = '#1c1c20'; c.font = 'bold 34px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; c.fillText(String(i), 128 + Math.sin(a) * 92, 128 - Math.cos(a) * 92); } });
const clock = new THREE.Group(); clock.position.set(0, 3.15, GZ + 0.06); scene.add(clock);
const cf = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.08, 32), M(0x1c1c20, { metalness: 0.5 })); cf.rotation.x = Math.PI / 2; clock.add(cf);
const cfp = new THREE.Mesh(new THREE.CircleGeometry(0.42, 32), M(0xffffff, { map: clockFace, roughness: 0.6 })); cfp.position.z = 0.045; clock.add(cfp);
const hand = (len, w) => { const p = new THREE.Group(); p.position.z = 0.06; const m = new THREE.Mesh(new THREE.BoxGeometry(w, len, 0.015), M(0x1c1c20)); m.position.y = len / 2 - 0.03; p.add(m); clock.add(p); return p; };
const hourH = hand(0.24, 0.05), minH = hand(0.36, 0.03);
const setClock = (h, m) => { minH.rotation.z = -m / 60 * Math.PI * 2; hourH.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; };
// the hook on the left post + the hanging red leash loop
const leashM = M(0xc0302a, { roughness: 0.55 });
box(0.04, 0.04, 0.12, M(0x8a8a90, { metalness: 0.7 }), -1.55, 1.25, GZ + 0.3).name = 'hook';
const leashLoop = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([v3(-1.55, 1.27, GZ + 0.34), v3(-1.42, 0.95, GZ + 0.38), v3(-1.5, 0.6, GZ + 0.4), v3(-1.6, 0.62, GZ + 0.39), v3(-1.66, 0.95, GZ + 0.37), v3(-1.55, 1.27, GZ + 0.34)]), 40, 0.018, 6, false), leashM); scene.add(leashLoop);
const leashClip = box(0.05, 0.09, 0.04, M(0xb8b0a0, { metalness: 0.8 }), -1.5, 0.56, GZ + 0.4); leashClip.name = 'clip';
const crustPost = bread(0.2); crustPost.position.set(-1.55, 2.37, GZ); crustPost.rotation.y = 0.4; scene.add(crustPost);
// the moving leash (hand to collar), rebuilt each frame
const leashLive = new THREE.Mesh(new THREE.BufferGeometry(), leashM); leashLive.userData.noGuard = true; scene.add(leashLive);
function setLeash(a, b, sag = 0.35) { const m = a.clone().lerp(b, 0.5); m.y -= sag; const c = new THREE.QuadraticBezierCurve3(a, m, b); leashLive.geometry.dispose(); leashLive.geometry = new THREE.TubeGeometry(c, 20, 0.014, 5, false); leashLive.visible = true; }
// ---------- the bakery ----------
const bakery = building({ w: 7, h: 4.6, d: 6, wallColor: 0xf0d8b0, roofColor: 0x8a4a3a, roofKind: 'gable', wall: 'siding', windowRows: 1, windowCols: 2, lit: 0.2, doorSide: 0, seed: 31 }); bakery.position.set(14, 0, -10); scene.add(bakery);
const bsign = signboard('BAKERY', '#f2d08a', 2.2); bsign.position.set(14, 3.6, -6.9); scene.add(bsign);
const awn = canvasTex(64, 16, (c, W, H) => { for (let x = 0; x < W; x += 8) { c.fillStyle = (x / 8) % 2 ? '#f4ecd8' : '#c8503a'; c.fillRect(x, 0, 8, H); } });
box(5.6, 0.08, 1.3, M(0xffffff, { map: awn }), 14, 2.65, -6.4).rotation.x = 0.25;
for (let i = 0; i < 4; i++) { const b = bread(0.3); b.position.set(12.6 + i * 0.9, 1.0, -6.85); scene.add(b); }
box(4.2, 0.9, 0.5, M(0x7a4a2a), 14, 0.45, -6.73).name = 'ok:sill';
// ---------- the duck pond + the wooden bridge ----------
const PC = v3(33, 0, -12.5);
const pond = new THREE.Mesh(new THREE.CircleGeometry(6, 48), new THREE.MeshStandardMaterial({ color: 0x3a7a8a, roughness: 0.12, metalness: 0.35 })); pond.rotation.x = -Math.PI / 2; pond.position.set(PC.x, 0.03, PC.z); pond.name = 'ok:pond'; scene.add(pond);
const bank = new THREE.Mesh(new THREE.RingGeometry(6, 6.6, 48), M(0x8a7a5a)); bank.rotation.x = -Math.PI / 2; bank.position.set(PC.x, 0.025, PC.z); bank.name = 'ok:bank'; scene.add(bank);
const rip = [ripples({ position: v3(PC.x - 2.5, 0.05, PC.z + 1.5), radius: 1.4, period: 2.2 }), ripples({ position: v3(PC.x + 2.2, 0.05, PC.z - 2), radius: 1.2, period: 1.9, t0: 0.7 })]; rip.forEach(r => scene.add(r));
const woodM = M(0x8a7058, { roughness: 0.85 });
const BZ = PC.z;   // the bridge runs along x over the pond
box(13, 0.16, 1.6, woodM, PC.x, 0.42, BZ).name = 'ok:deck';
for (const z of [BZ - 0.75, BZ + 0.75]) { box(13, 0.07, 0.07, woodM, PC.x, 1.12, z).name = 'ok:brail'; for (let x = -6; x <= 6; x += 1.5) box(0.09, 0.7, 0.09, woodM, PC.x + x, 0.8, z).name = 'ok:bpost'; }
const path = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 6.6), M(0xb8a888)); path.rotation.x = -Math.PI / 2; path.position.set(PC.x - 7.2, 0.018, -8.6); path.name = 'ok:path'; scene.add(path);
const ducks = [];
for (let i = 0; i < 4; i++) { const d = new THREE.Group(); const wht = i % 2 ? M(0xf4f0e8) : M(0x6a5a3a); box(0.32, 0.18, 0.2, wht, 0, 0.09, 0, d); const hd = box(0.13, 0.14, 0.13, i % 2 ? M(0xf4f0e8) : M(0x2a6a3a), 0.15, 0.24, 0, d); box(0.08, 0.035, 0.07, M(0xe8a030), 0.24, 0.22, 0, d); d.userData.hd = hd; scene.add(d); ducks.push(d); }
// ---------- Grandpa's house (porch, door, bench) ----------
const HX = -18, HZF = -10.5;   // house centre x, front wall z
const house = building({ w: 8, h: 5.4, d: 7, wallColor: 0xdcc8a0, roofColor: 0x5a3a2a, roofKind: 'gable', wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.1, doorSide: 0, chimney: true, seed: 12 }); house.position.set(HX, 0, HZF - 3.5); scene.add(house);
box(6.4, 0.3, 1.9, woodM, HX, 0.15, HZF + 0.97).name = 'ok:porch'; box(1.6, 0.15, 0.45, woodM, HX, 0.075, HZF + 2.12).name = 'ok:step';
box(6.8, 0.14, 2.2, M(0x5a3a2a), HX, 2.9, HZF + 1.0); const POSTX = [HX - 3.0, HX + 3.0]; for (const px of POSTX) box(0.16, 2.6, 0.16, M(0xf0e8d8), px, 1.6, HZF + 1.8).name = 'porchPost';
box(1.1, 2.2, 0.1, M(0x3a5a4a, { roughness: 0.6 }), HX, 1.4, HZF + 0.03).name = 'frontDoor';
const pbench = bench(1.7); pbench.position.set(HX + 2.0, 0.3, HZF + 0.45); scene.add(pbench);
const BOXES = []; for (const [x, z, h, sd] of [[-2.4, 0.6, 0.5, 1], [-2.0, 1.2, 0.45, 2], [-2.5, 1.25, 0.45, 3], [-2.2, 0.9, 0.42, 4]]) { const b = box(0.6, h, 0.5, M(0xc89a62), HX + x, 0.3 + h / 2 + (sd > 3 ? 0.5 : 0), HZF + z); b.rotation.y = sd * 0.2; b.name = 'ok:box' + sd; BOXES.push(b); }
const pathH = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 3.3), M(0xb0a490)); pathH.rotation.x = -Math.PI / 2; pathH.position.set(HX, 0.016, HZF + 4.0); pathH.name = 'ok:path'; scene.add(pathH);
const chim = smoke(v3(HX + 2.2, 7.2, HZF - 4.5), { count: 10, height: 4, size: 0.3 }); scene.add(chim);
const tapeRoll = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.025, 8, 16), M(0xd8c8a0)); scene.add(tapeRoll);
// ---------- the friend's house across the street: party ----------
const fh = building({ w: 8, h: 5, d: 7, wallColor: 0xa8c8e0, roofColor: 0x3a4a6a, roofKind: 'gable', wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.2, doorSide: 0, seed: 44 }); fh.position.set(14, 0, 14); fh.rotation.y = Math.PI; scene.add(fh);
const bunt = bunting(v3(10.4, 2.6, 10.3), v3(17.6, 2.6, 10.3), { count: 14 }); scene.add(bunt);
const BAL = [0xe84a5f, 0xf6c445, 0x3fb8af, 0x7a5cff, 0xff8c42, 0xe84a5f];
const mkBalloons = (n, seed) => { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), M(BAL[(i + seed) % BAL.length], { roughness: 0.3 })); b.scale.y = 1.2; b.position.set(Math.sin(i * 2.4) * 0.22, 1.0 + (i % 3) * 0.2, Math.cos(i * 2.4) * 0.22); g.add(b); const str = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, b.position.y, 3), M(0xffffff)); str.position.set(b.position.x / 2, b.position.y / 2, b.position.z / 2); str.lookAt(b.position.x, b.position.y * 2, b.position.z); str.rotation.x += Math.PI / 2; g.add(str); } g.traverse(o => o.userData.noGuard = true); scene.add(g); return g; };
const porchBal = [mkBalloons(5, 0), mkBalloons(4, 2)]; porchBal[0].position.set(10.6, 0.3, 10.2); porchBal[1].position.set(17.4, 0.3, 10.2);
const handBal = [mkBalloons(3, 1), mkBalloons(3, 3), mkBalloons(2, 4)];
const flyer = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.42), M(0xffffff, { map: canvasTex(128, 180, (c, W, H) => { c.fillStyle = '#ffe2ec'; c.fillRect(0, 0, W, H); c.fillStyle = '#c8304a'; c.font = 'bold 26px Inter'; c.textAlign = 'center'; c.fillText('PARTY', W / 2, 50); c.font = 'bold 22px Inter'; c.fillText('FRI', W / 2, 95); c.fillText('4:00', W / 2, 125); }), side: THREE.DoubleSide })); scene.add(flyer);
const pcar = car(0x6a8ab0, 3); pcar.position.set(HX + 1, 0, -1.8); scene.add(pcar);
for (const [x, y, z] of [[HX + 0.6, 2.0, -1.8], [HX + 1.4, 2.0, -1.8]]) { const b = box(0.7, 0.35, 0.6, M(0xc89a62), x, y, z); b.name = 'ok:roofbox'; pcar.attach(b); }
// ---------- life ----------
const flock = birds(6, v3(8, 16, -20), 14, 3); scene.add(flock);
const dust = motes(60, { x0: -6, x1: 40, y0: 0.4, y1: 3, z0: -6, z1: -2 }, 0xfff0c8, 0.03, 4); scene.add(dust);
const fall = leaves(70, { x0: -5, x1: 5, y0: 0, y1: 4.5, z0: -6, z1: 1 }, [0xd8902a, 0xc8602a, 0xe8b040], 6); scene.add(fall);
// ================= THE NIGHT ROOM (far away, its own set) =================
const RO = v3(-400, 0, 0);
const nroom = room({ w: 7, d: 6, h: 3.2, wall: 0xe8d8b8, stripe: 0x8a6a5a, floorColor: 0x9a6a42, windowWall: 'left', windows: 1 }); nroom.position.copy(RO); scene.add(nroom);
nroom.traverse(o => { if (o.isMesh && o.material && o.material.isMeshBasicMaterial) o.material.color.set(0x1a2a4a); });
const nrug = rug(0x8a4a4a); nrug.position.copy(RO).add(v3(0.4, 0.01, 0.4)); scene.add(nrug);
const nl = nightLamp(); nl.position.copy(RO).add(v3(2.4, 0, -2.4)); scene.add(nl); const nsh = shelf(); nsh.position.copy(RO).add(v3(-1.6, 0, -2.75)); scene.add(nsh);
const dogBed = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.16, 24), M(0x7a6a62)); dogBed.position.copy(RO).add(v3(0.9, 0.1, 0.2)); dogBed.scale.z = 0.8; scene.add(dogBed);
const lampL = new THREE.PointLight(0xffb870, 0, 9, 1.4); lampL.position.copy(RO).add(v3(2.2, 1.5, -2.0)); scene.add(lampL);
const phone = new THREE.Group(); const phBody = box(0.07, 0.14, 0.012, M(0x1a1a1e), 0, 0, 0, phone); const phScr = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.12), new THREE.MeshBasicMaterial({ color: 0x9ad0ff, toneMapped: false })); phScr.position.z = 0.007; phone.add(phScr); scene.add(phone);
const phLight = new THREE.PointLight(0x9ad0ff, 0, 2.5, 1.5); phone.add(phLight); phLight.position.z = 0.2;
// ================= THE CITY (the end, its own set) =================
const CX = 3000;   // far away: the city world's horizon hills must not reach Willowmere (dog1 lesson: a city hill stood behind the pond)
const city = makeWorld({ style: 'city', center: v3(CX, 0, 0), radius: 150, seed: 9, clear: [{ x: CX, z: -6, r: 26 }] }); scene.add(city.group);
const cground = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), M(0x9a9894)); cground.rotation.x = -Math.PI / 2; cground.position.set(CX, 0.004, -4); cground.name = 'ok:cground'; scene.add(cground);
const croad = road.clone(); croad.position.set(CX, 0.012, 0); croad.scale.x = 60 / 116; scene.add(croad);
const cschool = building({ w: 24, h: 12, d: 8, wallColor: 0xb8bcc4, roofColor: 0x4a4e56, roofKind: 'flat', windowRows: 3, windowCols: 8, lit: 0.1, doorSide: 0, seed: 77 }); cschool.position.set(CX, 0, -20); scene.add(cschool);
const steelM = M(0x6a7078, { metalness: 0.7, roughness: 0.35 });
for (const side of [-1, 1]) { for (let x = 1.9; x < 20; x += 0.3) box(0.04, 1.9, 0.04, steelM, CX + side * x, 0.95, GZ).name = 'ok:cbar'; box(18.2, 0.06, 0.06, steelM, CX + side * 10.9, 1.8, GZ).name = 'ok:crail'; }
const cpost = box(0.4, 2.3, 0.4, M(0x8a8e96), CX - 1.5, 1.15, GZ); box(0.4, 2.3, 0.4, M(0x8a8e96), CX + 1.5, 1.15, GZ);
// ---------- light rig extras ----------
const sunKey = new THREE.DirectionalLight(0xffc890, 0); sunKey.position.set(60, 30, 40); scene.add(sunKey);
// ---------- cast ----------
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const mira = mk('Mira', { seed: 401, scale: 0.3, skin: 0xf0cdb0, shirt: 'puffer', color: 0x3a8a8a, sleeve: 0x3a8a8a, pants: 0x3a3a5a, shoes: 0xf2f0ea, hair: { style: 'ponytail', color: 0x2a1a14 }, face: { lashes: true } });
const hal = mk('Grandpa Hal', { seed: 402, scale: 0.31, skin: 0xe8c4a8, shirt: 'coat', color: 0x6a5a4a, sleeve: 0x6a5a4a, pants: 0x4a4a44, hair: { style: 'slick', color: 0xd8d8d8 }, glasses: 'round', face: { mustache: 0xd0d0d0 } });
const friend = mk('Friend', { seed: 403, scale: 0.29, skin: 0x8a5a3a, shirt: 'tee', color: 0xe84a7a, sleeve: 0xe84a7a, pants: 0x3a4a6a, hair: { style: 'curly', color: 0x1a1210 }, face: { lashes: true } });
const mom = mk('Mom', { seed: 404, scale: 0.31, skin: 0xf0cdb0, shirt: 'jacket', color: 0x8a6a8a, sleeve: 0x8a6a8a, pants: 0x3a3a44, hair: { style: 'bob', color: 0x3a2418 } });
const kid1 = mk('Kid1', { seed: 405, scale: 0.27, skin: 0xe8c0a0, shirt: 'tee', color: 0xf0b030, sleeve: 0xf0b030, pants: 0x3a4a6a, hair: { style: 'swoop', color: 0x6a4a2a } });
const kid2 = mk('Kid2', { seed: 406, scale: 0.28, skin: 0xd8a888, shirt: 'puffer', color: 0x4a7ad0, sleeve: 0x4a7ad0, pants: 0x2a2a30, hair: { style: 'pixie', color: 0x2a1a10 } });
const kid3 = mk('Kid3', { seed: 407, scale: 0.27, skin: 0xf2d4bc, shirt: 'tee', color: 0x7ac85a, sleeve: 0x7ac85a, pants: 0x5a4a3a, hair: { style: 'bob', color: 0xc89a4a } });
const CAST = [mira, hal, friend, mom, kid1, kid2, kid3];
const dog = makeDog({ old: true, seed: 7, scale: 0.82 }); dog.name = 'Biscuit'; dog.add(contactShadow(1.1)); scene.add(dog); rimShade(dog);
const crust = bread(0.16), crust2 = bread(0.16); scene.add(crust); scene.add(crust2);
const handMark = new THREE.Object3D(); scene.add(handMark);
const lensFx = addLens(stage);
const end = endCard({ t0: ve('who') + 0.9, teaser: 'Who waited for YOU? Tell them below 👇', cta: 'FOLLOW', share: 'Send this to the one who always waited for you' });
const T = storyTools(stage, TL, { M: [mira], H: [hal], F: [friend] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /biscuit|mira|you/i, key: /four|gate|walk|walks|long way|two taps|paw/i, red: /saturday|late|tried|not ready|last|five/i });
const CUTS = [['dip', s(3) - 0.15, { half: 0.16, max: 0.7 }], ['dip', s(4) - 0.15, { half: 0.16, max: 0.7 }], ['dip', ST.GATE4[0] - 0.1, { half: 0.14, max: 0.6 }], ['dip', s(5) - 0.15, { half: 0.16, max: 0.7 }], ['dip', s(6) - 0.15, { half: 0.16, max: 0.7 }],
  ['dip', s(7) - 0.2, { half: 0.2, max: 0.75 }], ['dip', s(8) - 0.2, { half: 0.2, max: 0.75 }], ['dip', s(10) - 0.2, { half: 0.2, max: 0.7 }], ['dip', s(11) - 0.25, { half: 0.25, max: 0.75 }], ['dip', ST.CITY11[0] - 0.12, { half: 0.14, max: 0.7 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const tint = document.getElementById('tint');
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const K = (cam, look, fov = 40) => ({ cam, look, fov, raw: true });
const facing = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
const putDog = (x, z, ry, y = 0) => { dog.visible = true; dog.position.set(x, y, z); dog.rotation.set(0, ry, 0); };
const dogHead = () => dog.userData.headP();
const collarP = () => dog.userData.tag.getWorldPosition(v3(0, 0, 0));
const handP = (av = mira, h = 'R') => { grip(av, handMark, { hand: h, kind: 'fist' }); av.updateMatrixWorld(true); return handMark.getWorldPosition(v3(0, 0, 0)); };
const paw = (leg = 0, k = 1) => { const L = dog.userData.legs[leg]; L.hip.rotation.x = -1.05 * k; L.knee.rotation.x = 0.35 * k; };
const day = (id, text, t0, dur = 2.4, color = '#ffffff') => T.S(id, text, null, t0, { x: 540, y: 300, size: 92, color, dur, rot: 0, anim: 'none' });
const walkDog = (t, u, o = {}) => dog.userData.pose(t, { walk: u, speed: o.speed ?? 0.8, wag: o.wag ?? 0.4, tongue: o.tongue, brows: o.brows ?? 'flat', tired: o.tired });
const hideAll = () => { CAST.forEach(a => { a.visible = false; }); [dog, crust, crust2, leashLive, flyer, phone, tapeRoll, ...handBal].forEach(o => o.visible = false); leashLoop.visible = true; leashClip.visible = true; crustPost.visible = false; };
const GATE_SPOT = v3(0.6, 0, -4.35);
const gateShot = (u, o = {}) => K(v3(lerp(0.35, 0.15, E.inOut(u)), o.h ?? 0.8, lerp(0.2, -0.6, E.inOut(u)) + (o.back ?? 0)), v3(-0.2, o.ly ?? 1.5, GZ - 0.6), o.fov ?? 52);
window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); tint.style.opacity = 0;
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let C2, mood = 'golden', sky = 'gold', inside = false, night = 0, lo = { t, grain: 0.045, ca: 0.2 }, bloom = 0.35, lift = null, autumn = false, cityS = false;
  setClock(4, 0);
  switch (sc.id) {
    case 1: { // HOOK - the clock 3:59 to 4:00, then low behind Biscuit at the gate
      setClock(3, t < ST.FOUR1 ? 59 : 60); putDog(GATE_SPOT.x, GATE_SPOT.z, Math.PI); dog.userData.pose(t, { sit: 1, wag: t > ST.BELL1 + 0.3 ? 0.35 : 0.1, look: [0, 0.12], brows: 'worried', earUp: t > ST.BELL1 ? 0.3 : 0 });
      T.S('hook', 'HE WAITED HERE', null, 0.0, { x: 540, y: 250, size: 86, color: '#ffffff', dur: 5.6, rot: 0, anim: 'none' }); T.S('hook2', 'EVERY DAY AT 4:00', null, 0.0, { x: 540, y: 350, size: 86, color: '#ffd24a', dur: 5.6, rot: 0, anim: 'none' });
      if (t < ST.CLOCK1[1]) { C2 = K(v3(0.2, 3.0, GZ + 2.2), v3(0, 3.05, GZ), 34); lo.focusOn = clock.position.clone(); }
      else { C2 = gateShot(clamp((t - ST.CLOCK1[1]) / 4.5)); lo.focusOn = dogHead(); }
      break; }
    case 2: { // BOND - kids out, Mira runs to him, two taps, paw, the long way home: bakery, pond
      if (t < ST.BAKERY2[0]) {
        const run2 = clamp((t - ST.RUN2[0]) / (ST.RUN2[1] - ST.RUN2[0]));
        [[kid1, -0.8, 405, 0.2], [kid2, 0.7, 406, 0.5], [kid3, 1.6, 407, 0.8]].forEach(([k, x, sd, d0]) => { const u = clamp((t - s(2) - d0) / 3.2); put(k, x + u * 3 * Math.sign(x), lerp(-16, -3, u), facing(v3(x, 0, -16), v3(x + 3 * Math.sign(x), 0, -3))); act(k, 'smile', mix(walk(u * 13 / 0.3 * 0.3, 0.9, 0.7), bodyLife(t, sd)), 0.4); });
        const mp = v3(lerp(-0.3, -1.0, E.out(run2)), 0, lerp(-15, -5.05, E.out(run2)));
        put(mira, mp.x, mp.z, run2 < 1 ? 0 : facing(mp, postL.position));
        const tapK = t > ST.TAP2[0] - 0.3 && t < ST.TAP2[1] + 0.25 ? 1 : 0, tapBob = tapK * Math.max(0, Math.sin((t - ST.TAP2[0]) * Math.PI / 0.28 * 2)) * 0.25;
        act(mira, t > vs('hey') - 0.2 ? 'beam' : 'happy', mix(run2 < 1 ? run(run2 * 10, 1.0, 0.8) : bodyLife(t, 401), talkBeats(t, VO.hey), lookAt(mira, run2 < 1 ? dogHead() : t < ST.TAP2[1] + 0.2 ? postL.position.clone().add(v3(0, 0.6, 0)) : dogHead()), tapK ? { armRx: -1.35 - tapBob, elbowRx: -0.5 } : {}), 0.5);
        const dU = clamp((t - ST.TAP2[1]) / 0.6), dP = GATE_SPOT.clone().lerp(v3(-0.3, 0, -4.5), E.inOut(dU)); putDog(dP.x, dP.z, facing(dP, mp)); dog.userData.pose(t, { sit: t < ST.PAW2 + 1.2 && (dU <= 0 || dU >= 1) ? 1 : 0, walk: dU > 0 && dU < 1 ? 0.7 : 0, wag: run2 > 0.2 ? 1.0 : 0.3, look: [0, 0.25], brows: 'happy', tongue: run2 > 0.6, earUp: 0.4 });
        if (t > ST.PAW2 && t < ST.PAW2 + 1.3) paw(0, Math.min(1, (t - ST.PAW2) / 0.25));
        if (t < ST.TAP2[1] + 0.15) C2 = t < Math.min(ST.TAP2[0] - 0.4, vs('hey') - 0.1) ? K(v3(2.9, 1.45, -0.4), v3(-0.4, 1.0, -9), 46) : K(v3(-3.8, 1.55, -1.7), v3(-1.25, 1.1, GZ + 0.2), 42);   // wide on the run, then the insert on the taps
        else { C2 = K(v3(1.9, 0.95, -1.5), v3(-0.7, 0.55, -4.9), 50); lo.focusOn = dogHead(); }   // the paw on her shoe, low
        if (t > ST.PAW2 + 0.4) { leashLoop.visible = false; leashClip.visible = false; setLeash(handP(), collarP(), 0.25); }
        if (t > ST.TAP2[0] - 0.4 && t < ST.TAP2[1] + 0.15) lo.focusOn = postL.position.clone().add(v3(0, 0.0, 0.3));
      } else if (t < ST.POND2[0]) { // the bakery: one crust, half each
        const u = clamp((t - ST.BAKERY2[0]) / (ST.BAKERY2[1] - ST.BAKERY2[0])), stop = t > ST.CRUST2 - 0.6 && t < ST.CRUST2 + 1.0;
        const mx = lerp(11.5, 15.2, E.inOut(u)); put(mira, mx, -4.6, Math.PI / 2 + (stop ? 0.9 : 0)); act(mira, 'smile', mix(stop ? bodyLife(t, 401) : walk(mx * 2.2, 0.9, 0.7), lookAt(mira, stop ? dogHead() : v3(mx + 4, 1.2, -6)), stop ? { armRx: -0.9, elbowRx: -0.6 } : {}), 0.4);
        putDog(mx + 0.3, -3.85, Math.PI / 2); walkDog(t, stop ? 0 : 0.8, { wag: 0.8, tongue: !stop, brows: 'happy' }); if (stop) dog.userData.pose(t, { wag: 1, look: [-0.3, 0.35], brows: 'happy', tongue: false });
        if (stop) { crust.visible = true; grip(mira, crust, { hand: 'R', kind: 'fist', size: 1 }); crust2.visible = t < ST.CRUST2 + 0.4; crust2.position.copy(dogHead()).add(v3(0.08, -0.05, 0)); }
        setLeash(handP(mira, 'L'), collarP(), 0.3);
        C2 = K(v3(mx + 3.3, 1.05, -2.5), v3(mx + 0.2, 0.8, -4.3), 40); lo.focusOn = headP(mira).lerp(dogHead(), 0.5);
      } else { // the duck pond, golden
        const u = clamp((t - ST.POND2[0]) / (e(2) - ST.POND2[0])), mx = lerp(PC.x - 4.5, PC.x - 1.0, u);
        put(mira, mx, BZ - 0.15, Math.PI / 2, 0.5); act(mira, 'smile', mix(walk(mx * 2.2, 0.9, 0.6), lookAt(mira, v3(mx + 2, 0.3, BZ + 3))), 0.4);
        putDog(mx + 0.1, BZ + 0.45, Math.PI / 2, 0.5); walkDog(t, 0.7, { wag: 0.6, brows: 'happy' }); setLeash(handP(mira, 'L'), collarP(), 0.25);
        C2 = K(v3(mx + 3.4, 1.4, BZ + 6.6), v3(mx + 0.4, 0.95, BZ), 40); lo.focusOn = dogHead();
      }
      break; }
    case 3: { // INCITING - boxes on the porch, Grandpa: he stays with me, five more walks
      put(hal, HX + 2.0, HZF + 0.45, 0, T.sitY(hal, 0.75)); act(hal, 'sad', mix(T.SIT, bodyLife(t, 402, { calm: 1 }), talkBeats(t, VO.vet), lookAt(hal, t < ve('vet') ? headP(mira) : dogHead())), 0.3);
      putDog(HX + 0.7, HZF + 1.1, -0.4, 0.3); dog.userData.pose(t, { lie: 1, wag: 0.15, look: [0.3, 0.1], brows: 'sad', sleepy: 0.3 });
      put(mira, HX - 0.5, HZF + 2.15, Math.PI * 0.85, T.sitY(mira, 0.3)); act(mira, t > vs('change') - 0.1 ? 'smile' : 'worried', mix(T.SIT, bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.change), lookAt(mira, t < ve('vet') ? headP(hal) : dogHead()), t > vs('saturday') ? { armLx: -1.3, elbowLx: -0.4 } : {}), 0.3);
      put(mom, HX - 2.3, HZF + 1.4, Math.PI * 0.85, 0.3); const tap = t < ST.TAPE3 + 1.6; act(mom, 'flat', mix(bodyLife(t, 404, { calm: 1 }), tap ? { armRx: -0.9 + Math.sin(t * 9) * 0.15, elbowRx: -0.8, armLx: -0.8, elbowLx: -0.7, bodyX: 0.25 } : lookAt(mom, headP(mira))), 0.3);
      if (tap) { tapeRoll.visible = true; grip(mom, tapeRoll, { hand: 'R', kind: 'fist' }); }
      if (t > ST.FIVE3) T.S('five', '5 WALKS LEFT', null, ST.FIVE3, { x: 540, y: 330, size: 92, color: '#ff4a3a', dur: 4.5, rot: 0, anim: 'auto' });
      if (t < vs('saturday')) { C2 = K(v3(HX + 0.9, 1.55, HZF + 5.8), v3(HX + 0.8, 1.1, HZF + 1.2), 56); }
      else if (t < vs('change') - 0.3) { C2 = K(v3(HX + 1.45, 0.65, HZF + 3.0), v3(HX + 0.7, 0.5, HZF + 1.1), 38); lo.focusOn = dogHead(); }   // Biscuit, unaware
      else { const h = headP(mira); C2 = K(h.clone().add(v3(0.55, 0.05, -1.6)), h.clone().add(v3(0, -0.12, 0)), 36); lo.focusOn = h; }
      break; }
    case 4: { // MON on the bridge, TUE late at the gate
      if (t < ST.GATE4[0]) {
        day('mon', 'MONDAY', s(4) + 0.1, 2.2);
        put(mira, PC.x - 0.5, BZ - 0.45, Math.PI / 2 + 0.4, T.sitY(mira, 0.5)); act(mira, 'sad', mix(T.SIT, bodyLife(t, 401, { calm: 1 }), lookAt(mira, t < s(4) + 2.4 ? v3(PC.x + 2, 0.1, BZ + 3) : dogHead())), 0.3);
        putDog(PC.x + 0.3, BZ + 0.25, Math.PI / 2 + 0.5, 0.5); dog.userData.pose(t, { lie: 1, wag: 0.1, look: [-0.2, -0.05], brows: 'sad', sleepy: 0.5, tired: 1 });
        setLeash(handP(mira, 'L'), collarP(), 0.12);
        C2 = K(v3(PC.x + 3.6, 1.25, BZ + 0.25), v3(PC.x - 0.1, 0.7, BZ), 42); lo.focusOn = dogHead();
      } else {
        day('tue', 'TUESDAY  4:02', ST.GATE4[0] + 0.05, 2.4, '#ffd24a'); setClock(4, 2);
        put(mira, GATE_SPOT.x - 0.4, GATE_SPOT.z - 0.35, -Math.PI / 2 - 0.2); act(mira, t > vs('slowpoke') - 0.1 ? 'smile' : 'worried', mix(bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.slowpoke), lookAt(mira, dogHead())), 0.3);
        const u = clamp((t - ST.GATE4[0]) / (ST.ARRIVE4 - ST.GATE4[0])), dx = lerp(-7, GATE_SPOT.x - 1.6, E.out(u));
        putDog(dx, GATE_SPOT.z + 0.2, Math.PI / 2); walkDog(t, u < 1 ? 0.7 : 0, { speed: 0.6, wag: 0.5, tongue: true, brows: 'worried', tired: 1 });
        if (u >= 1) dog.userData.pose(t, { wag: 0.5, tongue: true, brows: 'sad', tired: 1, breathe: 3, look: [-0.5, 0.2] });
        C2 = t < ST.GATE4[0] + 1.3 ? gateShot(0.3) : K(v3(4.4, 1.5, -2.0), v3(-1.4, 1.1, -4.6), 46); lo.focusOn = t < ST.GATE4[0] + 1.3 ? v3(-1.4, 1.0, GZ) : dogHead();
      }
      break; }
    case 5: { // WED - the party flyer, the empty spot, Biscuit late again
      day('wed', 'WEDNESDAY', s(5) + 0.05, 2.0); setClock(4, 1);
      const fu = clamp((t - ST.FRIEND5 + 0.8) / 0.9); put(friend, lerp(6, 1.4, E.out(fu)), -4.2, -Math.PI / 2); act(friend, 'excited', mix(fu < 1 ? run(fu * 6, 1, 0.8) : bodyLife(t, 403), talkBeats(t, t < vs('haveto') ? VO.party : VO.haveto), lookAt(friend, headP(mira)), { armRx: -1.3, elbowRx: -0.3 }), 0.6);
      flyer.visible = true; grip(friend, flyer, { hand: 'R', kind: 'fist', size: 1 });
      put(mira, GATE_SPOT.x - 0.5, GATE_SPOT.z - 0.3, t < ST.LOOK5 ? Math.PI / 2 : -Math.PI / 2); act(mira, t > ST.LOOK5 ? 'worried' : 'surprise', mix(bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.atfour), lookAt(mira, t < ST.LOOK5 ? headP(friend) : t < ST.ARRIVE5 ? v3(-9, 0.6, -4.2) : dogHead())), 0.4);
      if (t > ST.LOOK5) T.S('fri', 'FRIDAY AT 4:00', null, ST.LOOK5, { x: 540, y: 420, size: 76, color: '#ff4a3a', dur: 3.2, rot: 0, anim: 'auto' });
      if (t > ST.ARRIVE5 - 1.6) { const u = clamp((t - ST.ARRIVE5 + 1.6) / 2.6); putDog(lerp(-10, -5.5, u), GATE_SPOT.z + 0.1, Math.PI / 2); walkDog(t, 0.6, { speed: 0.5, wag: 0.3, tongue: true, brows: 'worried', tired: 1 }); }
      if (t < Math.max(ST.LOOK5, ve('haveto') + 0.1)) C2 = K(v3(1.1, 1.3, 1.3), headP(mira).lerp(headP(friend), 0.5).add(v3(0, -0.35, 0)), 40);
      else if (t < ST.ARRIVE5 - 1.6) { C2 = K(headP(mira).add(v3(-1.0, 0.0, 1.7)), headP(mira).add(v3(0, -0.15, 0)), 38); lo.focusOn = headP(mira); }
      else { C2 = K(v3(1.6, 1.4, -1.2), v3(-6, 0.6, -4.4), 44); lo.focusOn = dogHead(); }
      break; }
    case 6: { // THU - the gate is EMPTY, the hook too. Home: he lies at the door, the leash in his mouth
      if (t < ST.RUN6[0]) {
        day('thu', 'THURSDAY  4:00', s(6) + 0.05, 2.4); leashLoop.visible = false; leashClip.visible = false;
        if (t > ST.BELL6 + 1.0) { const u = clamp((t - ST.BELL6 - 1.0) / 1.4); put(mira, lerp(0, GATE_SPOT.x - 0.4, u), lerp(-9, GATE_SPOT.z - 0.4, u), u < 1 ? 0 : -Math.PI / 2 + Math.sin(t * 2) * 0.6); act(mira, 'scared', mix(u < 1 ? walk(u * 8, 0.9, 0.7) : bodyLife(t, 401), talkBeats(t, VO.biscuit), lookAt(mira, v3(-8, 0.6, -4.2))), 0.4); }
        C2 = gateShot(clamp((t - s(6)) / 3.5), { fov: 50 }); lo.focusOn = v3(-1.4, 1.0, GZ);
      } else if (t < ST.HOME6[0]) { // she runs home along the sidewalk
        const u = clamp((t - ST.RUN6[0]) / (ST.RUN6[1] - ST.RUN6[0])), mx = lerp(-1, -12, u); put(mira, mx, -4.3, -Math.PI / 2); act(mira, 'scared', mix(run(-mx * 2.4, 1.0, 0.9), lookAt(mira, v3(mx - 6, 1.4, -6))), 0.6);
        C2 = K(v3(mx - 3.2, 1.4, -1.6), v3(mx, 1.1, -4.3), 44);
      } else { // home: Biscuit at the door, the leash in his mouth. Grandpa on the step.
        putDog(HX + 0.3, HZF + 0.75, 0.2, 0.3); dog.userData.pose(t, { lie: 1, headDown: 0.4, wag: 0.12, brows: 'sad', sleepy: 0.6, tired: 1, look: [0, -0.05] });
        const mp = dog.userData.muzzle.getWorldPosition(v3(0, 0, 0)); leashLive.visible = true; setLeash(mp.clone().add(v3(0.04, -0.06, 0.08)), mp.clone().add(v3(0.5, -0.3, 0.2)), 0.08);
        put(hal, HX + 1.5, HZF + 2.1, -1.2, T.sitY(hal, 0.3)); act(hal, 'sad', mix(T.SIT, bodyLife(t, 402, { calm: 1 }), talkBeats(t, VO.tried), lookAt(hal, t < vs('tried') + 1.2 ? headP(mira) : dogHead())), 0.3);
        const u = clamp((t - ST.HOME6[0]) / 1.2); put(mira, HX - 1.4, lerp(HZF + 6, HZF + 2.6, E.out(u)), Math.PI - 0.4); act(mira, 'sad', mix(u < 1 ? walk(u * 8, 0.9, 0.8) : bodyLife(t, 401, { calm: 1 }), lookAt(mira, dogHead())), 0.3);
        C2 = t < ve('tried') + 0.1 ? K(v3(HX - 1.0, 1.35, HZF + 5.2), v3(HX + 0.9, 0.75, HZF + 1.6), 52) : K(v3(HX + 0.5, 0.7, HZF + 2.7), v3(HX + 0.3, 0.5, HZF + 0.8), 36); lo.focusOn = dogHead();
      }
      break; }
    case 7: { // VALLEY - night, the floor beside him, the phone turned over, his paw on her shoe
      mood = 'night'; sky = 'night'; inside = true; night = 1; lampL.intensity = 6;
      put(mira, RO.x - 0.1, RO.z + 0.3, Math.PI / 2, T.sitY(mira, 0.05)); const flipped = t > ST.FLIP7 + 0.4;
      act(mira, 'sad', mix(T.SIT, bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.notready), lookAt(mira, flipped ? dogHead() : phone.position), { armRx: flipped ? -0.4 : -1.1, elbowRx: flipped ? -0.2 : -1.2 }), 0.3);
      phone.visible = true; if (!flipped) { grip(mira, phone, { hand: 'R', kind: 'fist' }); phScr.visible = true; phLight.intensity = t > ST.BUZZ7 ? 3 : 1; } else { phone.parent !== scene && scene.attach(phone); phone.position.copy(RO).add(v3(0.3, 0.012, 0.9)); phone.rotation.set(-Math.PI / 2, 0, 0.3); phScr.visible = false; phLight.intensity = 0; }
      putDog(RO.x + 0.9, RO.z + 0.2, -Math.PI / 2, 0.15); dog.userData.pose(t, { lie: 1, wag: 0.1, brows: 'sad', sleepy: 0.5, tired: 1, look: [0.15, 0.1] });
      if (t > ST.PAW7) paw(1, Math.min(1, (t - ST.PAW7) / 0.4) * 0.75);
      if (true) { C2 = K(v3(RO.x + 0.45, 1.5, RO.z + 3.4), v3(RO.x + 0.4, 0.4, RO.z + 0.25), 46); lo.focusOn = headP(mira); }
      else { C2 = K(v3(RO.x + 0.55, 1.5, RO.z + 1.35), v3(RO.x + 0.5, 0.1, RO.z + 0.3), 44); lo.focusOn = dogHead(); }
      lift = { lift: 1.3, liftGamma: 0.8, camFill: 5 };
      break; }
    case 8: { // CHOICE - the party waits at four. She walks the other way. The leash clips on: I'll come to you.
      day('fri', 'FRIDAY  3:55', s(8) + 0.05, 2.4, '#ffd24a');
      if (t < ST.PARTY8[1]) {
        [[friend, 12.8, 9.6, 403], [kid1, 14.2, 9.4, 405], [kid2, 15.6, 9.7, 406], [kid3, 11.6, 9.9, 407]].forEach(([k, x, z, sd], i) => { put(k, x, z, Math.PI - 0.2 + i * 0.1); act(k, i === 0 ? 'smile' : 'happy', mix(bodyLife(t, sd), lookAt(k, v3(4, 1.4, 0)), i === 0 ? { armLx: -1.5, elbowLx: -1.4 } : {}), 0.4); if (i < 3) { handBal[i].visible = true; handBal[i].position.copy(handP(k, 'R')).add(v3(0, -0.95, 0)); } });
        const turnU = clamp((t - ST.TURN8) / 0.6), mx = t < ST.TURN8 ? lerp(7.2, 8.6, clamp((t - s(8)) / (ST.TURN8 - s(8)))) : lerp(8.6, 4.0, clamp((t - ST.TURN8 - 0.5) / 2.4));
        put(mira, mx, 4.2, t < ST.TURN8 ? Math.PI / 2 : lerp(Math.PI / 2, -Math.PI / 2, E.inOut(turnU))); act(mira, 'sad', mix(walk(mx * 2.2, 0.9, 0.6), lookAt(mira, t < ST.TURN8 + 0.3 ? headP(friend) : v3(-10, 1.4, 4))), 0.3);
        C2 = K(v3(4.6, 1.6, 0.7), v3(13.5, 1.0, 9.6), 42); lo.focusOn = headP(mira);
      } else {
        putDog(HX + 0.3, HZF + 0.75, 0.2, 0.3); const up = t > ST.CLIP8 + 0.3; dog.userData.pose(t, { lie: up ? 0.4 : 1, sit: up ? 0.6 : 0, wag: up ? 0.9 : 0.2, brows: up ? 'happy' : 'sad', look: [0.2, 0.25], earUp: up ? 0.4 : 0 });
        put(mira, HX + 0.15, HZF + 1.75, Math.PI, T.sitY(mira, 0.3)); act(mira, 'sad', mix(T.SIT, bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.comeyou), lookAt(mira, dogHead()), { armRx: -1.0, elbowRx: -0.6 }), 0.3);
        if (t > ST.CLIP8) setLeash(handP(), collarP(), 0.2);
        C2 = t < Math.min(ST.CLIP8 + 0.5, vs('comeyou')) ? K(v3(HX + 1.6, 0.8, HZF + 1.5), collarP(), 34) : K(v3(HX + 2.7, 0.95, HZF + 1.4), headP(mira).lerp(dogHead(), 0.5).add(v3(0, -0.1, 0)), 40); lo.focusOn = t < Math.min(ST.CLIP8 + 0.5, vs('comeyou')) ? collarP() : headP(mira);
      }
      break; }
    case 9: { // CLIMAX - the last long way at sunset. He gives the crust back. The friends follow with balloons.
      mood = 'golden'; sky = 'sunset';
      if (t < ST.POND9[0]) {
        const u = clamp((t - ST.BAKERY9[0]) / (ST.BAKERY9[1] - ST.BAKERY9[0])), stop = t > ST.GIVE9 - 1.0, mx = lerp(12.2, 13.6, E.out(Math.min(1, u * 1.6)));
        put(mira, mx, -4.7, Math.PI / 2 + (stop ? 0.6 : 0)); act(mira, stop && t > ST.GIVE9 + 0.4 ? 'sad' : 'smile', mix(stop ? bodyLife(t, 401, { calm: 1 }) : walk(mx * 2.2, 0.9, 0.5), lookAt(mira, dogHead()), stop ? { armRx: -0.95, elbowRx: -0.5 } : {}), 0.3);
        putDog(mx + 0.6, -3.95, Math.PI / 2 + (stop ? 1.2 : 0)); walkDog(t, stop ? 0 : 0.4, { speed: 0.5, wag: 0.3, brows: 'sad', tired: 1 });
        if (stop) dog.userData.pose(t, { wag: 0.3, brows: 'sad', tired: 1, look: [0, t > ST.GIVE9 ? 0.25 : -0.2], headDown: t < ST.GIVE9 ? 0.4 : 0 });
        if (stop) { crust.visible = true; if (crust.parent !== scene) scene.attach(crust); if (t < ST.GIVE9) { crust.position.copy(dogHead()).add(v3(0.12, -0.42, 0.1)); crust.rotation.set(0, 0.5, 0); } else { crust.position.copy(dogHead()).add(v3(0.05, -0.08, 0.0)).lerp(handP(), clamp((t - ST.GIVE9) / 0.8)); } }
        setLeash(handP(mira, 'L'), collarP(), 0.25);
        C2 = K(v3(mx + 3.2, 1.0, -2.6), v3(mx + 0.3, 0.75, -4.3), 40); lo.focusOn = dogHead();
      } else if (t < ST.CROWD9[0]) {
        const u = clamp((t - ST.POND9[0]) / (ST.POND9[1] - ST.POND9[0])), mx = lerp(PC.x - 3, PC.x - 1.2, u);
        put(mira, mx, BZ - 0.2, Math.PI / 2, 0.5); act(mira, 'sad', mix(walk(mx * 2.2, 0.9, 0.45), lookAt(mira, dogHead())), 0.3);
        putDog(mx + 0.15, BZ + 0.4, Math.PI / 2, 0.5); walkDog(t, 0.35, { speed: 0.45, wag: 0.4, brows: 'sad', tired: 1 }); setLeash(handP(mira, 'L'), collarP(), 0.25);
        C2 = K(v3(mx - 1.2, 1.7, BZ + 7.4), v3(mx + 0.8, 1.0, BZ), 40); lo.focusOn = headP(mira);   // against the sunset
      } else { // wide from above: the slow walk, the friends behind with the balloons
        const u = clamp((t - ST.CROWD9[0]) / (e(9) - ST.CROWD9[0])), mx = lerp(-4, -8, u);
        put(mira, mx, -4.3, -Math.PI / 2); act(mira, 'sad', mix(walk(-mx * 2.2, 0.9, 0.45), lookAt(mira, dogHead())), 0.3);
        putDog(mx - 0.1, -3.7, -Math.PI / 2); walkDog(t, 0.35, { speed: 0.45, wag: 0.4, brows: 'sad', tired: 1 }); setLeash(handP(mira, 'L'), collarP(), 0.25);
        [[friend, 3.2, 403, -4.5], [kid1, 4.2, 405, -3.9], [kid2, 5.0, 406, -4.6]].forEach(([k, off, sd, z], i) => { put(k, mx + off, z, -Math.PI / 2); act(k, 'sad', mix(walk((-mx + off) * 2.2, 0.9, 0.45), bodyLife(t, sd, { calm: 1 })), 0.3); handBal[i].visible = true; handBal[i].position.copy(handP(k, 'R')).add(v3(0, -0.95, 0)); });
        C2 = K(v3(mx - 6.5, lerp(6.0, 7.5, u), 5.5), v3(mx + 1.6, 0.6, -4.2), 44);
      }
      break; }
    case 10: { // TWIST - Saturday morning, the car packed. Two taps on the porch post, the last paw.
      mood = 'bright'; sky = 'morning'; day('sat', 'SATURDAY', s(10) + 0.05, 2.0);
      put(mira, POSTX[0] + 0.55, HZF + 1.65, 0, T.sitY(mira, 0.3)); const tapK = t > ST.TAP10[0] - 0.3 && t < ST.TAP10[1] + 0.25 ? 1 : 0;
      act(mira, 'sad', mix(T.SIT, bodyLife(t, 401, { calm: 1 }), talkBeats(t, VO.yourturn), lookAt(mira, tapK ? v3(POSTX[0], 0.9, HZF + 1.8) : dogHead()), tapK ? { armRx: -1.2 - Math.max(0, Math.sin((t - ST.TAP10[0]) * Math.PI / 0.28 * 2)) * 0.25, armRz: -0.5, elbowRx: -0.4 } : {}), 0.3);
      putDog(POSTX[0] + 0.6, HZF + 2.55, Math.PI, 0); dog.userData.pose(t, { sit: 1, wag: 0.5, brows: 'sad', look: [0.15, 0.3], tired: 1 });
      if (t > ST.PAW10) paw(0, Math.min(1, (t - ST.PAW10) / 0.3) * 0.9);
      put(hal, HX + 0.1, HZF + 0.35, 0, 0.3); act(hal, 'sad', mix(bodyLife(t, 402, { calm: 1 }), lookAt(hal, headP(mira))), 0.2);
      put(mom, HX + 2.6, -2.4, Math.PI * 0.95); act(mom, 'sad', mix(bodyLife(t, 404, { calm: 1 }), lookAt(mom, headP(mira))), 0.2);
      if (t < ST.TAP10[1] + 0.3) { C2 = K(v3(POSTX[0] - 1.5, 1.0, HZF + 3.8), v3(POSTX[0] + 0.3, 0.8, HZF + 1.9), 42); lo.focusOn = v3(POSTX[0], 0.85, HZF + 1.8); }
      else if (t < vs('yourturn') + 1.4) { C2 = K(v3(POSTX[0] + 3.3, 0.95, HZF + 3.9), v3(POSTX[0] + 0.45, 0.55, HZF + 2.1), 46); lo.focusOn = dogHead(); }
      else { C2 = K(v3(POSTX[0] + 2.0, 1.45, HZF + 4.3), headP(mira).lerp(dogHead(), 0.3), 44); lo.focusOn = headP(mira); }
      break; }
    case 11: { // ENDING - autumn: only the leash on the hook, a crust on the post. The city: she taps a strange gate twice.
      if (t < ST.CITY11[0]) {
        mood = 'whisper'; sky = 'autumn'; autumn = true; crustPost.visible = true; T.S('later', 'MONTHS LATER  4:00', null, s(11) + 0.05, { x: 540, y: 300, size: 80, color: '#ffffff', dur: 2.6, rot: 0, anim: 'none' });
        C2 = gateShot(clamp((t - s(11)) / 3.2), { fov: 48, ly: 1.5 }); C2.cam.y = 0.9; lo.focusOn = v3(-1.5, 1.0, GZ + 0.35);
      } else {
        mood = 'bright'; sky = 'city'; cityS = true;
        const u = clamp((t - ST.CITY11[0]) / 0.5); put(mira, CX - 0.6, lerp(GZ - 1.4, GZ + 0.7, E.out(u)), u < 1 ? 0 : -Math.PI / 2 - 0.3);
        const tapK = t > ST.TAP11[0] - 0.3 && t < ST.TAP11[1] + 0.25 ? 1 : 0; act(mira, 'sad', mix(u < 1 ? walk(u * 6, 0.9, 0.6) : bodyLife(t, 401, { calm: 1 }), lookAt(mira, t < ST.TAP11[1] + 0.6 ? cpost.position.clone().add(v3(0, 0.3, 0)) : v3(CX - 1.4, 0.3, GZ + 1.5)), tapK ? { armRx: -1.35 - Math.max(0, Math.sin((t - ST.TAP11[0]) * Math.PI / 0.28 * 2)) * 0.25, elbowRx: -0.5 } : {}), 0.3);
        const h = headP(mira); C2 = K(v3(CX + 1.4, 1.25, GZ + 3.0), h.clone().lerp(cpost.position.clone().add(v3(0, 0.6, 0)), 0.35).add(v3(0, -0.2, 0)), 42); lo.focusOn = h;
        T.S('q', 'WHO WAITED', null, vs('who') - 0.05, { x: 540, y: 290, size: 92, color: '#ffffff', dur: 6, rot: 0, anim: 'auto' }); T.S('q2', 'FOR YOU?', null, vs('who') + 0.15, { x: 540, y: 400, size: 104, color: '#ffd24a', dur: 6, rot: 0, anim: 'auto' });
      }
      break; }
  }
  // ---------- world state ----------
  for (const k in SK) SK[k].visible = k === sky; stage.sky = SK[sky]; ns.visible = sky === 'night'; if (ns.visible) ns.userData.update?.(t, camera);
  const sunPos = { gold: v3(80, 34, 60), sunset: v3(90, 8, -160), morning: v3(-80, 40, 60), autumn: v3(60, 20, 80), city: v3(-60, 50, 60), night: v3(0, -50, 0) }[sky];
  sunG.visible = sky === 'gold' || sky === 'sunset'; sunG.position.copy(camera.position).add(sunPos);
  scene.fog.color.set({ gold: 0xf0c898, sunset: 0xe89a6a, morning: 0xdce8f0, autumn: 0xc8b8a0, city: 0xc8d0d8, night: 0x1a2440 }[sky]); scene.fog.near = sky === 'city' ? 40 : 60; scene.fog.far = sky === 'autumn' ? 180 : 260;
  sunKey.intensity = sky === 'sunset' ? 1.2 : sky === 'gold' ? 0.45 : 0; sunKey.color.set(sky === 'sunset' ? 0xff9a5a : 0xffe0b8); sunKey.position.copy(sunPos.clone().normalize().multiplyScalar(60)).add(camera.position);
  crownMats.forEach(([m, c]) => m.color.copy(autumn ? new THREE.Color(0xd8842a).lerp(c, 0.15) : c));
  fall.visible = autumn; dust.visible = sky === 'gold' || sky === 'sunset'; flock.visible = !inside && !cityS;
  ducks.forEach((d, i) => { const a = t * 0.12 + i * 1.6, r = 2.4 + i * 0.6; d.position.set(PC.x + Math.cos(a) * r, 0.04 + Math.sin(t * 2 + i) * 0.01, PC.z + Math.sin(a) * r * 0.7 + 0.6); d.rotation.y = -a; d.userData.hd.rotation.z = Math.sin(t * 1.7 + i) * 0.2; });
  if (sc.id !== 3) tapeRoll.visible = false;
  pcar.visible = sc.id === 10;
  BOXES.forEach(b => b.visible = sc.id === 3 || sc.id === 6 || sc.id === 7 || sc.id === 8);
  porchBal.forEach(b => b.visible = sc.id === 8 || sc.id === 9);
  updateAll([dust, flock, fall, chim, bunt, ...rip], t);
  if (!C2) C2 = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  if (window.COVER) { hideAll(); setClock(4, 0); putDog(GATE_SPOT.x, GATE_SPOT.z, 0.25); dog.userData.pose(1.2, { sit: 1, wag: 0.2, look: [0, 0.25], brows: 'sad', tired: 1 }); C2 = K(v3(1.0, 0.75, -2.7), v3(0.45, 0.62, GZ), 50); lo.focusOn = dogHead(); }
  if (window.CAMOVR) C2 = window.CAMOVR(t, C2, v3);
  lensFx.set(lo);
  // FLOAT: every locked-off shot drifts slowly around its look point (a calm handheld feel). dog1 film-gate lesson: static shots read as a slideshow
  if (C2 && C2.raw && !window.COVER) { const off = C2.cam.clone().sub(C2.look), d0 = off.length(), a = Math.sin(t * 0.55) * 0.1 + Math.sin(t * 0.29 + 1) * 0.06; off.applyAxisAngle(v3(0, 1, 0), a); off.multiplyScalar(1 - 0.1 * Math.sin(t * 0.4)); C2 = { ...C2, cam: C2.look.clone().add(off).add(v3(0, Math.sin(t * 0.37) * 0.04 * Math.min(1, d0 / 3), 0)) }; }
  const r = T.finish(t, C2, { mood, night, HL, inside, bloom: sky === 'sunset' ? 0.5 : bloom, ...(lift || {}) });
  cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
