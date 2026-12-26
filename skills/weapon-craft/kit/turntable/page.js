// the page: a GLB with its textures, turned by finger or mouse. No internet needed.
import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
const $ = (id) => document.getElementById(id), fail = (e) => { $("err").style.display = "block"; console.error(e); };
try {
  const R = new T.WebGLRenderer({ canvas: $("c"), antialias: true, alpha: true }), S = new T.Scene(), C = new T.PerspectiveCamera(28, 1, .1, 200), O = new OrbitControls(C, $("c"));
  R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = T.NoToneMapping; S.environment = new T.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .30;
  for (const [x, y, z, c, i] of [[5, 6, 6, 0xfff1dc, 1.15], [-6, 3, -5, 0xbfe0ff, 1.3], [-3, -4, 6, 0xcfe0ff, .35]]) { const l = new T.DirectionalLight(c, i); l.position.set(x, y, z); S.add(l); }
  O.enableDamping = true; O.autoRotate = !matchMedia("(prefers-reduced-motion: reduce)").matches; O.autoRotateSpeed = 1.4; O.enablePan = false;
  const pivot = new T.Group(); S.add(pivot); let size = new T.Vector3(7, 4, 1), glow = [], model, ready = false;
  const fit = () => { const w = innerWidth, h = innerHeight; R.setSize(w, h, false); C.aspect = w / h; C.updateProjectionMatrix(); };
  const place = () => { const v = Math.tan(C.fov * Math.PI / 360), up = innerWidth < innerHeight, w = up ? size.y : size.x, h = up ? size.x : size.y, d = Math.max(w / 2 / (v * C.aspect), h / 2 / v / .80) * 1.06 + size.z; C.position.set(.32, .16, 1).normalize().multiplyScalar(d); O.minDistance = d * .16; O.maxDistance = d * 1.6; O.update(); };
  const stand = () => { model.rotation.z = innerWidth < innerHeight ? Math.PI / 2 : .0; };
  const bytes = Uint8Array.from(atob($("glb").textContent.trim()), (c) => c.charCodeAt(0)).buffer;
  new GLTFLoader().parse(bytes, "", (g) => {
    const inner = g.scene; model = new T.Group(); model.add(inner); inner.rotation.y = -Math.PI / 2; inner.updateMatrixWorld(true);       // the tip (-Z) points right, on an upright phone up; flat side to the viewer
    const b = new T.Box3().setFromObject(inner), m = b.getCenter(new T.Vector3()); inner.position.sub(m); b.getSize(size); pivot.add(model); stand();
    inner.traverse((o) => { if (o.isMesh) { o.material.emissiveIntensity = .9; o.material.side = T.FrontSide; for (const k of ["map", "emissiveMap"]) if (o.material[k]) o.material[k].anisotropy = 8; glow.push(o.material); } }); place(); ready = true; document.body.dataset.ready = 1;
  }, fail);
  addEventListener("resize", () => { fit(); if (ready) { stand(); place(); } }); fit();
  $("spin").onclick = () => { O.autoRotate = !O.autoRotate; $("spin").setAttribute("aria-pressed", O.autoRotate); }; $("spin").setAttribute("aria-pressed", O.autoRotate);
  let on = true; $("light").onclick = () => { on = !on; $("light").setAttribute("aria-pressed", on); for (const m of glow) m.emissiveIntensity = on ? .9 : 0; };
  $("reset").onclick = place; R.setAnimationLoop(() => { O.update(); R.render(S, C); }); window.__t = { O, C, place };
} catch (e) { fail(e); }
