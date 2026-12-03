// gifts1 "In This Town, Every Gift Shows How Much Love It Took" — batch 2026-12-03, story 2. humor: NONE. Quiet, emotional. No badge.
// Locations: Lanternby snowy street with paper lanterns (x 0: dusk for the rule, morning for the ending) · school hall with the tree (x 2600)
//   · Sadie's tiny kitchen at night (x 5200) · Preston's big empty villa at night (x 7800)
// Skill pass (MANDATORY): background → makeWorld({snow}) + horizonRing + building row + treePine (big-worlds, mood-skies); life → snowfall,
//   swaying paper lanterns, chimney smoke, motes, birds (living-worlds); surfaces → snow texture, newspaper/knit canvas textures (fine-details);
//   interiors → buildRoom classroom / kitchen / living (interiors); props → hand-props grip (needles, hat, parcel, phone, note);
//   people → body-motion bodyLife/talkBeats + acting lookAt/listen; the LOVE NUMBER = gold stickers pinned to the gift (hud/motion-presets),
//   counter roll 1 → 9,999 with silence before it; cinematic-lens DOF + light shafts in the hall; ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, table } from '../../shared/prop_kit.js';
import { smoke, birds, motes, windSway, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, listen } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip, place } from '../../shared/hand_kit.js';
import { useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x5a6aa8, 0xf0b890, 3000); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0xb8b8cc, 60, 650);
const ns = nightSky({ seed: 21, moonAz: 0.6, moonEl: 0.4, moonSize: 1.2 }); scene.add(ns);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.9, depthWrite: false }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef3fa'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(150,170,205,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(8, 6);

// ================= LANTERNBY STREET (x 0) =================
const town = makeWorld({ center: v3(0, 0, -20), radius: 170, style: 'town', seed: 91, snow: true, clear: [{ x: 0, z: -10, r: 32 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 330, kind: 'hills', color: 0xd8e0ec, fogColor: 0xb8b8cc, seed: 8 }));
const snowGround = new THREE.Mesh(new THREE.PlaneGeometry(120, 80), new THREE.MeshStandardMaterial({ color: 0xd8e0ee, roughness: 0.95, map: snowTex })); snowGround.rotation.x = -Math.PI / 2; snowGround.position.set(0, 0.02, -10); snowGround.receiveShadow = true; snowGround.name = 'ok:snow'; scene.add(snowGround);
const ROW = [[-15, 0xc8a890], [-6, 0xa8b8c8], [3, 0xb89a8a], [12, 0xc8c0a0]];
const houses = ROW.map(([x, w], i) => { const h = building({ w: 8, h: 6.2, d: 7, wallColor: w, roofColor: 0xeef2f8, wall: 'brick', windowRows: 2, windowCols: 2, lit: 0.6, doorSide: 1, chimney: true, seed: 70 + i }); h.position.set(x, 0, -16); scene.add(h); return h; });
for (const [x, z, s] of [[-26, -6, 1], [24, -8, 2], [-32, -26, 3], [31, -27, 4]]) { const tr = treePine(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
// paper lanterns strung over the street (they sway)
const lanterns = []; for (let row = 0; row < 3; row++) for (let i = 0; i < 9; i++) { const g = new THREE.Group(); const col = [0xff5a3a, 0xffb03a, 0xff7a5a][((i + row) % 3)];
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.9, roughness: 0.8 })); body.scale.y = 1.25; body.position.y = -0.45; g.add(body);
  for (const y of [-0.05, -0.85]) { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.08, 10), mat(0x2a1a10)); cap.position.y = y; g.add(cap); }
  g.position.set(-16 + i * 4, 6.4 - Math.sin(i / 8 * Math.PI) * 0.6, -4 - row * 5); windSway(g, i + row * 9, 0.6); scene.add(g); lanterns.push(g); }
const snow = fallField(1800, 60, 22, 0xffffff, 0.11, 0.9); snow.position.set(0, 0, -8);
const chimneys = houses.map(h => smoke(h.localToWorld(v3(-2.6, 7.4, -1.5)), { height: 5 })); chimneys.forEach(s => scene.add(s));
const streetLife = [snow, ...chimneys, ...lanterns, birds(6, v3(0, 24, -30), 20, 3)]; streetLife.forEach(o => { if (!o.parent) scene.add(o); });
// hook props: the huge box (2) and a tiny envelope (4,500) on a bench in front of Sadie's house
const bench = rbox(2.4, 0.5, 0.8, 0.05, mat(0x6a4a30)); bench.position.set(-6, 0.25, -11); scene.add(bench);
const bigBox = new THREE.Group(); { const b = rbox(1.2, 1.0, 1.0, 0.04, mat(0x2a8ad8, { roughness: 0.5 })); b.position.y = 0.5; bigBox.add(b); const r1 = rbox(1.22, 1.02, 0.14, 0.02, mat(0xffd23a, { metalness: 0.5, roughness: 0.3 })); r1.position.y = 0.5; bigBox.add(r1); const r2 = rbox(0.14, 1.02, 1.02, 0.02, mat(0xffd23a, { metalness: 0.5, roughness: 0.3 })); r2.position.y = 0.5; bigBox.add(r2); }
bigBox.position.set(-6.5, 0.5, -11); scene.add(bigBox);
const envelope = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.02, 0.24), new THREE.MeshStandardMaterial({ map: txt(180, 120, (c, W, H) => { c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, W, H); c.strokeStyle = '#b8a080'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(W / 2, H * 0.6); c.lineTo(W, 0); c.stroke(); c.fillStyle = '#c0302a'; c.font = '28px Comic Sans MS'; c.fillText('♥ for Mom', 30, H - 20); }) }));
envelope.position.set(-5.1, 0.52, -10.9); envelope.rotation.y = 0.3; scene.add(envelope);
// montage props: gas-station flowers, grandma's soup
const flowers = new THREE.Group(); { const wrap = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.45, 10, 1, true), new THREE.MeshStandardMaterial({ color: 0xd8e8f0, side: THREE.DoubleSide, transparent: true, opacity: 0.8 })); wrap.rotation.x = Math.PI; wrap.position.y = 0.22; flowers.add(wrap);
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), mat([0xff4a6a, 0xffd23a, 0xff8ad0][i % 3])); f.position.set(Math.cos(i * 1.3) * 0.08, 0.48, Math.sin(i * 1.3) * 0.08); flowers.add(f); }
  const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.08), new THREE.MeshBasicMaterial({ color: 0xffd23a })); tag.position.set(0.1, 0.2, 0.12); flowers.add(tag); } scene.add(flowers);
