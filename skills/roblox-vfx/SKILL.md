---
name: roblox-vfx
description: "Designs, builds, tests and improves ANY Roblox visual effect with our VfxKit (auras incl. brainrot/simulator and RNG-style, combat slashes/impacts, elemental specials, environment, cinematic transformations). Use when the user asks for a Roblox VFX, aura, ability effect, slash, explosion, transformation or 'make a red fire aura with ...'. Previews first, code type-checked + smoke-tested, Studio test on the user's laptop."
---

# roblox-vfx – our Roblox VFX workflow

Kit: `roblox/vfx-kit/` in this repo (VfxKit). Notes for the user (German): vault AI-Roblox-Games `VFX/` (guide with 11
lessons, verified facts, demo previews). Deep reference: fwjelaa vault `07 Lighting VFX and Audio/` and the fwjelaa-vfx
skill (blind-review lessons). The user's rules win: **show a preview picture first and wait for OK**, ask before credits.

## The 7 steps for every new effect ("make a red demonic aura with six floating swords and black lightning")
1. **Interpret**: look, intensity, scale, tier (1 minimal … 5 cinematic), gameplay purpose (who sees it, how often, phone?).
2. **Decompose** into parts; for each part pick the technology: ParticleEmitter (soft/many), Beam (lines, lightning),
   Trail (short weapon paths only), flat cards (`Build.card`: rings, runes, slash ink), parts/meshes (shapes:
   spikes, swords, planets), Lighting/Screen (`Screen.pulse/shake`), Blender meshes when a shape is needed.
3. **Timeline**: combat = anticipation → charge → release → impact → residual → cleanup;
   aura = activation → formation → idle loop → movement response → deactivation.
4. **Preview**: concept sheet (`tools/poses.py` + `tools/concepts.py` pattern: avatar render + our textures composited).
   Show it, wait for OK.
5. **Build** one file in `src/Effects/<Name>.luau` returning `{ kind, life | fadeOut, build(job, ctx, kit) }`.
   Use Runner.at / Runner.every / Motion.* / Build.* only; never own loops or connections.
6. **Test here**: `tools/check.sh <luau tools dir>` = luau-lsp type check with Roblox types + property-table check
   (`check_props.py`) + runtime smoke test with a mock Roblox (`tools/smoke`) + installer build. All must pass.
   Then **on the laptop** (Studio): paste `out/VfxKit_Install.luau` into the command bar, Play, use the VfxShowcase panel.
   Never call something "tested in Studio" before that happened.
7. **Refine**: check against the design rules below, fix the weakest layer, re-run step 6.

## Design rules (from fwjelaa blind reviews + docs)
- 3 tones: thin white core, element body, saturated dark ink (never grey). Max one accent hue.
- One readable silhouette; the character stays visible (big layers beside/ahead, rims not washes).
- Fast in, short hold, slow out. Flash small (~0.6x body), 1-2 frames. Rings grow AND fade.
- Slashes frontal only (±100° of the look direction); sparks/debris away from the body.
- More layers ≠ better: each new layer → shrink or cut another. Each repeat bigger/brighter/different.
- Phones: `Quality.count/allows`, Rate ≤ 100/s per emitter on mobile, 1 light per effect, no shadows.
- Client draws, server decides (`VfxKitNet`: allow-list, rate limit, range, shared seed).
- Textures white/greyscale, tinted in code; ids only after a real upload ("" = placeholder, never invented).

## Copy, learn or design particle effects
"Make it 1:1 like that file", "the Carnage aura in blue", new aura/portal/storm/hit out of particles: skill **vfx-meister** (own
building blocks, 35 own pictures, preview without Studio, learning log). This skill stays for VfxKit code, combat timing, meshes, animations.

## Verified facts (Creator Hub, 2026-12-21)
Particle Lifetime max 20 s; Rate max 400/s (100/s mobile); flipbook ≤ 30 fps (Loop), 1024² with spacing; Highlight
max 255 per client; Trail.Lifetime is a number; Beam TextureMode Wrap/Static/Stretch.

## An aura people wear in the game: AuraKit (2026-12-28)
`roblox/aura-kit/` (README first): blue-violet star fire in three levels, server rules, key and phone button, distance steps, R15 and R6, reacts to running, jumping, landing. **For a new wearable aura copy this kit and change `Look.luau`** (colours, levels, layers), do not start from zero. `tools/aura.py` shows pictures and film from the real code, `tools/check.sh` tries 55 rules, `tools/sounds.py` builds its own sounds (sfx-designer). Not yet in Studio; three pictures (threads, cracks) and the sound file are not uploaded, silent until then.

## Demos (run without errors in Studio, 2026-12-21; textures uploaded)
BrainrotAura (T2), CosmicAura (T4), SwordCombo (T3-4), FrostSpecial (T4), Transformation → StormAura (T5).
**StarTideAura** (T5, 2026-12-28, our own galaxy aura: lake of stars, two ribbons of milky way, umbrella of night sky, falling stars; tint with `color` and `accent`, size with `scale`). Checked in the imitation, **not yet in Studio**; six new pictures not uploaded, plainer ones stand in. Film: `roblox/cutscene-studio/scenes/StarTide.luau`.
Directional flat shapes (slashes): use `Build.glowCard`, never VelocityPerpendicular particles (Roblox picks their
in-plane rotation). Card textures point to +Z: turn the card half a turn to point forward. Decal cards are lit by the scene
(dark ink reads best on bright ground).
Pointed shapes: `Build.spike`. Lightning: untextured beams, short segments (~2 studs), thin; glow with low LightEmission so
its colour shows on a bright sky. Keep `Screen.pulse` brightness ~0.1: more turns the whole screen white.

## Character animations
`VfxKit.perform(name, ctx)` = animation + effect. New one: write `anims/VFX_<Move>.py` (copy the make-anim pack to a scratch
folder first, put the file in its `anims/`), show the preview and wait for OK, then `node tools/pack_anims.js <pack>/out` (add it
to MAP) and register it in `Anims.luau`. Hits must land on the effect's own timeline. Live games need published ids; ask first,
then upload in Edit mode with `AssetService:CreatePlatformContentAsync(Anims.build(name), Enum.AssetType.Animation, { Name = ... })`
and paste the id into `Anims.ids`. Images: `upload_image` accepts http://localhost files only. Always test the first click
after a fresh Play: uploaded clips have to download (`Anims.preload()`).

## VFX Forge
The user owns VFX Forge v2.4.0-rc1 (Studio plugin, laptop only). Run `tools/ForgeAudit.luau` there and ask for
screenshots of its windows before using any Forge feature. Never invent Forge APIs.
