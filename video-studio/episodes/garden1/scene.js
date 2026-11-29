// "In This World, the Giant's Garden Stays in Winter…" — spark: The Selfish Giant (Oscar Wilde 1888, public domain); story, names + look are ours.
// Gorrum's walled garden (x 0, z -6) in the middle of the town of Brookmere; his big house behind it (z -24).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, building } from '../../shared/world_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, camBreath, popScale, hash } from '../../shared/motion_kit.js';
import { birds, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style } = stage;
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 8); scene.add(clouds);
scene.fog = new THREE.Fog(0xe0e8f0, 140, 800);
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, depthWrite: false }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.3; pos[i * 3 + 1] = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h; pos[i * 3 + 2] = (c - 0.5) * w * 0.8; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; scene.add(p); return p; }

// ================= BROOKMERE + THE GARDEN =================
const G = v3(0, 0, -6), GW = 26, GD = 20; // garden centre, width (x), depth (z)
const town = makeWorld({ center: v3(0, 0, -6), radius: 150, style: 'town', seed: 37, clear: [{ x: 0, z: -10, r: 26 }] }); scene.add(town.group);
const lawn = new THREE.Mesh(new THREE.PlaneGeometry(GW, GD), mat(0x6ab84a, { roughness: 1 })); lawn.rotation.x = -Math.PI / 2; lawn.position.set(G.x, 0.03, G.z); lawn.receiveShadow = true; lawn.userData.noBlock = true; scene.add(lawn);
const snowLawn = new THREE.Mesh(new THREE.PlaneGeometry(GW, GD), mat(0xf4f8ff, { roughness: 0.9 })); snowLawn.rotation.x = -Math.PI / 2; snowLawn.position.set(G.x, 0.05, G.z); snowLawn.receiveShadow = true; snowLawn.userData.noBlock = true; snowLawn.name = 'ok:snow'; scene.add(snowLawn);
const flowers = grassTufts(700, { x0: -GW / 2 + 0.5, x1: GW / 2 - 0.5, z0: G.z - GD / 2 + 0.5, z1: G.z + GD / 2 - 0.5 }, { flowers: 0.7, seed: 12 }); scene.add(flowers);
scene.add(grassTufts(500, { x0: -24, x1: 24, z0: 6, z1: 14 }, { flowers: 0.6, seed: 13 }));
const house = building({ w: 8, h: 7, d: 6, wallColor: 0xb8a890, roofColor: 0x4a5a6a, roofKind: 'hip', wall: 'brick', windowRows: 2, windowCols: 3, lit: 0.3, chimney: true, seed: 81 }); house.scale.setScalar(2.2); house.position.set(0, 0, -24); scene.add(house);
// the wall: blocks along the front and both sides, rising one by one; a hole low in the front wall at x -6
const wallM = mat(0x9a8a7a, { roughness: 0.95 }), wallD = mat(0x7a6a5a, { roughness: 0.95 });
const wall = new THREE.Group(); scene.add(wall); const bricks = [];
const addRun = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 1.3); for (let i = 0; i < n; i++) for (let row = 0; row < 3; row++) { const u = (i + 0.5 + (row % 2) * 0.25) / n; const x = lerp(x0, x1, u), z = lerp(z0, z1, u);
  if (z0 === z1 && z0 > 0 && Math.abs(x + 6) < 1.2 && row === 0) continue; // the hole
  const b = new THREE.Mesh(new THREE.BoxGeometry(L / n - 0.06, 0.96, 0.8), (i + row) % 3 ? wallM : wallD); b.rotation.y = Math.atan2(x1 - x0, z1 - z0) + Math.PI / 2; b.position.set(x, 0.5 + row, z); b.castShadow = b.receiveShadow = true; b.userData.k = (i / n + row) / 3; b.userData.home = b.position.clone(); wall.add(b); bricks.push(b); } };
const FZ = G.z + GD / 2; addRun(-GW / 2, FZ, GW / 2, FZ); addRun(-GW / 2 + 0.03, FZ - 0.45, -GW / 2 + 0.03, G.z - GD / 2); addRun(GW / 2 - 0.03, FZ - 0.45, GW / 2 - 0.03, G.z - GD / 2);
const HOLE = v3(-6, 0, FZ);
const setWall = (h, fall = 0) => { wall.visible = h > 0.01; bricks.forEach((b, i) => { const k = clamp((h * 1.34 - b.userData.k) * 3); b.visible = k > 0; b.scale.setScalar(Math.max(0.01, E.outBack(k)));
  b.position.copy(b.userData.home); if (fall > 0) { const f = clamp(fall * 1.6 - hash(i) * 0.6); b.position.y = Math.max(0.3, b.userData.home.y - f * b.userData.home.y); b.position.z += f * (0.6 + hash(i * 3) * 1.4); b.rotation.x = f * (hash(i * 5) - 0.5) * 2; } }); };
