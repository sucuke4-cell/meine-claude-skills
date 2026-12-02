// ===== Story kit: the shared skeleton of every story episode (from alive1, 2026-11-29) =====
// setupStage(TL, opt) → { renderer, scene, camera, composer, bloom, style, rig, glb }   (renderer + light rig + grade + HUD)
// storyTools(stage, TL, speakMap) → helpers that every scene.js needs:
//   put(av,x,z,ry,y)  act(av,face,pose,energy)  SIT  sitY(av,seat)  headP(av)  topP(av)
//   shots(t,t0,[[end,camFn],...])  push(cam,look,fov,k)  glide(cA,cB,lA,lB,fov,ease)  cu(av,{ang,d,zoom,ly,up,fov})  objCam(p,yaw,d,h,fov,k,lookY)
//   S(id,text,worldPosOrNull,t0,{x,y,dx,dy,size,color,banner,dur})   — stickers (hidden automatically when not requested)
//   begin(t)   — call first in renderAt (resets stickers, stores T)
//   finish(t, C, { mood, inside, night, sty, styAmt, kin, kinT0, HL, shake, safe })   — camera, light rig, rim, render, stickers, captions
// Rules baked in (glitch-guard + pace-and-polish): every push is clearly visible (×1.9, max 40 %), stickers outside the frame are skipped,
// NOHUD=1 renders clean stills for thumbnails, safeCam only outdoors, env light dims at night.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { setBlockFace } from './avatars_block.js';
import { v3, lerpV, setupRenderer, setupComposer } from './world_kit.js';
import { addStylePass, kineticTitle, hideOverlays } from './style_kit.js';
import { safeCam } from './camera_kit.js';
import { initHUD, popWord, sticker, toScreen } from './hud_kit.js';
import { E, clamp, idle, addPose, applyBlock, faceFrame, camBreath } from './motion_kit.js';
import { lightRig, RIM, MOODS } from './light_kit.js';

export async function setupStage(TL, opt = {}) {
  // landscape (sleep videos): setupStage(TL, { W: 1920, H: 1080 }) + LANDSCAPE=1 for render.mjs
  const W = opt.W ?? 1080, H = opt.H ?? 1920; const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
  const camera = new THREE.PerspectiveCamera(55, W / H, 0.1, opt.far ?? 3000); scene.add(camera);
  const { composer, bloom, vignette } = setupComposer(renderer, scene, camera, W, H, { contrast: opt.contrast ?? 0.24, vibrance: opt.vibrance ?? 0.42 });
  const style = addStylePass(composer, W, H); const rig = lightRig(scene, { mood: opt.mood || 'bright', shadowSize: opt.shadowSize ?? 26, punch: opt.punch ?? 0.45 }); initHUD();   // punch: deeper shadows = contrast in the light, not the grade (lesson dragonegg1)
  const loader = new GLTFLoader();
  const glb = async (n, s = 1.8) => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.scale.setScalar(s); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
  // lip-sync data (skill: lip-sync) — written by shared/visemes.py; optional
  let visemes = null; try { const r = await fetch('./visemes.json'); if (r.ok) visemes = await r.json(); } catch (e) { }
  return { W, H, renderer, scene, camera, composer, bloom, vignette, style, rig, glb, visemes };
}

