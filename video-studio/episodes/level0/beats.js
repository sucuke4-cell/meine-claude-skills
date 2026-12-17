// level0 story-beat previews (2026-12-17): 6 key moments × 6 s, rendered after the 20 s map fly-through. User rule: show the content before the real build.
export async function setupBeats(K) {
  const { THREE, scene, camera, stage, T, lens, rowan, lia, darius, crowd, hall, gate9, dun, cage, beastEyes, W_TOWN, W_DUN, showSet, placeCast, poseBlock, setBlockFace, walkBlock, makeAnimeAvatar, shadowArmor, powerAura, gate, beast } = K;
  const V = (x, y, z) => new THREE.Vector3(x, y, z), L = (a, b, u) => a.clone().lerp(b, u), cl = u => Math.min(1, Math.max(0, u)), ez = u => { u = cl(u); return u * u * (3 - 2 * u); };
  const PURPLE = 0x9a4aff;
  stage.renderer.localClippingEnabled = true;
  // armoured Rowan (same face/hair, purple ray-aura eyes)
  const rowanA = makeAnimeAvatar({ seed: 31, skin: 0xf0d0bc, shirt: 'jacket', color: 0x14121a, sleeve: 0x14121a, pants: 0x14121a, shoes: 0x14121a,
    hair: { style: 'swoop', color: 0x1a161a }, face: { iris: 0x4a3a5a, glow: 0xb07aff, glowStyle: 'halo' }, scale: 0.3, wear: 0 });
  shadowArmor(rowanA, { glow: PURPLE }); scene.add(rowanA); rowanA.visible = false;
  const aura = powerAura(rowanA, { color: PURPLE }); scene.add(aura); aura.visible = false;
  // clipping: the armour grows from the feet up (rowanA below h, plain Rowan above h)
  const below = new THREE.Plane(V(0, -1, 0), 100), above = new THREE.Plane(V(0, 1, 0), 100);
  const others = new Set(); [lia, darius, ...crowd].forEach(a => a.traverse(o => { if (o.material) [].concat(o.material).forEach(m => others.add(m)); }));
  const clipAv = (av, plane) => av.traverse(o => { if (!o.material) return; const ms = [].concat(o.material).map(m => { const mm = others.has(m) ? m.clone() : m; mm.clippingPlanes = [plane]; mm.clipping = true; return mm; }); o.material = Array.isArray(o.material) ? ms : ms[0]; });
  clipAv(rowan, above); clipAv(rowanA, below);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.02, 8, 48), new THREE.MeshBasicMaterial({ color: 0xd8b0ff, fog: false })); ring.rotation.x = Math.PI / 2; scene.add(ring); ring.visible = false;
  // the monster: a giant shadow wolf behind the rune orb
  const wolf = beast({ kind: 'wolf', color: 0x241e30, belly: 0x2e2640, eyes: 0x3a7aff, seed: 7 }); wolf.scale.setScalar(6.5); wolf.position.set(0, 0, -22); dun.add(wolf); wolf.visible = false;
  const wolfLight = new THREE.PointLight(0x6a8aff, 90, 34, 1.4); wolfLight.position.set(0, 9, -14); dun.add(wolfLight);
  // LV 0 label over the orb
  const lvTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.font = '900 170px Inter, DejaVu Sans, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.shadowColor = '#ff2a3a'; x.shadowBlur = 40; x.fillStyle = '#ff5a6a'; x.fillText('LV 0', 256, 128); x.shadowBlur = 0; x.fillStyle = '#fff0f0'; x.fillText('LV 0', 256, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const lv = new THREE.Sprite(new THREE.SpriteMaterial({ map: lvTex, transparent: true, depthWrite: false, fog: false })); lv.scale.set(1.6, 0.8, 1); lv.position.set(300, 3.2, -8.3); scene.add(lv);
  // slash arc for the strike
  const slash = new THREE.Mesh(new THREE.RingGeometry(2.2, 2.5, 48, 1, 0.3, 2.2), new THREE.MeshBasicMaterial({ color: 0xe8d0ff, transparent: true, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  scene.add(slash); slash.visible = false;
  // street gate for the walk-out
  const streetGate = gate({ radius: 1.7, color: 0x7a3aff, core: 0xf0e4ff, light: 25 }); streetGate.position.set(0, 1.75, -11); scene.add(streetGate); streetGate.visible = false;
  // overlays: German beat label (preview only), SYSTEM window, big word
  const lab = document.createElement('div'); lab.style.cssText = 'position:absolute;left:50%;top:70px;transform:translateX(-50%);z-index:9;background:rgba(0,0,0,.62);color:#fff;font:800 40px Inter,DejaVu Sans,sans-serif;padding:14px 28px;border-radius:14px;white-space:nowrap';
  document.body.appendChild(lab);
  const word = document.createElement('div'); word.style.cssText = 'position:absolute;left:0;right:0;top:1150px;text-align:center;z-index:8;color:#f0e4ff;font:900 130px Inter,DejaVu Sans,sans-serif;text-shadow:0 0 30px #9a4aff,0 6px 0 #000;opacity:0';
  document.body.appendChild(word);
  const sys = document.getElementById('sys');
  const SYS = { lock: '<div class="h">WARNING</div><div class="t">ACCESS:<br>LEVEL <span class="w">BELOW 1</span> ONLY</div>',
    accept: '<div class="h">NOTICE</div><div class="t">LEVEL 0 IS NOT THE WEAKEST.<br>IT IS THE <span class="w">FIRST</span>.</div><div class="s">Accept? &nbsp; [ YES ] &nbsp; [ NO ]</div>',
    lv1: '<div class="h">LEVEL UP</div><div class="t">LEVEL 0 → <span class="w">1</span></div><div class="s">Next gate: 6 days</div>' };
  const showSys = (k, a) => { sys.innerHTML = k ? SYS[k] : ''; sys.style.opacity = k ? a : 0; sys.style.transform = `translateX(-50%) scale(${0.9 + 0.1 * a})`; };
  const head = av => { av.updateMatrixWorld(true); const h = new THREE.Vector3(); av.userData.P.head.getWorldPosition(h); return h; };
  const faceCam = (av, yaw = 0, d = 1.25, up = 0) => { const h = head(av); return { cam: h.clone().add(V(Math.sin(av.rotation.y + yaw) * d, up, Math.cos(av.rotation.y + yaw) * d)), look: h }; };
  const LABELS = ['1 · Die Kugel zeigt LV 0 – alle lachen', '2 · 3:07 Uhr: Maschine 9 wird zum Tor', '3 · Im Dungeon: Lia gefangen, Rowan am Ende', '4 · Er sagt JA – die Rüstung wächst', '5 · Ein Schlag – „Kneel.“', '6 · Er trägt Lia raus, Darius sieht zu'];

  window.beatAt = (bt, t) => { T.begin(t); const b = Math.min(5, Math.floor(bt / 6)), u = bt - b * 6; lab.textContent = LABELS[b];
    let set = ['hall', 'lau', 'dun', 'dun', 'dun', 'town'][b]; showSet(set); placeCast(set, t);
    rowanA.visible = false; aura.visible = false; ring.visible = false; wolf.visible = set === 'dun'; beastEyes.visible = false; lv.visible = false; slash.visible = false; streetGate.visible = false; cage.visible = set === 'dun';
    above.constant = 100; below.constant = 100; word.style.opacity = 0; showSys(null, 0); gate9.scale.setScalar(1); gate9.position.set(-295.8, 0.52, -3.06);
    let C, mood = 'night', opt = {};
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
    if (b === 1) {   // ---- laundromat: machine 9 spins open into a gate and pulls Lia in
      const g = 1 + ez((u - 0.6) / 2) * 3.6; gate9.scale.setScalar(g); gate9.position.set(-295.8, 0.52 + (g - 1) * 0.16, -3.06 + (g - 1) * 0.12);
      const pull = ez((u - 2.4) / 1.6);
      lia.position.copy(L(V(-297.6, 0, -0.9), V(-295.8, 1.0, -2.6), pull)); lia.rotation.set(0, 0.4 + pull * 3, -pull * 0.6); lia.scale.setScalar(0.22 * (1 - 0.9 * pull)); lia.visible = pull < 0.98;
      poseBlock(lia, { armLx: -2.6 * ez(u - 2), armRx: -2.4 * ez(u - 2) }); setBlockFace(lia, u > 2 ? 'scared' : 'smile');
      rowan.position.set(-300.2, 0, -0.6); rowan.rotation.y = 2.09; poseBlock(rowan, { armRx: -1.5 * ez((u - 2.6) / 0.5), armRz: 0.2, armLx: 0.05 }); setBlockFace(rowan, u > 2.4 ? 'scared' : 'default');
      if (u > 4.4) showSys('lock', ez((u - 4.4) / 0.3));
      C = u < 2.4 ? { cam: L(V(-300.6, 1.7, 3.6), V(-300.4, 1.5, 2.6), u / 2.4), look: V(-296.4, 0.8, -2.6), fov: 50 } : { cam: V(-300.8, 1.5, 2.4), look: V(-296.4, 0.9, -2.4), fov: 54 };
      opt = { inside: true };
    }
    if (b === 2 || b === 3 || b === 4) wolf.userData.update(t, null, 0, 0, b === 4 && u > 1.6 ? 'loaf' : 'stand', b === 4 ? ez((u - 1.6) / 1.4) : 1);
    if (b === 2) {   // ---- dungeon: Lia in the rune orb, the shadow wolf, Rowan beaten
      rowan.position.set(600, 0, -4); rowan.rotation.y = Math.PI; poseBlock(rowan, { headX: 0.35, armLx: 0.25, armRx: 0.35, armLz: -0.15, armRz: 0.2 }); setBlockFace(rowan, 'hurt');
      if (u < 2.2) { rowan.rotation.y = Math.PI; C = { cam: L(V(601.6, 0.9, 0.5), V(601.2, 1.0, -0.5), u / 2.2), look: V(600, 5, -20), fov: 54 }; }
      else { rowan.rotation.y = 0.2; setBlockFace(rowan, 'scared'); const fc = faceCam(rowan, 0.2, 2.4); C = { cam: fc.cam, look: fc.look.add(V(0, 0.32, 0)), fov: 42 }; if (u > 2.8) showSys('accept', ez((u - 2.8) / 0.3)); }
      mood = 'void'; opt = { camFill: 6 };
    }
    if (b === 3) {   // ---- armour grows from the feet up
      rowan.position.set(600, 0, -4); rowan.rotation.y = 0.15; rowanA.position.copy(rowan.position); rowanA.rotation.y = 0.15; rowanA.visible = true;
      const pose = { armLx: 0.1, armRx: 0.1, armLz: -0.25, armRz: 0.25, headX: -0.1 }; poseBlock(rowan, pose); poseBlock(rowanA, pose); setBlockFace(rowan, 'determined'); setBlockFace(rowanA, 'focus');
      const H = 5.4 * 0.3 + 0.15, h = ez(u / 4) * H; above.constant = -h; below.constant = h; ring.visible = u < 4.1; ring.position.set(600, h, -4); ring.scale.setScalar(1 + 0.1 * Math.sin(t * 20));
      rowan.visible = u < 4.05; aura.visible = u > 3.6; rowanA.userData.armorUpdate(t); if (aura.visible) aura.userData.update(t);
      C = u < 4.4 ? { cam: L(V(601.2, 0.45, -1.6), V(600.5, 0.6, -1.4), u / 4.4), look: V(600, 0.9 + h * 0.3, -4), fov: 48 } : { ...faceCam(rowanA, 0.15, 1.8 - (u - 4.4) * 0.15), fov: 38 };
      mood = 'void'; opt = { camFill: u > 4.4 ? 1.8 : 4, bloom: 0.6 };
    }
    if (b === 4) {   // ---- one strike, then the monster kneels
      rowanA.visible = true; aura.visible = true; rowanA.userData.armorUpdate(t); aura.userData.update(t);
      const d = ez(u / 1.1); rowanA.position.copy(L(V(600, 0, -4), V(602.4, 0, -16.5), d)); rowanA.rotation.y = Math.PI + 0.2;
      poseBlock(rowanA, u < 1.2 ? { ...walkBlock(t * 22, 0.9), armRx: -1.9 } : { armRx: -0.4, armRz: 0.6, armLx: 0.1, armLz: -0.2 }); setBlockFace(rowanA, 'focus');
      slash.visible = u > 1.0 && u < 1.6; slash.position.set(601, 5.5, -18); slash.rotation.set(0, 0, -0.6 + (u - 1) * 3); slash.material.opacity = 1 - (u - 1) / 0.6;
      cage.visible = u < 1.3; if (u >= 1.3) { lia.position.set(597.8, 0, -12.5); lia.rotation.set(0, 0.9, 0); setBlockFace(lia, 'scared'); }
      if (u > 2.6) { word.textContent = 'Kneel.'; word.style.opacity = ez((u - 2.6) / 0.3); }
      if (u < 1.0) C = { cam: L(V(598.2, 1.2, -6), V(599, 1.6, -11), u), look: rowanA.position.clone().add(V(0, 1, 0)), fov: 52 };
      else if (u < 2.6) C = { cam: V(605.5, 1.2, -9), look: V(601, 4, -20), fov: 58 };
      else C = { cam: L(V(606.5, 1.4, -7.5), V(606.0, 1.2, -8.5), (u - 2.6) / 3.4), look: V(601, 2.4, -19), fov: 54 };
      mood = 'void'; opt = { camFill: 6, bloom: u > 1 && u < 1.5 ? 1.4 : 0.6 };
    }
    if (b === 5) {   // ---- walk-out through a gate in the street, carrying Lia; Darius watches
      streetGate.visible = true; rowanA.visible = true; aura.visible = true; rowanA.userData.armorUpdate(t); aura.userData.update(t);
      const z = -10.6 + ez(u / 4.5) * 5.5; rowanA.position.set(0, 0, z); rowanA.rotation.y = 0; const ph = (z + 10.6) / 0.55 * Math.PI;
      poseBlock(rowanA, { ...walkBlock(ph, u < 4.5 ? 0.35 : 0), armLx: -1.25, armRx: -1.25, armLz: 0.15, armRz: -0.15, headX: 0.25 }); setBlockFace(rowanA, 'focus');
      lia.visible = true; lia.scale.setScalar(0.22); lia.position.set(0.55, 0.86, z + 0.36); lia.rotation.set(0, 0, Math.PI / 2 - 0.08); poseBlock(lia, { armLx: -0.4, armRx: -0.4 }); setBlockFace(lia, 'sleep');
      rowan.visible = false; darius.visible = true; darius.position.set(2.4, 0, -3.2); darius.rotation.y = -2.3; poseBlock(darius, { armLx: 0.05, armRx: 0.05 }); setBlockFace(darius, 'shock');
      crowd.forEach((a, i) => { if (i > 2) return; a.visible = true; a.position.set(-2.6 - i * 0.7, 0, -2.5 - i * 0.6); a.rotation.y = 2.4; setBlockFace(a, 'shock'); });
      if (u > 4.6) showSys('lv1', ez((u - 4.6) / 0.3));
      C = u < 3.2 ? { cam: L(V(0.6, 0.55, -2.2), V(0.4, 0.6, -2.6), u / 3.2), look: V(0, 1.4, -9), fov: 52 } : u < 4.6 ? { cam: V(-0.9, 1.7, -7.6), look: V(2.4, 1.7, -3.2), fov: 46 } : { cam: V(0.3, 2.4, 1.5), look: V(0.2, 1.2, -6), fov: 54 };
      W_TOWN.update(t, camera); opt = { night: true };
    }
    if (set === 'dun') { W_DUN.update(t, camera); cage.userData.update(t); }
    if (set === 'lau') gate9.userData.update(t); if (streetGate.visible) streetGate.userData.update(t);
    C.raw = true; camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); lens.set({ t });
    return T.finish(t, C, { mood, ...opt }); };
}