// garden trees: bare winter crown (snow caps) ↔ blossom crown (pink + green)
const trees = [[-8, -12], [0, -13], [8, -12], [-9, -4], [9, -3], [5, 0]].map(([x, z], i) => { const g = new THREE.Group(); const bark = mat(0x5a3a22, { roughness: 0.9 });
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 4, 8), bark); tr.position.y = 2; g.add(tr);
  const br = []; for (let j = 0; j < 4; j++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.16, 2.4, 6), bark); const a = j * Math.PI / 2 + i; b.position.set(Math.cos(a) * 0.7, 4.6, Math.sin(a) * 0.7); b.rotation.set(Math.sin(a) * 0.7, 0, -Math.cos(a) * 0.7); g.add(b); br.push(b); }
  const snowCaps = new THREE.Group(); br.forEach(b => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 6), mat(0xffffff)); s.position.copy(b.position).add(v3(0, 1.0, 0)); s.scale.set(1.2, 0.5, 1.2); snowCaps.add(s); }); g.add(snowCaps);
  const bloom = new THREE.Group(); [[0, 5.4, 0, 1.9, 0xffb0d0], [1.1, 5.0, 0.4, 1.3, 0xffc8e0], [-1.0, 5.1, -0.3, 1.3, 0x8ad06a], [0.2, 6.2, -0.5, 1.2, 0xffa0c8]].forEach(([x, y, z, r, c]) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), mat(c, { roughness: 0.8, flatShading: true })); m.position.set(x, y, z); bloom.add(m); }); g.add(bloom);
  g.position.set(x, 0, z); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); g.userData = { snowCaps, bloom, branch: v3(x + 0.6, 3.6, z + 0.6) }; return g; });