export function storyTools(stage, TL, SPEAK = {}) {
  const { scene, camera, composer, bloom, style, rig, renderer } = stage; const VO = TL.vo; const tool = { T: 0 };
  const speaking = av => Object.values(VO).some(v => (SPEAK[v.spk] || []).includes(av) && tool.T >= v.start && tool.T < v.start + v.dur - 0.05);
  // lip-sync: the mouth shape of the frame comes from visemes.json (real audio + text); falls back to random talk shapes
  const lineOf = av => Object.entries(VO).find(([k, v]) => (SPEAK[v.spk] || []).includes(av) && tool.T >= v.start && tool.T < v.start + v.dur);
  const mouth = (av, base, s) => { const L = lineOf(av); const vis = stage.visemes; if (!L || !vis || !vis.lines[L[0]]) return faceFrame(base, tool.T, speaking(av), s);
    if (faceFrame(base, tool.T, false, s) !== base) return base + '~b'; const str = vis.lines[L[0]], i = Math.floor((tool.T - L[1].start) * vis.fps); const c = str[Math.min(str.length - 1, Math.max(0, i))];
    return c && c !== '_' ? base + '~' + c : base; };
  tool.mouth = mouth;
  tool.talking = spk => Object.values(VO).some(v => v.spk === spk && tool.T >= v.start && tool.T < v.start + v.dur - 0.05);
  tool.put = (av, x, z, ry, y = 0) => { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); av.userData.P.hip.rotation.set(0, 0, 0); return av; };
  tool.act = (av, face, p = {}, energy = 1) => { const s = av.userData.P.o.seed ?? 0; applyBlock(av, addPose(idle(tool.T, s, energy), p)); setBlockFace(av, mouth(av, face, s));
    const P = av.userData.P; if (P.tail) P.tail.rotation.y = Math.sin(tool.T * (face === 'beam' || face === 'laugh' ? 9 : 2.5) + s) * (face === 'scared' ? 0.08 : 0.35); };
  tool.SIT = { legL: -1.5, legR: -1.5 }; tool.sitY = (av, seat) => seat - 2.0 * av.scale.x;
  tool.headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0)); tool.topP = av => av.position.clone().add(v3(0, 5.6 * av.scale.y, 0));
  tool.shots = (t, t0, list) => { let s0 = t0; for (let i = 0; i < list.length; i++) { const [end, f] = list[i]; if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } };
  tool.push = (cam, look, fov = 50, k = 0.1, amp = 0.02) => u => ({ cam: cam.clone().lerp(look, Math.min(0.4, k * 1.9) * E.inOut(u)).add(camBreath(tool.T, amp)), look: look.clone(), fov });
  tool.glide = (cA, cB, lA, lB, fov = 50, ez = 'inOut') => u => ({ cam: lerpV(cA, cB, E[ez](u)).add(camBreath(tool.T, 0.015)), look: lerpV(lA, lB || lA, E[ez](u)), fov });
  tool.cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = tool.headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0));
    const c = h.clone().addScaledVector(dir, d * (1 - Math.min(0.4, (o.zoom ?? 0.12) * 1.6) * E.inOut(u))).add(v3(0, (o.up ?? 0.2) * av.scale.x * 4, 0)).add(camBreath(tool.T, 0.015)); return { cam: c, look, fov: o.fov ?? 44 }; };
  tool.objCam = (p, yaw, d, h, fov = 42, k = 0.12, lookY = 0) => u => { const c = p.clone().add(v3(Math.sin(yaw) * d, h, Math.cos(yaw) * d)); const l = p.clone().add(v3(0, lookY, 0)); return { cam: c.lerp(l, Math.min(0.4, k * 1.9) * E.inOut(u)).add(camBreath(tool.T, 0.012)), look: l, fov }; };
  // TWO-SHOT: frame two characters side by side, camera on the perpendicular of the line between them (side: +1/-1 picks which side)
  tool.twoShot = (a, b, o = {}) => u => { const pa = a.position, pb = b.position, mid = pa.clone().add(pb).multiplyScalar(0.5); const d = pb.clone().sub(pa).setY(0); const L = Math.max(1, d.length()); d.normalize();
    const perp = v3(-d.z, 0, d.x).multiplyScalar(o.side ?? 1); const dist = (o.dist ?? 1.6) * L + (o.min ?? 2.5); const look = mid.clone().add(v3(0, o.lookY ?? 1.2, 0));
    const cam = mid.clone().addScaledVector(perp, dist).add(v3(0, o.h ?? 1.5, 0)).lerp(look, Math.min(0.35, (o.k ?? 0.1) * 1.9) * E.inOut(u)).add(camBreath(tool.T, 0.015)); return { cam, look, fov: o.fov ?? 50 }; };
  let stick = []; const stickIds = new Set(); tool.S = (id, text, at, t0, o = {}) => { stick.push([id, text, at, t0, o]); stickIds.add(id); };
  // ---------- SHOT GUARD (skill shot-guard): checks every frame of the smoke test before a full render ----------
  const _rc = new THREE.Raycaster(), _v = new THREE.Vector3();
  const isChild = (o, av) => { while (o) { if (o === av) return true; o = o.parent; } return false; };
  const shotGuard = t => { const out = (window.__shotIssues ||= []); camera.updateMatrixWorld(); const avs = [...new Set(Object.values(SPEAK).flat())];
    for (const av of avs) { if (!av || !av.visible || !speaking(av)) continue; const h = tool.headP(av); const ndc = h.clone().project(camera);
      const nm = av.name || ('speaker ' + (Object.entries(SPEAK).find(([k, v]) => v.includes(av)) || ['?'])[0]);
      if (ndc.z > 1 || Math.abs(ndc.x) > 0.92 || ndc.y > 0.95 || ndc.y < -0.95) { out.push(`${t.toFixed(2)}s ${nm} speaks but the face is off-screen`); continue; }
      const dir = h.clone().sub(camera.position); const dist = dir.length(); _rc.set(camera.position, dir.normalize()); _rc.camera = camera; _rc.far = dist - 0.25 * av.scale.x * 4;
      let hits = []; try { hits = _rc.intersectObjects(scene.children, true); } catch (e) { }
      const hit = hits.find(x => x.object.isMesh && x.object.visible && !isChild(x.object, av) && !(x.object.material && x.object.material.transparent && x.object.material.opacity < 0.5) && !x.object.userData.noGuard);
      if (hit) { let o = hit.object, vis = true; while (o) { if (!o.visible) vis = false; o = o.parent; } if (vis) out.push(`${t.toFixed(2)}s ${nm}'s face is blocked by ${hit.object.name || hit.object.parent?.name || hit.object.geometry.type} at ${hit.distance.toFixed(1)} m`); }
      const mouth = h.clone().add(new THREE.Vector3(0, -0.35 * av.scale.y, 0)).project(camera);
      if (mouth.y < -0.14 && mouth.y > -0.34 && Math.abs(mouth.x) < 0.45) out.push(`${t.toFixed(2)}s caption line covers ${nm}'s mouth (aim lower: cu ly -0.6)`); } };
  // view guard: something big right in front of the lens (a tree, a wall, a lantern) — kappa1 lesson: a tree wall at the bank blacked out 3 shots
  const viewGuard = (t, C) => { const out = (window.__shotIssues ||= []); const dir = C.look.clone().sub(camera.position); const dist = dir.length(); if (dist < 0.5) return;
    _rc.set(camera.position, dir.normalize()); _rc.camera = camera; _rc.far = Math.min(dist * 0.35, 3); let hits = []; try { hits = _rc.intersectObjects(scene.children, true); } catch (e) { }
    const hit = hits.find(x => x.object.isMesh && x.object.visible && !x.object.userData.noGuard && !(x.object.material && x.object.material.transparent && x.object.material.opacity < 0.5));
    if (hit) { let o = hit.object, vis = true; while (o) { if (!o.visible) vis = false; o = o.parent; } if (vis) out.push(`${t.toFixed(2)}s view blocked ${hit.distance.toFixed(1)} m in front of the camera by ${hit.object.name || hit.object.parent?.name || hit.object.geometry.type}`); } };
  tool.begin = t => { tool.T = t; stick = []; hideOverlays(); if (typeof window !== 'undefined' && window.__fxReset) window.__fxReset(); };   // impact_fx layers hidden unless called this frame
  tool.finish = (t, C, o = {}) => {
    // safeCam only for ground-level outdoor shots: aerials (camera > 8 m above the look point) would be shoved into canopies (wolf1 lesson)
    if (o.safe !== false && !C.raw && !o.inside && C.cam.y - C.look.y < 8) C.cam = safeCam(scene, C.look, C.cam).cam;
    if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
    camera.position.copy(C.cam).add(o.shake || new THREE.Vector3()); camera.lookAt(C.look); if (C.roll) camera.rotateZ(C.roll);   // dutch angle (cut_kit.dutch) camera.updateMatrixWorld();
    if (stage.sky) stage.sky.position.copy(camera.position);
    const mood = o.mood || 'bright', md = MOODS[mood]; scene.environmentIntensity = o.night ? (o.inside ? 0.2 : 0.12) : 0.3;
    // readable darkness: dark moods get a higher exposure (dark = blue moonlight, never black) — creature-craft lesson
    { const dark = mood === 'night' || mood === 'whisper'; if (stage.vignette) { stage.vignette.uniforms.expo.value = o.lift ?? (dark ? 1.25 : o.inside ? 1.15 : 1.0); stage.vignette.uniforms.gamma.value = o.liftGamma ?? (dark ? 0.78 : o.inside ? 0.86 : 1.0); } }
    rig.update(camera, C.look, mood); RIM.set(md.edge, md.edgeI * (o.inside ? 0.8 : 1));
    if (o.inside) { rig.hemi.intensity *= 0.85; rig.key.intensity *= o.night ? 0.55 : 0.85; } else if (o.night) { rig.key.intensity *= 0.75; rig.hemi.intensity *= 0.85; }  // lesson (alive1+wolf1): stronger dimming made night exteriors unreadable
    // camera fill for dark moods: a soft light just above the lens keeps faces and creatures readable at night / in caves
    if (!stage._camFill) { stage._camFill = new THREE.PointLight(0xc8d4ff, 0, 22, 1.3); scene.add(stage._camFill); }
    stage._camFill.intensity = o.camFill ?? ((mood === 'night' || mood === 'whisper') ? 16 : 0); stage._camFill.position.copy(camera.position).add(new THREE.Vector3(0, 1.2, 0));
    bloom.strength = o.bloom ?? (o.night ? 0.45 : 0.3); style.set(o.sty || 'none', o.styAmt || 0, t); composer.render();
    if (typeof window !== 'undefined' && window.SHOTGUARD) { shotGuard(t); viewGuard(t, C); }   // skill shot-guard: speaker visible, not blocked, no caption over the mouth
    if (typeof window !== 'undefined' && window.NOHUD) { popWord('', 0, t, null); for (const id of stickIds) sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 }); return true; }
    for (const id of stickIds) if (!stick.some(s => s[0] === id)) sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 });
    for (const [id, text, at, t0, so] of stick) { let pos = { x: so.x ?? 540, y: so.y ?? 400 }; if (at) { const p = toScreen(at, camera); if (p.behind) { sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 }); continue; } pos = { x: clamp(p.x + (so.dx ?? 0), 170, 910), y: clamp(p.y + (so.dy ?? 0), 220, 1250) }; } sticker(id, text, pos, t, t0, so); }
    if (o.kin) kineticTitle('kin', o.kin, t, o.kinT0, { y: 360, size: 120, colors: o.kinColors || ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#fff'] });
    const cap = o.kin && t > o.kinT0 ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
    popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? ((o.HL && o.HL(cap.text)) || null) : null);
    return true;
  };
  return tool;
}

