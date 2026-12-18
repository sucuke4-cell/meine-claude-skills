// level0 story-beat previews (2026-12-17, v2): portal in the laundromat, dungeon guard, armour forming, EPIC fight vs the Red Knight, walk-out.
// User rule: show the content before the real build. Beats start at window time 20 (after the 20 s map fly-through).
import { hitTime } from '../../shared/impact_fx.js';
export const BEAT_LEN = [6, 6, 6, 6, 19.6, 6];
export async function setupBeats(K) {
  const { THREE, scene, camera, stage, T, lens, rowan, lia, darius, crowd, mop, lau, gate9, cage, beastEyes, W_TOWN, W_DUN, showSet, placeCast, poseBlock, setBlockFace, walkBlock, makeAnimeAvatar, shadowArmor, powerAura, gate, redKnight } = K;
  const V = (x, y, z) => new THREE.Vector3(x, y, z), L = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u))), cl = u => Math.min(1, Math.max(0, u)), ez = u => { u = cl(u); return u * u * (3 - 2 * u); };
  const lerp = (a, b, u) => a + (b - a) * cl(u), hash = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
  const PURPLE = 0x9a4aff;
  stage.renderer.localClippingEnabled = true;
  // ---------- armoured Rowan ----------
  const rowanA = makeAnimeAvatar({ seed: 31, skin: 0xf0d0bc, shirt: 'jacket', color: 0x14121a, sleeve: 0x14121a, pants: 0x14121a, shoes: 0x14121a,
    hair: { style: 'swoop', color: 0x1a161a }, face: { iris: 0x4a3a5a, glow: 0xb07aff, glowStyle: 'halo' }, scale: 0.3, wear: 0 });
  shadowArmor(rowanA, { glow: PURPLE, wispStyle: 'rune' });   /* user pick 2026-12-18: rune ribbons */ scene.add(rowanA); rowanA.visible = false;
  const aura = powerAura(rowanA, { color: PURPLE }); scene.add(aura); aura.visible = false;
  // clipping for the forming: every material of BOTH Rowans is cloned (shared hair/skin materials made plain Rowan bald in v1)
  const below = new THREE.Plane(V(0, -1, 0), 100), above = new THREE.Plane(V(0, 1, 0), 100);
  const clipAv = (av, plane) => { const P = av.userData.P, done = new Map(); av.traverse(o => { if (!o.material) return;
    const ms = [].concat(o.material).map(m => { if (!done.has(m)) { const mm = m.clone(); mm.clippingPlanes = [plane]; mm.clipping = true; done.set(m, mm); if (m === P.faceM) P.faceM = mm; } return done.get(m); });
    o.material = Array.isArray(o.material) ? ms : ms[0]; }); };
  clipAv(rowan, above); clipAv(rowanA, below);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.025, 8, 48), new THREE.MeshBasicMaterial({ color: 0xd8b0ff, fog: false })); ring.rotation.x = Math.PI / 2; scene.add(ring); ring.visible = false;
  // ---------- the Red Knight ----------
  const knight = redKnight({ scale: 0.42 }); scene.add(knight); knight.visible = false; const KP = knight.userData.P;
  const blade = knight.userData.blade, bladeParts = knight.userData.sword.children.filter(m => m.position.y < -0.4);
  const knightLight = new THREE.PointLight(0xff3a2a, 4, 6, 1.5); scene.add(knightLight);
  // shards of the broken blade
  const shardM = new THREE.MeshStandardMaterial({ color: 0x6a6a72, metalness: 0.9, roughness: 0.2, emissive: 0xff4a2a, emissiveIntensity: 1.2 });
  const shards = Array.from({ length: 16 }, (_, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.05 + hash(i) * 0.08, 0.14 + hash(i + 9) * 0.25, 0.02), shardM); m.visible = false; scene.add(m); return m; });
  // ---------- spark bursts (deterministic from t, frames render out of order) ----------
  const sparkTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.6)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const POOL = Array.from({ length: 220 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sparkTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); s.visible = false; scene.add(s); return s; });
  const waves = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.8, 1.0, 64), new THREE.MeshBasicMaterial({ color: 0xe8d0ff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); m.rotation.x = -Math.PI / 2; m.visible = false; scene.add(m); return m; });
  function drawFX(t, bursts, rings) { let k = 0; POOL.forEach(s => s.visible = false); waves.forEach(w => w.visible = false);
    bursts.forEach((b, bi) => { const d = t - b.t0; if (d < 0 || d > (b.life ?? 0.6)) return; const n = b.n ?? 36;
      for (let i = 0; i < n && k < POOL.length; i++, k++) { const s = POOL[k], h1 = hash(bi * 97 + i), h2 = hash(bi * 31 + i * 7), h3 = hash(bi * 13 + i * 3), sp = (b.speed ?? 5) * (0.4 + h3);
        const dir = V(h1 - 0.5, h2 * 0.9 - 0.2, hash(i * 5 + bi) - 0.5).normalize(); s.position.copy(b.pos).addScaledVector(dir, sp * d).add(V(0, -4.5 * d * d, 0));
        const life = 1 - d / (b.life ?? 0.6); s.visible = true; s.material.color.set(i % 3 ? b.col : 0xffffff); s.material.opacity = life; s.scale.setScalar((b.size ?? 0.09) * (0.6 + h1) * (0.4 + life)); } });
    rings.forEach((r, i) => { const d = t - r.t0, w = waves[i]; if (!w || d < 0 || d > 0.55) return; w.visible = true; w.position.copy(r.pos); w.position.y = 0.04; w.scale.setScalar(0.4 + d * (r.speed ?? 7)); w.material.color.set(r.col ?? 0xe8d0ff); w.material.opacity = 1 - d / 0.55; }); }
  // slash arcs
  const slashes = Array.from({ length: 3 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.05, 48, 1, 0, 2.4), new THREE.MeshBasicMaterial({ color: 0xe0c0ff, transparent: true, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.visible = false; scene.add(m); return m; });
  // ---------- shadow pool: the knight sinks into Rowan's shadow ----------
  const poolTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, 'rgba(2,0,6,1)'); g.addColorStop(0.6, 'rgba(6,1,16,0.95)'); g.addColorStop(0.82, 'rgba(70,30,140,0.55)'); g.addColorStop(0.92, 'rgba(120,60,230,0.35)'); g.addColorStop(1, 'rgba(80,40,200,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })();
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: poolTex, transparent: true, depthWrite: false, depthTest: false, fog: false })); pool.rotation.x = -Math.PI / 2; pool.renderOrder = 3; scene.add(pool); pool.visible = false;
  const kAura = powerAura(knight, { color: PURPLE }); scene.add(kAura); kAura.visible = false;
  // ---------- LV 0 label ----------
  const lvTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.font = '900 170px Inter, DejaVu Sans, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.shadowColor = '#ff2a3a'; x.shadowBlur = 40; x.fillStyle = '#ff5a6a'; x.fillText('LV 0', 256, 128); x.shadowBlur = 0; x.fillStyle = '#fff0f0'; x.fillText('LV 0', 256, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const lv = new THREE.Sprite(new THREE.SpriteMaterial({ map: lvTex, transparent: true, depthWrite: false, fog: false })); lv.scale.set(1.6, 0.8, 1); lv.position.set(300, 3.2, -8.3); scene.add(lv);
  // ---------- laundromat portal: suction streaks + door glow ----------
  const streaks = Array.from({ length: 70 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sparkTex, color: i % 4 ? 0x8a5aff : 0xe8dcff, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); s.visible = false; scene.add(s); return s; });
  let door9 = null; lau.traverse(o => { if (o.name === 'door') { const p = new THREE.Vector3(); o.getWorldPosition(p); if (!door9 || p.x > door9.userData.wx) { door9 = o; o.userData.wx = p.x; } } });
  const door9M = door9.material.clone(); door9.material = door9M;
  // street gate for the walk-out
  const streetGate = gate({ radius: 1.7, color: 0x7a3aff, core: 0xf0e4ff, light: 25 }); streetGate.position.set(0, 1.75, -11); scene.add(streetGate); streetGate.visible = false;
  // ---------- overlays ----------
  const lab = document.createElement('div'); lab.style.cssText = 'position:absolute;left:50%;top:70px;transform:translateX(-50%);z-index:9;background:rgba(0,0,0,.62);color:#fff;font:800 40px Inter,DejaVu Sans,sans-serif;padding:14px 28px;border-radius:14px;white-space:nowrap';
  document.body.appendChild(lab);
  const word = document.createElement('div'); word.style.cssText = 'position:absolute;left:0;right:0;top:1150px;text-align:center;z-index:8;color:#f0e4ff;font:900 130px Inter,DejaVu Sans,sans-serif;text-shadow:0 0 30px #9a4aff,0 6px 0 #000;opacity:0';
  document.body.appendChild(word);
  const flash = document.createElement('div'); flash.style.cssText = 'position:absolute;inset:0;z-index:7;background:#f4e8ff;opacity:0;pointer-events:none'; document.body.appendChild(flash);
  const flashes = (u, times) => { let a = 0; times.forEach(h => { const d = u - h; if (d >= 0 && d < 0.1) a = Math.max(a, 0.55 * (1 - d / 0.1)); }); flash.style.opacity = a; };
  const sys = document.getElementById('sys');
  const SYS = { lock: '<div class="h">WARNING</div><div class="t">ACCESS:<br>LEVEL <span class="w">BELOW 1</span> ONLY</div>',
    accept: '<div class="h">NOTICE</div><div class="t">LEVEL 0 IS NOT THE WEAKEST.<br>IT IS THE <span class="w">FIRST</span>.</div><div class="s">Accept? &nbsp; [ YES ] &nbsp; [ NO ]</div>',
    boss: '<div class="h">BOSS</div><div class="t">THE <span class="w">RED KNIGHT</span></div><div class="s">Level 61</div>',
    recruit: '<div class="h">NOTICE</div><div class="t">THE <span class="w">RED KNIGHT</span> KNEELS.<br>TAKE HIM AS YOUR SHADOW?</div><div class="s"><span id="yesB" style="display:inline-block;padding:4px 14px;border-radius:8px">[ YES ]</span> &nbsp; [ NO ]</div>',
    lv1: '<div class="h">LEVEL UP</div><div class="t">LEVEL 0 → <span class="w">1</span></div><div class="s">Next gate: 6 days</div>' };
  const showSys = (k, a, top) => { sys.style.top = top ?? (k === 'lock' ? '1180px' : '520px'); sys.innerHTML = k ? SYS[k] : ''; sys.style.opacity = k ? a : 0; sys.style.transform = `translateX(-50%) scale(${0.9 + 0.1 * a})`; };
  const wpos = (obj, x = 0, y = 0, z = 0) => { obj.updateMatrixWorld(true); return obj.localToWorld(V(x, y, z)); };
  const head = av => wpos(av.userData.P.head);
  const faceCam = (av, yaw = 0, d = 1.25, up = 0) => { const h = head(av); return { cam: h.clone().add(V(Math.sin(av.rotation.y + yaw) * d, up, Math.cos(av.rotation.y + yaw) * d)), look: h }; };
  const LABELS = ['1 · Die Kugel zeigt LV 0 – alle lachen', '2 · 3:07 Uhr: Maschine 9 öffnet ein Portal', '3 · Im Dungeon: der Rote Ritter bewacht Lia', '4 · Er sagt JA – die Rüstung wächst', '5 · Der Kampf gegen den Roten Ritter', '6 · Er trägt Lia raus, Darius sieht zu'];
  const START = BEAT_LEN.reduce((a, l, i) => (a.push(i ? a[i - 1] + BEAT_LEN[i - 1] : 0), a), []);
  const kPose = (p) => poseBlock(knight, p);

  window.beatAt = (bt, t) => { let b = 0; while (b < 5 && bt >= START[b + 1]) b++; return seg(b, bt - START[b], t, {}); };
  const SETS = { 0: 'hall', 1: 'lau', 2: 'dun', 3: 'dun', 4: 'dun', 5: 'town', hook: 'hall', mop: 'hall', bond: 'lau', clock: 'lau', jump: 'lau', hit: 'dun', accept: 'dun' };
  const bucket = mop.children[2]; mop.remove(bucket); scene.add(bucket); bucket.visible = false;
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(0.5, 32), new THREE.MeshStandardMaterial({ color: 0x6a8aa0, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.55 })); puddle.rotation.x = -Math.PI / 2; scene.add(puddle); puddle.visible = false;
  const card = document.createElement('div'); card.style.cssText = 'position:absolute;left:50%;top:330px;width:520px;transform:translateX(-50%) rotate(-4deg);z-index:7;opacity:0;padding:18px;background:#fff8e8;box-shadow:0 18px 50px rgba(0,0,0,.6);border-radius:8px';
  const drawCanvas = lau.getObjectByName('drawing').material.map.image; const cimg = document.createElement('img'); cimg.src = drawCanvas.toDataURL(); cimg.style.cssText = 'width:100%;display:block'; card.appendChild(cimg); document.body.appendChild(card);
  const clock = document.createElement('div'); clock.style.cssText = 'position:absolute;left:0;right:0;top:300px;text-align:center;z-index:7;opacity:0;color:#ff5a6a;font:900 150px Inter,DejaVu Sans,sans-serif;letter-spacing:6px;text-shadow:0 0 30px #ff2a3a,0 6px 0 #000';
  clock.textContent = '3:07 AM'; document.body.appendChild(clock);
  window.FINAL = false;
  const seg = (b, u, t, o) => { T.begin(t); lab.textContent = o.final ? '' : (LABELS[b] ?? ''); lab.style.display = o.final ? 'none' : 'block'; card.style.opacity = 0; clock.style.opacity = 0; bucket.visible = false; puddle.visible = false; lia.scale.setScalar(0.22); rowan.rotation.set(0, 0, 0); rowan.scale.setScalar(0.3); lia.rotation.set(0, 0, 0);
    const set = SETS[b]; showSet(set); placeCast(set, t); window.__seg = b;
    rowanA.visible = false; aura.visible = false; ring.visible = false; beastEyes.visible = false; lv.visible = false; streetGate.visible = false; cage.visible = set === 'dun';
    knight.visible = set === 'dun'; knightLight.visible = set === 'dun'; knight.userData.setShadow(0); bladeParts.forEach(m => m.visible = true); shards.forEach(s => s.visible = false); slashes.forEach(s => s.visible = false);
    streaks.forEach(s => s.visible = false); door9M.emissive.set(0x0a1420); door9M.emissiveIntensity = 1; pool.visible = false; kAura.visible = false;
    above.constant = 100; below.constant = 100; word.style.opacity = 0; showSys(null, 0); gate9.scale.setScalar(1); gate9.position.set(-295.8, 0.52, -3.06); gate9.rotation.set(0, 0, 0);
    let C, mood = 'night', opt = {}, bursts = [], rings = [], shakeT = [], flashT = [];
    if (b === 0) {   // ---- ceremony: Rowan touches the orb, it says LV 0, the crowd laughs
      rowan.position.set(299.1, 0.6, -7.7); rowan.rotation.y = 0.25; poseBlock(rowan, { armRx: -1.25, armRz: -0.35, armLx: 0.05, armLz: -0.06, headX: u > 2.5 ? 0.25 : 0 }); setBlockFace(rowan, u > 2.5 ? 'sad' : 'default');
      lv.visible = u > 1.6; lv.material.opacity = ez((u - 1.6) / 0.3); lv.scale.set(1.6, 0.8, 1).multiplyScalar(1 + 0.3 * Math.max(0, 1 - (u - 1.6) * 4));
      crowd.forEach((a, i) => { if (u > 2.2) { setBlockFace(a, 'laugh'); poseBlock(a, { headX: -0.25 + 0.08 * Math.sin(t * 14 + i), armLx: -0.5, armRx: -0.2 }); } });
      setBlockFace(darius, u > 2.2 ? 'smug' : 'default'); poseBlock(darius, { armLx: -0.4, armRx: -0.4, armLz: 0.5, armRz: -0.5 });
      if (u < 2.4) C = { cam: L(V(300.5, 3.0, 5.5), V(300.3, 2.6, 2.5), u / 2.4), look: V(300, 2.0, -8.3), fov: 46 };
      else if (u < 4.2) C = { cam: V(299.4, 2.5, -4.6), look: V(300, 2.7, -8.3), fov: 42 };
      else if (u < 5.1) C = { cam: V(300, 1.8, -2.4), look: V(300, 1.3, 2.2), fov: 66 };
      else C = { ...faceCam(rowan, 0.25, 1.8 - (u - 5.1) * 0.1), fov: 40 };
      mood = 'bright'; opt = { inside: true, camFill: 2 };
    }
    if (b === 'clock') {   // ---- FINAL scene 4 start: 3:07 AM, machine nine spins by itself
      clock.style.opacity = ez(u / 0.3) * (1 - ez((u - 2.0) / 0.3)); door9M.emissive.set(0x3a2a6a); door9M.emissiveIntensity = 0.5 + 0.5 * Math.abs(Math.sin(t * 9));
      lia.position.set(-298.6, 0, -0.5); lia.rotation.y = 0.6; setBlockFace(lia, 'worried'); rowan.position.set(-300.6, 0, 0.3); rowan.rotation.y = 2.25;
      C = { cam: L(V(-296.9, 0.85, -0.5), V(-296.6, 0.75, -1.0), u / 2.2), look: V(-295.8, 0.55, -3.06), fov: 46 }; opt = { inside: true, camFill: 3 };
    }
    if (b === 1) {   // ---- 3:07: machine 9's door glows, a portal grows OUT of the door into the open room and swallows Lia
      const glow = ez((u - 0.2) / 0.8); door9M.emissive.set(0x7a3aff); door9M.emissiveIntensity = glow * (2 + Math.sin(t * 30) * 0.6);
      const mv = ez((u - 0.9) / 0.8), g = ez((u - 1.6) / 1.0), GP = mv < 0.5 ? L(V(-295.8, 0.52, -2.45), V(-295.9, 0.9, -1.9), mv * 2) : L(V(-295.9, 0.9, -1.9), V(-297.0, 1.3, -1.55), mv * 2 - 1); gate9.position.copy(GP); gate9.scale.setScalar(1 + g * 3.6); gate9.rotation.y = -0.75 * mv;   /* first float OUT of the door, then grow (it cut through the machine) */
      streaks.forEach((s, i) => { if (u < 1.6) return; const ph = (u * 0.9 + hash(i)) % 1, ang = hash(i + 3) * 6.28 + u * 3, rad = (1 - ph) * 2.6 + 0.2;
        s.visible = true; s.position.set(GP.x + Math.cos(ang) * rad * 0.9, GP.y + Math.sin(ang) * rad * 0.7, GP.z + (1 - ph) * 1.2); s.scale.setScalar(0.05 + ph * 0.08); s.material.opacity = ph * 0.9; });
      const pull = ez((u - 2.6) / 1.5);
      /* v3: Lia stays VISIBLE inside the portal (user: she was not in the bubble the whole time) — she floats in its centre, small and turning */
      const PN = V(Math.sin(-0.75 * g), 0, Math.cos(-0.75 * g)), sc = 0.22 * (1 - 0.5 * pull), inside = GP.clone().addScaledVector(PN, 0.18).add(V(0, -sc * 2.7, 0));
      lia.position.copy(L(V(-298.6, 0, -0.5), inside, pull)); lia.position.y += Math.sin(pull * Math.PI) * 0.4 + (pull >= 1 ? Math.sin(t * 2.2) * 0.05 : 0);
      lia.rotation.set(0.25 * pull * Math.sin(t * 1.7), 0.6 + pull * 4.2 + (pull >= 1 ? Math.sin(t * 0.9) * 0.4 : 0), -0.35 * pull * Math.sin(t * 1.3)); lia.scale.setScalar(sc); lia.visible = true;
      poseBlock(lia, { armLx: -2.6 * ez(u - 2.2), armRx: -2.4 * ez(u - 2.2), legL: 0.3 * pull, legR: -0.3 * pull }); setBlockFace(lia, u > 2.1 ? 'scared' : 'focus');
      rowan.position.set(-300.6, 0, 0.3); rowan.rotation.y = 2.25; poseBlock(rowan, { armRx: -1.5 * ez((u - 2.8) / 0.5), armRz: 0.2, armLx: 0.05, ...(u > 3.2 ? walkBlock(t * 9, 0.4) : {}), armRx: -1.5 * ez((u - 2.8) / 0.5) });
      rowan.position.x += ez((u - 3.2) / 1.2) * 0.9; setBlockFace(rowan, u > 2.4 ? 'scared' : 'default');
      if (u > 4.6 && !o.noSys) showSys('lock', ez((u - 4.6) / 0.3));
      if (u < 1.6) C = { cam: L(V(-296.6, 0.75, -0.6), V(-296.4, 0.7, -1.1), u / 1.6), look: V(-295.8, 0.6, -3.06), fov: 46 };   // close on the glowing door
      else if (u < 3.0) C = { cam: V(-301.6, 1.6, 2.9), look: V(-297.2, 1.1, -1.6), fov: 56 };
      else C = { cam: L(V(-299.4, 1.3, 2.9), V(-299.7, 1.35, 3.3), (u - 3) / 3), look: V(-297.2, 1.15, -1.55), fov: 56 };
      opt = { inside: true, camFill: 3 };
    }
    if (b === 2) {   // ---- dungeon: the Red Knight guards Lia's rune orb; Rowan is beaten
      knight.position.set(600, 0, -9.0); knight.rotation.y = 0; kPose({ armRx: -0.45, armLx: -0.45, armLz: 0.32, armRz: -0.32, headX: 0.05 });
      rowan.position.set(600, 0, -3.2); rowan.rotation.y = Math.PI; poseBlock(rowan, { headX: 0.35, armLx: 0.25, armRx: 0.35, armLz: -0.15, armRz: 0.2 }); setBlockFace(rowan, 'hurt');
      if (u < 2.6) { C = { cam: L(V(601.3, 0.5, -5.6), V(601.0, 0.55, -6.0), u / 2.6), look: V(600, 1.8, -9), fov: 50 }; if (u > 1.0) showSys('boss', ez((u - 1.0) / 0.3) * (1 - ez((u - 2.4) / 0.2))); }
      else { rowan.rotation.y = 0.2; setBlockFace(rowan, 'scared'); const fc = faceCam(rowan, 0.2, 2.4); C = { cam: fc.cam, look: fc.look.add(V(0, 0.32, 0)), fov: 42 }; if (u > 3.0) showSys('accept', ez((u - 3.0) / 0.3)); }
      mood = 'void'; opt = { camFill: 8, lift: 1.7, liftGamma: 0.72 };
    }
    if (b === 3) {   // ---- armour grows from the feet up
      knight.position.set(600, 0, -9.0); kPose({ armRx: -0.45, armLx: -0.45, armLz: 0.32, armRz: -0.32 });
      rowan.position.set(600, 0, -3.2); rowan.rotation.y = 0.15; rowanA.position.copy(rowan.position); rowanA.rotation.y = 0.15; rowanA.visible = true;
      const pose = { armLx: 0.1, armRx: 0.1, armLz: -0.25, armRz: 0.25, headX: -0.1 }; poseBlock(rowan, pose); poseBlock(rowanA, pose); setBlockFace(rowan, 'determined'); setBlockFace(rowanA, 'focus');
      const H = 5.4 * 0.3 + 0.15, h = ez(u / 4) * H; above.constant = -h; below.constant = h; ring.visible = u < 4.1; ring.position.set(600, h, -3.2); ring.scale.setScalar(1 + 0.1 * Math.sin(t * 20));
      rowan.visible = u < 4.05; aura.visible = u > 3.6; rowanA.userData.armorUpdate(t); if (aura.visible) aura.userData.update(t);
      C = u < 4.4 ? { cam: L(V(601.2, 0.45, -0.8), V(600.5, 0.6, -0.6), u / 4.4), look: V(600, 0.9 + h * 0.3, -3.2), fov: 48 } : { ...faceCam(rowanA, 0.15, 1.8 - (u - 4.4) * 0.15), fov: 38 };
      mood = 'void'; opt = u > 4.4 ? { camFill: 0.8, bloom: 0.6, lift: 1.3, liftGamma: 0.82 } : { camFill: 6, bloom: 0.6, lift: 1.55, liftGamma: 0.75 };
    }
    if (b === 4) {   // ---- EPIC FIGHT vs the Red Knight (12 s)
      const HITS = [2.15, 8.2], ua = hitTime(u, HITS, { hold: 0.12 });   // hit-stop on the two big clashes
      rowanA.visible = true; aura.visible = true; rowanA.userData.armorUpdate(t); aura.userData.update(t); setBlockFace(rowanA, 'focus');
      let kz = -9.0, kRot = 0, kp = {}, rz = -4.0, rx = 600, rRot = Math.PI, rp = { armLx: -0.3, armRx: -0.3, armLz: -0.35, armRz: 0.35 }, ry = 0, ky = 0;
      if (ua < 1.2) { kp = { armRx: lerp(-0.45, -3.0, ez(ua / 1.0)), armLx: lerp(-0.45, -3.0, ez(ua / 1.0)), armLz: 0.3, armRz: -0.3, headX: -0.1 }; }
      else if (ua < 2.0) { const c = ez((ua - 1.2) / 0.8); kz = lerp(-9.0, -5.9, c); kp = { ...walkBlock(ua * 18, 0.7), armRx: -3.0, armLx: -3.0, armLz: 0.3, armRz: -0.3 }; }
      else if (ua < 3.4) { kz = -5.9; const ch = ez((ua - 2.0) / 0.15), th = lerp(-3.0, -1.6, ch) + (ua > 2.2 ? Math.sin(t * 40) * 0.02 : 0); kp = { armRx: th, armLx: th, armLz: 0.3, armRz: -0.3, headX: 0.15 };
        rp = { armRx: lerp(-0.3, -2.6, ez((ua - 1.8) / 0.3)), armRz: 0.1, armLx: -0.6, armLz: -0.4, headX: -0.1 }; rz = -4.0 + (ua > 2.2 ? Math.sin(t * 37) * 0.015 : 0); }
      else if (ua < 4.0) { const c = ez((ua - 3.4) / 0.3); kz = -5.9 - c * 0.5; kp = { armRx: -2.8, armLx: -2.8, armRz: -0.9, armLz: -0.3 }; const d = ez((ua - 3.45) / 0.45);
        rx = 600 + Math.sin(d * Math.PI) * 1.3; rz = lerp(-4.0, -8.4, d); rp = { ...walkBlock(ua * 24, 0.9), armRx: -1.9, armRz: 0.6 }; rRot = Math.PI; }
      else if (ua < 5.6) { const s = ez((ua - 4.0) / 1.0); kz = -6.4; kRot = s * Math.PI * 1.85 + (ua > 5.0 ? ez((ua - 5.0) / 0.5) * Math.PI * 0.15 : 0); kp = { armRx: -1.57, armLx: -1.57, armLz: 0.3, armRz: -0.3 };
        const j = ez((ua - 4.25) / 1.0); rz = lerp(-8.4, -10.4, j); ry = Math.sin(j * Math.PI) * 0.75; rRot = 0; rp = { armLx: -2.2, armRx: -2.2, armLz: -0.6, armRz: 0.6, legL: -0.6 * Math.sin(j * Math.PI), legR: 0.4 * Math.sin(j * Math.PI) }; }
      else if (ua < 7.6) { kRot = Math.PI; const hits = [6.3, 6.7, 7.1], n = hits.filter(h => ua > h).length; kz = -6.4 - n * 0.28 * 0 + n * 0.25; kp = { armRx: -0.9, armLx: -0.9, armLz: 0.4, armRz: -0.4, headX: -0.25 * (n > 0) };
        const d = ez((ua - 5.6) / 0.6); rRot = 0; rz = lerp(-10.4, -8.1, d) + n * 0.25; const sw = n % 2; rp = ua < 6.2 ? { ...walkBlock(ua * 24, 0.9), armRx: -1.8 } : { armRx: sw ? -2.4 : -0.6, armRz: sw ? 0.9 : -0.4, armLx: sw ? -0.6 : -2.2, armLz: sw ? -0.3 : -0.9, legL: -0.4, legR: 0.3 };
        hits.forEach((h, i) => { bursts.push({ t0: h, pos: V(600 + (i - 1) * 0.15, 1.35 + i * 0.1, -6.4 + i * 0.25 - 0.3), col: 0xb07aff, n: 30, speed: 4.5 }); flashT.push(h); shakeT.push(h);
          const s = slashes[i], d2 = ua - h; if (d2 > 0 && d2 < 0.35) { s.visible = true; s.position.set(600, 1.4 + i * 0.1, -6.6 + i * 0.25); s.rotation.set(0.2, 0, (i % 2 ? 2.4 : -0.6) + d2 * 6); s.material.opacity = 1 - d2 / 0.35; } }); }
      else if (ua < 9.0) { kRot = Math.PI; kz = -5.7; const up = ez((ua - 7.6) / 0.4), ch = ez((ua - 8.05) / 0.15), th = ua < 8.05 ? lerp(-0.9, -3.0, up) : lerp(-3.0, -1.6, ch); kp = { armRx: th, armLx: th, armLz: 0.3, armRz: -0.3 };
        rRot = 0; rz = -7.6; rp = { armRx: lerp(-0.6, -2.6, ez((ua - 7.8) / 0.25)), armRz: 0.1, armLx: -0.4, armLz: -0.4, headX: -0.15 };
        bladeParts.forEach(m => m.visible = ua < 8.8); knight.userData.blade.material.emissiveIntensity = 0.6 + ez((ua - 8.2) / 0.6) * 4; }
      else if (ua < 10.0) { kRot = Math.PI; const f = ez((ua - 9.15) / 0.45); kz = lerp(-5.7, -2.9, f); ky = Math.sin(f * Math.PI) * 0.6; kp = { armRx: -1.0 + f * 0.8, armLx: -0.6, armLz: 0.6, armRz: -0.6, headX: -0.5 * f };
        rRot = 0; rz = -7.6 + ez((ua - 9.0) / 0.15) * 0.4; rp = { armLx: lerp(-0.4, -1.6, ez((ua - 9.0) / 0.12)), armLz: -0.05, armRx: -0.3, armRz: 0.4, legL: -0.4, legR: 0.35 }; bladeParts.forEach(m => m.visible = false); }
      else { kRot = Math.PI; kz = -2.9; const kn = ez((ua - 10.4) / 1.3);   /* v2 (user: kneel was too fast to see): he sinks slowly onto one knee, head bowed */
        ky = -0.42 * kn; kp = { armRx: lerp(-0.2, -0.6, kn), armLx: lerp(-0.6, 0.2, kn), armLz: 0.2, armRz: -0.2, legL: -1.0 * kn, legR: 1.25 * kn, headX: lerp(0.15, 0.6, kn) }; bladeParts.forEach(m => m.visible = false);
        rRot = 0; rz = lerp(-7.2, -5.2, ez((ua - 10.0) / 1.4)); rp = ua < 11.4 ? { ...walkBlock((rz + 7.2) / 0.5 * Math.PI, 0.35), armLz: -0.25, armRz: 0.25 } : { armLz: -0.25, armRz: 0.25 };
        /* v3 (user): SYSTEM asks to take the knight as a shadow → Rowan presses YES → the knight turns purple → sinks into Rowan's shadow */
        if (ua > 12.0 && ua < 15.0) { showSys('recruit', ez((ua - 12.0) / 0.3) * (1 - ez((ua - 14.7) / 0.3)), '300px'); const yb = document.getElementById('yesB'); if (yb && ua > 14.15) { yb.style.background = '#5ad0ff'; yb.style.color = '#001428'; yb.style.boxShadow = '0 0 24px #5ad0ff'; yb.style.transform = `scale(${1.15 - 0.15 * ez((ua - 14.15) / 0.25)})`; } }
        if (ua > 13.7 && ua < 14.8) rp = { armRx: -1.75 * Math.sin(cl((ua - 13.7) / 1.1) * Math.PI), armRz: 0.15, armLz: -0.25 };   /* he reaches out and presses YES */
        knight.userData.setShadow(ez((ua - 14.6) / 1.4));
        kAura.visible = ua > 14.8; if (kAura.visible) kAura.userData.update(t);
        const sink = ez((ua - 16.8) / 1.8); ky -= sink * 2.7;
        const pw = ez((ua - 16.0) / 0.8) * (1 - ez((ua - 18.8) / 0.7));   /* the pool stretches from his feet to the knight, then pulls back */
        if (pw > 0.01) { pool.visible = true; const zA = -5.2, zB = lerp(-5.2, -2.9, ez((ua - 16.0) / 0.8)) , zC = lerp(zB, -5.2, ez((ua - 18.8) / 0.7)); pool.position.set(600, 0.03, (zA + zC) / 2); pool.scale.set(1.1 + 0.4 * pw, Math.abs(zC - zA) + 1.3, 1); }
        if (ua > 16.8) { for (let i = 0; i < 6; i++) bursts.push({ t0: 16.8 + i * 0.3, pos: V(600, 0.1, -2.9), col: 0x9a4aff, n: 18, speed: 1.6, life: 0.9, size: 0.14 }); }
        if (ua > 10.3 && !o.final) { word.textContent = 'Kneel.'; word.style.opacity = ez((ua - 10.3) / 0.3) * (1 - ez((ua - 11.8) / 0.3)); } }
      knight.position.set(600, ky, kz); knight.rotation.y = kRot; kPose(kp); rowanA.position.set(rx, ry, rz); rowanA.rotation.y = rRot; poseBlock(rowanA, rp);
      if ((ua > 1.8 && ua < 3.4) || (ua > 7.8 && ua < 9.0)) { const bx = wpos(knight.userData.sword, 0, -2.6, 0).x, hx = wpos(rowanA.userData.P.armR, 0, -2.0, 0).x; rowanA.position.x += bx - hx; }   /* claw meets the blade */
      cage.visible = ua < 10.3; if (ua >= 10.3) { lia.position.set(598.4, 0, -12.6); lia.rotation.set(0, 0.8, 0); setBlockFace(lia, 'scared'); }
      // big clashes: sparks at Rowan's raised claw, shockwave on the floor, flash, shake
      const handW = wpos(rowanA.userData.P.armR, 0, -2.0, 0);
      for (const [h, col] of [[2.15, 0xffa040], [8.2, 0xffa040]]) { if (u >= h) { bursts.push({ t0: h, pos: handW.clone(), col, n: 60, speed: 6, life: 0.7 }, { t0: h, pos: handW.clone(), col: 0xb07aff, n: 30, speed: 3.5, life: 0.5 }); rings.push({ t0: h, pos: V(600, 0, (rz + kz) / 2), col: 0xffc080 }); shakeT.push(h); flashT.push(h); } }
      for (const h of [2.6, 3.0, 8.5]) if (u >= h) bursts.push({ t0: h, pos: handW.clone(), col: 0xffb050, n: 14, speed: 3, life: 0.4 });
      if (ua >= 3.75) bursts.push({ t0: 3.75, pos: V(600.4, 1.5, -6.4), col: 0xb07aff, n: 34, speed: 5 }), flashT.push(3.75);
      if (u >= 3.75 && u < 4.1) { const s = slashes[0]; s.visible = true; s.position.set(600.3, 1.5, -6.5); s.rotation.set(0, 1.4, -0.4 + (u - 3.75) * 7); s.material.opacity = 1 - (u - 3.75) / 0.35; }
      if (ua >= 8.8) { const origin = V(600, 1.9, -6.7); shards.forEach((m, i) => { const d = ua - 8.8; if (d > 1.6) return; m.visible = true; const dir = V(hash(i) - 0.5, hash(i + 4) * 0.8 + 0.1, hash(i + 8) - 0.5).normalize();
        m.position.copy(origin).addScaledVector(dir, d * (3 + hash(i + 2) * 3)); m.position.y = Math.max(0.03, m.position.y - 4.9 * d * d); m.rotation.set(d * 9 * hash(i), d * 7, d * 5); });
        bursts.push({ t0: 8.8, pos: origin, col: 0xff6a3a, n: 40, speed: 5 }); flashT.push(8.8); shakeT.push(8.8); }
      if (ua >= 9.15) { bursts.push({ t0: 9.15, pos: V(600, 1.4, -7.0), col: 0xb07aff, n: 40, speed: 6 }); shakeT.push(9.15); flashT.push(9.15); }
      if (ua >= 9.6) { rings.push({ t0: 9.6, pos: V(600, 0, -2.9), col: 0xb07aff, speed: 9 }); shakeT.push(9.6); }
      // cameras
      const kH = V(600, 1.9 + ky, kz), rH = V(rx, 1.3 + ry, rz);
      if (ua < 1.2) C = { cam: L(V(603.4, 0.9, -1.0), V(603.0, 0.9, -1.4), ua / 1.2), look: V(600, 1.4, -7.4), fov: 56 };
      else if (ua < 2.0) C = { cam: V(600.85, 1.75, -1.7), look: kH, fov: 50 };
      else if (ua < 3.4) C = { cam: L(V(606.4, 1.5, -4.9), V(605.8, 1.55, -4.9), (ua - 2.0) / 1.4), look: V(600, 1.4, -4.95), fov: 52 };
      else if (ua < 4.0) C = { cam: V(595.6, 1.5, -5.2), look: V(600.4, 1.1, -6.9), fov: 50 };
      else if (ua < 5.6) { const a = lerp(1.2, 2.0, (ua - 4.0) / 1.6); C = { cam: V(600 + Math.sin(a) * 7.0, 1.0, -8.2 + Math.cos(a) * 7.0), look: V(600, 1.1, -8.2), fov: 54 }; }
      else if (ua < 7.6) C = { cam: V(606.2, 1.5, -7.1), look: V(600, 1.3, -7.1), fov: 52 };
      else if (ua < 9.0) C = { cam: L(V(606.4, 0.8, -6.7), V(606.0, 0.75, -6.8), (ua - 7.6) / 1.4), look: V(600.1, 1.5, -6.65), fov: 54 };
      else if (ua < 10.0) C = { cam: V(604.6, 1.1, -5.4), look: V(600, 1.1, -4.8), fov: 56 };
      else if (ua < 10.45) C = { ...faceCam(rowanA, 0.35, 1.7), fov: 42 };   /* "Kneel." on his face */
      else if (ua < 12.0) { const k = ez((ua - 10.45) / 1.6), a = lerp(0.5, 0.8, k), r = lerp(5.4, 5.0, k);   /* slow bird's-eye orbit over the kneeling knight */
        C = { cam: V(600 + Math.sin(a) * r, lerp(7.2, 6.0, k), -4.0 + Math.cos(a) * r), look: V(600, 0.5, -3.6), fov: 50 }; }
      else if (ua < 14.6) C = { cam: L(V(602.2, 2.7, 0.4), V(602.1, 2.65, 0.1), (ua - 12) / 2.6), look: V(600, 1.2, -5.2), fov: 46 };   /* over the kneeling knight: Rowan presses YES */
      else if (ua < 16.2) C = { cam: V(604.9, 1.7, -1.8), look: V(600, 0.8, -4.0), fov: 52 };   /* the knight turns purple */
      else { const k = ez((ua - 16.2) / 3.4); C = { cam: V(601.8 + k * 0.4, lerp(6.4, 5.4, k), lerp(-0.6, -1.2, k)), look: V(600, 0, -4.0), fov: 50 }; }   /* from above: he sinks into the shadow */
      if (o.standoff) C = { cam: V(602.3, 0.5, -5.8), look: V(600, 1.45, -4.2), fov: 52 };
      let sh = 0; shakeT.forEach(h => { const d = u - h; if (d >= 0 && d < 0.4) sh = Math.max(sh, (1 - d / 0.4) * 0.07); });
      C.cam.add(V(Math.sin(t * 71) * sh, Math.sin(t * 53 + 1) * sh, Math.sin(t * 61 + 2) * sh * 0.5));
      flashes(u, flashT);
      knightLight.position.copy(kH).add(V(0, 0.4, 1.6 * (kRot ? -1 : 1))); knightLight.color.set(ua > 14.6 ? 0x9a4aff : 0xff3a2a); knightLight.visible = ua < 12.0 || (ua > 14.6 && ua < 18.0);
      mood = 'void'; opt = ua >= 10.0 && ua < 10.45 ? { camFill: 1.0, bloom: 0.6, lift: 1.3, liftGamma: 0.82 } : { camFill: 10, bloom: 0.75, lift: 1.8, liftGamma: 0.7 };
    } else if (b !== 'jump' && b !== 'hit' && b !== 'accept') flashes(0, []);

    if (b === 'hook') {   // ---- FINAL scene 1: ceremony (lines: hook 0.15, strong 2.7, zero 4.66)
      rowan.position.set(299.1, 0.6, -7.7); rowan.rotation.y = 0.25; const touch = ez((u - 1.4) / 0.6);
      poseBlock(rowan, { armRx: -1.25 * touch, armRz: -0.35 * touch, armLx: 0.05, armLz: -0.06, headX: u > 5.0 ? 0.3 : 0 }); setBlockFace(rowan, u > 4.9 ? 'sad' : u > 3 ? 'worried' : 'default');
      lv.visible = u > 4.7; lv.material.opacity = ez((u - 4.7) / 0.25); lv.scale.set(1.6, 0.8, 1).multiplyScalar(1 + 0.35 * Math.max(0, 1 - (u - 4.7) * 4));
      crowd.forEach((a, i) => { if (u > 5.2) { setBlockFace(a, 'laugh'); poseBlock(a, { headX: -0.25 + 0.08 * Math.sin(t * 14 + i), armLx: -0.5, armRx: -0.2 }); } });
      setBlockFace(darius, u > 5.2 ? 'smug' : 'default'); poseBlock(darius, { armLx: -0.4, armRx: -0.4, armLz: 0.5, armRz: -0.5 });
      if (u < 1.4) C = { cam: L(V(300.5, 3.0, 5.5), V(300.4, 2.9, 4.6), u / 1.4), look: V(300, 2.0, -8.3), fov: 46 };
      else if (u < 3.0) C = { cam: L(V(298.0, 2.1, -5.4), V(298.2, 2.1, -5.7), (u - 1.4) / 1.6), look: V(299.6, 1.9, -8.0), fov: 44 };
      else if (u < 4.6) C = { ...faceCam(rowan, 0.25, 1.9 - (u - 3) * 0.12), fov: 40 };
      else if (u < 6.1) C = { cam: V(299.4, 2.5, -4.6), look: V(300, 2.7, -8.3), fov: 42 };
      else C = { cam: V(303.6, 1.9, -2.6), look: V(298.6, 1.1, 2.4), fov: 60 };
      mood = 'bright'; opt = { inside: true, camFill: 2 };
    }
    if (b === 'mop') {   // ---- FINAL scene 2: Rowan mops the hall, Darius kicks the bucket (nogates 0.3, mop 2.5, darius 4.6–7.8)
      crowd.forEach((a, i) => { a.visible = i < 2; if (i < 2) { a.position.set(296.4 + i * 0.8, 0, 1.2 - i * 0.5); a.rotation.y = 1.9; setBlockFace(a, u > 7 ? 'laugh' : 'smirk'); } });
      const R = V(302.6, 0, 7.4); rowan.position.copy(R); rowan.rotation.y = -0.9; const sw = Math.sin(t * 2.6);
      poseBlock(rowan, { armRx: -0.75, armLx: -0.85, armRz: 0.25 + sw * 0.15, armLz: -0.1 + sw * 0.15, headX: u > 7.2 ? 0.45 : 0.3 }); setBlockFace(rowan, u > 6.6 ? 'sad' : 'default');
      const fwd = V(Math.sin(rowan.rotation.y), 0, Math.cos(rowan.rotation.y)), side = V(fwd.z, 0, -fwd.x);
      mop.visible = true; mop.position.copy(R).addScaledVector(fwd, 0.55).addScaledVector(side, sw * 0.22); mop.rotation.set(0, rowan.rotation.y, 0); mop.rotateX(-0.45);
      const BK = V(301.9, 0, 8.3); bucket.visible = true; const kick = ez((u - 6.5) / 0.35);
      bucket.position.copy(BK).add(V(-0.5 * kick, 0.16 + Math.sin(kick * Math.PI) * 0.25, 0.5 * kick)); bucket.rotation.set(0, 0, kick * 1.5);
      puddle.visible = u > 6.6; puddle.position.set(BK.x - 0.6, 0.02, BK.z + 0.55); puddle.scale.setScalar(0.3 + ez((u - 6.6) / 0.6) * 1.1);
      darius.visible = true; const dw = ez((u - 3.8) / 2.6); darius.position.copy(L(V(297.6, 0, 11.0), V(301.3, 0, 8.9), dw)); darius.rotation.y = 2.05;
      poseBlock(darius, u < 6.4 ? { ...walkBlock(dw * 14, dw < 1 ? 0.45 : 0), armLz: 0.1, armRz: -0.1 } : { legR: -1.1 * Math.sin(cl((u - 6.4) / 0.45) * Math.PI), armLx: 0.3, armRx: -0.2, armLz: 0.2, armRz: -0.2 });
      setBlockFace(darius, 'smug');
      if (u < 2.4) C = { cam: L(V(299.0, 3.4, 14.0), V(299.3, 3.2, 13.4), u / 2.4), look: V(302.2, 0.9, 7.4), fov: 50 };
      else if (u < 4.4) C = { cam: V(300.7, 1.9, 9.7), look: V(302.5, 0.55, 7.5), fov: 50 };
      else if (u < 6.3) C = { cam: V(303.4, 1.4, 12.0), look: darius.position.clone().add(V(0, 1.4, 0.0)), fov: 50 };
      else if (u < 7.3) C = { cam: V(303.9, 1.0, 10.8), look: V(301.6, 0.5, 8.5), fov: 54 };
      else if (u < 8.2) C = { ...faceCam(darius, 0.2, 1.9), fov: 42 };
      else C = { ...faceCam(rowan, -0.3, 1.8), fov: 42 };
      mood = 'bright'; opt = { inside: true, camFill: 2 };
    }
    if (b === 'bond') {   // ---- FINAL scene 3: night shift, Lia draws (night 0.4, lia 2.2–5.2, drawing 5.8–7.7)
      rowan.position.set(-296.6, 0, 1.45); rowan.rotation.y = 0; poseBlock(rowan, { armRx: -1.0 + Math.sin(t * 2) * 0.1, armLx: -1.0 - Math.sin(t * 2) * 0.1, armRz: 0.15, armLz: -0.15, headX: u < 8.4 ? 0.35 : 0 }); setBlockFace(rowan, u > 8.4 ? 'smile' : 'default');
      lia.position.set(-302.8, 0, 2.3); lia.rotation.y = Math.PI; poseBlock(lia, { armLx: -1.1, armRx: -1.25 + Math.sin(t * 9) * 0.12, armRz: Math.sin(t * 5) * 0.1, headX: 0.4 }); setBlockFace(lia, 'focus');
      if (u > 5.7 && u < 8.4) card.style.opacity = ez((u - 5.7) / 0.3) * (1 - ez((u - 8.2) / 0.2));
      if (u < 2.2) C = { cam: L(V(-300.2, 2.3, 6.6), V(-300.1, 2.2, 6.0), u / 2.2), look: V(-299.6, 0.9, 0.2), fov: 54 };
      else if (u < 3.8) C = { cam: V(-296.2, 1.5, 4.2), look: V(-296.6, 1.0, 1.45), fov: 46 };
      else if (u < 5.6) C = { cam: V(-302.5, 1.0, 0.55), look: V(-302.8, 0.95, 2.1), fov: 46 };
      else if (u < 8.4) C = { cam: V(-302.6, 1.75, 2.5), look: V(-302.8, 0.75, 1.6), fov: 46 };
      else C = { ...faceCam(rowan, 0.1, 1.7), fov: 42 };
      opt = { inside: true, camFill: 3 };
    }
    if (b === 'jump') {   // ---- FINAL scene 5: ACCESS window, "except me", Rowan leaps into the portal (access 0.5, toostrong 2.4, exceptme 5.1)
      const GP = V(-297.0, 1.3, -1.55); gate9.position.copy(GP); gate9.scale.setScalar(4.6); gate9.rotation.y = -0.75;
      const PN = V(Math.sin(-0.75), 0, Math.cos(-0.75)), sc = 0.11, ins = GP.clone().addScaledVector(PN, 0.18).add(V(0, -sc * 2.7, 0));
      lia.visible = true; lia.scale.setScalar(sc); lia.position.copy(ins).add(V(0, Math.sin(t * 2.2) * 0.05, 0)); lia.rotation.set(0.2 * Math.sin(t * 1.7), 4.8 + Math.sin(t * 0.9) * 0.4, -0.3 * Math.sin(t * 1.3)); poseBlock(lia, { armLx: -2.6, armRx: -2.4 }); setBlockFace(lia, 'scared');
      streaks.forEach((s2, i) => { const ph = (u * 0.9 + hash(i)) % 1, ang = hash(i + 3) * 6.28 + u * 3, rad = (1 - ph) * 2.6 + 0.2; s2.visible = true; s2.position.set(GP.x + Math.cos(ang) * rad * 0.9, GP.y + Math.sin(ang) * rad * 0.7, GP.z + (1 - ph) * 1.2); s2.scale.setScalar(0.05 + ph * 0.08); s2.material.opacity = ph * 0.9; });
      const R0 = V(-299.7, 0, 0.7), jp = ez((u - 6.4) / 1.3); rowan.rotation.y = 2.26; rowan.position.copy(L(R0, GP.clone().add(V(0, -0.5, 0)), jp)); rowan.position.y += Math.sin(jp * Math.PI) * 0.8 * (jp > 0.35 ? 1 : jp / 0.35);
      rowan.scale.setScalar(0.3 * (1 - 0.6 * ez((jp - 0.6) / 0.4))); rowan.visible = jp < 0.98;
      poseBlock(rowan, u < 6.4 ? { armLx: 0.1, armRx: 0.1, armLz: -0.2, armRz: 0.2, headX: -0.05 } : { ...walkBlock(t * 16, 0.8), armLx: -2.4 * ez((jp - 0.3) / 0.3), armRx: -2.4 * ez((jp - 0.3) / 0.3) }); setBlockFace(rowan, u > 4.9 ? 'determined' : 'scared');
      if (u > 0.4 && u < 4.9) showSys('lock', ez((u - 0.4) / 0.3) * (1 - ez((u - 4.6) / 0.3)), '260px');
      if (jp > 0.9) flashT.push(6.4 + 1.25);
      if (u < 4.9) C = { cam: L(V(-301.4, 1.5, 3.0), V(-301.1, 1.45, 2.6), u / 4.9), look: V(-297.6, 1.2, -1.2), fov: 54 };
      else if (u < 6.4) C = { ...faceCam(rowan, 0.25, 1.5), fov: 40 };
      else C = { cam: V(-301.6, 1.3, 2.6), look: V(-297.3, 1.1, -1.4), fov: 54 };
      flashes(u, flashT); opt = { inside: true, camFill: 3 };
    }
    if (b === 'hit' || b === 'accept') {   // ---- FINAL scenes 6+7: the knight knocks Rowan down; lying there, the SYSTEM offer; "yes", he stands up
      cage.visible = true; knight.visible = true; let kz = -9.0, kp = { armRx: -0.45, armLx: -0.45, armLz: 0.32, armRz: -0.32 }, rz = -5.4, lying = 0, kr = 0;
      if (b === 'hit') {
        if (u >= 4.6) { const c = ez((u - 4.6) / 0.7); kz = lerp(-9.0, -6.7, c); const sw = ez((u - 5.25) / 0.25); kp = u < 5.25 ? { ...walkBlock(u * 16, 0.6), armRx: -1.3, armLx: -1.3, armRz: -1.2, armLz: 0.2 } : { armRx: -1.5, armLx: -1.4, armRz: lerp(-1.2, 1.0, sw), armLz: 0.3 }; }
        if (u >= 5.45) { const f = ez((u - 5.45) / 0.55); rz = lerp(-5.4, -3.2, f); lying = f; }
        if (u >= 7.0) kz = -6.7 - ez((u - 7.0) / 1.5) * 1.8;
        if (u >= 5.45) { bursts.push({ t0: 5.45, pos: V(600, 1.2, -5.5), col: 0xffa040, n: 40, speed: 5 }); rings.push({ t0: 5.45, pos: V(600, 0, -5.4), col: 0xffc080 }); shakeT.push(5.45); flashT.push(5.45); }
      } else { kz = -8.5; rz = -3.2; lying = 1 - ez((u - 6.2) / 1.4); }
      knight.position.set(600, 0, kz); knight.rotation.y = kr; kPose(kp);
      rowan.position.set(600, 0.15 * lying, rz); rowan.rotation.set(-Math.PI / 2 * lying, Math.PI * (lying < 0.5 && b === 'hit' ? 1 : 0), 0); rowan.rotation.y = b === 'hit' && u < 5.45 ? Math.PI : 0;
      poseBlock(rowan, lying > 0.5 ? { armLx: 0.3, armRx: -0.4, armLz: -0.6, armRz: 0.5, headX: b === 'accept' && u > 0.3 ? -0.35 : 0, legL: 0.15 } : { armLx: 0.1, armRx: 0.1, armLz: -0.2, armRz: 0.2 }); setBlockFace(rowan, b === 'hit' ? (u > 5.4 ? 'hurt' : 'scared') : u > 5.6 ? 'determined' : 'hurt');
      if (b === 'hit') {
        if (u > 2.4 && u < 4.6) showSys('boss', ez((u - 2.4) / 0.3) * (1 - ez((u - 4.3) / 0.3)));
        if (u < 2.3) C = { cam: L(V(601.6, 1.7, -1.2), V(601.3, 1.6, -1.8), u / 2.3), look: V(600, 1.6, -9), fov: 52 };
        else if (u < 4.6) C = { cam: L(V(601.3, 0.5, -5.6 - 0.4), V(601.0, 0.55, -6.4), (u - 2.3) / 2.3), look: V(600, 1.8, -9), fov: 50 };
        else if (u < 6.6) C = { cam: V(606.0, 1.2, -4.9), look: V(600, 1.0, -5.0), fov: 54 };
        else { const h = head(rowan); C = { cam: h.clone().add(V(0.25, 1.25, 0.45)), look: h, fov: 44 }; }
      } else {
        if (u > 0.3 && u < 5.9) showSys('accept', ez((u - 0.3) / 0.3) * (1 - ez((u - 5.6) / 0.3)), '1290px');
        if (u < 6.2) { const h = head(rowan); C = { cam: h.clone().add(V(0.2, 1.4 - u * 0.06, 0.4)), look: h, fov: 44 }; }
        else C = { cam: V(601.2, 0.5, -0.6), look: V(600, 1.1, -3.4), fov: 50 };
      }
      let sh = 0; shakeT.forEach(h => { const d = u - h; if (d >= 0 && d < 0.4) sh = Math.max(sh, (1 - d / 0.4) * 0.07); }); C.cam.add(V(Math.sin(t * 71) * sh, Math.sin(t * 53 + 1) * sh, 0));
      const faceShot = (b === 'hit' && u >= 6.6) || (b === 'accept' && u < 6.2);   /* face close-ups: little fill, or the face blows out white */
      flashes(u, flashT); mood = 'void'; opt = faceShot ? { camFill: 1.2, lift: 1.35, liftGamma: 0.8 } : { camFill: 8, lift: 1.7, liftGamma: 0.72 };
    }
    if (b === 5) {   // ---- walk-out through a gate in the street, carrying Lia; Darius watches
      streetGate.visible = true; rowanA.visible = true; aura.visible = true; rowanA.userData.armorUpdate(t); aura.userData.update(t);
      const z = -10.6 + ez(u / (o.final ? 4.2 : 4.5)) * 5.5; rowanA.position.set(0, 0, z); rowanA.rotation.y = 0; const ph = (z + 10.6) / 0.55 * Math.PI;
      poseBlock(rowanA, { ...walkBlock(ph, u < 4.5 ? 0.35 : 0), armLx: -1.25, armRx: -1.25, armLz: 0.15, armRz: -0.15, headX: 0.25 }); setBlockFace(rowanA, 'focus');
      lia.visible = true; lia.scale.setScalar(0.22); lia.position.set(0.55, 0.86, z + 0.36); lia.rotation.set(0, 0, Math.PI / 2 - 0.08); poseBlock(lia, { armLx: -0.4, armRx: -0.4 }); setBlockFace(lia, 'sleep');
      rowan.visible = false; darius.visible = true; darius.position.set(2.4, 0, -3.2); darius.rotation.y = -2.3; poseBlock(darius, { armLx: 0.05, armRx: 0.05 }); setBlockFace(darius, 'shock');
      crowd.forEach((a, i) => { if (i > 2) return; a.visible = true; a.position.set(-2.6 - i * 0.7, 0, -2.5 - i * 0.6); a.rotation.y = 2.4; setBlockFace(a, 'shock'); });
      if (o.final) { setBlockFace(lia, u > 4.0 ? 'smile' : 'sleep'); if (u > 4.0) poseBlock(lia, { armLx: -0.4, armRx: -1.2, headX: -0.3 });
        if (u > 5.0 && u < 6.6) card.style.opacity = ez((u - 5.0) / 0.3) * (1 - ez((u - 6.3) / 0.3));
        if (u > 7.2) showSys('lv1', ez((u - 7.2) / 0.3), '300px');
        if (u < 3.6) C = { cam: L(V(0.6, 0.55, -2.2), V(0.4, 0.6, -2.6), u / 3.6), look: V(0, 1.4, -9), fov: 52 };
        else if (u < 4.3) C = { cam: V(-0.9, 1.7, -7.6), look: V(2.4, 1.7, -3.2), fov: 46 };
        else if (u < 6.6) { const h = head(rowanA); C = { cam: h.clone().add(V(0.7, -0.15, 2.7)), look: h.clone().add(V(0.25, -0.4, 0)), fov: 44 }; }
        else C = { cam: L(V(1.6, 1.3, 0.2), V(2.4, 2.0, 2.6), (u - 6.6) / 8.4), look: V(0.3, 1.2, -5.5), fov: 54 };
      } else {
      if (u > 4.6) showSys('lv1', ez((u - 4.6) / 0.3));
      C = u < 3.2 ? { cam: L(V(0.6, 0.55, -2.2), V(0.4, 0.6, -2.6), u / 3.2), look: V(0, 1.4, -9), fov: 52 } : u < 4.6 ? { cam: V(-0.9, 1.7, -7.6), look: V(2.4, 1.7, -3.2), fov: 46 } : { cam: V(0.3, 2.4, 1.5), look: V(0.2, 1.2, -6), fov: 54 };
      }
      W_TOWN.update(t, camera); opt = { night: true };
    }
    if (set === 'dun') { W_DUN.update(t, camera); cage.userData.update(t); knight.userData.update(t); }
    if (set === 'lau') gate9.userData.update(t); if (streetGate.visible) streetGate.userData.update(t);
    drawFX(b === 4 || b === 'hit' ? u : -99, bursts, rings);
    C.raw = true; camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); lens.set({ t });
    return T.finish(t, C, { mood, ...opt }); };
  window.segAt = seg;
  return START.at(-1) + BEAT_LEN.at(-1);
}
