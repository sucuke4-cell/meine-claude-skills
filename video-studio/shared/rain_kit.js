// rain_kit.js — REAL-looking rain for the sleep channel + stories (skill real-rain, 2026-12-03; user: "so echt wie möglich, soll an echten Regen erinnern").
// What makes rain read as real (and what the old version lacked):
//  1. Rain ON THE GLASS is not grey dots: every drop is a tiny lens that shows the outside upside-down/distorted, has a dark rim and a
//     small highlight; big drops stick, then slide in jerks, leave a CLEAR trail through slightly fogged glass, and small beads sit in the trail.
//  2. Rain OUTSIDE is only visible where it is LIT (a lamp / window light behind it) and in depth layers: near streaks long, bright, slanted;
//     far ones short, faint, lost in mist. Streaks are tapered (dark top → bright bottom, additive).
//  3. Splashes where it lands (window sill, puddles): tiny rings + jumping droplets.
// Everything is a pure function of the loop phase u = ph(t) (loop_kit) → seamless loops.
//   import { rainStreaks, glassRainPass, splashes } from '../../shared/rain_kit.js';
import * as THREE from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// ---------- 1. outside rain: tapered additive streaks in a box, lit by an optional light position ----------
// o: { count, box: {x0,x1,y0,y1,z0,z1}, len: [a,b], trips: [a,b] (whole falls per loop → seamless), slant (x per y), color, light: V3, lightR, base, seed }
export function rainStreaks(o = {}) { const N = o.count ?? 2500, B = o.box, r = rng(o.seed ?? 3), col = new THREE.Color(o.color ?? 0xd8e4f0);
  const pos = new Float32Array(N * 6), clr = new Float32Array(N * 6); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(clr, 3));
  const mat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: true });
  const P = Array.from({ length: N }, () => { const x = B.x0 + r() * (B.x1 - B.x0), z = B.z0 + r() * (B.z1 - B.z0); const near = 1 - (z - B.z0) / (B.z1 - B.z0 + 1e-6);
    let b = (o.base ?? 0.18) * (0.5 + r() * 0.5); if (o.light) { const d = Math.hypot(x - o.light.x, z - o.light.z); b += Math.max(0, 1 - d / (o.lightR ?? 4)) * 0.9; }   // lit rain shows, unlit rain disappears
    return { x, z, off: r(), n: Math.round((o.trips ?? [22, 34])[0] + r() * ((o.trips ?? [22, 34])[1] - (o.trips ?? [22, 34])[0])), len: (o.len ?? [0.25, 0.6])[0] + r() * ((o.len ?? [0.25, 0.6])[1] - (o.len ?? [0.25, 0.6])[0]) * (0.6 + near * 0.6), b: Math.min(1.2, b) }; });
  P.forEach((p, i) => { clr.set([0, 0, 0, col.r * p.b, col.g * p.b, col.b * p.b], i * 6); });                                  // tapered: top black (invisible in additive), bottom bright
  const lines = new THREE.LineSegments(geo, mat); lines.frustumCulled = false; const H = B.y1 - B.y0, sl = o.slant ?? 0.12;
  lines.userData.update = (u) => { for (let i = 0; i < N; i++) { const p = P[i], f = (u * p.n + p.off) % 1, y = B.y1 - f * (H + p.len);
    pos.set([p.x + sl * (B.y1 - y), y + p.len, p.z, p.x + sl * (B.y1 - y + p.len), y, p.z], i * 6); } geo.attributes.position.needsUpdate = true; };
  lines.userData.update(0); return lines; }

