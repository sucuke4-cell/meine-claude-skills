# How Roblox really draws particles, beams and screen effects

Source: comments in the player of the free SNAPLINE packs (read 2026-12-24). Its author compared Studio captures with a Blender preview (Nov 2026).
Facts retold, no code copied. **We have not measured any of this ourselves.** "Assumed" = the author did not measure it either. When a line decides something, test it in Studio first.

## Particles
- `Size` = HALF the side: Size 5 draws 10 x 10 studs. (2026-12-28: a second, independent source says the same. `play.mjs` shows it this way only with `real=1`.) Taking it as the full side covers 4x the area and drowns the effect in white.
- `RotSpeed`: drawn angle = Rotation + RotSpeed x (Lifetime - age). The picture is born already turned and turns the other way. To get "start at r, turn by w": RotSpeed = -w, Rotation = r + w x Lifetime.
- `VelocityParallel` lays the top of the picture at 90 degrees to the flight. For a picture that points up: Rotation -90 (the sign is assumed), RotSpeed 0.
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

## Do not copy
Black/white/red full-screen flips every 1/24 s: dangerous for people with epilepsy (the common web rule is at most 3 flashes per second, saturated red is worst). At most one soft flash per hit, and an off switch.
