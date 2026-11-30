// gloss_kit.js — the glossy "Frutiger Aero" look (meme3, 2026-11-30): clearcoat surfaces, glass, iridescent bubbles, and a
// finish() that turns any model glossy (or flat grey matte) without breaking block-avatar faces.
//   glossy(color, {rough, metal}) · glass(color, opacity) · bubbleMat() · finish(root, shiny)
// Rules learned: a WHITE glossy floor blows out every shot (use pale aqua 0x8acce0, rough 0.35); keep scene.environmentIntensity ~0.6;
// a block avatar's face material (P.faceM) must be kept, setBlockFace swaps its map.
import * as THREE from 'three';
export const glossy = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: o.rough ?? 0.12, metalness: o.metal ?? 0.05, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.6, ...(o.extra || {}) });
export const glass = (c, op = 0.55) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.05, metalness: 0.1, clearcoat: 1, transparent: true, opacity: op, envMapIntensity: 2.0, depthWrite: false });
export const bubbleMat = () => new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0, metalness: 0, transparent: true, opacity: 0.28, iridescence: 1, iridescenceIOR: 1.3, clearcoat: 1, envMapIntensity: 2.5, depthWrite: false });
export function finish(root, shiny) { const keep = root.userData.P && root.userData.P.faceM;
  root.traverse(o => { if (!o.isMesh || !o.material) return; const ms = [].concat(o.material).map(m => { if (!m.isMeshStandardMaterial || m === keep) return m;
    const n = new THREE.MeshPhysicalMaterial({ color: m.color, map: m.map, roughness: shiny ? 0.15 : 1, metalness: shiny ? 0.08 : 0, clearcoat: shiny ? 1 : 0, clearcoatRoughness: 0.06, envMapIntensity: shiny ? 1.7 : 0.4, transparent: m.transparent, opacity: m.opacity });
    if (!shiny) { const hsl = {}; n.color.getHSL(hsl); n.color.setHSL(hsl.h, hsl.s * 0.15, Math.min(0.62, hsl.l * 0.9 + 0.08)); } n.onBeforeCompile = m.onBeforeCompile; n.customProgramCacheKey = m.customProgramCacheKey; return n; });
    o.material = Array.isArray(o.material) ? ms : ms[0]; }); return root; }
