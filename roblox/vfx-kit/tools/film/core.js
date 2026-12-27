// Film renderer for VFX films with many fine details: real light and shadow, mirror floor, HDR glow, tens of thousands of points, engraved
// lines and "front" materials (a wave turns every object into a star drawing). A film module exports { dur, w, h, build(F) -> draw(t) }.
// draw(t) is a pure function of the time: it sets everything for that moment, so any second can be rendered alone and in parallel.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshSurfaceSampler } from 'three/addons/math/MeshSurfaceSampler.js';
const film = (await import('/film.js')).default, Q = new URLSearchParams(location.search), SC = +(Q.get('s') || 1), W = Math.round(film.w * SC), H = Math.round(film.h * SC);
const V = THREE.Vector3, V3 = (x, y, z) => new V(x, y, z), C = c => new THREE.Color(c);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * k) : a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a)), ease = k => k * k * (3 - 2 * k), rnd = (a, b = 0) => { const x = Math.sin(a * 127.1 + b * 311.7 + 1.3) * 43758.5453; return x - Math.floor(x); };
let sd = 7; const rng = () => (sd = (sd * 16807) % 2147483647) / 2147483647; // same numbers in every parallel page
const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H); document.body.append(R.domElement); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.autoClear = false;
const HF = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false };
const NOISE = `float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=p*2.03+17.3;a*=.5;}return s;}`;
// ---------- full screen passes ----------
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); qs.add(quad); quad.frustumCulled = false;
const pass = (fs, u = {}) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;' + fs, depthTest: false, depthWrite: false });
const run = (m, rt) => { quad.material = m; R.setRenderTarget(rt); R.render(qs, qc); };
const bake = (fs, w, h, u) => { const rt = new THREE.WebGLRenderTarget(w, h, { ...HF, wrapS: THREE.RepeatWrapping, wrapT: THREE.ClampToEdgeWrapping, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); run(pass(fs, u), rt); return rt.texture; };
const main = new THREE.WebGLRenderTarget(W, H, { ...HF, depthBuffer: true, samples: 4 }), refl = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { ...HF, depthBuffer: true, samples: 0 });
const pyr = Array.from({ length: 7 }, (_, i) => new THREE.WebGLRenderTarget(Math.max(2, W >> i + 1), Math.max(2, H >> i + 1), HF)), pyu = pyr.map(r => r.clone());
const down = pass(`uniform sampler2D a;uniform vec2 p;uniform float th;void main(){vec3 c=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec3 s=clamp(texture2D(a,u+vec2(x,y)*p).rgb,0.,60.);s=s.r+s.g+s.b>=0.?s:vec3(0.);float w=(x==0?2.:1.)*(y==0?2.:1.);c+=s*w/16.;}float l=max(c.r,max(c.g,c.b));if(th>0.)c*=smoothstep(th*.6,th*1.8,l);gl_FragColor=vec4(c,1.);}`, { a: null, p: new THREE.Vector2(), th: 0 });
const up = pass(`uniform sampler2D a,b;uniform vec2 p;uniform float k;void main(){vec3 c=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float w=(x==0?2.:1.)*(y==0?2.:1.);c+=texture2D(a,u+vec2(x,y)*p).rgb*w/16.;}gl_FragColor=vec4(texture2D(b,u).rgb+c*k,1.);}`, { a: null, b: null, p: new THREE.Vector2(), k: .85 });
const fin = pass(NOISE + `uniform sampler2D a,b;uniform float bloom,expo,ca,vig,grain,fade,flash,t,scope,asp,sat,rays;uniform vec3 flashC,tint;uniform vec2 sun;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 d=u-.5;float r2=dot(d,d);vec2 o=d*r2*ca;vec3 c=vec3(texture2D(a,u+o).r,texture2D(a,u).g,texture2D(a,u-o).b)+texture2D(b,u).rgb*bloom;
if(rays>0.){vec3 g=vec3(0.);vec2 s=(sun-u)/22.;float j=h13(vec3(u*900.,t));for(int i=0;i<20;i++)g+=texture2D(b,u+s*(float(i)+j)).rgb*(1.-float(i)/20.);c+=g*rays/20.;}
c*=expo;float l=dot(c,vec3(.25,.6,.15));c=mix(vec3(l),c,sat)*tint;c*=1.-vig*smoothstep(.12,.75,r2*1.9);c=aces(c);
c=mix(c,flashC,flash);c*=fade;c=pow(c,vec3(1./2.2));c+=(h13(vec3(gl_FragCoord.xy,t*60.))-.5)*grain;if(scope>0.){vec2 q=(u-.5)*vec2(asp,1.);float r=length(q),a=atan(q.y,q.x);float m=smoothstep(.482,.468,r);float ln=0.;ln+=smoothstep(.0016,.0004,abs(q.x))*step(.05,abs(q.y))+smoothstep(.0016,.0004,abs(q.y))*step(.05,abs(q.x));ln+=smoothstep(.0014,.0003,abs(r-.45))+.6*smoothstep(.0012,.0003,abs(r-.30));float tk=abs(fract(a*180./3.14159/5.)-.5)*5.*3.14159/180.*r;ln+=smoothstep(.0014,.0004,tk)*step(.432,r)*step(r,.45);float tx=abs(fract(q.x*40.)-.5)/40.,ty=abs(fract(q.y*40.)-.5)/40.;ln+=smoothstep(.0013,.0003,tx)*step(abs(q.y),.007)*step(.05,abs(q.x))+smoothstep(.0013,.0003,ty)*step(abs(q.x),.007)*step(.05,abs(q.y));c=(c+vec3(.95,.55,.2)*ln*.32*step(r,.46))*m*(1.-.55*smoothstep(.3,.48,r));c+=vec3(.5,.32,.12)*exp(-pow((r-.483)*150.,2.))*.5;}gl_FragColor=vec4(c,1.);}`,
  { a: null, b: null, bloom: 1, expo: 1, ca: .008, vig: .5, grain: .03, fade: 1, flash: 0, t: 0, scope: 0, asp: W / H, sat: 1, rays: 0, flashC: C('#dfeaff'), tint: V3(1, 1, 1), sun: new THREE.Vector2(.5, .5) });