// ---------- caption colour roles (from the herk-edit-kit playbook, MIT): colour MEANS something, whole word only ----------
// red = danger / loss / the wrong way · teal = the key idea or rule · green = the fix / payoff / safety · gold = YOU and the series' magic word
// Use:  const HL = roleHL({ key: /forty-one|41/i, gold: /lantern/i });   then  T.finish(t, C, { HL, ... })
// Aim for colour on roughly 25–45 % of the words that carry meaning — not on every word, never on filler.
export function roleHL(extra = {}) {
  const R = { red: '#ff4a3a', teal: '#46d6e0', green: '#7dffa8', gold: '#ffd24a' };
  const danger = /^(gone|dead|die[sd]?|lost|lose|never|wrong|trapped|alone|blood|scream|monster|copy|fake|fire|broke|stolen|vanish\w*|missing|empty|afraid|run)\W*$/i;
  const payoff = /^(home|safe|saved|free|found|love[sd]?|friends?|together|back|alive|win|won|yes|thank\w*)\W*$/i;
  return w => { const s = String(w);
    if (extra.red && extra.red.test(s)) return R.red; if (extra.key && extra.key.test(s)) return R.teal; if (extra.green && extra.green.test(s)) return R.green; if (extra.gold && extra.gold.test(s)) return R.gold;
    if (/^YOU\W*$/.test(s)) return R.gold; if (danger.test(s)) return R.red; if (payoff.test(s)) return R.green; return null; };
}
