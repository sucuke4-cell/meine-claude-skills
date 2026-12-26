// The living sword: wings, tails and antennae of the GLB. Used by the film and by the page. Everything is a small step in time, always the same for the same input.
// The beat follows measured luna moth flight (Actias luna; Sikandar, Aiello, Sponberg 2024): body pitch between 2 and 25 degrees, lowest at .37 of the beat; body rises fastest at .08.
import * as T from "three";
const D = Math.PI / 180, TAU = 2 * Math.PI, Y = new T.Vector3(0, 1, 0), BLADE = new T.Vector3(0, 0, -1);
export const stroke = (p) => { p -= Math.floor(p); const u = p < .52 ? p / .52 * .5 : .5 + (p - .52) / .48 * .5; return { open: -Math.cos(TAU * u), speed: Math.sin(TAU * u), pitch: (14 + 11.5 * Math.cos(TAU * (p - .86))) * D, rise: Math.sin(TAU * (p - .08)) }; };
const q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), s1 = new T.Vector3();

export class Moth {
  constructor(scene) {
    this.root = scene; this.w = scene.getObjectByName("Weapon"); scene.updateMatrixWorld(true); const inv = this.w.getWorldQuaternion(new T.Quaternion()).invert(); this.b = {}; this.sides = [];
    scene.traverse((o) => { if (o.isBone) this.b[o.name] = { o, q0: o.quaternion.clone(), p0: inv.clone().multiply(o.parent.getWorldQuaternion(new T.Quaternion())), len: 0 }; if (o.isSkinnedMesh || o.isMesh) o.frustumCulled = false; });
    for (const u of ["U", "L"]) for (const f of ["F", "B"]) {
      const s = (u === "U" ? 1 : -1) * (f === "F" ? 1 : -1), span = v1.copy(this.b[`Fore${u}${f}3`].o.getWorldPosition(new T.Vector3())).sub(this.b[`Fore${u}${f}1`].o.getWorldPosition(v2)).normalize().applyQuaternion(inv).clone();
      this.sides.push({ k: u + f, s, span, tail: [1, 2, 3, 4, 5].map(() => ({ p: null, v: new T.Vector3() })) });
    }
    for (const n in this.b) { const c = this.b[n].o.children.find((x) => x.isBone); this.b[n].len = c ? c.position.length() : this.b[n].o.parent.isBone ? this.b[n].o.position.length() * .9 : .3; }
    this.x = { hind: [0, 0], b2: [0, 0], b3: [0, 0], h2: [0, 0], tw: [0, 0], a: [0, 0], a2: [0, 0] }; this.last = null; this.vel = 0; this.acc = 0; this.materials();
  }
  materials() {
    const base = this.b && this.root.getObjectByName("Blade").material; this.mat = base; base.emissiveIntensity = .3; base.vertexColors = false; this.moons = []; this.moonDir = new T.Vector3(0, .4, -1);
    const own = (n) => { const o = this.root.getObjectByName(n); o.material = base.clone(); return o.material; }; for (let i = 1; i <= 7; i++) this.moons.push(own("Moon" + i)); this.orb = own("Orb");
    this.wing = base.clone(); this.through = { value: 1 }; this.dirView = { value: new T.Vector3(0, 0, 1) }; this.wing.onBeforeCompile = (s) => {           // moonlight shines through the thin wings
      s.uniforms.uThrough = this.through; s.uniforms.uMoon = this.dirView; s.fragmentShader = "uniform float uThrough; uniform vec3 uMoon;\n" + s.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance += pow(diffuseColor.rgb, vec3(1.25)) * vec3(.80, 1.05, 1.0) * uThrough * (.06 + .75 * max(0., dot(-normal, uMoon)));");
    };
    for (const n of ["WingUp", "WingLow", "TailUp", "TailLow"]) this.root.getObjectByName(n).material = this.wing;
  }
  // rotation given in the axes of the sword, carried along by everything before it in the chain
  turn(name, q) { const b = this.b[name]; if (b) b.o.quaternion.copy(q1.copy(b.p0).invert().multiply(q).multiply(b.p0).multiply(b.q0)); }
  spring(key, goal, hz, damp, push, dt) { const s = this.x[key], w = TAU * hz; s[1] += (w * w * (goal - s[0]) - 2 * damp * w * s[1] + push) * dt; s[0] += s[1] * dt; return s[0]; }
  // c: flap (radians more open than at rest), ant (how far the antennae are up), wind (Vector3), stiff
  step(dt, c) {
    if (this.last === null) { this.last = c.flap; this.x.hind[0] = c.flap * .85; this.x.a[0] = c.ant; }
    const v = (c.flap - this.last) / dt, acc = (v - this.vel) / dt; this.last = c.flap; this.vel = v; this.acc += (acc - this.acc) * Math.min(1, dt * 60);
    const hind = Math.min(this.spring("hind", c.flap * .85, 4.2, .75, 0, dt), c.flap + .10), b2 = this.spring("b2", 0, 3.6, .5, -.22 * this.acc - 11 * v, dt), b3 = this.spring("b3", 0, 3.0, .45, -.28 * this.acc - 13 * v, dt), h2 = this.spring("h2", 0, 3.0, .5, -.2 * this.acc - 10 * v, dt), tw = this.spring("tw", T.MathUtils.clamp(v * .045, -.34, .34) * (c.thrust ?? 1), 5, .7, 0, dt);
    const ant = this.spring("a", c.ant, 2.6, .42, -1.2 * v, dt), an2 = this.spring("a2", c.ant * .5, 2.0, .35, -2.4 * v, dt);
    for (const d of this.sides) {
      const r = (a) => q2.setFromAxisAngle(BLADE, a * d.s).clone(), tws = (a) => new T.Quaternion().setFromAxisAngle(d.span, -a * d.s);
      this.turn(`Fore${d.k}1`, r(c.flap).multiply(tws(tw))); this.turn(`Fore${d.k}2`, r(b2 * .8).multiply(tws(tw * .5))); this.turn(`Fore${d.k}3`, r(b3).multiply(tws(tw * .6)));
      this.turn(`Hind${d.k}1`, r(hind).multiply(tws(tw * .5))); this.turn(`Hind${d.k}2`, r(h2 * .9));
      const u = d.k[0] === "U" ? 1 : -1, f = d.k[1] === "F" ? 1 : -1, ax = new T.Vector3(1, 0, 0), out = (a, l) => new T.Quaternion().setFromAxisAngle(ax, a * u).multiply(new T.Quaternion().setFromAxisAngle(Y, -l * f));
      this.turn(`Ant${d.k}1`, out(ant, .10 + ant * .25)); this.turn(`Ant${d.k}2`, out(an2 * .6, an2 * .1)); this.turn(`Ant${d.k}3`, out(an2 * .7, an2 * .1));
    }
    this.w.updateMatrixWorld(true); this.tails(dt, c);
  }
  // five links per tail: each end is a small weight on a soft spring that drags through the air
  tails(dt, c) {
    for (const d of this.sides) d.tail.forEach((n, i) => {
      const b = this.b[`Tail${d.k}${i + 1}`], o = b.o, pq = o.parent.getWorldQuaternion(q1), p = v1.copy(o.position).applyMatrix4(o.parent.matrixWorld), rq = q2.copy(pq).multiply(b.q0), dir = v2.set(0, 1, 0).applyQuaternion(rq), goal = v3.copy(p).addScaledVector(dir, b.len);
      if (!n.p) n.p = goal.clone(); const K = 520 - i * 75, C = 17 - i * 1.9;
      s1.copy(goal).sub(n.p).multiplyScalar(K).addScaledVector(n.v, -C); if (c.wind) s1.addScaledVector(c.wind, C * .35); s1.y -= 2.2; n.v.addScaledVector(s1, dt); { const l = this.w.worldToLocal(s1.copy(n.p)), f = d.k[1] === "F" ? 1 : -1, near = .24 - l.x * f; if (near > 0) n.v.addScaledVector(v3.set(f, 0, 0).transformDirection(this.w.matrixWorld), near * 420 * dt); }          // every tail keeps to its own side: never through the grip or its neighbour
      n.p.addScaledVector(n.v, dt); { const l = this.w.worldToLocal(s1.copy(n.p)), f = d.k[1] === "F" ? 1 : -1; if (l.x * f < .05) { l.x = .05 * f; n.p.copy(this.w.localToWorld(l)); } }
      let e = s1.copy(n.p).sub(p).normalize(); const a = dir.angleTo(e), max = .42, soft = max * Math.tanh(a / max); if (a > 1e-4) { const ax = new T.Vector3().crossVectors(dir, e).normalize(); e = s1.copy(dir).applyAxisAngle(ax, soft); } n.p.copy(p).addScaledVector(e, b.len);
      const turn = new T.Quaternion().setFromUnitVectors(dir, e); o.quaternion.copy(pq.clone().invert().multiply(turn).multiply(rq)); o.updateMatrix(); o.updateWorldMatrix(false, false);
    });
    this.w.updateMatrixWorld(true);
  }
  at(y, x = 0, z = 0) { return this.w.localToWorld(new T.Vector3(x, z, -y)); }                                   // a point of the sword in weapon numbers (y = along the blade)
  wingTip(k) { return this.b[`Fore${k}3`].o.localToWorld(new T.Vector3(0, this.b[`Fore${k}3`].len * 1.0, 0)); }
  light(camera) { this.dirView.value.copy(this.moonDir).normalize().transformDirection(camera.matrixWorldInverse); }
}