const soup = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.11, 0.12, 18), mat(0xf4f0e8)); soup.add(b); const s2 = new THREE.Mesh(new THREE.CircleGeometry(0.14, 18), mat(0xd8902a)); s2.rotation.x = -Math.PI / 2; s2.position.y = 0.05; soup.add(s2); } scene.add(soup);
const steam = smoke(v3(0, 0, 0), { height: 0.7 }); scene.add(steam);
// ending: the small box at Sadie's door (house 1 at x -6)
const smallBox = new THREE.Group(); { const b = rbox(0.4, 0.3, 0.4, 0.03, mat(0xc8302a)); b.position.y = 0.15; smallBox.add(b); const rb = rbox(0.42, 0.31, 0.07, 0.01, mat(0xf4f0e8)); rb.position.y = 0.15; smallBox.add(rb);
  const card = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.2), new THREE.MeshStandardMaterial({ map: txt(240, 160, (c, W, H) => { c.fillStyle = '#fffbea'; c.fillRect(0, 0, W, H); c.fillStyle = '#3a2a1a'; c.font = 'bold 40px Comic Sans MS'; c.textAlign = 'center'; c.fillText('THANK YOU', W / 2, 70); c.font = '30px Comic Sans MS'; c.fillText('— P.', W / 2, 120); }) }));
  card.position.set(0, 0.42, 0.1); card.rotation.x = -0.4; smallBox.add(card); }
smallBox.position.set(-6 + 2.2, 0.05, -11.9); scene.add(smallBox);

// ================= SCHOOL HALL (x 2600) =================
const HX = 2600; const hall = buildRoom('classroom', { w: 14, d: 11, h: 5.6, seed: 3 }); hall.group.position.set(HX, 0, 0); scene.add(hall.group);
hall.group.children.forEach(o => { if (o.position.z > -2 && o.position.z < 4.5 && !o.isLight && o.type !== 'Mesh') o.visible = false; });   // clear the desks out of the middle: the kids stand in a circle
const htree = new THREE.Group(); { const g2 = mat(0x2a6a3a, { roughness: 0.8 }); for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(1.5 - i * 0.32, 1.6, 10), g2); c.position.y = 1.1 + i * 0.85; c.castShadow = true; htree.add(c); }
  const st = new THREE.Mesh(new THREE.OctahedronGeometry(0.25), new THREE.MeshStandardMaterial({ color: 0xffd23a, emissive: 0xffc020, emissiveIntensity: 1.5 })); st.position.y = 4.5; htree.add(st);
  for (let i = 0; i < 50; i++) { const a = i * 2.4, y = 0.6 + hash(i) * 3.3, r = (1.5 - (y - 0.6) * 0.36) * 0.92; const c = [0xff3a3a, 0xffd23a, 0x3aa0ff, 0xff8ad0][i % 4]; const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.2 })); b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); htree.add(b); } }
