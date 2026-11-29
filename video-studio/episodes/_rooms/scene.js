// room_kit test: one room type per second
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { cuts, crashZoom, dutch } from '../../shared/cut_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene, camera } = stage;
const KINDS = ['kitchen', 'bedroom', 'classroom', 'throne', 'tavern', 'cave', 'living'];
const rooms = KINDS.map((k, i) => { const r = buildRoom(k, { seed: i + 1 }); r.group.position.set(i * 100, 0, 0); scene.add(r.group); return r; });
const av = makeBlockAvatar({ seed: 5, scale: 0.5, skin: 0xe0ac69, shirt: 'jacket', color: 0x3a8ad8, sleeve: 0x3a8ad8, pants: 0x3a3a4a, hair: { style: 'swoop', color: 0x3a2a1a } }); av.userData.noBlock = true; scene.add(av);
const T = storyTools(stage, TL, {}); const cut = cuts(stage.renderer.domElement, [['whip', 1.0], ['iris', 2.0], ['swipe', 3.0], ['glitch', 4.0], ['flash', 5.0], ['zoomBlur', 6.0]]);
window.renderAt = function (t) { T.begin(t); const i = Math.min(KINDS.length - 1, Math.floor(t)), X = i * 100; rooms[i].update(t);
  T.put(av, X + 1.5, 1.5, -0.4); T.act(av, 'smile', {}, 0.5);
  let C = { cam: v3(X + 3.2, 3.3, 4.6), look: v3(X - 0.8, 1.8, -2.5), fov: 62, raw: true }; if (i === 6) C = dutch(crashZoom(C, t, 6.2), 0.18); cut.update(t); return T.finish(t, C, { mood: KINDS[i] === 'cave' ? 'night' : 'golden', inside: true }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
