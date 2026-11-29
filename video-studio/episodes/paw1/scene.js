// "In This World, a Magic Paw Grants Three Wishes…" — spark: The Monkey's Paw (W. W. Jacobs 1902, public domain); child-safe, story + characters are ours.
// Flea market + street (x 0) · Pinecrest school at night (x 90) · Ollie's room (x 2400).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, bed, rug, shelf, streetLamp, sign, schoolBuilding } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, texMat, grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, bunting, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { addEyes, wakeCurve } from '../../shared/alive_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [pawM, stallM, junkM] = await Promise.all(['paw', 'stall', 'junk'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 3); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e4ec, 140, 800);

// ================= TOWN: flea market square + street =================
const SCH = 90;
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 77, clear: [{ x: 0, z: -6, r: 24 }, { x: SCH, z: -6, r: 26 }] }); scene.add(town.group);
[[-15, 0xe8c890, 'plaster', 'gable', 141], [0, 0xa8c8e0, 'siding', 'hip', 142], [15, 0xd8a8b8, 'brick', 'gable', 143]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
const stalls = [[-6, -9, 0], [0, -9.5, 0], [6, -9, 0], [-3, -2.5, Math.PI], [4, -2.5, Math.PI]].map(([x, z, r], i) => { const s = stallM.clone(); s.position.set(x, 0, z); s.rotation.y = r; scene.add(s); const j = junkM.clone(); j.position.set(x + (i % 2 ? 0.3 : -0.3), 1.5, z); j.rotation.y = r; scene.add(j); return s; });
scene.add(bunting(v3(-10, 4.2, -6), v3(10, 4.2, -6)));
const wc = new THREE.Group(); { const b = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.4, 2.4), mat(0x8ab0c8)); b.position.y = 1.7; wc.add(b); const d = new THREE.Mesh(new THREE.BoxGeometry(1.0, 2.2, 0.06), mat(0x5a3a2a)); d.position.set(0, 1.1, 1.23); wc.add(d); const s = sign(['WC'], 0.9, 0.5, '#ffffff', '#2a5aa8', 'bold 160px Inter, Arial', null); s.position.set(0, 2.85, 1.24); wc.add(s); } wc.position.set(14, 0, -2.5); scene.add(wc);
const trees = [[-22, -11], [22, -11], [-20, 3], [20, 4]].map(([x, z], i) => { const t = treeRound(i + 51, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.03, 18), mat(0xe8c040, { metalness: 0.9, roughness: 0.25 })); scene.add(coin);
// school at night
const school = schoolBuilding('PINECREST SCHOOL'); school.scale.setScalar(1.25); school.position.set(SCH, 0, -20); scene.add(school);
const yard = new THREE.Mesh(new THREE.PlaneGeometry(34, 18), texMat(TEX.asphalt(9), 3, 1.6)); yard.rotation.x = -Math.PI / 2; yard.position.set(SCH, 0.03, -6); yard.receiveShadow = true; scene.add(yard);
const schoolLamp = new THREE.PointLight(0x9ab8ff, 0, 30, 1.4); schoolLamp.position.set(SCH, 6, -4); scene.add(schoolLamp);
const outLife = [birds(8, v3(0, 34, -30), 26, 2), ...trees];

// ================= OLLIE'S ROOM (x 2400) =================
const RX = 2400; const oroom = room({ w: 8, d: 7, h: 4.2, wall: 0xb8d8c8, stripe: 0x4a8a6a, floor: 'wood', floorColor: 0x9a7a5a, windowWall: 'left', windows: 1 }); oroom.position.set(RX, 0, 0); scene.add(oroom); oroom.traverse(o => { if (o.isMesh) o.castShadow = false; });
const owin = oroom.userData.winGlow; const obed = bed(0x3a6ad0); obed.scale.setScalar(1.35); obed.position.set(RX + 0.6, 0, -1.4); scene.add(obed);
const orug = rug(0xd8a040); orug.scale.setScalar(1.5); orug.position.set(RX - 0.6, 0.01, 1.2); scene.add(orug);
const roomLamp = new THREE.PointLight(0xffb060, 0, 12, 1.5); roomLamp.position.set(RX + 2.2, 2.6, -2.4); scene.add(roomLamp);
const glow = new THREE.PointLight(0xffd080, 0, 8, 1.4); scene.add(glow);
const sparks = motes(60, { x0: RX - 0.6, x1: RX + 1.2, y0: 1.2, y1: 3.4, z0: -1.4, z1: 0.4 }, 0xffe890, 0.06, 2); scene.add(sparks);
const roomMotes = motes(40, { x0: RX - 3, x1: RX + 3, y0: 0.4, y1: 3.6, z0: -3, z1: 3 }, 0xfff0d0, 0.03, 9); scene.add(roomMotes);

// ================= THE PAW (alive, sad eyes) =================
const paw = pawM; paw.scale.setScalar(2.4); scene.add(paw); const pawEyes = addEyes(paw, { pos: v3(0, 0.12, 0.065), spread: 0.07, size: 0.02, lid: 0x5a3a24, brow: 0x2a1a10, seed: 3 });
const pawGlow = new THREE.PointLight(0xffb040, 0, 4, 1.6); scene.add(pawGlow);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const ollie = mk({ seed: 1, scale: 0.42, skin: 0xf2d2b4, shirt: 'tee', color: 0x2a8ad8, sleeve: 0x2a8ad8, stripe: 0xffffff, pants: 0x3a3a4a, shoes: 0xf2c230, hair: { style: 'swoop', color: 0x8a4a2a }, glasses: 'square', face: { freckles: true } });
const olliePJ = mk({ seed: 1, scale: 0.42, skin: 0xf2d2b4, shirt: 'tee', color: 0xd8e8a0, sleeve: 0xd8e8a0, pants: 0xd8e8a0, shoes: 0xd8e8a0, sole: 0xd8e8a0, hair: { style: 'swoop', color: 0x8a4a2a }, glasses: 'square', face: { freckles: true } });
const seller = mk({ seed: 2, scale: 0.54, skin: 0xe8c8a8, shirt: 'coat', color: 0x5a3a6a, sleeve: 0x5a3a6a, pants: 0x3a2a3a, hair: { style: 'bun', color: 0x9a9aa0 }, hat: 'hood', hatColor: 0x3a2a4a, glasses: 'round', pearls: true, face: { lashes: true } });
const monkey = mk({ seed: 3, scale: 0.24, skin: 0x8a5a32, animal: { kind: 'mouse', light: 0xe8c8a0, inner: 0xe8c8a0 }, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd83a3a, pants: 0x8a5a32, shoes: 0x8a5a32, sole: 0x8a5a32, bowtie: 0xf2c230 });
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4], [0x4a4a5a, 'jacket', 'swoop', 0x6a3a1a, 0x6b4226], [0xd8a040, 'tee', 'bun', 0x2a1a10, 0xe0ac69], [0x3a8ab0, 'puffer', 'pixie', 0xd86a2a, 0xf2d2b4]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.56, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const ALL = [ollie, olliePJ, seller, monkey, ...FOLK];
const T = storyTools(stage, TL, { O: [ollie, olliePJ], S: [seller] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /wish|wishes/i.test(w) ? '#ffd24a' : /worst|alone/i.test(w) ? '#ff5a4a' : /free|smiling/i.test(w) ? '#7dffa8' : null;
const holdPaw = (av, up = 0) => { av.updateMatrixWorld(true); const hp = new THREE.Vector3(); av.userData.P.armR.children[0].getWorldPosition(hp); paw.visible = true; paw.position.copy(hp).add(v3(0, -0.35 + up * 0.4, 0.35)); paw.rotation.set(0, av.rotation.y, 0); };

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); paw.visible = false; paw.scale.setScalar(2.4); coin.visible = false; glow.intensity = 0; pawGlow.intensity = 0; roomLamp.intensity = 0; sparks.visible = false; schoolLamp.intensity = 0; town.setNight(0);
  pawEyes.set(t, { open: 0 });
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, night = 0, sty = 'none', styAmt = 0, kin = null, life = outLife, sky2 = [0x5aa8f0, 0xfff0dc], fogC = 0xd8e4ec, shake = v3(), flash = 0;
  const bedroomNight = () => { inside = true; night = 1; mood = 'night'; life = [roomMotes]; owin.forEach(m => m.color.setHex(0x1a2a5a)); roomLamp.intensity = 2.0; };
  const curl = (tc) => { paw.rotation.z = Math.max(0, 1 - Math.abs(t - tc) / 0.25) * 0.2; pawGlow.intensity = Math.max(0, 1 - Math.abs(t - tc) / 0.4) * 4; pawGlow.position.copy(paw.position).add(v3(0, 0.3, 0.3)); };
  switch (sc.id) {
    case 1: { bedroomNight(); paw.visible = true; paw.position.set(RX + 0.6, 1.32, -0.6); paw.rotation.set(0, 0.2, 0); pawEyes.set(t, { open: wakeCurve(t, 0.4, 1.0), mood: 'grumpy', look: [Math.sin(t * 1.5) * 0.4, 0.2], glow: 0.4 }); pawGlow.intensity = 2.5; pawGlow.position.set(RX + 0.6, 1.8, -0.2);
      S('x3', '3 WISHES', null, 1.6, { x: 540, y: 320, size: 84, color: '#ffd24a', banner: true, dur: 2.6 });
      C = shots(t, 0, [[2.2, objCam(v3(RX + 0.6, 1.55, -0.6), 0.15, 1.6, 0.4, 40, 0.25)], [99, push(v3(RX + 2.4, 2.0, 1.6), v3(RX + 0.6, 1.5, -0.6), 44, 0.15)]]); break; }
    case 2: { put(seller, 0.0, -10.4, 0); T.act(seller, t > vs('refunds') ? 'smug' : 'smile', t > vs('found') + 0.8 ? { armRx: -1.4 } : {}, 0.5); put(ollie, 0.2, -7.4, Math.PI); T.act(ollie, 'beam', t < vs('found') + 1.2 ? { armRx: -1.4 } : {}, 1.2);
      paw.visible = true; paw.position.set(-0.4, 1.6, -9.3); coin.visible = t < vs('found') + 1.2; coin.position.set(0.25, 1.55 + Math.max(0, Math.sin((t - vs('found')) * 6)) * 0.2, -8.2); FOLK.slice(0, 4).forEach((f, i) => { put(f, [-8, -5, 5, 8][i], -5.5 - (i % 2) * 1.2, i % 2 ? 0.4 : -0.4); T.act(f, 'smile', {}, 0.8); });
      C = shots(t, sc.start, [[vs('refunds'), glide(v3(-4, 3.4, -2), v3(-3, 3.2, -3), v3(0, 1.8, -9), null, 50)], [99, cu(seller, { ang: 0.2, d: 6.2, zoom: 0.2 })]]); break; }
    case 3: { const poof = vs('poof') + 0.05; flash = Math.max(0, 1 - Math.abs(t - poof) / 0.15);
      if (t < poof) { bedroomNight(); mood = 'golden'; night = 0; owin.forEach(m => m.color.setHex(0xffd0a0)); put(olliePJ, RX - 0.4, 0.4, 0.3); T.act(olliePJ, 'determined', { armRx: -2.6, headX: -0.3 }, 1.2); holdPaw(olliePJ, 1); curl(vs('late') + 0.6);
        C = shots(t, sc.start, [[99, cu(olliePJ, { ang: 0.3, d: 6.6, zoom: 0.18 })]]); }
      else { mood = 'night'; night = 0.3; sky2 = [0x0c1638, 0x2a3a6a]; fogC = 0x1a2038; town.setNight(1); schoolLamp.intensity = 2; put(olliePJ, SCH, -4, 0); T.act(olliePJ, 'scared', take(t, poof, 1.4), 1.6);
        S('3am', '3:00 AM', null, poof + 0.3, { x: 540, y: 320, size: 96, color: '#8ad0ff', banner: true, dur: 2.0 });
        C = shots(t, poof, [[poof + 1.0, cu(olliePJ, { ang: 0.1, d: 6.4, zoom: 0.2 })], [99, glide(v3(SCH + 8, 5, 10), v3(SCH + 12, 9, 16), v3(SCH, 1.4, -4), v3(SCH, 3, -10), 54)]]); }
      break; }
    case 4: { if (t < vs('town')) { mood = 'bright'; put(ollie, 2, -6, 0.3); T.act(ollie, 'beam', { armRx: -2.6, headX: -0.3 }, 1.3); holdPaw(ollie, 1); curl(vs('liked') + 0.6);
        C = shots(t, sc.start, [[99, cu(ollie, { ang: -0.2, d: 6.4, zoom: 0.2 })]]); }
      else { const d = (t - vs('town')) * 5.2; const ox = -14 + d; const wcPhase = t > vs('town') + 1.7;
        if (!wcPhase) { put(ollie, ox, -6, Math.PI / 2); T.act(ollie, 'scared', run(d, 2.4 * ollie.scale.x * 1.3), 1.8);
          FOLK.forEach((f, i) => { const fx = ox - 2.2 - i * 1.2; put(f, fx, -6 + ((i % 3) - 1) * 1.1, Math.PI / 2); T.act(f, 'love', run(fx * 1.1, 2.4 * f.scale.x * 1.2), 1.6); });
          S('hearts', '♥ ♥ ♥', null, vs('town') + 0.2, { x: 540, y: 330, size: 100, color: '#ff6a8a', banner: true, dur: 1.5 });
          C = { cam: v3(ox + 6, 2.2, -1.6).add(camBreath(t, 0.03)), look: v3(ox - 1.5, 1.6, -6), fov: 54 }; }
        else { FOLK.forEach((f, i) => { put(f, 14 + ((i % 4) - 1.5) * 1.1, 0.8 + Math.floor(i / 4) * 1.2, Math.PI); T.act(f, 'love', {}, 1.2); });
          S('wc', 'OCCUPIED', v3(14, 3.6, -1.2), vs('town') + 1.8, { size: 80, color: '#ff5a4a', banner: true, dur: 1.4 });
          C = push(v3(10, 2.4, 5.6), v3(14, 2.0, -1.4), 50, 0.12)(clamp((t - vs('town') - 1.7) / 1.4)); } }
      break; }
    case 5: case 6: { bedroomNight(); put(olliePJ, RX + 0.1, -0.1, 0.25, sitY(olliePJ, 0.95)); T.act(olliePJ, sc.id === 6 ? 'smile' : 'worried', addPose(SIT, { armRx: -1.3, armLx: -1.2, headX: 0.35 }), 0.5);
      paw.visible = true; paw.position.set(RX + 0.3, 1.45, 0.85); paw.rotation.set(0, Math.PI - 0.2, 0); pawEyes.set(t, { open: 1, mood: 'sad', look: [0, -0.3], glow: 0.15 }); paw.rotation.y = Math.PI + 0.25;
      if (sc.id === 6) curl(vs('free') + 0.9);
      if (sc.id === 5) C = shots(t, sc.start, [[vs('left') + 1.4, cu(olliePJ, { ang: 0.4, d: 6.6, zoom: 0.15 })], [99, push(v3(RX + 0.75, 2.5, 0.1), v3(RX + 0.3, 1.55, 0.85), 40, 0.15)]]);
      else C = shots(t, sc.start, [[99, cu(olliePJ, { ang: 0.2, d: 6.0, zoom: 0.22 })]]); break; }
    case 7: { bedroomNight(); const tg = vs('glowed') + 0.3, tm = vs('glowed') + 1.8; put(olliePJ, RX + 0.1, -0.1, 0.25, sitY(olliePJ, 0.95)); T.act(olliePJ, t > tm + 0.4 ? 'beam' : 'surprise', addPose(SIT, t > vs('every') + 1.6 ? { armLx: -1.6, armRx: -1.6 } : {}), 0.8);
      const gk = clamp((t - tg) / 1.4); glow.intensity = gk * (t < tm + 0.4 ? 5 : 1.5); glow.position.set(RX + 0.3, 2.0, 1.0); sparks.visible = gk > 0 && t < tm + 1.5; flash = Math.max(0, 1 - Math.abs(t - tm) / 0.2) * 0.7;
      if (t < tm) { paw.visible = true; paw.position.set(RX + 0.3, 1.45 + gk * 0.4, 0.85); paw.rotation.set(0, Math.PI + 0.25 + gk * 4, 0); paw.scale.setScalar(2.4 * (1 - Math.max(0, gk - 0.7) * 2)); pawEyes.set(t, { open: 1, mood: 'surprise', glow: gk }); }
      else { put(monkey, RX + 0.3, 1.8, 0.3, 0.0); monkey.scale.setScalar(0.24 * popScale(t, tm, 0.4)); T.act(monkey, 'beam', t < vs('every') ? { armRz: -2.6 + Math.sin(t * 9) * 0.4 } : { armLx: -1.6, armRx: -1.6 }, 2);
        if (t > vs('every') + 1.6) { monkey.position.set(RX + 0.15, sitY(olliePJ, 0.95) + 1.4, 0.35); } }
      const ghost = t > vs('every') && t < vs('every') + 1.6; if (ghost) { inside = false; sty = 'sepia'; styAmt = 0.9; mood = 'golden'; night = 0; sky2 = [0xff9a5e, 0xffe0b0];
        FOLK.slice(0, 3).forEach((f, i) => { put(f, -2 + i * 2.2, -7, 0); T.act(f, ['smug', 'evil', 'grin'][i], { armRx: -2.4 }, 0.8); }); S('me', 'ME! ME! ME!', null, vs('every') + 0.1, { x: 540, y: 320, size: 80, banner: true, dur: 1.4 });
        C = push(v3(0, 2.6, 2.4), v3(0, 2.4, -7), 52, 0.15)(clamp((t - vs('every')) / 1.6)); break; }
      C = shots(t, sc.start, [[tm, push(v3(RX + 0.9, 2.2, 3.6), v3(RX + 0.3, 1.7, 0.6), 46, 0.2)], [vs('every'), objCam(v3(RX + 0.3, 0.8, 1.8), 0.2, 2.4, 0.5, 42, 0.15)], [99, push(v3(RX + 1.2, 2.2, 4.4), v3(RX + 0.2, 1.4, 0.6), 50, 0.12)]]); break; }
    case 8: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; put(ollie, 1.2, -6, 0.2); T.act(ollie, 'laugh', {}, 1.2); put(monkey, 0.4, -6, 0.3, 0); monkey.scale.setScalar(0.24); T.act(monkey, 'beam', { armRz: -2.5 + Math.sin(t * 9) * 0.4 }, 2);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(2, 2.6, 0), v3(6, 14, 18), v3(0.8, 1.4, -6), v3(0, 2, -10), 52, 'in')], [99, glide(v3(6, 14, 18), v3(10, 28, 40), v3(0, 2, -10), v3(0, 0, -30), 52)]]);
      kin = ['What', 'would', 'YOUR', 'third', 'wish', 'be?']; break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x1a1a24 : fogC);
  updateAll(life, t); if (sparks.visible) updateAll([sparks], t); outLife[0].visible = !inside && mood !== 'night'; roomMotes.visible = inside; clouds.position.x = (t * 1.2) % 60;
  const tn = document.getElementById('tint'); tn.style.background = '#fff6e0'; tn.style.opacity = flash;
  return T.finish(t, C, { mood, inside, night, sty, styAmt, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#ffd24a', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