htree.position.set(HX + 4.8, 0, -3.6); scene.add(htree);
const rays = godRays({ pos: v3(HX - 6.5, 5, -2), dir: v3(1, -0.7, 0.3), length: 10, radius: 1.2, count: 4, opacity: 0.08 }); scene.add(rays);
const hallLife = [motes(80, { x0: HX - 6, x1: HX + 6, y0: 0.4, y1: 4.5, z0: -4, z1: 4 }, 0xfff0d0, 0.04, 5)]; hallLife.forEach(o => scene.add(o));
const nameSlip = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.16), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, map: txt(260, 100, (c, W, H) => { c.fillStyle = '#fffbea'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a1a2a'; c.font = 'bold 54px Comic Sans MS'; c.textAlign = 'center'; c.fillText('PRESTON', W / 2, 70); }) }));
scene.add(nameSlip);
const phoneBox = new THREE.Group(); { const b = rbox(0.5, 0.12, 0.3, 0.02, mat(0x111118, { roughness: 0.3 })); b.position.y = 0.06; phoneBox.add(b); const sc2 = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.24), new THREE.MeshStandardMaterial({ color: 0x2a3a5a, emissive: 0x3a5a9a, emissiveIntensity: 0.6, roughness: 0.1 })); sc2.rotation.x = -Math.PI / 2; sc2.position.y = 0.125; phoneBox.add(sc2); }
scene.add(phoneBox);
const parcel = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.22, 0.32), new THREE.MeshStandardMaterial({ map: txt(256, 256, (c, W, H) => { c.fillStyle = '#e8e4d8'; c.fillRect(0, 0, W, H); c.fillStyle = '#3a3a3a'; c.font = 'bold 30px Georgia'; c.fillText('LANTERNBY', 20, 36); for (let y = 52; y < H; y += 12) { c.fillStyle = `rgba(40,40,40,${0.35 + hash(y) * 0.3})`; c.fillRect(12 + hash(y) * 20, y, 100 + hash(y + 1) * 120, 5); } c.strokeStyle = '#c0302a'; c.lineWidth = 6; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.stroke(); }), roughness: 0.9 }));
scene.add(parcel);
// the knitted hat: lumpy half-sphere + ribbed band + pom-pom; hat.userData.grow(k) shows a half-made hat
function knitHat() { const g = new THREE.Group(); const knit = txt(256, 256, (c, W, H) => { c.fillStyle = '#b8282a'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 10) for (let x = 0; x < W; x += 12) { c.fillStyle = `rgba(255,255,255,${0.06 + hash(x * 7 + y) * 0.08})`; c.beginPath(); c.ellipse(x + 3, y + 5, 3, 5, 0.5, 0, 7); c.fill(); c.beginPath(); c.ellipse(x + 9, y + 5, 3, 5, -0.5, 0, 7); c.fill(); } }); knit.wrapS = knit.wrapT = THREE.RepeatWrapping; knit.repeat.set(3, 2);
  const km = new THREE.MeshStandardMaterial({ map: knit, roughness: 1 }); const geo = new THREE.SphereGeometry(0.3, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2); const P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), n = 1 + (hash(Math.round(x * 40) * 13 + Math.round(z * 40)) - 0.5) * 0.12 + Math.sin(x * 14) * 0.03; P.setXYZ(i, x * n + y * 0.12, y * n * 1.1, z * n); } geo.computeVertexNormals();   // lumpy + leaning: handmade
  const dome = new THREE.Mesh(geo, km); dome.castShadow = true; g.add(dome); const band = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.05, 8, 28), km); band.rotation.x = Math.PI / 2; band.position.y = 0.02; g.add(band);
  const pom = new THREE.Mesh(new THREE.IcosahedronGeometry(0.08, 1), new THREE.MeshStandardMaterial({ color: 0xf4e8e0, roughness: 1, flatShading: true })); pom.position.set(0.05, 0.36, 0); g.add(pom);
  g.userData.grow = k => { dome.scale.set(1, Math.max(0.05, k), 1); pom.visible = k > 0.95; }; return g; }
