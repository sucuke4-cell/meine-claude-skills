// water_kit.js — living water for the user's three.js story videos (skill: living-water).
// The old water was a flat blue plane (or a few sine bumps with one colour) → it looked dead.
// ocean(o) → a MeshStandardMaterial ocean with:
//   - Gerstner waves on the GPU (crests get sharp, troughs round; 5 waves, direction + wavelength mix), amplitude scales with `storm`
//   - animated small ripples (procedural noise bent into the normal → moving sun glints that sparkle)
//   - depth colour: deep blue in the troughs, turquoise/lighter on the wave faces, sky colour reflected at grazing angles (fresnel)
//   - white foam on the crests (more in a storm) + foam band where the water meets the shore (o.shoreZ / o.shoreDist)
//   - fog, lights and shadows still work (it is a patched standard material)
// water.userData.update(t, {storm, sky}) · water.userData.heightAt(x, z, t) → surface y for floating things (boats, fish, debris)
// splash(o) → droplets + spray ring; call .userData.update(t) (starts at o.t0) · ripples(o) → expanding rings on calm water
// stream(o) → flowing river ribbon with scrolling foam streaks (rivers, waterfalls via o.vertical)
import * as THREE from 'three';
import { rng, canvasTex } from './world_kit.js';

const WAVES = [ // dirX, dirZ, wavelength, amp, steepness
  [1.0, 0.25, 18, 0.32, 0.55], [0.7, -0.7, 11, 0.2, 0.5], [-0.3, 1.0, 7, 0.12, 0.45], [0.2, 0.9, 4.2, 0.06, 0.4], [-0.9, 0.35, 2.6, 0.035, 0.35]];

