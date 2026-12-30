# How Roblox really draws particles, beams and screen effects

Source: comments in the player of the free SNAPLINE packs (read 2026-12-24). Its author compared Studio captures with a Blender preview (Nov 2026).
Facts retold, no code copied. **We have not measured any of this ourselves.** "Assumed" = the author did not measure it either. When a line decides something, test it in Studio first.

## Particles
- `Size` = HALF the side: Size 5 draws 10 x 10 studs. (2026-12-28: a second, independent source says the same. `play.mjs` shows it this way only with `real=1`.) Taking it as the full side covers 4x the area and drowns the effect in white.
- `RotSpeed`: drawn angle = Rotation + RotSpeed x (Lifetime - age). The picture is born already turned and turns the other way. To get "start at r, turn by w": RotSpeed = -w, Rotation = r + w x Lifetime.
- `VelocityParallel` lays the top of the picture at 90 degrees to the flight. For a picture that points up: Rotation -90, RotSpeed 0. **Seen in Studio on 2026-12-28 in eight directions:** with Rotation 0 the LEFT side of the picture leads, so streaks fly sideways and flames foot first; Squash acts on the picture before it is turned.
- `FacingCameraWorldUp` stands parallel to the screen, not towards the eye; big bubbles beside the middle look shifted. Fix: a one-segment Beam as a panel, turned to the camera every frame.
- A Disc shape emits along its normal only. For "outwards in the plane": 12 small emitters in a ring.
- Exact births: Rate 0 and Emit(n) at the moment of the beat; slow motion with TimeScale.

## Beams, flat pictures, trails
- FaceCamera false: the width follows the Y axis of the attachments. The TOP of the picture is at Attachment0.
- Flat picture that glows (ground ring, disc): one-segment Beam instead of a Decal; a Decal can neither add light nor use Brightness. Two at one height flicker: lift each by 0.003 studs x its rank.
- TextureSpeed > 0 runs from Attachment0 to Attachment1; a growing SetTextureOffset goes the other way.
- Do not change Trail.Lifetime while it runs: the age of all old pieces is recalculated and the tail jumps.
- Transparent things are sorted by their CENTRE. A big wall whose centre is nearer than the effect covers it (assumed from captures).

## Light, dark, screen
- Neon does not show its own colour (grey 47 of 255 came out as 12, 128 as 224). A Beam without a picture (LightInfluence 0, LightEmission 0) stays true.
- Bloom starts wherever two bright layers add up beyond white and fattens every white core. Fewer overlaps, or bloom off while it is dark.
- Darkening the world: turning Lighting down darkens the ground, NOT the sky. Put a dark screen-facing sheet behind the effect. Never use ExposureCompensation, it dims the effect too.
- All ColorCorrectionEffects ADD up, also those of the place. Contrast works after the tint, so a two-tone frame is clean only with pure colours (each channel 0 or 255).
- A Highlight is drawn after ColorCorrection: it is neither thresholded nor inverted.
- PointLight for an effect: Brightness 2 with range 60 already lit the grass like day. Start near 0.25-0.5.

## Building it so that it does not stutter or stay behind
- Creating 298 layers at once cost 23 ms (more than one frame). Create each layer shortly before it shows, the rest with a small budget of milliseconds per frame.
- Everything lives in one folder. A second clock (Heartbeat) cleans up when the window is minimised and RenderStepped stops.
- Preload pictures first: beams without their picture show as plain rectangles.
- Remember every Lighting value once, also with several effects at once, and give it back only if nobody else changed it.
- Camera: only a small turn as shake, added after all scripts and removed after drawing. No forced zoom or look in a fight.
- Target dies in the air: ground layers drop to the real ground up to 8 studs, above that they are left out.
- Screen effects only for the two players involved.

## Design plan worth using again (own pictures, own shapes)
- **Colour tells the story:** one colour per act (red hit, violet room, blue end). Each change comes with the same short package: flat ring + two crescents + big faint dome.
- **A glass ball is about 10 thin pictures in one place:** glass rim, two caustics, two fragment layers, nebula, rays, star, one DARK layer behind (LightEmission 0), each turning differently.
- **Black hole:** black ball, bright rim twice, 7 discs of different size on one plane, each fainter than the last, 16 thin light threads (1-3 studs wide) that bend slowly.
- **Time freeze:** at each big hit the effect runs at 40 % for 0.2 s.