const hat = knitHat(); scene.add(hat); const hat2 = knitHat(); scene.add(hat2);   // hat2 = the half-made one on the needles
const needles = new THREE.Group(); for (const s of [-1, 1]) { const n = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.55, 6), mat(0xd8c8a0, { metalness: 0.3 })); n.rotation.z = s * 0.5; n.position.x = s * 0.06; needles.add(n); } scene.add(needles);
// ================= SADIE'S KITCHEN (x 5200, night) =================
const KX = 5200; const kitchen = buildRoom('kitchen', { w: 8, d: 7, h: 4.2, seed: 7, wall: 0xc8c0a8 }); kitchen.group.position.set(KX, 0, 0); scene.add(kitchen.group);
if (kitchen.group.userData.windowGlass) kitchen.group.userData.windowGlass.material.color.set(0x1a2448);
// the room_kit table + chairs are built for adults (table top 1.25 m) → an 11-year-old disappears behind it: stool + armchair instead (gifts1 lesson)
kitchen.group.children.forEach(o => { const p = o.position; if ((Math.abs(p.x) < 0.01 && Math.abs(p.z - 0.5) < 0.01) || (Math.abs(Math.abs(p.x) - 1.6) < 0.01 && Math.abs(p.z - 0.5) < 0.01)) o.visible = false; });
const stool = rbox(0.6, 0.55, 0.6, 0.05, mat(0x8a5a32)); stool.position.set(KX - 0.6, 0.275, 0.8); scene.add(stool);
const armchair = new THREE.Group(); { const m2 = mat(0x6a7a5a, { roughness: 1 }); const seat = rbox(1.2, 0.7, 1.1, 0.1, m2); seat.position.y = 0.35; armchair.add(seat); const back = rbox(1.2, 1.2, 0.25, 0.1, m2); back.position.set(0, 0.9, -0.45); armchair.add(back); for (const x of [-0.55, 0.55]) { const a = rbox(0.18, 0.5, 1.1, 0.06, m2); a.position.set(x, 0.85, 0); armchair.add(a); } }
armchair.position.set(KX + 1.5, 0, 0.4); armchair.rotation.y = -0.6; scene.add(armchair);
const lamp = new THREE.PointLight(0xffc070, 6, 6, 1.6); lamp.position.set(KX, 2.2, 0.6); scene.add(lamp); const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); bulb.position.copy(lamp.position); scene.add(bulb);
const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.9), new THREE.MeshStandardMaterial({ map: txt(140, 180, (c, W, H) => { c.fillStyle = '#fffbea'; c.fillRect(0, 0, W, H); c.fillStyle = '#c0302a'; c.fillRect(0, 0, W, 40); c.fillStyle = '#fff'; c.font = 'bold 26px Arial'; c.textAlign = 'center'; c.fillText('DECEMBER', W / 2, 29); c.fillStyle = '#334'; c.font = '14px Arial'; for (let i = 0; i < 28; i++) { c.fillText(String(i + 1), 16 + (i % 7) * 18, 62 + Math.floor(i / 7) * 28); if (i < 21) { c.strokeStyle = '#c0302a'; c.beginPath(); c.moveTo(8 + (i % 7) * 18, 50 + Math.floor(i / 7) * 28); c.lineTo(24 + (i % 7) * 18, 66 + Math.floor(i / 7) * 28); c.stroke(); } } }) }));
cal.position.set(KX + 1.6, 2.0, -3.44); scene.add(cal);
const kLife = [motes(30, { x0: KX - 3, x1: KX + 3, y0: 0.5, y1: 3, z0: -2.5, z1: 2.5 }, 0xffe0b0, 0.03, 4)]; kLife.forEach(o => scene.add(o));
// ================= PRESTON'S VILLA (x 7800, night) =================
const VX = 7800; const villa = buildRoom('living', { w: 14, d: 11, h: 5.6, seed: 12, wall: 0xdfe4ea, floor: 0xc8c8cc }); villa.group.position.set(VX, 0, 0); scene.add(villa.group);
if (villa.group.userData.windowGlass) villa.group.userData.windowGlass.material.color.set(0x0e1630);
villa.group.children.forEach(o => { const p = o.position; if ((Math.abs(p.x) < 0.01 && Math.abs(p.z - 0.5) < 0.01) || (Math.abs(Math.abs(p.x) - 1.8) < 0.01 && Math.abs(p.z - 0.8) < 0.01)) o.visible = false; });
const desk = table({ w: 2.2, d: 1.0, h: 0.85 }); desk.position.set(VX + 1.5, 0, -2.2); scene.add(desk);
const note = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.24), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, map: txt(240, 170, (c, W, H) => { c.fillStyle = '#fffbea'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a1a2a'; c.font = 'bold 30px Comic Sans MS'; c.fillText('Can we just', 16, 60); c.fillText('have dinner?', 16, 100); c.font = '24px Comic Sans MS'; c.fillText('— P', 150, 150); }) }));
scene.add(note); const vLife = [motes(30, { x0: VX - 5, x1: VX + 5, y0: 0.5, y1: 4, z0: -4, z1: 3 }, 0xdfe8ff, 0.03, 2)]; vLife.forEach(o => scene.add(o));

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const sadie = mk('Sadie', { seed: 21, scale: 0.31, skin: 0xf4d4bc, shirt: 'coat', color: 0x8a8a8e, sleeve: 0x8a8a8e, pants: 0x4a3a3a, hair: { style: 'ponytail', color: 0xc0402a }, freckles: true, lashes: true, face: {} });
const preston = mk('Preston', { seed: 22, scale: 0.33, skin: 0xf2d6c0, shirt: 'puffer', color: 0x1e2230, sleeve: 0x1e2230, pants: 0x2a2a32, hair: { style: 'slick', color: 0xe8cc78 }, face: {} });
const mom = mk('Mom', { seed: 23, scale: 0.42, skin: 0xf0d0b8, shirt: 'tee', color: 0x3a8a9a, sleeve: 0x3a8a9a, pants: 0x2a2a3a, apron: 0xd8e0e4, hair: { style: 'bun', color: 0x8a3a2a }, lashes: true, face: {} });
const dad = mk('Dad', { seed: 24, scale: 0.45, skin: 0xf0d4c0, shirt: 'suit', color: 0x2a2e3a, sleeve: 0x2a2e3a, pants: 0x2a2e3a, tie: 0x8a2a2a, hair: { style: 'slick', color: 0x8a7040 }, face: {} });
const nell = mk('Nell', { seed: 25, scale: 0.31, skin: 0xc8946a, shirt: 'jacket', color: 0x8a5ae0, sleeve: 0x8a5ae0, pants: 0x3a3a5a, hair: { style: 'bob', color: 0x2a1a10 }, lashes: true, face: {} });
const teacher = mk('Mrs. Wendell', { seed: 26, scale: 0.42, skin: 0xe8c0a0, shirt: 'tee', color: 0x5a7a4a, sleeve: 0x5a7a4a, pants: 0x3a3a3a, hair: { style: 'bob', color: 0x9a9a9a }, glasses: 'round', face: {} });
const kids = [0, 1, 2, 3].map(i => mk('Kid ' + i, { seed: 40 + i, scale: 0.3 + (i % 2) * 0.02, skin: [0xf2d0b0, 0x8a5a3a, 0xf0d0b8, 0xd8a880][i], shirt: i % 2 ? 'jacket' : 'puffer', color: [0x3ab07a, 0xd8b03a, 0x3a6ad8, 0xd85a3a][i], sleeve: [0x3ab07a, 0xd8b03a, 0x3a6ad8, 0xd85a3a][i], pants: 0x2a2a3a, hair: { style: ['curly', 'bun', 'swoop', 'pixie'][i], color: [0x3a2a1a, 0x1a1a1a, 0xd8b060, 0x6a3a1a][i] }, face: {} }));
const flowerMan = mk('Flower man', { seed: 50, scale: 0.43, skin: 0xe0b890, shirt: 'puffer', color: 0x4a6a3a, sleeve: 0x4a6a3a, pants: 0x2a2a3a, hat: 'beanie', hatColor: 0x8a2a2a, face: {} });
const flowerWoman = mk('Flower woman', { seed: 51, scale: 0.41, skin: 0xf0d0b8, shirt: 'coat', color: 0xd8b8a0, sleeve: 0xd8b8a0, pants: 0x3a3a4a, hair: { style: 'long', color: 0x2a1a10 }, lashes: true, face: {} });
const grandma = mk('Grandma', { seed: 52, scale: 0.39, skin: 0xf0d0b8, shirt: 'coat', color: 0x8a5a7a, sleeve: 0x8a5a7a, pants: 0x3a3a4a, hair: { style: 'bun', color: 0xe8e8e8 }, glasses: 'round', face: {} });
const grandkid = mk('Grandkid', { seed: 53, scale: 0.28, skin: 0xd8a880, shirt: 'puffer', color: 0xf2c23a, sleeve: 0xf2c23a, pants: 0x3a3a5a, hat: 'beanie', hatColor: 0x3a6ad8, face: {} });
const ALL = [sadie, preston, mom, dad, nell, teacher, ...kids, flowerMan, flowerWoman, grandma, grandkid];
const PROPS = [nameSlip, phoneBox, parcel, hat, hat2, needles, note, flowers, soup];
const lens = addLens(stage);
const end = endCard({ t0: vs('best') + 0.3, teaser: 'Tell us the best gift you ever got 🎁', cta: 'FOLLOW', share: 'Send this to someone who made you something' });
const T = storyTools(stage, TL, { S: [sadie], P: [preston], M: [mom], K: [nell] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /sadie|preston/i, key: /love|number|gift|nine|ninety|thousand/i, red: /nobody|nothing|three\.?|whatever|sock/i, green: /made|dinner|thank/i });
const CUTS = [['whip', vs('flowers') - 0.08], ['whip', vs('soup') - 0.08], ['dip', vs('santa') - 0.15, { half: 0.2 }], ['whip', vs('what') - 0.06], ['whip', vs('everything') - 0.08],
  ['dip', vs('nights') - 0.15, { half: 0.25 }], ['dip', vs('twice') - 0.1, { half: 0.18 }], ['dip', vs('courier') - 0.15, { half: 0.25 }], ['whip', vs('newspaper') - 0.08], ['whip', vs('sock') - 0.06],
  ['dip', vs('note') - 0.2, { half: 0.3 }], ['dip', vs('morning') - 0.2, { half: 0.3 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ================= helpers =================
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const objCam = (p, yaw, d, h, fov = 38, ly = 0) => ({ cam: p.clone().add(v3(Math.sin(yaw) * d, h, Math.cos(yaw) * d)), look: p.clone().add(v3(0, ly, 0)), fov, raw: true });
const NUM = (id, text, at, t0, o = {}) => T.S(id, text, at, t0, { dy: o.dy ?? -60, size: o.size ?? 110, color: o.color ?? '#ffd24a', dur: o.dur ?? 3, rot: 0, anim: o.anim ?? 'auto' });
const lineOf = spk => Object.values(VO).find(v => v.spk === spk && T.T >= v.start && T.T < v.start + v.dur);
const hideAll = () => { [...ALL, ...PROPS].forEach(a => { a.visible = false; }); ALL.forEach(a => a.rotation.set(0, 0, 0)); };
const SX = HX - 1.0, SZ = 0.6, PX = HX + 0.9, PZ = 0.2;   // Sadie + Preston in the hall
const fmt = n => Math.round(n).toLocaleString('en-US');

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); hall.update(t); kitchen.update && kitchen.update(t); villa.update(t); rays.userData.update && rays.userData.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'golden', lo = { t, grain: 0.04, ca: 0.2 }, inside = false, night = 0, where = 'street';
  switch (sc.id) {
    case 1: { // HOOK: a huge box → "2". A tiny envelope beside it → "4,500".
      const u = clamp((t - sc.start) / (sc.end - sc.start));
      if (t < vs('notprice') - 0.1) { C = objCam(bigBox.position.clone().add(v3(0, 0.6, 0)), 0.2, 3.6 - u * 0.6, 0.9, 40, 0.1); NUM('n2', '2', bigBox.position.clone().add(v3(0, 1.5, 0)), 0.35, { dur: 3, size: 170 }); }
      else { C = objCam(envelope.position.clone(), -0.3, 1.7 - u * 0.3, 0.6, 38, 0.05); lo.focusOn = envelope.position.clone(); NUM('n4500', '4,500', envelope.position.clone().add(v3(0, 0.35, 0)), vs('notprice') + 0.25, { size: 120, dur: 3 }); }
      break; }
    case 2: { // montage: gas-station flowers → 1 · grandma's soup → 800
      if (t < vs('soup') - 0.08) { put(flowerMan, 0.6, -6.5, -0.9, 0); act(flowerMan, 'grin', mix(bodyLife(t, 50), { armRx: -1.4, elbowRx: -0.4 }), 0.5); grip(flowerMan, flowers, { hand: 'R', kind: 'fist', size: 0.9 });
        put(flowerWoman, -0.9, -6.8, 1.0, 0); act(flowerWoman, 'flat', mix(bodyLife(t, 51), lookAt(flowerWoman, flowers.getWorldPosition(v3(0, 0, 0)))), 0.4);
        C = objCam(v3(-0.15, 1.5, -6.6), 0.05, 7.2, 0.4, 42, 0.0); NUM('n1', '1', flowers.getWorldPosition(v3(0, 0, 0)).add(v3(0, 0.7, 0)), vs('flowers') + 1.6, { dur: 1.6, size: 100 }); }
      else { put(grandma, 3.5, -7.2, -1.0, 0); act(grandma, 'beam', mix(bodyLife(t, 52), { armLx: -1.3, armRx: -1.3, elbowLx: -0.5, elbowRx: -0.5 }), 0.4); grip(grandma, soup, { hand: 'R', kind: 'palm', size: 1.1 });
        put(grandkid, 2.1, -6.9, 1.1, 0); act(grandkid, 'beam', mix(bodyLife(t, 53), lookAt(grandkid, headP(grandma))), 0.6); steam.position.copy(soup.getWorldPosition(v3(0, 0, 0)));
        C = objCam(v3(2.8, 1.3, -7.0), -0.1, 7.0, 0.4, 42, 0.0); NUM('n800', '800', soup.getWorldPosition(v3(0, 0, 0)).add(v3(0, 0.7, 0)), vs('soup') + 1.0, { dur: 2.0, size: 110 }); }
      break; }
    case 3: { // Secret Santa in the hall: Sadie unfolds PRESTON — Nell whispers
      where = 'hall'; inside = true; put(sadie, SX, SZ, 0.15, 0); act(sadie, t > vs('drew') + 1.0 ? 'worried' : 'flat', mix(bodyLife(t, 21), { armLx: -0.6, armRx: -0.9, elbowLx: -0.5, elbowRx: -0.9, headX: 0.25 }), 0.4);
      grip(sadie, nameSlip, { hand: 'R', kind: 'pinch', size: 1.0 }); nameSlip.scale.x = -Math.abs(nameSlip.scale.x);
      put(nell, SX - 1.3, SZ + 0.5, 0.5, 0); act(nell, 'suspicious', mix(bodyLife(t, 25), talkBeats(t, lineOf('K')), { headY: 0.35 }), 0.5); put(kids[0], SX - 2.3, SZ + 0.8, 1.0, 0); act(kids[0], 'surprise', listen(t, 40), 0.4);
      put(preston, PX + 2.6, PZ - 2.2, -0.4, 0); act(preston, 'flat', mix(bodyLife(t, 22, { calm: 1 }), { headY: 0.6 }), 0.3); put(teacher, HX + 0.2, -2.8, 0, 0); act(teacher, 'beam', bodyLife(t, 26), 0.4);
      if (t < vs('drew') - 0.08) C = { cam: v3(HX - 0.5, 2.6, 6.5), look: v3(HX, 1.3, -1), fov: 48, raw: true };
      else if (t < vs('what') - 0.08) { C = cuCam(sadie, { dir: 0.1, d: 5.6, ly: -0.8 }); lo.focusOn = headP(sadie); NUM('pn', '📝 PRESTON', null, vs('drew') + 0.9, { size: 80, color: '#ffffff', dur: 2.2 }); }
      else { C = cuCam(nell, { dir: 0.2, d: 5.2 }); lo.focusOn = headP(nell); }
      break; }
    case 4: { // Preston had everything (new jacket, alone by the window) / Sadie: three coins in her mitten
      where = 'hall'; inside = true; const half = vs('everything') + 1.7;
      if (t < half) { put(preston, PX + 2.6, PZ - 2.2, -0.4, 0); act(preston, 'flat', mix(bodyLife(t, 22, { calm: 1 }), { headY: 0.5 }), 0.3); C = cuCam(preston, { dir: 0.3, d: 6.0 }); lo.focusOn = headP(preston); }
      else { put(sadie, SX, SZ, 0.15, 0); act(sadie, 'sad', mix(bodyLife(t, 21, { calm: 1 }), { armRx: -1.3, elbowRx: -0.9, headX: 0.35 }), 0.3); C = cuCam(sadie, { dir: -0.2, d: 4.8 }); lo.focusOn = headP(sadie);
        NUM('coins', '$0.75', null, half + 0.2, { size: 80, color: '#ffffff', dur: 1.6 }); }
      break; }
    case 5: { // Sadie's kitchen, night, time-lapse: the scarf becomes a hat, Mom asleep after her shift, the hat unravels twice
      where = 'kitchen'; inside = true; night = 1; mood = 'whisper';
      put(sadie, KX - 0.6, 0.8, 0.35, T.sitY(sadie, 0.55)); const kn = Math.sin(t * 9) * 0.12;
      act(sadie, t > vs('almost') - 0.1 && t < ve('almost') + 0.3 ? 'beam' : 'determined', mix(T.SIT, { armLx: -0.75 + kn, armRx: -0.75 - kn, elbowLx: -0.9, elbowRx: -0.9, headX: 0.4 }, talkBeats(t, VO.almost)), 0.2);
      grip(sadie, needles, { hand: 'R', kind: 'palm', size: 1.0 });
      const tw = vs('twice'), g = t < tw ? clamp((t - sc.start) / (tw - sc.start)) * 0.8 : 0.8 * (1 - clamp((t - tw) / 0.6)) + clamp((t - tw - 1.0) / 1.2) * 0.9;
      hat2.visible = true; hat2.userData.grow(Math.max(0.08, g)); grip(sadie, hat2, { hand: 'L', kind: 'palm', size: 0.75 });
      put(mom, KX + 1.5, 0.45, -0.6, T.sitY(mom, 0.72)); act(mom, t > vs('bed') - 0.2 && t < ve('bed') + 0.3 ? 'sleepy' : 'sleep', mix(T.SIT, { headX: 0.35, headZ: 0.2, armLx: -0.4, armRx: -0.4 }, talkBeats(t, VO.bed)), 0.1);
      if (t < vs('bed') - 0.08) { const u = clamp((t - sc.start) / (vs('bed') - sc.start)); C = { cam: v3(KX + 0.3 - u * 0.3, 1.7, 4.4 - u * 0.6), look: v3(KX - 0.1, 1.0, 0.6), fov: 44, raw: true }; lo.focusOn = headP(sadie); }
      else if (t < vs('almost') - 0.08) { C = cuCam(mom, { dir: 0.1, d: 5.0 }); lo.focusOn = headP(mom); }
      else if (t < vs('twice') - 0.08) { C = cuCam(sadie, { dir: 0.1, d: 4.8 }); lo.focusOn = headP(sadie); }
      else { C = objCam(hat2.getWorldPosition(v3(0, 0, 0)), 0.35, 2.4, 0.9, 38, 0.1); lo.focusOn = hat2.getWorldPosition(v3(0, 0, 0)); }
      break; }
    case 6: { // gift day: Preston's courier box → newest phone → the number: 3 (silence) → "Whatever. It's fine."
      where = 'hall'; inside = true; put(preston, PX, PZ, -0.25, 0); const thr = vs('three') - 0.1;
      act(preston, t > vs('whatever') - 0.1 ? 'sad' : t > thr ? 'flat' : 'bored', mix(bodyLife(t, 22, { calm: 1 }), talkBeats(t, VO.whatever), { armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6, headX: 0.3 }, t > vs('whatever') ? { headX: 0.45, headY: -0.3 } : {}), 0.3);
      grip(preston, phoneBox, { hand: 'R', kind: 'palm', size: 1.0 });
      kids.forEach((k, i) => { put(k, PX - 2.6 + i * 1.6, PZ - 2.6 + (i % 2) * 0.4, (i - 1.5) * -0.2, 0); act(k, t > thr ? 'confused' : 'beam', lookAt(k, headP(preston)), 0.4); });
      if (t < vs('phone') - 0.08) C = { cam: v3(HX + 0.2, 2.4, 5.6), look: v3(PX - 0.3, 1.3, PZ - 0.6), fov: 46, raw: true };
      else if (t < vs('whatever') - 0.08) { C = cuCam(preston, { dir: 0.1, d: 7.5, ly: -1.3 }); lo.focusOn = phoneBox.getWorldPosition(v3(0, 0, 0)); NUM('n3', '3', phoneBox.getWorldPosition(v3(0, 0, 0)).add(v3(0, 0.35, 0)), vs('three') - 0.05, { size: 150, color: '#c8d0dc', dur: 4 }); }
      else { C = cuCam(preston, { dir: 0.15, d: 4.6 }); lo.focusOn = headP(preston); }
      break; }
    case 7: case 8: { // Sadie hands him the newspaper parcel — "a sock?" — the number climbs to 9,999, the hall goes still
      where = 'hall'; inside = true; const open = vs('sock') - 0.3, c0 = vs('climb') + 0.6, c1 = vs('nines') - 0.1;
      put(sadie, PX - 1.1, PZ + 0.5, 1.0, 0); act(sadie, t > c1 ? 'beam' : 'worried', mix(bodyLife(t, 21, { calm: 1 }), t < open ? { armLx: -1.4, armRx: -1.4, elbowLx: -0.3, elbowRx: -0.3 } : { armLx: -0.2 }, lookAt(sadie, headP(preston))), 0.3);
      put(preston, PX, PZ, -0.7, 0); act(preston, t > c1 ? 'surprise' : 'flat', mix(bodyLife(t, 22, { calm: 1 }), t > open - 0.3 ? { armLx: -1.3, armRx: -1.3, elbowLx: -0.6, elbowRx: -0.6, headX: 0.25 } : {}, t > c1 ? reactTo(t, c1, 'startle') : {}), 0.3);
      if (t < open) grip(sadie, parcel, { hand: 'R', kind: 'palm', size: 1.0 }); else { grip(preston, hat, { hand: 'R', kind: 'palm', size: 0.75 }); hat.userData.grow(1); }
      put(nell, PX - 2.4, PZ - 1.6, 0.6, 0); act(nell, t > c1 ? 'surprise' : 'smug', mix(talkBeats(t, VO.sock), lookAt(nell, hat.getWorldPosition(v3(0, 0, 0)))), 0.4);
      kids.forEach((k, i) => { put(k, PX - 3.6 + i * 1.7, PZ - 3.0 + (i % 2) * 0.4, (i - 1.5) * -0.2, 0); act(k, t > c1 ? 'surprise' : 'flat', lookAt(k, hat.getWorldPosition(v3(0, 0, 0))), 0.4); });
      const hp = (t < open ? parcel : hat).getWorldPosition(v3(0, 0, 0));
      if (t < vs('sock') - 0.08) C = { cam: v3(PX - 0.4, 1.9, PZ + 4.0), look: v3(PX - 0.55, 1.5, PZ + 0.2), fov: 44, raw: true };
      else if (t < vs('climb') - 0.08) { C = cuCam(nell, { dir: -0.7, d: 5.0 }); lo.focusOn = headP(nell); }
      else if (sc.id === 7) { const u = clamp((t - vs('climb')) / (sc.end - vs('climb'))); C = cuCam(preston, { dir: 0.15, d: 7.2 - u * 1.2, ly: -1.2 }); lo.focusOn = hp;
        const k = clamp((t - c0) / (sc.end - c0)); const val = 1 + 9998 * Math.pow(k, 2.2); if (t > c0) NUM('roll', fmt(val), hp.clone().add(v3(0, 0.45, 0)), c0, { size: 110 + k * 40, anim: 'none', dur: 30 }); }
      else { const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(PX - 0.5 - u * 0.8, 2.2 + u * 0.6, PZ + 5.0 + u * 1.5), look: v3(PX - 0.6, 1.5, PZ - 0.6), fov: 46, raw: true };
        NUM('roll', '9,999', hp.clone().add(v3(0, 0.45, 0)), c0, { size: 150, anim: 'none', dur: 30 }); }
      break; }
    case 9: { // "Nobody's ever… made me something before." — he puts the crooked hat on and keeps it on
      where = 'hall'; inside = true; const on = vs('crooked') - 0.3;
      put(preston, PX, PZ, -0.5, 0); act(preston, t > on ? 'beam' : 'cry', mix(bodyLife(t, 22, { calm: 1 }), talkBeats(t, VO.nobody), t < on ? { armLx: -1.3, armRx: -1.3, elbowLx: -0.6, elbowRx: -0.6, headX: 0.2 } : {}), 0.3);
      if (t < on) { grip(preston, hat, { hand: 'R', kind: 'palm', size: 0.75 }); } else { place(scene, hat, headP(preston).add(v3(0.03, 0.62 * preston.scale.x, 0)), preston.rotation.y); hat.rotation.z = 0.25; hat.scale.setScalar(0.85 * preston.scale.x / 0.33); }
      hat.userData.grow(1); put(sadie, PX - 1.1, PZ + 0.5, 1.0, 0); act(sadie, t > on ? 'beam' : 'worried', mix(bodyLife(t, 21, { calm: 1 }), lookAt(sadie, headP(preston))), 0.3);
      if (t < on) { C = cuCam(preston, { dir: 0.35, d: 4.4 }); lo.focusOn = headP(preston); }
      else { C = { cam: v3(PX - 0.2, 1.7, PZ + 3.8), look: v3(PX - 0.5, 1.45, PZ + 0.2), fov: 42, raw: true }; lo.focusOn = headP(preston); }
      break; }
    case 10: { // the empty villa at night: phone + note on Dad's desk → Dad (on the phone) reads it → puts his phone down
      where = 'villa'; inside = true; night = 1; mood = 'whisper'; const dIn = vs('read') - 0.3;
      place(scene, phoneBox, v3(VX + 1.2, 0.86, -2.1), 0.2); place(scene, note, v3(VX + 1.75, 0.87, -2.0), 0); note.rotation.x = -Math.PI / 2;
      if (t < dIn) { put(preston, VX + 1.5, -1.0, Math.PI * 0.95, 0); act(preston, 'sad', mix(bodyLife(t, 22, { calm: 1 }), { armRx: -0.6, headX: 0.3 }), 0.2); place(scene, hat, headP(preston).add(v3(0.03, 0.62 * preston.scale.x, 0)), preston.rotation.y); hat.rotation.z = 0.25; hat.scale.setScalar(0.85 * preston.scale.x / 0.33); hat.userData.grow(1);
        const u = clamp((t - sc.start) / (dIn - sc.start)); C = { cam: v3(VX - 3.5 + u, 2.6, 4.5), look: v3(VX + 1.2, 1.0, -1.6), fov: 46, raw: true };
        NUM('nn', '9,999', note.position.clone().add(v3(0, 0.3, 0)), vs('note') + 3.0, { size: 90, dur: 2 }); }
      else { const down = t > vs('read') + 1.5; put(dad, VX + 1.5, -1.3, Math.PI, 0); act(dad, down ? 'sad' : 'flat', mix(bodyLife(t, 24, { calm: 1 }), down ? { headX: 0.4 } : { armRx: -2.4, elbowRx: -1.8, armRz: -0.3, headX: 0.35 }), 0.2);
        C = cuCam(dad, { dir: 0.4, d: 5.0, ly: -0.6 }); lo.focusOn = headP(dad); }
      break; }
    case 11: { // Christmas morning at Sadie's door: a small box + "THANK YOU — P." → Sadie smiles → question + end card
      mood = 'bright'; const doorX = -6 + 2.2, doorZ = -12.0; const out = t > vs('morning') + 2.0;
      if (out) { put(sadie, doorX, doorZ + 0.9, 0.1, 0); act(sadie, 'beam', mix(bodyLife(t, 21), { headX: 0.3, armLx: -0.8, armRx: -0.8 }), 0.4); }
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = out ? { cam: v3(doorX + 0.4, 1.4, doorZ + 4.8), look: v3(doorX, 1.0, doorZ + 0.6), fov: 42, raw: true } : objCam(smallBox.position.clone().add(v3(0, 0.3, 0)), 0.15, 1.8 - u * 0.4, 0.5, 38, 0);
      if (!out) { lo.focusOn = smallBox.position.clone(); NUM('nb', '9,999', smallBox.position.clone().add(v3(0, 0.8, 0)), vs('morning') + 1.4, { size: 100, dur: 6 }); }
      break; }
  }
  const outside = where === 'street'; sky.visible = outside; snow.visible = outside; ns.visible = false;
  if (outside) updateAll(streetLife, t); else if (where === 'hall') updateAll(hallLife, t); else if (where === 'kitchen') updateAll(kLife, t); else updateAll(vLife, t);
  steam.visible = sc.id === 2 && t >= vs('soup') - 0.08; if (steam.visible) steam.userData.update(t);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'hall'; inside = true; mood = 'golden'; put(preston, PX, PZ, -0.7, 0); act(preston, 'cry', { armLx: -1.3, armRx: -1.3, elbowLx: -0.6, elbowRx: -0.6 }, 0.1); grip(preston, hat, { hand: 'R', kind: 'palm', size: 0.75 }); hat.userData.grow(1); hat.visible = true;
    put(sadie, PX - 1.1, PZ + 0.5, 1.0, 0); act(sadie, 'worried', {}, 0.1); C = { cam: v3(PX - 0.4, 1.9, PZ + 4.0), look: v3(PX - 0.55, 1.5, PZ + 0.2), fov: 44, raw: true }; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, HL, bloom: inside ? 0.35 : 0.3 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
