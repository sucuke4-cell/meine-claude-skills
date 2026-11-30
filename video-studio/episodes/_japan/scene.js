// japan_kit showcase (test scene)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, ground } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { machiya, torii, toro, chochin, bridge, bamboo, yatai, stairs } from '../../shared/japan_kit.js';
import { stream } from '../../shared/water_kit.js';
import { updateAll } from '../../shared/life_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0x0a1030, 0x2a3a6a, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0x1a2440, 40, 220);
const ns = nightSky({ seed: 5, moonAz: 0.3, moonEl: 0.35 }); scene.add(ns); scene.add(horizonRing({ center: v3(0, 0, 0), radius: 150, kind: 'mountains', fogColor: 0x1a2440 }));
const G = new THREE.Group(); G.scale.setScalar(1.6); scene.add(G); const gr = ground(200, 200, 'stone', 0x5a5650, 0x4a4640, 30); G.add(gr);
const life = [];
for (let i = 0; i < 4; i++) { const m = machiya({ seed: i + 1, w: 6, noren: [0x1e3a6a, 0x6a1e1e, 0x2a5a3a, 0x3a2a5a][i] }); m.position.set(-9, 0, -12 + i * 6.5); m.rotation.y = Math.PI / 2; G.add(m); life.push(m.userData.lantern); }
for (let i = 0; i < 3; i++) { const m = machiya({ seed: i + 7, w: 6 }); m.position.set(9, 0, -12 + i * 6.5); m.rotation.y = -Math.PI / 2; G.add(m); life.push(m.userData.lantern); }
const t1 = torii({ rope: true }); t1.position.set(0, 0, -20); G.add(t1);
for (const x of [-2.5, 2.5]) { const l = toro(); l.position.set(x, 0, -16); G.add(l); }
const st = stairs(); st.position.set(0, 0, -21); G.add(st);
const y = yatai(); y.position.set(4, 0, 4); y.rotation.y = -0.5; G.add(y); life.push(y.userData.lantern);
const b = bamboo({ seed: 4 }); b.position.set(-6, 0, 10); G.add(b); life.push(b);
const s = stream({ width: 4, length: 60 }); s.rotation.y = Math.PI / 2; s.position.set(0, 0.05, 14); G.add(s);
const br = bridge({ length: 7 }); br.position.set(0, 0, 14); br.rotation.y = Math.PI / 2; G.add(br);
const T = storyTools(stage, TL, {});
window.renderAt = function (t) { T.begin(t); updateAll(life, t); ns.userData.update(t, camera); if (s.userData.update) s.userData.update(t);
  const C = t < 3 ? { cam: v3(0, 4, 34), look: v3(0, 4, -10), fov: 55, raw: true } : { cam: v3(6, 3, -14), look: v3(0, 5, -32), fov: 55, raw: true };
  return T.finish(t, C, { mood: 'night' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