// ---------- 2. rain on the glass: post-processing pass that refracts the rendered frame inside window panes ----------
// panes: array of up to 8 screen-space rects [x0, y0, x1, y1] in 0..1 uv (bottom-left origin), e.g. from paneRects(camera, corners)
export function glassRainPass(o = {}) {
  const pass = new ShaderPass({ uniforms: { tDiffuse: { value: null }, u: { value: 0 }, res: { value: new THREE.Vector2(o.W ?? 1920, o.H ?? 1080) }, fogAmt: { value: o.fog ?? 0.55 },
      panes: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 0, 0)) }, nPanes: { value: 0 }, density: { value: o.density ?? 1 }, slide: { value: o.slide ?? 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float u, fogAmt, density, slide; uniform vec2 res; uniform vec4 panes[8]; uniform int nPanes; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      vec3 blur(vec2 uv, float r){ vec3 c = vec3(0.0); for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) c += texture2D(tDiffuse, uv + vec2(float(i), float(j)) * r / res).rgb; return c / 25.0; }
      // static beads in PIXELS (sleep2 lesson: pane-relative sizes made 2-px drops on small on-screen panes): cell = cell size px
      vec3 beads(vec2 p, float cell, float minR, float maxR, float keep, float seed){ vec2 g = p / cell; vec2 c = floor(g); vec2 f = fract(g) - 0.5; float k = h(c + seed);
        if (k > keep * density) return vec3(0.0); vec2 off = (vec2(h(c + seed + 1.3), h(c + seed + 7.1)) - 0.5) * 0.5; float r = mix(minR, maxR, pow(h(c + seed + 3.7), 2.5));
        vec2 d = (f - off) / r; d.y *= 1.12; float l = length(d); if (l > 1.0) return vec3(0.0); return vec3(d * (1.0 - l * l), smoothstep(1.0, 0.7, l)); }
      void main(){ vec4 base = texture2D(tDiffuse, vUv); int hit = -1; vec4 R = vec4(0.0);
        for (int i = 0; i < 8; i++) { if (i >= nPanes) break; vec4 p = panes[i]; if (vUv.x > p.x && vUv.x < p.z && vUv.y > p.y && vUv.y < p.w) { hit = i; R = p; } }
        if (hit < 0) { gl_FragColor = base; return; }
        vec2 S = (R.zw - R.xy) * res; vec2 p = (vUv - R.xy) * res; float ps = float(hit) * 17.0;      // pane size + position in pixels
        vec2 nrm = vec2(0.0); float cov = 0.0, trail = 0.0;
        // sliding drops: one column every ~34 px, each falls whole times per loop (seamless), stick-slip, wobble, clear trail
        float K = floor(S.x / 34.0);
        for (int i = 0; i < 16; i++) { float fi = float(i); if (fi >= K) break; float hx = h(vec2(fi, ps + 3.0)); if (hx > 0.6 * slide) continue;
          float n = 1.0 + floor(h(vec2(fi, ps + 9.0)) * 2.0); float ph = fract(u * n + h(vec2(fi, ps + 11.0)));
          float pj = ph + 0.03 * sin(ph * 6.2831 * 5.0 + fi);
          float y = S.y + 14.0 - pj * (S.y + 40.0); float x0 = (fi + 0.5) / K * S.x + (hx - 0.5) * 14.0;
          float wob = 2.2 * sin(y * 0.09 + fi * 3.0) + 1.0 * sin(y * 0.23 + fi);
          vec2 d = (p - vec2(x0 + wob, y)) / vec2(5.6, 7.0); float l = length(d);
          if (l < 1.0) { nrm += d * (1.0 - l * l) * 1.6; cov = max(cov, smoothstep(1.0, 0.65, l)); }
          float above = p.y - y; float tw = 2.2 * sin(p.y * 0.09 + fi * 3.0) + 1.0 * sin(p.y * 0.23 + fi); float fadeT = (1.0 - smoothstep(0.88, 1.0, ph)) * smoothstep(0.0, 0.04, ph);
          if (above > 0.0 && above < 70.0 && abs(p.x - x0 - tw) < 3.0) { trail = max(trail, (1.0 - above / 70.0) * fadeT);
            vec2 g2 = vec2((p.x - x0 - tw) / 2.2, fract(above / 7.0) - 0.5); if (length(g2 * vec2(0.9, 2.0)) < 0.5 && h(vec2(fi, floor(above / 7.0))) > 0.5) { nrm += g2 * 0.25 * fadeT; cov = max(cov, 0.55 * fadeT); } } }
        vec3 b1 = beads(p, 9.0, 0.1, 0.36, 0.6, ps), b2 = beads(p, 19.0, 0.12, 0.34, 0.32, ps + 40.0), b3 = beads(p, 4.5, 0.12, 0.4, 0.45, ps + 80.0);
        float beadMask = 1.0 - trail;
        nrm += (b1.xy + b2.xy * 1.4 + b3.xy * 0.5) * beadMask; cov = max(cov, max(max(b1.z, b2.z), b3.z * 0.6) * beadMask);
        // glass: slightly fogged (blurred + cold + lighter) except in trails and inside drops
        vec3 sharp = base.rgb, fogged = blur(vUv, 3.5) * vec3(0.92, 0.97, 1.05) + 0.025; vec3 glass = mix(sharp, fogged, fogAmt * (1.0 - trail * 0.85));
        // drops: lens = sample the frame flipped + shifted by ~15 px (shows the scene behind the drop bent) (shows the world through a small lens), dark rim, highlight
        vec2 refr = -nrm * vec2(14.0, 18.0) / res; vec3 lens = texture2D(tDiffuse, vUv + refr).rgb * 1.08;
        float rim = smoothstep(0.35, 1.0, length(nrm)); vec3 drop = lens * (1.0 - rim * 0.45);
        float spec = pow(max(0.0, dot(normalize(nrm + 1e-4), normalize(vec2(-0.5, 0.75)))), 12.0) * smoothstep(0.2, 0.7, length(nrm));
        drop += spec * 0.55;
        gl_FragColor = vec4(mix(glass, drop, cov), base.a); }` });
  pass.userData = { setPanes(rects) { rects.slice(0, 8).forEach((r, i) => pass.uniforms.panes.value[i].set(...r)); pass.uniforms.nPanes.value = Math.min(8, rects.length); }, update(u) { pass.uniforms.u.value = u; } };
  return pass; }
// project a pane's 4 world corners to a screen rect (uv, bottom-left origin)
export function paneRect(camera, corners) { let x0 = 1, y0 = 1, x1 = 0, y1 = 0; for (const c of corners) { const p = c.clone().project(camera); const x = (p.x + 1) / 2, y = (p.y + 1) / 2; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return [x0, y0, x1, y1]; }

// ---------- 3. splashes on a ledge / puddle: tiny rings + droplets, loop-safe ----------
export function splashes(o = {}) { const N = o.count ?? 40, r = rng(o.seed ?? 7), g = new THREE.Group(); const B = o.area;   // area: {x0,x1,y,z0,z1}
  const ringM = new THREE.MeshBasicMaterial({ color: o.color ?? 0xc8d8e8, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending });
  const S = Array.from({ length: N }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.8, 1, 20), ringM.clone()); m.rotation.x = -Math.PI / 2; g.add(m);
    const dot = new THREE.Mesh(new THREE.SphereGeometry(0.004, 6, 4), ringM.clone()); g.add(dot); return { m, dot, x: B.x0 + r() * (B.x1 - B.x0), z: B.z0 + r() * (B.z1 - B.z0), off: r(), n: 8 + Math.floor(r() * 10) }; });
  g.userData.update = (u) => S.forEach(s => { const k = (u * s.n + s.off) % 1; const life = Math.min(1, k / 0.18); const vis = k < 0.18;
    s.m.visible = s.dot.visible = vis; if (!vis) return; s.m.position.set(s.x, B.y + 0.002, s.z); s.m.scale.setScalar(0.004 + life * 0.03); s.m.material.opacity = 0.55 * (1 - life);
    s.dot.position.set(s.x + life * 0.01, B.y + Math.sin(life * Math.PI) * 0.025, s.z); s.dot.material.opacity = 0.7 * (1 - life); });
  g.userData.update(0); return g; }