const cam = new THREE.PerspectiveCamera(45, W / H, .08, 4000);
const mcam = new THREE.PerspectiveCamera(); mcam.matrixAutoUpdate = false;
// ---------- "front": a growing ball turns things into drawings of light ----------
const front = { uC: { value: V3(0, 0, 0) }, uR: { value: 0 }, uT: { value: 0 }, uNeb: { value: null }, uRefl: { value: refl.texture }, uRes: { value: new THREE.Vector2(W, H) }, uClip: { value: -1e4 }, uPx: { value: H } };
const patch = (m, o = {}) => { m.onBeforeCompile = s => {
  Object.assign(s.uniforms, front, o.u || {});
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 rest;attribute vec2 mask;varying vec2 vMk;varying vec3 wP;varying vec3 wN;varying vec3 oP;').replace('#include <project_vertex>', `#include <project_vertex>
  vec4 wq=vec4(transformed,1.);vec3 wn=objectNormal;\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;wn=mat3(instanceMatrix)*wn;\n#endif\nwP=(modelMatrix*wq).xyz;wN=normalize(mat3(modelMatrix)*wn);oP=rest.w<.5?rest.xyz:position;vMk=mask;`);
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE}\nvarying vec2 vMk;varying vec3 wP;varying vec3 wN;varying vec3 oP;uniform vec3 uC;uniform float uR,uT,uClip;uniform sampler2D uNeb,uRefl;uniform vec2 uRes;${o.head || ''}`)
    .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif(wP.y<uClip)discard;')
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.bump ? `vec3 bN=normalize(wN);{float bh=0.,fw=length(fwidth(oP));${o.bump}\nvec3 vx=dFdx(-vViewPosition),vy=dFdy(-vViewPosition),r1=cross(vy,normal),r2=cross(normal,vx);float de=dot(vx,r1)*faceDirection;vec3 gr=sign(de)*(dFdx(bh)*r1+dFdy(bh)*r2);normal=normalize(abs(de)*normal-gr+1e-12*normal);bN=normalize((vec4(normal,0.)*viewMatrix).xyz);}` : ''}`)
    .replace('#include <opaque_fragment>', `${o.bump ? (o.body || '').replace(/\bwN\b/g, 'bN') : o.body || ''}\n#include <opaque_fragment>
  ${o.noFront ? '' : `if(uR>0.){float ds=distance(wP,uC)+(vn(wP*1.7)-.5)*1.6;float k=smoothstep(uR,uR-1.2,ds);vec3 vd=normalize(cameraPosition-wP);float fr=pow(1.-abs(dot(vd,normalize(wN))),2.5);
  vec2 nu=vec2(atan(-vd.z,-vd.x)/6.2832+.5,asin(clamp(-vd.y,-1.,1.))/3.1416+.5);vec3 sk=texture2D(uNeb,nu).rgb;
  vec3 st=sk*mix(.10,.42,smoothstep(11.5,13.,max(length(wP.xz),wP.y)))+vec3(.003,.008,.022)+vec3(.08,.24,.7)*fr*.32;gl_FragColor.rgb=mix(gl_FragColor.rgb,st,k*.96);
  float e=exp(-pow((ds-uR+.5)*2.2,2.));gl_FragColor.rgb+=(vec3(.2,.5,1.3)*.55+vec3(1.6,1.,.35)*pow(vn(wP*14.),5.)*2.2)*e;}`}`);
}; m.customProgramCacheKey = () => (o.key || '') + (o.noFront ? 'n' : 'f') + (o.bump ? 'b' : ''); return m; };
const std = (o, p) => patch(new THREE.MeshStandardMaterial(o), p);
// ---------- points: tiny round lights, the big ones get a cross of light ----------
// attributes: position, col, siz, sd. `move` is GLSL that may change p (position), s (size) and a (brightness); uniforms k0..k3 are free to use.
const PT = (pos, col, siz, o = {}) => { const g = new THREE.BufferGeometry(), n = pos.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('siz', new THREE.Float32BufferAttribute(siz, 1)); g.setAttribute('sd', new THREE.Float32BufferAttribute(Float32Array.from({ length: n }, rng), 1)); for (const k in o.attr || {}) g.setAttribute(k, new THREE.Float32BufferAttribute(...o.attr[k]));
  const u = { ...front, k0: { value: 0 }, k1: { value: 0 }, k2: { value: 0 }, k3: { value: 0 }, amp: { value: 1 }, ...(o.u || {}) };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, depthTest: o.depth !== false, blending: THREE.AdditiveBlending,
    vertexShader: NOISE + `attribute vec3 col;attribute float siz,sd;uniform float uT,uR,k0,k1,k2,k3,amp,uPx,uClip;uniform vec3 uC;varying vec3 c;varying float big;${o.head || ''}
void main(){vec3 p=position;float s=siz,a=1.;a*=.72+.28*sin(uT*(1.5+sd*5.)+sd*40.);{${o.move || ""}}
vec4 w=modelMatrix*vec4(p,1.);if(w.y<uClip)a=0.;vec4 m=viewMatrix*w;gl_Position=projectionMatrix*m;float px=s*uPx*projectionMatrix[1][1]*.5/max(-m.z,.01);
float rs=uPx/544.,z=clamp(px,${(o.min || 1.4).toFixed(2)}*rs,${(o.max || 90).toFixed(1)}*rs);a*=min(1.,px*px/(z*z)*1.6+${(o.far || .12).toFixed(2)});${o.near ? `a*=smoothstep(${o.near[0].toFixed(2)},${o.near[1].toFixed(2)},-m.z);` : ''}gl_PointSize=z;big=smoothstep(7.,26.,z/rs);c=col*a*amp;if(a<.004)gl_Position=vec4(9.);}`,
    fragmentShader: `varying vec3 c;varying float big;void main(){vec2 q=gl_PointCoord*2.-1.;float r=length(q);if(r>1.)discard;float core=exp(-r*r*mix(3.,42.,big)),halo=pow(1.-r,3.)*mix(0.,.16,big),x=big*.55*(exp(-abs(q.x)*26.-abs(q.y)*5.)+exp(-abs(q.y)*26.-abs(q.x)*5.))*(1.-r);gl_FragColor=vec4(c*(core*mix(1.,2.6,big)+halo+x),1.);}` });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.u = u; p.renderOrder = o.order || 5; return p; };
