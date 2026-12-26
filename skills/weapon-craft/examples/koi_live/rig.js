// The JavaScript twin of roblox/src/LivingRig.luau: soft bones for any weapon in films and pages. rig.turn(name, quaternion in weapon axes), rig.spring(...), rig.chain([...names], opt, wind, dt)
import * as T from "three"; const TAU = 2 * Math.PI, ID = new T.Quaternion();
export const about = (x, y, z, a) => new T.Quaternion().setFromAxisAngle(new T.Vector3(x, y, z), a);
export class Rig {
  constructor(scene) {
    this.w = scene.getObjectByName("Weapon"); scene.updateMatrixWorld(true); const inv = this.w.getWorldQuaternion(new T.Quaternion()).invert(); this.b = {}; this.x = {}; this.link = {};
    scene.traverse((o) => { if (o.isBone) this.b[o.name] = { o, q0: o.quaternion.clone(), p0: inv.clone().multiply(o.parent.getWorldQuaternion(new T.Quaternion())), len: 0 }; if (o.isMesh) o.frustumCulled = false; });
    for (const n in this.b) { const o = this.b[n].o, c = o.children.find((x) => x.isBone); this.b[n].len = c ? c.position.length() : o.position.length() * .95; }
  }
  turn(n, q) { const b = this.b[n]; b.o.quaternion.copy(b.p0).invert().multiply(q).multiply(b.p0).multiply(b.q0); }
  spring(k, goal, hz, damp, push, dt) { const s = this.x[k] ??= [goal, 0], w = TAU * hz; s[1] += (w * w * (goal - s[0]) - 2 * damp * w * s[1] + push) * dt; s[0] += s[1] * dt; return s[0]; }
  chain(names, { stiff = 520, soft = 17, limit = .42, fall = 2.2 } = {}, wind, dt) {
    names.forEach((n, i) => {
      const b = this.b[n], o = b.o, pq = o.parent.getWorldQuaternion(new T.Quaternion()), p = o.position.clone().applyMatrix4(o.parent.matrixWorld), rq = pq.clone().multiply(b.q0), dir = new T.Vector3(0, 1, 0).applyQuaternion(rq), goal = p.clone().addScaledVector(dir, b.len), l = this.link[n] ??= { p: goal.clone(), v: new T.Vector3() }, C = soft * (1 - i * .112);
      const a = goal.clone().sub(l.p).multiplyScalar(stiff * (1 - i * .144)).addScaledVector(l.v, -C); if (wind) a.addScaledVector(wind, C * .35); a.y -= fall; l.v.addScaledVector(a, dt); l.p.addScaledVector(l.v, dt);
      const e = l.p.clone().sub(p).normalize(), ang = dir.angleTo(e); let turn = ID; if (ang > 1e-4) turn = new T.Quaternion().setFromAxisAngle(dir.clone().cross(e).normalize(), limit * Math.tanh(ang / limit)); l.p.copy(dir).applyQuaternion(turn).multiplyScalar(b.len).add(p);
      o.quaternion.copy(pq.invert().multiply(turn).multiply(rq)); o.updateMatrix(); o.updateWorldMatrix(false, false);
    });
  }
  at(x, y, z) { return this.w.localToWorld(new T.Vector3(x, z, -y)); }                                     // numbers of the Blender script: y = along the barrel, z = up
}
// A fish swims with a wave that runs from the head to the tail and grows on the way (carp type: head nearly still, tail tip about a tenth of the body length to each side)
export const SWIM = [.050, .085, .120, .160, .210, .260];
export function koi(rig, dt, c) {                             // c: phase, amp 0..1.5, bend (-1..1 whole body to one side), kick (recoil 0..1), fold 0..1 (fins lie down), wind
  const { phase, amp, bend = 0, fold = 0 } = c, k = rig.spring("kick", 0, 3.4, .28, (c.kick ?? 0) * 900, dt); let yaw = 0;
  for (let i = 0; i < 6; i++) { const a = amp * SWIM[i] * Math.sin(phase - .62 * i) + bend * .16 + k * .10 * Math.sin(1.1 * i + .6), lag = i > 2 ? rig.spring("s" + i, a, 5.5 - .7 * i, .42, 0, dt) : a; rig.turn(`Spine${i + 1}`, about(0, 1, 0, lag).multiply(about(1, 0, 0, k * .05 * (i + 1) * .5))); if (i < 3) yaw += lag; }
  const back = rig.spring("back", -yaw * .55 - .12 * amp * Math.sin(phase - .8), 3.2, .4, 0, dt), lie = rig.spring("lie", fold, 3, .6, 0, dt); for (let i = 0; i < 3; i++) rig.turn(`Back${i + 1}`, about(0, 0, 1, back * (.5 + .5 * i)).multiply(about(1, 0, 0, lie * (.42 - .1 * i))));
  for (const [s, x] of [["F", 1], ["B", -1]]) { const f = rig.spring("side" + s, .30 + .22 * Math.sin(phase * .5 + (x > 0 ? 0 : 1.2)) * (1 - .6 * fold) + .5 * k - .25 * fold, 3, .45, 0, dt), r = .16 * Math.sin(phase * .5 - 1.2 + x); for (let i = 0; i < 3; i++) rig.turn(`Side${s}${i + 1}`, about(0, 1, 0, x * f * (i ? .35 : .9)).multiply(about(0, 0, 1, x * r * (.4 + .5 * i)))); }
  rig.w.updateMatrixWorld(true); for (const s of ["F", "B"]) rig.chain([1, 2, 3, 4].map((i) => `Barb${s}${i}`), { stiff: 330, soft: 12, limit: .5, fall: 3 }, c.wind, dt); rig.w.updateMatrixWorld(true);
}
