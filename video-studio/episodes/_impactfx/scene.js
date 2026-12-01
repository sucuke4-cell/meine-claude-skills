// impact-fx test sheet: anime impact, combo counter + hit numbers, flying words, typewriter, glitch, spotlight, flashes, freeze frame, hit-stop
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, mat } from '../../shared/world_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { animeImpact, hitTime, comboCounter, hitNumber, flyingWords, typewriter, glitchText, spotlight, flashes, freezeFrame, useCanvas } from '../../shared/impact_fx.js';
const stage = await setupStage(TL); const { scene } = stage; useCanvas(stage.renderer.domElement); const sky = makeSky(0x6aa6ee, 0xffe2c4, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({ color: 0x7aa86e })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 16), mat(0xff7a2a)); ball.castShadow = true; scene.add(ball);
const T = storyTools(stage, TL, {}); const HITS = [0.5, 0.9, 1.3];
window.renderAt = function (t) { T.begin(t); const ts = hitTime(t, HITS); ball.position.set(Math.sin(ts * 3) * 2, 1 + Math.abs(Math.sin(ts * 6)) * 1.5, 0);
  comboCounter('k', t, HITS, { label: 'KICK ' }); HITS.forEach((h, i) => hitNumber('n' + i, t, h, ['-10', '-25', '-99'][i], { x: 380 + i * 160 }));
  animeImpact(t, 2.0, { x: 540, y: 1000 }); flyingWords('w', t, 2.2, 2.0, ['NAP', 'SNACK', 'NAP', 'BELT?', 'FISH', 'NAP', 'KARATE', 'NAP', 'TUNA', 'SUN', 'NAP', 'BOX'], { hot: ['KARATE'] });
  typewriter('t', t, 4.3, { prefix: 'MANGO IS ', wrong: 'LAZY', right: 'A LEGEND', y: 300 }); glitchText('g', t, 6.0, 1.4, 'MATTE?!', { y: 600 });
  spotlight(t, 7.5, 1.2, { x0: 540, y0: 1000 }); flashes(t, [8.8, 9.0, 9.25]); freezeFrame(t, 9.5, 1.0, { label: "Yep. That's Mango." });
  const C = { cam: v3(0, 2.4, 8), look: v3(0, 1.5, 0), fov: 52, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 11; window.READY = true;