export function ocean(o = {}) {
  const size = o.size ?? 600, seg = o.segments ?? 220, seed = o.seed ?? 1;
  const geo = new THREE.PlaneGeometry(size, size, seg, seg); geo.rotateX(-Math.PI / 2);
  const U = { uTime: { value: 0 }, uStorm: { value: o.storm ?? 0 }, uDeep: { value: new THREE.Color(o.deep ?? 0x0b3a5a) }, uShallow: { value: new THREE.Color(o.shallow ?? 0x1f8fa8) },
    uFoam: { value: new THREE.Color(o.foam ?? 0xf4fbff) }, uSky: { value: new THREE.Color(o.sky ?? 0x9ac8ff) }, uShoreZ: { value: o.shoreZ ?? 1e5 }, uShoreDir: { value: o.shoreDir ?? 1 }, uCalm: { value: o.calm ?? 1 } };
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.12, metalness: 0.05, transparent: !!o.opacity, opacity: o.opacity ?? 1 });
  const waveGLSL = WAVES.map(([dx, dz, L, A, Q], i) => { const len = Math.hypot(dx, dz); return `{ vec2 D = vec2(${(dx / len).toFixed(4)}, ${(dz / len).toFixed(4)}); float k = ${(2 * Math.PI / L).toFixed(5)}; float c = sqrt(9.8 / k);
      float a = ${A.toFixed(4)} * amp; float q = ${Q.toFixed(3)}; float f = k * (dot(D, p.xz) - c * uTime * 0.8) + ${(i * 1.7 + seed).toFixed(2)};
      disp.x += q * a * D.x * cos(f); disp.z += q * a * D.y * cos(f); disp.y += a * sin(f);
      nrm.x -= D.x * k * a * cos(f); nrm.z -= D.y * k * a * cos(f); nrm.y -= q * k * a * sin(f); }`; }).join('\n');
  m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      uniform float uTime, uStorm, uCalm, uShoreZ, uShoreDir; varying vec3 vWPos; varying float vH;`)
      .replace('#include <beginnormal_vertex>', `vec3 p = (modelMatrix * vec4(position, 1.0)).xyz; float amp = mix(0.35, 1.0, uCalm) + uStorm * 2.2; if (uShoreZ < 9e4) amp *= mix(0.12, 1.0, smoothstep(-0.5, 10.0, (p.z - uShoreZ) * uShoreDir));   // waves calm down at the beach
        vec3 disp = vec3(0.0); vec3 nrm = vec3(0.0, 1.0, 0.0);
        ${waveGLSL}
        vec3 objectNormal = normalize(nrm);
        #ifdef USE_TANGENT
          vec3 objectTangent = vec3(1.0, 0.0, 0.0);
        #endif`)
      .replace('#include <begin_vertex>', `vec3 transformed = position + disp; vH = disp.y / max(0.05, 0.6 * amp); vWPos = p + disp;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform float uTime, uStorm, uShoreZ, uShoreDir; uniform vec3 uDeep, uShallow, uFoam, uSky; varying vec3 vWPos; varying float vH;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        if (uShoreZ < 9e4 && (vWPos.z - uShoreZ) * uShoreDir < -0.6) discard;   // never draw water on the land side
        float rip = fbm(vWPos.xz * 0.35 + vec2(uTime * 0.25, uTime * 0.18)) ;
        float face = clamp(vH * 0.5 + 0.5, 0.0, 1.0);
        vec3 water = mix(uDeep, uShallow, smoothstep(0.2, 0.95, face) * 0.85 + rip * 0.15);
        float foamN = fbm(vWPos.xz * 0.9 + vec2(uTime * 0.6, -uTime * 0.4));
        float crest = smoothstep(0.62 - uStorm * 0.25, 0.95 - uStorm * 0.2, face + (foamN - 0.5) * 0.35);
        float shore = uShoreZ > 9e4 ? 0.0 : (1.0 - smoothstep(0.0, 2.6 + uStorm * 3.0, (vWPos.z - uShoreZ) * uShoreDir)) * smoothstep(0.3, 0.75, foamN + 0.15 * sin(uTime * 1.3 + vWPos.x * 0.4));
        float foam = clamp(crest * (0.55 + uStorm * 0.6) + shore, 0.0, 1.0);
        diffuseColor.rgb = mix(water, uFoam, foam);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { vec2 q = vWPos.xz * 1.6 + vec2(uTime * 0.9, uTime * 0.55); float e = 0.08;
          float a0 = fbm(q), ax = fbm(q + vec2(e, 0.0)), az = fbm(q + vec2(0.0, e)); vec3 g = vec3(-(ax - a0) / e, 0.0, -(az - a0) / e) * (0.07 + uStorm * 0.1);
          normal = normalize(normal + (viewMatrix * vec4(g, 0.0)).xyz); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { float fr = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 4.0); totalEmissiveRadiance += uSky * fr * 0.55 * (1.0 - foam); }`);
  };
  m.customProgramCacheKey = () => 'water_kit_ocean_' + seed;
  const mesh = new THREE.Mesh(geo, m); mesh.receiveShadow = true; mesh.userData.noBlock = true; mesh.name = 'ok:ocean';
  if (o.position) mesh.position.copy(o.position);
  mesh.userData.update = (t, p = {}) => { U.uTime.value = t; if (p.storm != null) U.uStorm.value = p.storm; if (p.sky != null) U.uSky.value.set(p.sky); if (p.deep != null) U.uDeep.value.set(p.deep); if (p.shallow != null) U.uShallow.value.set(p.shallow); };
  // CPU mirror of the vertical part (for floating objects); same constants as the shader
  mesh.userData.heightAt = (x, z, t) => { const storm = U.uStorm.value; let amp = (0.35 + 0.65 * U.uCalm.value) + storm * 2.2; let y = 0;
    if (U.uShoreZ.value < 9e4) { const d = (z - U.uShoreZ.value) * U.uShoreDir.value, u = Math.min(1, Math.max(0, (d + 0.5) / 10.5)); amp *= 0.12 + 0.88 * u * u * (3 - 2 * u); }
    WAVES.forEach(([dx, dz, L, A], i) => { const len = Math.hypot(dx, dz), k = 2 * Math.PI / L, c = Math.sqrt(9.8 / k); y += A * amp * Math.sin(k * ((dx / len) * x + (dz / len) * z - c * t * 0.8) + i * 1.7 + seed); });
    return y + mesh.position.y; };
  mesh.userData.uniforms = U;
  return mesh;
}

