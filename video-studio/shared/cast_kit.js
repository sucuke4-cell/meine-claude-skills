// cast_kit.js — the character bible for series (skill: character-bible).
// One JSON per recurring character in video-studio/cast/<id>.json. Every episode builds the SAME look, voice and habits from it:
//   import { castAvatar, castInfo } from '../../shared/cast_kit.js';
//   const vera = await castAvatar('vera', makeBlockAvatar);          // identical look in Part 1, 2, 3…
//   const info = await castInfo('vera');  info.voice → use in make_vo.py SPK, info.moves → favourite gestures (move_kit), info.catchphrase
// JSON fields: id, name, role, age, look (makeBlockAvatar options incl. seed/scale/colours/hair/hat/face/accessories), voice {voice, speed, pitch, lang},
//   personality, catchphrase, moves (signature move_kit moves), idle (move_kit idle), props (what they always carry), episodes (where they appeared), rules (never/always).
export async function castInfo(id) { const r = await fetch(`../../cast/${id}.json`); if (!r.ok) throw new Error('cast_kit: no character ' + id); return r.json(); }
export async function castAvatar(id, makeBlockAvatar, extra = {}) { const c = await castInfo(id); const a = makeBlockAvatar({ ...c.look, ...extra }); a.name = 'cast:' + id; a.userData.cast = c; return a; }
