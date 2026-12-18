// roblox_kit.js — Roblox Studio layout + Blender models → three.js (decision 2026-12-18: Roblox + Blender, animation in three.js)
// layout.json comes from video-studio/roblox/export_layout.lua (compact form: parts = [name, shape, size, pos, color, material, extra]).
// extra.blender = "<GLB name>" replaces the part by ./models/<name>.glb (bottom of the model on the bottom of the part, centred),
// extra.blender = "-" hides the part (it is part of a Blender model), extra.light → PointLight, extra.fire → flame.
// Units: studs × S (default 0.3) — R6 block avatars (avatars_block.js) have the same proportions as Roblox R6, so Blender gear in studs fits them.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const col = c => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
const ROUGH = { Slate: 0.92, Cobblestone: 0.95, Brick: 0.9, Metal: 0.45, Neon: 1, Plastic: 0.6, SmoothPlastic: 0.4, Wood: 0.8, WoodPlanks: 0.8, Concrete: 0.95, Glass: 0.1 };
const loader = new GLTFLoader();
const cache = {};
export async function loadGLB(name, dir = './models') {
  if (!cache[name]) cache[name] = loader.loadAsync(`${dir}/${name}.glb`).then(g => g.scene);
  const src = await cache[name]; const g = src.clone(true);
  g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; const m = o.material; if (m && m.emissive && m.emissiveIntensity > 0 && m.emissive.getHex() !== 0) m.emissiveIntensity = Math.min(m.emissiveIntensity, 1.5); } });
  return g;
}

// stud position → three position (arena centre = origin, floor top = y 0)
export function makeMap(o = {}) {
  const S = o.S ?? 0.3, O = o.origin ?? [0, 1.05, -100];
  return { S, p: (x, y, z) => new THREE.Vector3((x - O[0]) * S, (y - O[1]) * S, (z - O[2]) * S) };
}

export async function buildRobloxLayout(scene, layout, o = {}) {
  const map = makeMap(o), S = map.S; const root = new THREE.Group(); root.name = 'robloxLayout'; scene.add(root);
  const lights = [], fires = [];
  for (const row of layout.parts) {
    const [name, shape, size, pos, color, material, extra = {}] = row;
    if (o.skip && o.skip.includes(name)) continue;
    const P = map.p(...pos);
    const R = new THREE.Matrix4();
    if (extra.rot) { const r = extra.rot; R.makeBasis(new THREE.Vector3(r[0], r[1], r[2]), new THREE.Vector3(r[3], r[4], r[5]), new THREE.Vector3(r[6], r[7], r[8])); }
    const quat = new THREE.Quaternion().setFromRotationMatrix(R);
    if (extra.light) { const L = new THREE.PointLight(col(extra.light.color), extra.light.brightness * (o.lightScale ?? 6), extra.light.range * S * 1.3, 1.6); L.position.copy(P); L.castShadow = false; root.add(L); lights.push(L); }
    if (extra.fire) fires.push(flame(root, P.clone().add(new THREE.Vector3(0, 0.35 * S, 0)), S));
    if (extra.blender === '-' || extra.tr >= 1) continue;
    if (extra.blender) {
      const g = await loadGLB(extra.blender, o.modelDir);
      g.scale.setScalar(S);
      // only the yaw of the part is used: Blender models stand upright (a Roblox cylinder placeholder lies on its X axis → crater stood up like a wall)
      const ax = new THREE.Vector3(1, 0, 0).applyQuaternion(quat); const yaw = shape === 'Cylinder' ? 0 : Math.atan2(-ax.z, ax.x);
      g.rotation.set(0, yaw, 0);
      g.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(g); const c = box.getCenter(new THREE.Vector3());
      // bottom of the model on the bottom of the part (cylinders in Roblox lie on their X axis → their "height" is size[0])
      const partBottom = P.y - (shape === 'Cylinder' && extra.rot ? size[0] : size[1]) / 2 * S;
      g.position.set(P.x - c.x, partBottom - box.min.y, P.z - c.z);
      g.name = name; root.add(g); continue;
    }
    let geo;
    if (shape === 'Ball') geo = new THREE.SphereGeometry(size[0] / 2 * S, 32, 20);
    else if (shape === 'Cylinder') { geo = new THREE.CylinderGeometry(size[1] / 2 * S, size[1] / 2 * S, size[0] * S, 64); geo.rotateZ(-Math.PI / 2); } // Roblox cylinder axis = X
    else geo = new THREE.BoxGeometry(size[0] * S, size[1] * S, size[2] * S);
    const mat = material === 'Neon' ? new THREE.MeshBasicMaterial({ color: col(color), fog: false })
      : new THREE.MeshStandardMaterial({ color: col(color), roughness: ROUGH[material] ?? 0.7, metalness: material === 'Metal' ? 0.6 : 0, transparent: extra.tr > 0, opacity: 1 - (extra.tr || 0) });
    const m = new THREE.Mesh(geo, mat); m.position.copy(P); m.quaternion.copy(quat); m.castShadow = m.receiveShadow = material !== 'Neon'; m.name = name; root.add(m);
  }
  const fighters = {}; for (const [k, [p, ry]] of Object.entries(layout.fighters || {})) fighters[k] = { pos: map.p(p[0], p[1] - 3, p[2]), ry };  // torso centre → feet
  const update = t => { fires.forEach((f, i) => f(t + i * 0.37)); lights.forEach((L, i) => { L.userData.base ??= L.intensity; if (layout.parts) L.intensity = L.userData.base * (0.88 + 0.12 * Math.sin(t * 13 + i * 2.1) * Math.sin(t * 7.3 + i)); }); };
  return { root, map, lights, fighters, update };
}

// simple layered flame (additive cones) that flickers
function flame(parent, P, S) {
  const g = new THREE.Group(); g.position.copy(P); parent.add(g);
  const mk = (c, r, h, op) => { const m = new THREE.Mesh(new THREE.ConeGeometry(r * S, h * S, 12, 1, true), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.position.y = h * S / 2; g.add(m); return m; };
  const outer = mk(0xff5a14, 1.0, 3.4, 0.55), mid = mk(0xff9a2a, 0.7, 2.6, 0.7), core = mk(0xffe6a0, 0.35, 1.6, 0.9);
  return t => { const k = 1 + 0.18 * Math.sin(t * 17) * Math.sin(t * 9.1); outer.scale.set(1, k, 1); mid.scale.set(1, 1.1 - (k - 1), 1); core.scale.set(1, k * 0.95, 1); g.rotation.y = t * 1.7; };
}

// Blender gear on an R6 block avatar (avatars_block.js): gear is modelled in studs around the head centre / torso top / arm top
export async function dressR6(av, items, dir) {
  const P = av.userData.P; const out = [];
  for (const it of items) {
    const g = await loadGLB(it.glb, dir); const parent = it.on === 'head' ? P.head : it.on === 'armR' ? P.armR : it.on === 'armL' ? P.armL : P.body;
    g.position.set(...(it.at || [0, 0, 0])); if (it.mirror) g.scale.x = -1; if (it.ry) g.rotation.y = it.ry;
    parent.add(g); out.push(g);
  }
  return out;
}