## Measured in Studio on 2026-12-28 (MoveKit, 39 moves with real pictures)
- **Beam picture:** its TOP edge lies at Attachment0, the bottom edge at Attachment1. `FaceCamera = false`: the left edge is at +Y of the attachment; `true`: on the other side. Pictures for lines, bolts and blades must stand upright.
- **Plain white or coloured plate instead of the picture:** the card gets a picture only when it is drawn. `PreloadAsync` alone is not enough, drawing it for the first eight seconds was not safe either (once a square for 0.3 s, 21 s after joining). Keep every picture drawn, 0.03 studs wide, transparency 0.98, 6 studs in front of the camera. Three fresh starts and 72 s of waiting then showed no plate. Hide a beam for its first two frames as a second net.
- `PreloadAsync` with bare ids reports failure for some pictures; give it the Beam or Decal itself.
- `ParticleEmitter.Transparency` also changes particles that are already flying: smoke can clear away while the camera comes closer.
- Pictures with a solid middle (cracks, discs) in black at full strength read as a hole. Use dark earth, 0.3 transparent, and fade; never shrink them to a dot.
- People thrown at the camera fill the screen: `LocalTransparencyModifier` by distance (12 to 5 studs), set back to 0 at the end.
- Test pictures and sounds without uploading: `StudioService:PromptImportFilesAsync`, `File:GetTemporaryId()`. The ids live as long as Studio runs, also in another place file.
- A `.rbxlx` without the Lighting attribute `RBX_LightingTechnologyUnifiedMigration = true` opens with LightingStyle Soft, whatever the file says.
- Built-in Fabric and Leather swallow about half of the light at night; SmoothPlastic does not.
- Phone check: `UserInputService.PreferredInput == Enum.PreferredInput.Touch` plus its changed signal. In the simulator keyboard and mouse stay enabled, so the old checks fail.
- **GLB import turns every mesh by 180 degrees around the upright axis** (x and z negated); size, vertex colours and faces stay exact. Turn the data the other way before the upload (`roblox/move-kit/tools/shapes_glb.py`).
- 201 uploaded meshes through `AssetService:CreateMeshPartAsync(Content.fromUri(id))`: about 2 s all at once. Keep a way to build a shape from its data for the case that Roblox refuses an id.
- Upload through the Studio tools works only while a place of the own experience is open, not in a local file. `get_permissions` shows `upload_directories: []` even while a folder is released: look into the settings window.
- "No asset content representation found while do_not_fallback_to_baseline is set to true" in the output is harmless, the picture appears.
- One sound file with many `PlaybackRegion`s: 25 at the same time played fine (`PlaybackLoudness` 160 to 450).

## Colours: compared with 8 real Studio pictures of auras (2026-12-28)
- Overlapping particles add up **as written** (screen values), not as light, and are cut hard at white. Three pieces of `#8a4dff` with `LightEmission` 1 are already white-pink. That is what `studio=1` in `play.mjs` shows.
- `Size` is half the side: confirmed again on these pictures.

## Do not copy
Black/white/red full-screen flips every 1/24 s: dangerous for people with epilepsy (the common web rule is at most 3 flashes per second, saturated red is worst). At most one soft flash per hit, and an off switch.

**Calm version that keeps the look (measured 2026-12-29 on two big finished effects):**
- Count first: `scripts/flash_check.py film.mp4` (own, after WCAG 2.2: more than 3 flashes a second over a quarter of a 10 degree field = FAIL). Film at **60 pictures a second**, 24 hides fast flicker. It is an own reading of the rule, not a certified test.
- Do not freeze a dark two-tone picture instead of the flips: grey, flat, and still a flash. **One drawing per hit in the effect's own colour (opacity .4 to .55) lights up, grows by 40 % and burns out in six steps over the real picture.**
- Camera roll and zoom that jump with the impact frames must go together with them. Keep only the punch outwards after the hit.
- Night falls over 0.2 s, never within one picture.
- Still too much? Switch off layer after layer over the bad half second and measure. In our case ONE floor spiral that jumped to full size in 0.4 s made a quarter of the flicker: opacity x .35 on that layer, nothing else touched.
- **Lighter for phones:** halve the number of sparks, never drop a whole spark layer (the black hole lost its stars). Drop only layers that change no spot of a small picture visibly. That saves particles, hardly any overdraw: 13 -> 12 times painted over, that weight sits in the big planes and nebula walls.

## Phone: what costs, and big figures made of parts (2026-12-30)
Read on 2026-12-30 in the Roblox docs ([Improve performance](https://create.roblox.com/docs/performance-optimization/improve), [Design for performance](https://create.roblox.com/docs/performance-optimization/design)):
- Identical meshes with the same texture are drawn in one call (instancing). So one mesh id used 100 times is cheap, 100 different ones are not.
- Transparency other than 0 and 1 costs: layers in front of each other are drawn again and again (overdraw). Shrink a part away instead of fading it.
- Lights: few, small range, `Shadows` off where no shadow is needed.
- Real numbers in Studio: Render Stats (Shift F2). We have not measured there yet.
Own rules:
- **Far side:** a closed figure of flat faces needs parts only for the faces that look at the camera. Every second picture: give back faces that turned away, hand their wedges to the ones that came into view (`Stars.luau`, `piece`, `free`). Bear 399 -> 271 parts, looked at from two cameras, no hole seen.
- House limit on a phone: 300 parts at once, good is under 220 (own estimate, not from Roblox). `effect_film.sh phone` says it.
- `EditableMesh` could make one mesh out of it, but the docs name strict memory budgets on the client: only with a fallback, not tried yet. Best for later: upload the bear as meshes (laptop, own yes).
