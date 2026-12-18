// _rbxtest (2026-12-18): first scene of the new workflow — layout from Roblox Studio (layout.json via roblox/export_layout.lua),
// models from Blender (models/*.glb via roblox/blender/make_fight_props.py), animation + film in three.js (fight_kit).
// Stills only (one shot per second) for the user's OK before a real fight is built.
const TL = await (await fetch('./timeline.json')).json();
const LAYOUT = await (await fetch('./layout.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { placeG } from '../../shared/fight_kit.js';
import { buildRobloxLayout, dressR6 } from '../../shared/roblox_kit.js';

const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {});
scene.background = new THREE.Color(0x070a18);
const fog = new THREE.FogExp2(0x141a30, 0.028); scene.fog = fog;
// stars
{ const g = new THREE.BufferGeometry(), n = 900, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, e = 0.08 + Math.random() * 1.3, r = 120; p.set([Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r], i * 3); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xdfe6ff, size: 0.35, fog: false }))); }

const W = await buildRobloxLayout(scene, LAYOUT, { S: 0.3, lightScale: 12 });
scene.add(new THREE.HemisphereLight(0x8a9ad8, 0x2a2430, 1.1));   // night base light (Roblox Ambient 95,100,135) — torches alone left the fighters black

// fighters: R6 block avatars (same proportions as Roblox R6) + Blender gear
const eyes = (av, color) => { for (const x of [-0.27, 0.27]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.12, 0.04), new THREE.MeshBasicMaterial({ color })); e.position.set(x, 0.08, 0.6); av.userData.P.head.add(e); } };
const hero = makeBlockAvatar({ seed: 3, skin: 0xb07a5a, color: 0x202228, sleeve: 0x202228, pants: 0x2d3040, shoes: 0xe6e6eb, scale: 0.3 });
const rival = makeBlockAvatar({ seed: 8, skin: 0xcd9e80, color: 0x961c20, sleeve: 0x961c20, pants: 0x1c1a1e, shoes: 0x282426, gloves: 0x191618, scale: 0.3 });
scene.add(hero, rival); setBlockFace(hero, 'angry'); setBlockFace(rival, 'angry'); eyes(hero, 0x7ad0ff); eyes(rival, 0xff4a3a);
await dressR6(hero, [{ glb: 'HeroHood', on: 'head' }, { glb: 'HeroScarf', on: 'body', at: [0, 2.0, 0] }]);
await dressR6(rival, [{ glb: 'RivalHeadGear', on: 'head' }, { glb: 'RivalPad', on: 'armR', at: [-0.05, 0, 0] }, { glb: 'RivalPad', on: 'armL', at: [0.05, 0, 0], mirror: true }]);

const crater = W.root.getObjectByName('Crater'); const CR = crater ? crater.position.clone() : v3(0.66, 0, 0);
const HR = Math.PI / 2, RR = -Math.PI / 2;   // three avatars face +Z → hero looks to +X, rival to -X
const pose = (av, p, x, ry, o = {}) => placeG(av, { pose: p, pos: v3(x, o.y ?? 0, o.z ?? 0), ry, rx: o.rx ?? 0, rz: 0, air: o.air });
const head = av => { av.updateMatrixWorld(true); return av.userData.P.head.getWorldPosition(new THREE.Vector3()); };

// shots: one per second
const SHOTS = [
  ['wide', () => { pose(hero, 'guard', -1.5, HR); pose(rival, 'guard', 1.5, RR); return { cam: v3(0.4, 1.0, 6.8), look: v3(0, 0.9, 0), fov: 52 }; }],
  ['heroFace', () => { pose(hero, 'guard', -1.5, HR); pose(rival, 'guard', 1.5, RR); const h = head(hero); return { cam: h.clone().add(v3(0.95, 0.05, 0.45)), look: h, fov: 34 }; }],
  ['rivalFace', () => { pose(hero, 'guard', -1.5, HR); pose(rival, 'guard', 1.5, RR); const h = head(rival); return { cam: h.clone().add(v3(-0.95, 0.05, 0.45)), look: h, fov: 34 }; }],
  ['heroBack', () => { pose(hero, 'guard', -1.2, HR); pose(rival, 'guard', 1.2, RR); return { cam: v3(-3.0, 1.0, 0.9), look: v3(0.8, 0.8, 0), fov: 50 }; }],
  ['clash', () => { pose(hero, 'punchR', -0.62, HR); pose(rival, 'recoil', 0.55, RR); return { cam: v3(0.2, 0.55, 2.8), look: v3(0, 0.75, 0), fov: 52 }; }],
  // crater: rival lies on his back; the body extends to +X from the feet
  ['crater', () => { pose(hero, 'land', CR.x - 1.9, HR); pose(rival, { lx: -2.3, lz: -0.6, rx: -1.9, rz: 0.9, llx: 0.15, llz: -0.15, rlx: -0.2, rlz: 0.2, hx: -0.25, hy: 0.4 }, CR.x - 0.75, RR, { rx: -Math.PI / 2, y: 0.16, air: true }); rival.updateMatrixWorld(true); const m = head(rival).add(head(hero)).multiplyScalar(0.5);
    return { cam: m.clone().add(v3(0.2, 2.0, 4.2)), look: m.clone().add(v3(0, -0.15, 0)), fov: 50 }; }],
];

window.renderAt = function (t) {
  T.begin(t);
  const [name, fn] = SHOTS[Math.min(SHOTS.length - 1, Math.floor(t))];
  const c = fn(); W.update(t);
  const C = { cam: c.cam, look: c.look, fov: c.fov, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld();
  const close = name.endsWith('Face');
  return T.finish(t, C, { mood: 'night', night: true, camFill: close ? 1.4 : 7, bloom: 0.5 });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
