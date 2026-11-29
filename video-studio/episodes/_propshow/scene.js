// prop_kit showcase / test scene (object-craft skill)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky } from '../../shared/world_kit.js';
import { timberHouse, cart, barrel, crate, sack, marketStall, well, lantern, fence, archGate, cumulus, bench, signboard, haystack, TEX } from '../../shared/prop_kit.js';
import { smoke, updateAll } from '../../shared/life_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage;
const sky = makeSky(0x3a8ae8, 0xe8f4ff, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0xd8e8f8, 120, 600);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x9aa0a8, 1, 14), roughness: 0.9 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; scene.add(ground);
const life = [];
[[-8, -10, 0, 1, 0xf0e6cc, 0x9a4a32, 2], [0, -11, 0, 2, 0xe8d8b0, 0x4a5a7a, 3], [8, -10, 0, 3, 0xf4ecd8, 0x8a3a2a, 2], [-13, -2, Math.PI / 2, 4, 0xd8c8a8, 0x5a4a3a, 2], [13, -2, -Math.PI / 2, 5, 0xf0e0c8, 0x9a4a32, 3]].forEach(([x, z, ry, s, wall, roof, fl]) => {
  const h = timberHouse({ w: 6, d: 5, floors: fl, wall, roof, seed: s }); h.position.set(x, 0, z); h.rotation.y = ry; scene.add(h);
  h.updateMatrixWorld(true); const top = h.userData.chimneyTop.clone().applyMatrix4(h.matrixWorld); const sm = smoke(top, { seed: s }); scene.add(sm); life.push(sm); });
const c = cart({ load: 'goods', seed: 2 }); c.position.set(-3.5, 0, -2); c.rotation.y = 0.6; scene.add(c);
const c2 = cart({ load: 'hay', seed: 3 }); c2.position.set(5, 0, 1); c2.rotation.y = -1.9; scene.add(c2);
[[-1.2, -4.5], [-0.5, -4.8]].forEach(([x, z], i) => { const b = barrel({ seed: i + 1 }); b.position.set(x, 0, z); scene.add(b); });
const cr = crate(0.7, 4); cr.position.set(0.5, 0, -4.6); scene.add(cr); const sk = sack(); sk.position.set(1.3, 0, -4.3); scene.add(sk);
const st = marketStall({ seed: 2 }); st.position.set(3.2, 0, -5); st.rotation.y = -0.2; scene.add(st);
const st2 = marketStall({ seed: 3, goods: 'bread', stripe: ['#3a6ad8', '#f4ecd8'] }); st2.position.set(-6.2, 0, -5.2); st2.rotation.y = 0.3; scene.add(st2);
const w = well({ seed: 2 }); w.position.set(0, 0, 2); scene.add(w);
[[-4, 3], [4, 4]].forEach(([x, z]) => { const l = lantern(); l.position.set(x, 0, z); scene.add(l); });
const f = fence(6); f.position.set(-7, 0, 5); f.rotation.y = 0.3; scene.add(f); const b = bench(); b.position.set(2.5, 0, 4.5); scene.add(b);
const hs = haystack(); hs.position.set(9, 0, 6); scene.add(hs); const sg = signboard('BAKERY'); sg.position.set(0, 4.6, -11 + 3.2); scene.add(sg);
const gate = archGate(); gate.position.set(0, 0, -30); scene.add(gate);
const wallM = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xb8ae96, 3, 9, 3), roughness: 0.95 }); for (const s of [-1, 1]) { const wl = new THREE.Mesh(new THREE.BoxGeometry(60, 14, 2), wallM); wl.position.set(s * 31.6, 7, -30); scene.add(wl); } const top = new THREE.Mesh(new THREE.BoxGeometry(3.3, 10.5, 2), wallM); top.position.set(0, 8.75, -30); scene.add(top);
for (let i = 0; i < 9; i++) { const cl = cumulus(i + 1, 14 + (i % 3) * 5); cl.position.set(-120 + i * 30, 60 + (i % 2) * 15, -150 - (i % 3) * 30); scene.add(cl); }
const T = storyTools(stage, TL, {}); const { shots, glide, objCam } = T;
window.renderAt = function (t) { T.begin(t); updateAll(life, t);
  const C = shots(t, 0, [[1, objCam(v3(-3.5, 1.2, -2), 1.2, 4.5, 0.8, 46, 0.1)], [2, glide(v3(2, 3, 14), v3(2, 3.2, 13), v3(0, 3, -10), null, 54)], [3, objCam(v3(3.2, 1.3, -5), 0.3, 4.4, 0.6, 46, 0.1)], [4, objCam(v3(-8, 3, -8), 0.7, 11, 0.5, 50, 0.1)], [5, objCam(v3(-1.5, 0.8, -4.5), 0.5, 4, 1.0, 46, 0.1)], [99, glide(v3(0, 1.5, -18), v3(0, 1.6, -19), v3(0, 3, -30), null, 54)]]);
  return T.finish(t, C, { mood: 'bright' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