// ---------- splash: droplets on ballistic arcs + a spray ring + a foam disc that fades ----------
export function splash(o = {}) {
  const N = o.count ?? 70, pos = o.position ? o.position.clone() : new THREE.Vector3(), t0 = o.t0 ?? 0, power = o.power ?? 1, r = rng(o.seed ?? 3), g = new THREE.Group();
  const geo = new THREE.BufferGeometry(), arr = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  const vel = Array.from({ length: N }, () => { const a = r() * Math.PI * 2, s = (1.5 + r() * 3.5) * power; return [Math.cos(a) * s * (0.3 + r() * 0.7), (3 + r() * 5) * power, Math.sin(a) * s * (0.3 + r() * 0.7)]; });
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xeaf6ff, size: 0.09 * power + 0.04, transparent: true, opacity: 0.95, depthWrite: false })); pts.frustumCulled = false; g.add(pts);
  const ringTex = canvasTex(128, 128, (c, w, h) => { const grd = c.createRadialGradient(w / 2, h / 2, w * 0.28, w / 2, h / 2, w / 2); grd.addColorStop(0, 'rgba(255,255,255,0)'); grd.addColorStop(0.6, 'rgba(255,255,255,0.9)'); grd.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = grd; c.fillRect(0, 0, w, h); });
  const ring = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: ringTex, transparent: true, depthWrite: false, opacity: 0 })); ring.rotation.x = -Math.PI / 2; g.add(ring);
  g.position.copy(pos); g.userData.noBlock = true; g.traverse(c => c.userData.noBlock = true);
  g.userData.update = t => { const d = t - t0; g.visible = d >= 0 && d < 2.2; if (!g.visible) return;
    for (let i = 0; i < N; i++) { const [vx, vy, vz] = vel[i]; arr[i * 3] = vx * d; arr[i * 3 + 1] = Math.max(-0.1, vy * d - 4.9 * d * d); arr[i * 3 + 2] = vz * d; } geo.attributes.position.needsUpdate = true;
    pts.material.opacity = 0.95 * (1 - Math.min(1, d / 1.6)); const rs = 0.6 + d * 3.5 * power; ring.scale.set(rs, rs, 1); ring.material.opacity = 0.85 * Math.max(0, 1 - d / 1.4); ring.position.y = o.surfaceY != null ? o.surfaceY - pos.y + 0.04 : 0.04; };
  return g;
}
// ---------- ripples: concentric rings that spread and fade (fish nibbling, raindrops, magic) ----------
export function ripples(o = {}) { const g = new THREE.Group(), n = o.rings ?? 4, period = o.period ?? 1.6, maxR = o.radius ?? 2.2, t0 = o.t0 ?? 0;
  const ringM = () => new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false });
  const rings = Array.from({ length: n }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.94, 1, 48), ringM()); m.rotation.x = -Math.PI / 2; g.add(m); return m; });
  if (o.position) g.position.copy(o.position); g.traverse(c => c.userData.noBlock = true);
  g.userData.update = t => { const d = t - t0; rings.forEach((m, i) => { const u = ((d / period + i / n) % 1 + 1) % 1; const s = 0.1 + u * maxR; m.scale.set(s, s, 1); m.material.opacity = d < 0 || (o.dur && d > o.dur) ? 0 : 0.6 * (1 - u); }); };
  return g; }
// ---------- stream: a flowing ribbon (river / brook / waterfall) with scrolling foam streaks ----------
export function stream(o = {}) { const w = o.width ?? 4, len = o.length ?? 40, speed = o.speed ?? 1.2;
  const tex = canvasTex(128, 512, (c, W, H) => { const r = rng(o.seed ?? 5); c.fillStyle = '#1f7fa0'; c.fillRect(0, 0, W, H); for (let i = 0; i < 140; i++) { c.strokeStyle = `rgba(255,255,255,${0.15 + r() * 0.45})`; c.lineWidth = 1 + r() * 3; const x = r() * W, y = r() * H; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 6, y + 10 + r() * 40); c.stroke(); } });
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(w / 4, len / 8);
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.15, metalness: 0.05, transparent: true, opacity: 0.92, emissive: 0x0a2a3a, emissiveIntensity: 0.3 });
  const geo = new THREE.PlaneGeometry(w, len, 8, 40); const mesh = new THREE.Mesh(geo, m); if (!o.vertical) mesh.rotation.x = -Math.PI / 2; mesh.userData.noBlock = true; mesh.name = 'ok:stream';
  const base = geo.attributes.position.array.slice();
  mesh.userData.update = t => { tex.offset.y = -t * speed / 8; const p = geo.attributes.position.array; for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(base[i + 1] * 0.8 - t * 3) * 0.05 + Math.sin(base[i] * 2 + t * 2) * 0.02; geo.attributes.position.needsUpdate = true; };
  return mesh; }