// thin light lines (1 px, many): birth = moment 0..1 at which a point of the line appears (k0 = progress)
const LN = (pos, col, birth, o = {}) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('b', new THREE.Float32BufferAttribute(birth, 1)); for (const k in o.attr || {}) g.setAttribute(k, new THREE.Float32BufferAttribute(...o.attr[k]));
  const u = { ...front, k0: { value: 1 }, k1: { value: 0 }, k2: { value: 0 }, k3: { value: 0 }, amp: { value: 1 }, ...(o.u || {}) };
  const l = new THREE.LineSegments(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: NOISE + `attribute vec3 col;attribute float b;uniform float uT,uR,k0,k1,k2,k3,amp,uClip;uniform vec3 uC;varying vec4 c;varying float wy;${o.head || ''}void main(){vec3 p=position;float a=1.;{${o.move || ""}}vec4 w=modelMatrix*vec4(p,1.);wy=w.y;gl_Position=projectionMatrix*viewMatrix*w;gl_Position.z-=.0004*gl_Position.w;c=vec4(col*a*amp,b);}`, fragmentShader: `varying vec4 c;varying float wy;uniform float k0,uClip;void main(){if(c.a>k0||wy<uClip)discard;gl_FragColor=vec4(c.rgb*(1.+7.*smoothstep(k0-.05,k0,c.a)*step(k0,.999)),1.);}` }));
  l.frustumCulled = false; l.u = u; l.renderOrder = 4; return l; };
