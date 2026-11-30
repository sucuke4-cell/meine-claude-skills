// lens_kit.js — cinematic camera look for the story videos (skill: cinematic-lens, 2026-11-30)
//   const lens = addLens(stage);   then every frame (BEFORE T.finish):  lens.set({ focusOn: headP(av), aperture: 0.004, blur: { x: 1, y: 0, amt: 0.8 }, grain: 0.04, ca: 0.4 })
//   · depth of field (BokehPass): sharp subject, soft background — ONLY for close-ups/medium shots (it costs a second render); off when focusOn is null
//   · directional motion blur (whip pans, chases, dragon dives): blur.amt 0..1 along blur.x/y
//   · film grain + a touch of chromatic aberration at the edges (ca) — keeps flat CG from looking "plastic"
//   godRays({ pos, dir, length, radius, color, count })  — light shafts through windows / clouds / a cave mouth (additive cones, cheap)
//   dustBurst({ pos, t0, size, color })                    — dust ring for landings, stomps, falls; .userData.update(t)
//   footprints(scene, points, o)                          — dark flattened prints on snow/sand/mud
import * as THREE from 'three';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
export function addLens(stage) { const { composer, scene, camera } = stage;
  const bokeh = new BokehPass(scene, camera, { focus: 6, aperture: 0.003, maxblur: 0.008 }); bokeh.enabled = false; composer.insertPass(bokeh, 1);
  const fx = new ShaderPass({ uniforms: { tDiffuse: { value: null }, dir: { value: new THREE.Vector2(1, 0) }, amt: { value: 0 }, grain: { value: 0 }, ca: { value: 0 }, time: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 dir; uniform float amt, grain, ca, time; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + time*7.0) * 43758.5453); }
      void main(){ vec2 d = dir * amt * 0.02; vec4 c = vec4(0.0); for (int i = 0; i < 9; i++) { float k = float(i) / 8.0 - 0.5; c += texture2D(tDiffuse, vUv + d * k); } c /= 9.0;
        vec2 e = (vUv - 0.5) * ca * 0.006; c.r = mix(c.r, texture2D(tDiffuse, vUv + e).r, step(0.001, ca)); c.b = mix(c.b, texture2D(tDiffuse, vUv - e).b, step(0.001, ca));
        c.rgb += (h(vUv * 1000.0) - 0.5) * grain; gl_FragColor = c; }` });
  fx.enabled = false; composer.insertPass(fx, composer.passes.indexOf(bokeh) + 1);
  return { bokeh, fx, set(o = {}) { const f = o.focusOn; bokeh.enabled = !!f; if (f) { bokeh.uniforms.focus.value = camera.position.distanceTo(f); bokeh.uniforms.aperture.value = o.aperture ?? 0.003; bokeh.uniforms.maxblur.value = o.maxblur ?? 0.008; }
    const b = o.blur || {}; const amt = b.amt ?? 0, gr = o.grain ?? 0.035, ca = o.ca ?? 0.3; fx.enabled = amt > 0.001 || gr > 0 || ca > 0;
    fx.uniforms.dir.value.set(b.x ?? 1, b.y ?? 0).normalize(); fx.uniforms.amt.value = amt; fx.uniforms.grain.value = gr; fx.uniforms.ca.value = ca; fx.uniforms.time.value = (o.t ?? 0) % 10; } }; }
function shaftTex() { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const gx = g.createLinearGradient(0, 0, 64, 0); gx.addColorStop(0, 'rgba(0,0,0,1)'); gx.addColorStop(0.5, 'rgba(0,0,0,0)'); gx.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = gx; g.fillRect(0, 0, 64, 256); const t = new THREE.CanvasTexture(c); return t; }
export function godRays(o = {}) { const g = new THREE.Group(), n = o.count ?? 5, L = o.length ?? 12, R = o.radius ?? 1.2, tex = shaftTex();
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(R * (0.6 + (i % 3) * 0.25), L, 12, 1, true), new THREE.MeshBasicMaterial({ map: tex, color: o.color ?? 0xfff2c8, transparent: true, opacity: (o.opacity ?? 0.16) * (0.6 + (i % 2) * 0.4), blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    m.geometry.translate(0, -L / 2, 0); m.position.set((i - n / 2) * R * 0.5, 0, (i % 2) * R * 0.3); m.userData.noBlock = m.userData.noGuard = true; g.add(m); }
  if (o.pos) g.position.copy(o.pos); const d = (o.dir || new THREE.Vector3(0.3, -1, 0.2)).clone().normalize(); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d);
  g.userData.update = t => g.children.forEach((m, i) => { m.material.opacity = (o.opacity ?? 0.16) * (0.6 + (i % 2) * 0.4) * (0.8 + 0.2 * Math.sin(t * 0.7 + i * 1.7)); }); return g; }
export function dustBurst(o = {}) { const N = o.count ?? 70, S = o.size ?? 1, g = new THREE.Group(), geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color: o.color ?? 0xc8b89a, size: 0.35 * S, transparent: true, opacity: 0.7, depthWrite: false }); const pts = new THREE.Points(geo, mat); pts.userData.noGuard = true; g.add(pts);
  const dirs = Array.from({ length: N }, (_, i) => { const a = i / N * Math.PI * 2 + Math.sin(i * 7.3) * 0.3; return [Math.cos(a), 0.15 + Math.abs(Math.sin(i * 3.1)) * 0.35, Math.sin(a), 0.6 + Math.abs(Math.sin(i * 1.7)) * 0.6]; });
  if (o.pos) g.position.copy(o.pos);
  g.userData.update = t => { const d = t - (o.t0 ?? 0); g.visible = d >= 0 && d < 2.5; if (!g.visible) return; const e = 1 - Math.exp(-d * 3);
    dirs.forEach(([x, y, z, s], i) => { const r = e * 2.6 * S * s; pos[i * 3] = x * r; pos[i * 3 + 1] = y * e * 1.4 * S + 0.1; pos[i * 3 + 2] = z * r; }); geo.attributes.position.needsUpdate = true; mat.opacity = 0.7 * (1 - d / 2.5); mat.size = 0.35 * S * (1 + d); };
  return g; }
export function footprints(scene, points, o = {}) { const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({ color: o.color ?? 0x000000, transparent: true, opacity: o.opacity ?? 0.22, depthWrite: false });
  points.forEach((p, i) => { const f = new THREE.Mesh(new THREE.CircleGeometry(o.size ?? 0.18, 10), m); f.scale.set(0.7, 1.3, 1); f.rotation.x = -Math.PI / 2; f.rotation.z = (o.yaw ?? 0); f.position.set(p.x + (i % 2 ? 0.12 : -0.12), 0.015, p.z); g.add(f); }); scene.add(g); return g; }