const setTree = (tr, b) => { const s = b <= 0 ? 0.001 : E.outBack(clamp(b)); tr.userData.bloom.scale.setScalar(Math.max(0.001, s)); tr.userData.bloom.visible = b > 0; tr.userData.snowCaps.visible = b < 0.5; };
const snow = fallField(2200, GW, 16, 0xffffff, 0.14, 2.0); snow.position.set(G.x, 0, G.z);
const petals = motes(80, { x0: -GW / 2, x1: GW / 2, y0: 0.5, y1: 7, z0: G.z - GD / 2, z1: FZ }, 0xffc8e0, 0.09, 3); scene.add(petals);
const sparkle = motes(40, { x0: -1.5, x1: 1.5, y0: 2, y1: 7, z0: -1.5, z1: 1.5 }, 0xffe890, 0.08, 6); scene.add(sparkle);
const springLife = [birds(10, v3(0, 22, -6), 18, 5)];

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const gorrum = mk({ seed: 1, scale: 1.45, skin: 0xc8956a, shirt: 'tee', color: 0x6a7a4a, sleeve: 0x6a7a4a, pants: 0x4a3a2a, boots: true, shoes: 0x3a2a1a, hair: { style: 'curly', color: 0x6a3a1a }, longBeard: 0x6a3a1a, beardLen: 1.0, scarf: 0xb83a3a, face: { brows: true } });
const KID = [[0xf2c230, 'curly', 0x1a1010, 0x8d5524], [0x3a8ad8, 'ponytail', 0xc8602a, 0xf2d2b4], [0xd83a8a, 'bob', 0x2a1a10, 0xe0ac69], [0x3aa86a, 'swoop', 0x3a2a1a, 0xc68642]];
const kids = KID.map(([c, hs, hc, sk], i) => mk({ seed: 10 + i, scale: 0.4, skin: sk, shirt: i % 2 ? 'tee' : 'jacket', color: c, sleeve: c, pants: [0x2a3a6a, 0x4a3a2a][i % 2], shoes: 0xffffff, hair: { style: hs, color: hc }, face: { freckles: i === 1, lashes: i % 2 === 1 } }));
const tiny = mk({ seed: 20, scale: 0.3, skin: 0xe0ac69, shirt: 'puffer', color: 0xff8a2a, sleeve: 0xff8a2a, pants: 0x3a4a7a, shoes: 0xd83a3a, hat: 'beanie', hatColor: 0x3a8ad8, face: { blush: true } });
const ALL = [gorrum, ...kids, tiny];
const T = storyTools(stage, TL, { G: [gorrum] }); const { put, act, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /winter|snow|frost|wall/i.test(w) ? '#bfe4ff' : /blossom|bloomed|spring/i.test(w) ? '#ff9ad0' : /melted|inside/i.test(w) ? '#ffd24a' : null;
const LAST = trees[5]; // the tree in the corner near the front, the tiny boy's tree

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); sparkle.visible = false; snow.visible = false; petals.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', night = 0, kin = null, life = springLife, sky2 = [0x5aa8f0, 0xfff0dc], fog = 0xe0e8f0, shake = v3();
  let winterK = 1, wallH = 1, wallFall = 0; const bloomOf = trees.map(() => 0);
  const spring = () => { winterK = 0; trees.forEach((_, i) => bloomOf[i] = 1); petals.visible = true; };
  switch (sc.id) {
    case 1: { snow.visible = true; mood = 'storm'; put(gorrum, 2, G.z - 2, 0.2); T.act(gorrum, 'grumpy', { armLz: -0.2, armRz: 0.2 }, 0.4);
      C = shots(t, 0, [[2.0, glide(v3(0, 40, FZ + 24), v3(0, 30, FZ + 14), v3(0, 0, G.z), v3(0, 0, G.z), 50)], [99, cu(gorrum, { ang: 0.1, d: 6.5, zoom: 0.15 })]]); break; }
    case 2: { spring(); wallH = 0; const back = t > vs('out') - 0.4;
      kids.forEach((k, i) => { const a = t * 1.4 + i * Math.PI / 2; if (!back) { put(k, Math.cos(a) * 4, G.z + 1 + Math.sin(a) * 3, a + Math.PI, Math.abs(Math.sin(t * 6 + i)) * 0.2); T.act(k, 'laugh', walk(t * 8 + i, 2.4 * k.scale.x), 1.2); }
        else { const r = travel(t, vs('out') + 0.1, 1.0, 12); put(k, -3 + i * 2, G.z + 2 + r, 0); T.act(k, 'scared', walk(r * 2, 2.4 * k.scale.x), 1.4); } });
      const w = travel(t, vs('play') + 2.0, 1.4, 9); put(gorrum, 0, G.z - 14 + w, 0); T.act(gorrum, back ? 'angry' : 'grumpy', back ? mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('out'), 1.4)) : walk(w * 2, 2.4 * gorrum.scale.x), 1.4); if (t > vs('out') && t < vs('out') + 0.5) shake = v3(Math.sin(t * 50) * 0.08, Math.sin(t * 43) * 0.08, 0);
      C = shots(t, sc.start, [[vs('play') + 2.0, glide(v3(-6, 3, G.z + 12), v3(-3, 3.4, G.z + 11), v3(0, 1, G.z + 1), null, 52)], [vs('out'), glide(v3(2.5, 1.4, G.z + 4), v3(2.2, 1.3, G.z + 3.4), v3(0, 6, G.z - 6), v3(0, 7, G.z - 4), 56)], [99, cu(gorrum, { ang: 0.0, d: 7.5, zoom: 0.18 })]]); break; }
    case 3: { const k = clamp((t - vs('wall') - 0.2) / 1.6); wallH = k; winterK = clamp((t - vs('wall') - 1.6) / 1.0); trees.forEach((_, i) => bloomOf[i] = 1 - winterK); if (winterK > 0.3) snow.visible = true; petals.visible = winterK < 0.5;
      put(gorrum, 0, G.z - 3, 0); T.act(gorrum, 'smug', { armLx: -0.4, armRx: -0.4 }, 0.6);
      C = shots(t, sc.start, [[vs('wall') + 1.6, glide(v3(10, 4, FZ + 9), v3(6, 4.4, FZ + 8), v3(0, 1.5, FZ), v3(-4, 1.5, FZ), 52)], [99, glide(v3(-GW / 2 - 2, 9, FZ + 2), v3(-GW / 2 - 1, 11, FZ + 1), v3(0, 0, FZ - 4), v3(4, 0, FZ - 4), 56)]]); break; }
    case 4: { snow.visible = true; mood = 'storm'; sky2 = [0x8a96a8, 0xd0d8e0]; fog = 0xc8d0d8; put(gorrum, 1, G.z - 4, 0.3); T.act(gorrum, t < vs('why') ? 'sad' : 'cry', t < vs('why') ? { armLx: -1.0, armRx: -1.0, headX: 0.3 } : { headX: -0.5, armLz: 0.8, armRz: -0.8 }, 0.6);
      if (t < vs('why')) shake = v3(Math.sin(t * 30) * 0.01, 0, 0);
      C = shots(t, sc.start, [[vs('snow') + 1.1, glide(v3(12, 3, G.z + 9), v3(9, 3.4, G.z + 8), v3(0, 3, G.z - 6), null, 52)], [99, cu(gorrum, { ang: 0.25, d: 7.0, zoom: 0.18 })]]); break; }
    case 5: { const t0 = vs('birds') + 1.6; const melt = clamp((t - t0 - 0.6) / 3.0); winterK = 1 - melt; if (melt < 0.8) snow.visible = t < t0; petals.visible = melt > 0.3;
      kids.forEach((k, i) => { const go = clamp((t - t0 - i * 0.6) / 1.2); const tr = trees[i]; if (go <= 0) { put(k, HOLE.x + 2 + i * 0.3, FZ + 1.5, Math.PI); T.act(k, 'determined', {}, 1); return; }
        const p = HOLE.clone().lerp(tr.userData.branch, go); put(k, p.x, p.z, Math.PI, go < 1 ? Math.max(0, (go - 0.6) / 0.4) * 3.4 : 3.4); T.act(k, go < 1 ? 'determined' : 'laugh', go < 1 ? walk(go * 10, 2.4 * k.scale.x) : { legL: -1.4, legR: -1.4, armRz: -2.4 }, 1.2); bloomOf[i] = clamp((t - t0 - i * 0.6 - 1.0) / 0.5); });
      put(gorrum, 4, -8, 0.0); T.act(gorrum, 'surprise', {}, 0.8);
      C = shots(t, sc.start, [[vs('birds') + 1.6, () => ({ cam: v3(-9.5, 1.6, FZ + 6.5).add(camBreath(t, 0.02)), look: v3(HOLE.x + 0.5, 0.7, FZ + 0.8), fov: 46, raw: true })], [vs('birds') + 3.6, glide(v3(-12, 8, FZ + 8), v3(-6, 9, FZ + 10), v3(-4, 3, G.z - 6), v3(2, 3, G.z - 6), 54)], [99, cu(gorrum, { ang: -0.4, d: 7.5, zoom: 0.15 })]]); break; }
    case 6: { petals.visible = true; winterK = 0.3; trees.forEach((_, i) => bloomOf[i] = i < 5 ? 1 : 0); kids.forEach((k, i) => { const b = trees[i].userData.branch; put(k, b.x, b.z, Math.PI, 3.4); T.act(k, 'laugh', { legL: -1.4, legR: -1.4 }, 1); });
      const L = LAST.position; put(tiny, L.x + 0.9, L.z + 0.8, Math.PI + 0.6); T.act(tiny, t > vs('tiny') + 1.2 ? 'cry' : 'determined', { armLz: 2.8 + Math.sin(t * 7) * 0.2, armRz: -2.8 - Math.sin(t * 7) * 0.2 }, 1); tiny.position.y = Math.max(0, Math.sin(t * 7)) * 0.25;
      C = shots(t, sc.start, [[vs('tiny') + 1.0, glide(v3(L.x + 6, 2.4, L.z + 6), v3(L.x + 5, 3, L.z + 5.4), v3(L.x, 2.6, L.z), v3(L.x, 3.6, L.z), 50)], [99, cu(tiny, { ang: 0.3, d: 4.4, zoom: 0.15 })]]); break; }
    case 7: { petals.visible = true; winterK = 0.2; trees.forEach((_, i) => bloomOf[i] = i < 5 ? 1 : clamp((t - vs('melted') - 2.2) / 0.6)); kids.forEach((k, i) => { const b = trees[i].userData.branch; put(k, b.x, b.z, Math.PI, 3.4); T.act(k, 'beam', { legL: -1.4, legR: -1.4 }, 1); });
      const L = LAST.position; const lift = clamp((t - vs('melted') + 0.0 - 1.2) / 1.0); put(gorrum, L.x + 1.8, L.z - 2.2, -0.3); T.act(gorrum, t < vs('melted') + 1.0 ? 'sad' : 'smile', t > vs('melted') + 1.0 ? { armLx: -1.2 - lift * 1.0, armRx: -1.2 - lift * 1.0 } : {}, 0.8);
      gorrum.updateMatrixWorld(true); const hand = v3(0, 0, 0); gorrum.userData.P.armR.getWorldPosition(hand); const top = LAST.userData.branch.clone().add(v3(0, 0.2, 0));
      if (t < vs('melted') + 1.2) { put(tiny, L.x + 0.9, L.z + 0.8, Math.PI + 0.6); T.act(tiny, 'cry', { armLz: 2.6, armRz: -2.6 }, 1); } else { const p = v3(L.x + 0.9, 0, L.z + 0.8).lerp(top, E.inOut(lift)); put(tiny, p.x, p.z, Math.PI + 0.6, lerp(0, top.y, E.inOut(lift))); T.act(tiny, lift < 1 ? 'surprise' : 'laugh', lift >= 1 ? { armLz: 2.6, armRz: -2.6, legL: -1.4, legR: -1.4 } : {}, 1.2); }
      if (t > vs('melted') + 2.2) { sparkle.visible = true; sparkle.position.set(L.x, 0, L.z); }
      C = shots(t, sc.start, [[vs('melted') + 1.2, cu(gorrum, { ang: 0.0, d: 7.5, zoom: 0.18 })], [99, glide(v3(L.x + 1.5, 6.5, L.z + 10), v3(L.x + 1.2, 7.5, L.z + 11), v3(L.x + 0.8, 3.6, L.z), v3(L.x + 0.6, 4.6, L.z), 50)]]); break; }
    case 8: { spring(); const kd = t > vs('knocked'); wallFall = clamp((t - vs('knocked') - 0.3) / 1.2); put(gorrum, 0, FZ - 2.5, kd ? 0 : Math.PI); if (!kd) gorrum.position.y = -1.4; // kneels
      T.act(gorrum, kd ? 'determined' : 'beam', kd ? { armRx: -2.4 + Math.min(1, wallFall * 3) * 1.6 } : { armLx: -0.8, armRx: -0.8 }, 1); if (wallFall > 0 && wallFall < 0.4) shake = v3(Math.sin(t * 50) * 0.06, Math.sin(t * 41) * 0.06, 0);
      kids.forEach((k, i) => { put(k, -2.4 + i * 1.6, FZ - 5.2, 0.0); T.act(k, kd ? 'laugh' : 'beam', kd ? { armLz: 2.6, armRz: -2.6 } : {}, 1); }); put(tiny, 0.6, FZ - 4.2, Math.PI); T.act(tiny, 'beam', {}, 1);
      C = shots(t, sc.start, [[vs('knocked'), cu(gorrum, { ang: 0.3, d: 6.5, zoom: 0.18 })], [99, glide(v3(7, 9, FZ + 11), v3(5, 10, FZ + 12), v3(0, 2, FZ - 2), null, 54)]]); break; }
    case 9: { spring(); wallH = 0; mood = 'golden'; sky2 = [0xff9a6e, 0xffe0c0]; put(gorrum, 0, G.z - 1, 0); T.act(gorrum, 'laugh', { armLz: 2.4 + Math.sin(t * 5) * 0.2, armRz: -2.4 - Math.sin(t * 5) * 0.2 }, 1);
      kids.forEach((k, i) => { const a = t * 1.6 + i * Math.PI / 2; put(k, Math.cos(a) * 3.4, G.z + 2 + Math.sin(a) * 1.8, a + Math.PI, Math.abs(Math.sin(t * 6 + i)) * 0.2); T.act(k, 'laugh', walk(t * 8 + i, 2.4 * k.scale.x), 1.2); });
      gorrum.updateMatrixWorld(true); const sh = v3(); gorrum.userData.P.head.getWorldPosition(sh); put(tiny, sh.x + 0.9, sh.z, 0, sh.y - 1.4); T.act(tiny, 'laugh', { armLz: 2.6, armRz: -2.6, legL: -1.4, legR: -1.4 }, 1.2);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(0, 3, G.z + 12), v3(2, 8, G.z + 18), v3(0, 3.6, G.z), v3(0, 3, G.z - 2), 52, 'in')], [99, glide(v3(2, 8, G.z + 18), v3(4, 26, G.z + 34), v3(0, 3, G.z - 2), v3(0, 0, G.z - 12), 52)]]);
      kin = ['Who', 'are', 'YOU', 'keeping', 'out?']; break; }
  }
  setWall(wallH, wallFall); snowLawn.visible = winterK > 0.02; snowLawn.material.opacity = winterK; snowLawn.material.transparent = winterK < 1; flowers.visible = winterK < 0.6;
  trees.forEach((tr, i) => setTree(tr, Math.max(bloomOf[i], 0))); if (snow.visible) updateAll([snow], t); if (petals.visible) updateAll([petals], t); if (sparkle.visible) updateAll([sparkle], t);
  if (winterK > 0.6 && sc.id !== 2) { sky2 = sc.id === 9 ? sky2 : [0x8a96a8, 0xd0d8e0]; fog = 0xc8d0d8; }
  sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(fog);
  springLife[0].visible = winterK < 0.5; updateAll(life, t); clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, night, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] });
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