const edges = (geo, ang = 28) => new THREE.EdgesGeometry(geo, ang).attributes.position.array;
const sample = (geo, n) => { const s = new MeshSurfaceSampler(new THREE.Mesh(geo)); s.setRandomGenerator(rng).build(); const p = V3(), N = V3(), out = new Float32Array(n * 3), no = new Float32Array(n * 3); for (let i = 0; i < n; i++) { s.sample(p, N); p.toArray(out, i * 3); N.toArray(no, i * 3); } return [out, no]; };
const canvas = (w, h, f, o = {}) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (!o.data) t.colorSpace = THREE.SRGBColorSpace; return t; };
const glowT = canvas(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); for (let i = 0; i <= 10; i++) r.addColorStop(i / 10, `rgba(255,255,255,${Math.pow(1 - i / 10, 2.6)})`); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }, { data: 1 });
const glow = (col, size, b = 1) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, color: C(col).multiplyScalar(b), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.setScalar(size); s.set = (p, z, b2) => { s.position.copy(p); s.scale.setScalar(z); s.material.color.set(col).multiplyScalar(b2); s.visible = b2 > .002; }; return s; };
const F = { THREE, V3, C, clamp, mix, seg, ease, rnd, rng, R, W, H, bake, pass, run, NOISE, cam, front, patch, std, PT, LN, edges, sample, canvas, glow, glowT, RoundedBoxGeometry, mergeGeometries, post: fin.uniforms, mirrorY: null, scene: null, bloomTh: 1 };
const look = (p, q, fov, roll = 0) => { cam.position.copy(p); cam.up.set(0, 1, 0); if (Math.abs(p.x - q.x) + Math.abs(p.z - q.z) < 1e-3) cam.up.set(0, 0, -1); cam.fov = fov; cam.lookAt(q); cam.rotateZ(roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }; F.look = look;
const draw = await film.build(F);
if (F.tiefe) { main.depthTexture = new THREE.DepthTexture(W, H, THREE.FloatType); main.depthTexture.format = THREE.DepthFormat; }
window.frame = t => {
  const d = fin.uniforms; d.bloom.value = 1; d.expo.value = 1; d.ca.value = .008; d.vig.value = .5; d.fade.value = 1; d.flash.value = 0; d.t.value = t; d.sat.value = 1; d.rays.value = 0; d.scope.value = 0; d.flashC.value.set('#dfeaff'); d.tint.value.set(1, 1, 1); d.grain.value = .025; F.mirrorY = null; F.bloomTh = 1; front.uT.value = t; front.uR.value = 0; front.uClip.value = -1e4;
  draw(t); const S = F.scene; R.setClearColor(0, 1);
  if (F.mirrorY !== null) { // mirror picture for the floor / water
    const y = F.mirrorY, M = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1); mcam.projectionMatrix.copy(cam.projectionMatrix); mcam.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
    // F.mirrorRes = 2: full size and smooth edges, for a shot in which the reflection is the picture (otherwise half size)
    const mr = F.mirrorRes === 2 ? 2 : 1, mw = mr === 2 ? W : W >> 1; if (refl.width !== mw) { refl.samples = mr === 2 ? 4 : 0; refl.dispose(); refl.setSize(mw, mr === 2 ? H : H >> 1); }
    // reflect the camera and flip its own y so that the winding stays right; the shader flips it back
    mcam.matrixWorld.multiplyMatrices(M, cam.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); mcam.matrixWorldInverse.copy(mcam.matrixWorld).invert(); mcam.matrixWorldAutoUpdate = false; front.uClip.value = y + .01; (F.mirrorHide || []).forEach(o => { o._v = o.visible; o.visible = false; }); (F.mirrorOnly || []).forEach(o => o.visible = true); // mirrorOnly: a ghost that only its reflection shows
    R.setRenderTarget(refl); R.clear(); R.render(S, mcam); (F.mirrorHide || []).forEach(o => o.visible = o._v); (F.mirrorOnly || []).forEach(o => o.visible = false); front.uClip.value = -1e4; }
  R.setRenderTarget(main); R.clear(); R.render(S, cam);
  // F.nach = extra passes that need the depth of the picture (smoke, soft shadow in corners, lens): ({ main, cam, pass, run, HF, W, H }) -> texture. Set F.tiefe = true in build()
  const pic = F.nach ? F.nach({ main, cam, pass, run, HF, W, H }) : main.texture;
  let src = pic, sw = W, sh = H; pyr.forEach((p, i) => { down.uniforms.a.value = src; down.uniforms.p.value.set(1 / sw, 1 / sh); down.uniforms.th.value = i ? 0 : F.bloomTh; run(down, p); src = p.texture; sw = p.width; sh = p.height; });
  let hi = pyr[6]; for (let i = 5; i >= 0; i--) { up.uniforms.a.value = hi.texture; up.uniforms.b.value = pyr[i].texture; up.uniforms.p.value.set(1 / hi.width, 1 / hi.height); run(up, pyu[i]); hi = pyu[i]; }
  d.a.value = pic; d.b.value = hi.texture; const b0 = d.bloom.value; d.bloom.value = b0 * .16; run(fin, null); return R.domElement.toDataURL('image/jpeg', .95);
};
window.READY = film.dur;
