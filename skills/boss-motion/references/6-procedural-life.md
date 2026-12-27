# 6 Procedural layer: exact recipes

Marks: **[S]** = from the linked page. **[S*]** = I only saw its search extract or abstract. **[T]** = I checked the maths numerically in Node. **[O]** = my own starting value, no source, tune by eye.
Scale: `k = sqrt(bossHeight / humanHeight)`. Times x k, frequencies / k (Froude: speed goes with the root of size, so time does too) [S*: https://www2.sjsu.edu/faculty/watkins/froude.htm]. For fights use `k^0.6` [O], or giants become too slow to read.

**Rule for late joiners.** Pure function of (job, time): breathing, noise, weight shift, blinks, small saccades, hit reactions, transitions, lagged chains, octopus wave. Local state: springs, look-at smoothing, foot unlock. Local state only follows the pure part, so it converges by itself; new joiners run about 0.5 s of springs before the first visible frame (Kawaii Physics has the same idea, `WarmUpFrames` [S, link in 1c]).

## 1. Springs

**1a. Exact damped spring** (any dt, never explodes) [S: https://theorangeduck.com/page/spring-roll-call] [T: 1 step = 120 steps to 6 digits]
```
w0 = 2*pi*f ; y = z*w0 ; w = w0*sqrt(1-z^2)      -- f Hz, z damping ratio < 1
d = x-g ; j = (v + y*d)/w ; e = exp(-y*dt) ; c,s = cos(w*dt), sin(w*dt)
x = g + e*(d*c + j*s)
v = e*(v*c - (y*j + w*d)*s)
```
Critical (z = 1), halflife h: `y = 2*ln2/h ; j = v + y*d ; x = g + e*(d + j*dt) ; v = e*(v - y*j*dt)`.
Fast `e^-x ~ 1/(1 + x + 0.48x^2 + 0.235x^3)`. Precompute e, c, s once per (f, z, dt) and share them over all bones.
Rotations: do it on the axis-angle vector of `x * g^-1`.

**1b. Second-order dynamics** (f, z, r): `k1 = z/(pi f), k2 = 1/(2 pi f)^2, k3 = r z/(2 pi f)`; `x += dt*v ; v += dt*(g + k3*g' - x - k1*v)/k2s`, `k2s = max(k2, dt^2/2 + dt*k1/2, dt*k1)`. r > 1 overshoots [S for formula and r > 1: https://gist.github.com/Andicraft/ab605dda924a0321e755abf8f573ebd7, no licence stated, so own code only]. Use 1a for bones; 1b only for "personality" of one value (head, staff tip).

**1c. Chain of bones** (own method, built from 1a)
```
for each bone, root to tip:   -- H = simulated head, L = length, Rp = simulated parent rotation
  G  = H + (Rp*restDir)*L + sag + wind
  Gm = (G + Gprev)/2                      -- goal at mid-frame, important
  T,V = spring(T, V, Gm, f_i, z_i, dt)
  dir = unit(T-H) ; cone clamp to animated direction ; push out of spheres
  T = H + dir*L ; V = V - dot(V,dir)*dir  -- length exact, no radial speed
```
[T] 5 bones, swinging root, error against 240 fps: goal at frame end 0.34 bone lengths at 20 fps; **with the mid-frame goal 0.035**; the usual VRM-style per-frame Verlet 1.8.

Verlet reference: `next = cur + (cur-prev)*(1-drag) + dt*stiffness*restDir + dt*gravity`, then length, then collider push, then length again, ancestors first [S: https://raw.githubusercontent.com/vrm-c/vrm-specification/master/specification/VRMC_springBone-1.0/README.md]. If you keep Verlet: fixed 60 Hz substeps, at most 3 per frame, or `keep = (1-drag)^(dt*60)` and scale inertia by `dt/dtPrev`.

Sphere: `n = T-C ; if |n| < R+r then T = C + unit(n)*(R+r)`. Two or three spheres per boss (belly, hips, thigh) are enough [O].

Known tool values [S: https://pafuhana1213.github.io/KawaiiPhysics-Portal/en/docs/parameters/physics and .../getting-started/quick-start]: damping 0.1 (recommended 0.1 to 0.3), stiffness 0.05 (0.05 to 0.2), **world damping 0.8** (only 20 % of body travel reaches the chain; recommended 0.5 to 0.8), stiff root and soft tip by curve, teleport if more than 300 cm or 10 degrees in one frame.

Start values at human size, divide f by k [O]; pendulum check `f = sqrt(g/L)/2pi`: 1 m = 0.50 Hz, 4 m = 0.25 Hz [T].

| Part | f root to tip (Hz) | z | cone |
|---|---|---|---|
| Hair, mane | 2.0 to 1.2 | 0.45 | 40 deg |
| Heavy coat, wet cloth | 0.9 to 0.5 | 0.7 | 30 deg |
| Chain | pendulum f | 0.12 to 0.2 | 70 deg |
| Belly fat (offset, max 5 % of belly) | 2.2 | 0.3 | - |
| Ears, antennae | 3.5 | 0.45 | 25 deg |
| Tail | 1.5 to 0.8 | 0.7 to 0.4 | 25 deg per bone |

**Teleport:** if the root moves more than 0.5 body heights in a frame [O], move all T and Gprev by the same transform, keep V. [T] jump test: 100 deg wrong swing without, 44 deg (same as normal) with. Finite-difference velocity is invalid on such a frame [S: https://theorangeduck.com/page/propagating-velocities-through-animation-systems]. Clamp dt to 0.1 s.

**Wind** (pure) [O]: `W = dirW * A * (0.6 + 0.3 sin(1.1t - 0.15*pos) + 0.1 sin(2.7t))`, added to G, growing toward the tip.

**Free alternative:** bake the springs offline into each clip and run live springs only on 1 or 2 showpieces per boss. Or lag: bone i of a chain samples the clip at `t - i*0.04*k` [O]. Pure and nearly free.

## 2. Transitions

**Inertialization**: evaluate only the new clip and add a fading offset; used in Gears of War 4 to avoid evaluating two states [S: https://gdcvault.com/play/1025165/Inertialization-High-Performance-Animation-Transitions].
Offset at switch t0: `x0 = old - new`, `v0 = oldVel - newVel`. Duration D, `u = clamp((t-t0)/D, 0, 1)`:
```
off(t) = (2u^3 - 3u^2 + 1)*x0 + (u^3 - 2u^2 + u)*D*v0        -- cubic
```
[S: propagating-velocities page above]. Smoother quintic after Bollo [S for the idea and safeguards, no coefficients there: https://animforgesystems.com/blog/inertialization-and-dead-blending.html; coefficients derived by me, T: lands on 0, no overshoot]:
```
flip sign so x0 >= 0 ; v0 = min(v0,0) ; if v0<0 then D = min(D, -5*x0/v0)
a0 = max(0, (-8*v0*D - 20*x0)/D^2)
A = -(a0 D^2 + 6 v0 D + 12 x0)/(2 D^5) ; B = (3 a0 D^2 + 16 v0 D + 30 x0)/(2 D^4)
C = -(3 a0 D^2 + 12 v0 D + 20 x0)/(2 D^3)
off = A t^5 + B t^4 + C t^3 + a0/2 t^2 + v0 t + x0
```
Rotation: `q = old * new^-1`, w >= 0, split into fixed axis and angle; the angle is x0. Hips position the same way.
**Fits our purity rule:** the job stores old clip, old clip time and t0; each client evaluates the old clip twice at t0 (t0 and t0-1/60) and gets the same offset. A clip that starts in the middle needs nothing extra.

**Dead blending**: `ext(t) = x0 + v0*(1-e^(-qt))/q, q = ln2/h`, then `mix(ext, new, smoothstep(t/D))`. Gentler, also one clip, but can drift into odd poses and shows the new clip later. About 0.2 s normal, 1 s is unrealistically long [S: https://theorangeduck.com/page/dead-blending, animforge page]. Use when a boss is interrupted often.

Times: 0.2 to 0.3 s in the sources; hands quicker, spine slower [S animforge]. Giants 0.3 to 0.5 s; into a hit reaction 0.08 to 0.12 s [O].

## 3. Look-at

**How much head.** Below 20 deg almost only eyes; head about a third at 30 deg; new VR data (N = 80): head 5 to 15 deg at 20, 12 to 25 at 30, about 38 at 50. Eyes reach 50 deg but rarely stay beyond 30 [S: https://arxiv.org/html/2602.06164v1].
`head = 0.95*max(0, |a|-10)` fits these averages [T: 9.5 / 19 / 38]; `eyes = a - head`, max 30. Bosses with small or glowing eyes: use `head = 0.8*|a|` [O].

**Split the head angle.** Lower neck 0.2, upper neck 0.3, head 0.5 [S: https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/05_look_at.html]. Above 40 deg give 30 % of the rest to the chest and spine [O]. Caps [O]: neck plus head 60 yaw, 35 pitch; chest 20; no roll except 10 % of yaw. Over 110 deg: stop looking, turn the body.

**Order and speed** [S: https://pages.cs.wisc.edu/~bilge/pubs/2012/ICMI12-W-Andrist.pdf]: eyes jump, head follows. Head start between -100 ms (head first: large, forced or predictable shifts) and +100 ms (eyes first). Peak head speed rises with angle, 24 deg gives about 50 deg/s; eyes saturate near 500 deg/s. When the eyes arrive they lock and counter-rotate while the head finishes: `eye = gaze - head`, every frame.
Head: critical spring, halflife 0.12 s x k [O]. Pursuit above about 30 deg/s needs catch-up jumps [S*, weak source]; update the target in steps every 0.15 to 0.25 s, not continuously [O].

**Saccade:** `D = 2.2 ms * deg + 21 ms` [S*: https://arxiv.org/pdf/1906.07183], curve `10u^3 - 15u^4 + 6u^5`. 10 deg = 43 ms, 30 deg = 87 ms [T]: 1 to 5 frames, so simply snap on phones.
Idle eyes: jumps of 2 to 10 deg, held 0.4 to 2 s, pure via `hash(bossId, floor(t/slot))` [O].

**Blink with big gaze changes:** lid muscle active in 97 % of gaze shifts over 33 deg, starting together with the movement [S*: Evinger 1994, https://researchconnect.stonybrook.edu/en/publications/not-looking-while-leaping-the-linkage-of-blinking-and-saccadic-ga/].

**Do not look** (weight to 0 in 0.15 s, back in 0.4 s) [O]: active frames of an attack (freeze the aim at the end of the wind-up, this is also fair to players), roar, stagger, death, target closer than one head size. Glance away 1 to 2 s every 4 to 7 s; permanent staring looks like a turret. Change targets at most every 1.5 s.

## 4. Idle life

**Breathing rate** `53.5 * M^-0.26` per minute [S: Stahl 1967 in table of https://arxiv.org/pdf/2005.12362]. Elephants: 4 to 5 per minute lying, about 10 standing [S*: https://www.sanparks.org/parks/kruger/elephants/about/biology.php]. From 70 kg x scale^3: 2x = 5.8 s, 4x = 10 s per breath [T]. In the fight cap at 4 to 5 s, below 30 % health 1.8 s [O].
**Curve:** in to out about 1:2, with a variable pause after breathing out [S: https://www.respiratorytherapyzone.com/eupnea/]:
```
p = phase 0..1
p < .32      : b = .5 - .5 cos(pi * p/.32)
p < .80      : b = .5 + .5 cos(pi * ((p-.32)/.48)^0.8)      -- quick start, soft end
otherwise    : b = 0
```
Bones at b = 1 [O]: belly out 3 % (starts first), chest pitch back 1.5 deg (0.05 phase later), collarbones up 1.5 deg (0.1 later), upper arms out 0.8 deg, head pitch **minus 70 % of the chest**, nostrils and jaw 1 deg. Exhausted: x 2.5.
**Voice:** breathe in *before* the line, let the chest fall linearly over the line, open mouth and nostrils on the in-breath [S: https://publications.aston.ac.uk/id/eprint/39126/1/08714737.pdf]. Our loudness curve already gives the line start.

**Noise** (pure) [O]: `n = .5 sin(2pi t/3.1 + h1) + .3 sin(2pi t/4.7 + h2) + .2 sin(2pi t/7.3 + h3)`, periods x k, h from a hash per bone. Spine 0.6 deg, head 1.0, upper arm 0.8, fingers 2 to 3 with 0.1 s between fingers. Never the same phase left and right.

**Weight shift:** standing people change posture about once every 20 s; a shift takes at most 5 s [S: Duarte in https://bmclab.pesquisa.ufabc.edu.br/pubs/pmcvii.pdf]. Slots of 12 to 22 s by hash, smoothstep over 1.2 s x k, hips 6 % of stance width sideways and 1 % down, pelvis roll 2.5 deg, chest counter -1.5, head level [O]. The feet stay through our leg IK.

**The Last of Us 2 layers:** six breathing sets, open or closed mouth, small saccades on top of the eye aim [S: https://blog.playstation.com/2020/08/28/the-story-behind-the-last-of-us-part-iis-staggeringly-realistic-in-game-character-facial-animation/].

## 5. Hit reactions (pure)

Server sends {t0, direction, strength}. `off(t) = P * e^(-yt) * sin(wt) / N`, N = peak of the curve [T]:

| Type | f | z | peak after | rebound | over (2 %) |
|---|---|---|---|---|---|
| Small hit | 2.5 | 0.45 | 0.08 s | 21 % | 0.55 s |
| Heavy hit | 1.5 | 0.40 | 0.13 s | 25 % | 1.0 s |
| Colossus | 0.9 | 0.35 | 0.23 s | 31 % | 2.0 s |

Axis = `up x hitDirection`. Peak angle P [O]: small 3 deg, heavy 9 deg over the whole spine; lower spine 0.2, middle 0.3, chest 0.5, head 1.3 in the same direction but 0.05 s x k later. **Roll at most 2 deg** or the spine looks twisted; rapid fire: carry over only 0.2 to 0.4 of the old reaction [S: https://ironsami-studio.gitbook.io/proceduralhitreactions/extra/troubleshooting-and-faq]. Limit the sum with `Pmax * tanh(sum/Pmax)`, keep the last 4 hits.
Attacks [O]: weight 0.4 in wind-up, 0 for the weapon arm and spine in the active frames, face stays 1 (blink, jaw). Do not move the pelvis. Stagger is a real clip, started above a damage threshold.

## 6. Feet and legs

- **Pelvis:** `drop = max(0, highest (animated foot y - ground y))`, only downward, smoothing rate 8 to 12 per s [S: https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/04_foot_placement.html] = halflife 0.07 s; giants 0.15 s [O].
- **Lock:** Unreal locks below a foot speed limit, releases beyond a radius or angle, and re-locks only below a *fraction* of these (hysteresis) [S: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/FootPlacementPlantSettings; no defaults given]. Start [O]: radius 6 % of leg length, angle 30 deg, re-lock 0.5. Better: bake contact flags into the clip.
- **Unlock:** the difference (locked - animated) becomes x0 of section 2, D = 0.2 s x k.
- **Toe roll** [O]: last 25 % of stance, turn the foot around the ball 0 to 35 deg while the toe bone counter-rotates; on heavy landings toes spread 5 deg, 0.05 s late.
- **Knee:** do not take the bend axis from the nearly straight leg; use `cross(hipToHeel, d)` with d = the animated knee's forward direction [S: https://theorangeduck.com/page/simple-two-joint].
- **Soft IK:** `da = L - ds ; if D > da then D = da + ds*(1 - e^(-(D-da)/ds))`, ds = 3 to 5 % of leg length [O]. [T] continuous in value and slope. Idea: [S: https://www.nickyliu.com/2015/07/16/soft-ik/], but that version lacks `/ds`, so its speed jumps. Give the missing length to the pelvis drop.

## 7. Twist, spine, tentacles, snakes

- **Twist about bone axis a:** `p = dot(q.xyz, a) ; twist = unit(q.w, a*p) ; swing = q * twist^-1`; if `q.w^2 + p^2` is tiny, twist = identity [S: https://marc-b-reynolds.github.io/quaternions/2022/01/31/QuatAxisFactor.html]. Angle = `2*atan2(p, w)` wrapped to +-pi. Two forearm bones get 1/3 and 2/3, the hand all; upper arm the reverse [O]. Bake it into the clips.
- **Reach (tentacle, neck):** FABRIK, 3 to 4 passes [S*: https://www.andreasaristidou.com/FABRIK]; limit the bend to about 20 deg per joint [O].
- **Snake:** `angle_i = alpha*sin(w t + beta*i) + gamma` [S*: https://par.nsf.gov/servlets/purl/10219592]. Constant length by construction. Travelling: put bone i at arc length `s_head - i*L` on the head's path; if the head path is a function of time, this is pure.
- **Octopus reach:** a bend wanders from base to tip, not a whole-arm sine. `kappa(s) = K*eps/(1 + (eps(s-mu))^2)`, mu moves 0.2 to 1 at about 0.8 arm lengths per s, K about 1.2 [S: https://ar5iv.labs.arxiv.org/html/2110.07211]. Per joint exactly: `K*(atan(eps(s_b-mu)) - atan(eps(s_a-mu)))` with s 0..1, eps 6 to 12. [T] 8 joints, eps 12 bend up to 88 deg in one joint; eps 6 gives 49 deg; use more bones.

## 8. Face

- **Blink:** closing fast, opening slow; best rated was 9 frames at 30 fps = 0.30 s for realistic faces, 0.23 s for cartoon; lids must close fully [S: https://la.disneyresearch.com/wp-content/uploads/Modeling-and-Animating-Eye-Blinks-Paper.pdf]. Split [O]: 0.09 s down, 0.03 closed, 0.18 up with `1-(1-u)^3`. About every 5 s; giants x 1.3 to 1.6.
- **Micro-expression:** total under 0.5 s or onset under 0.26 s [S*: https://www.doi.org/10.1007/s10919-013-0159-8].
- **Onset faster than offset** is proven for blinks, **not** for smiles: spontaneous smile 0.59 s on, 0.56 s off [S: https://sites.pitt.edu/~kschmidt/schmidt06DS.pdf]. For anger and pain use 0.12 on, 0.5 off anyway, it reads better [O].
- **Brows:** a raise starts about 60 ms before the stressed syllable in one study; another found no tight link [S: https://www.frontiersin.org/articles/10.3389/fcomm.2022.903015/full]. We know the audio, so look ahead: `brow(t) = peak(loudness, t + 0.06)`.
- Envelope: `env = (1 - e^(-t/on)) * e^(-max(0, t-hold)/off)`. Voice smoothing: 0.04 s up, 0.15 s down, precomputed in the curve [O].
- Wind-up: lids -25 %, brow down, nostrils wide, ears back. Pain: lids shut 0.2 s, jaw. Tired: lids -20 %, jaw open with breath. Left and right 10 to 20 % different [O].

## 9. Phones

- One developer measured about 0.002 ms per `Bone.Transform` write, 2,000 bones 3.5 to 4 ms [S: https://devforum.roblox.com/t/bone-transfrom-performance-greatly-reduced/2650723]; about 290 moving bones are judged fine on PC and phone [S: https://devforum.roblox.com/t/2528802, opinion]. So 1 ms is roughly 300 to 500 writes *without* maths. Measure on a real phone.
- Moving skinned meshes in a Model **without a Humanoid** rebuild their render clusters again and again; a Humanoid in the Model avoids that [S: https://create.roblox.com/docs/performance-optimization/improve]. Check all nine bosses.
- Fewer updates with distance is standard (SmartBone: UpdateRate, ThrottleDistance, ActivationDistance) [S: https://devforum.roblox.com/t/2087131].
- By screen height [O]: over 40 % everything; 15 to 40 % springs at 30 Hz, no fingers or saccades; under 15 % clip plus breathing at 20 Hz; off screen nothing but time. Exact springs allow changing rates without a jump.
- Skip a write if the change is under 0.1 deg. Share sin/cos per boss and frame. Reuse arrays.

## What to add to our module first (visible effect per cost)

1. **Look-at with eyes first, head late, lock while attacking** (section 3): strongest "it sees me", 5 to 7 bones.
2. **Breathing, weight shift, noise** (4): pure, about 10 bones, removes frozen idles; breath before the voice line.
3. **Hit reaction formula** (5): 5 bones, only during hits.
4. **Blinks and state face** (8): 4 to 8 bones; blink on gaze shift, wind-up and hit.
5. **Inertialization instead of cross-fade** (2): *saves* time, hides jumps, stays pure.
6. **Soft IK, stable knee axis, pelvis drop** (6): ends leg pops.
7. **Exact spring chain with mid-frame goal** (1c) replacing the simple pendulums; at most 25 bones per boss, the rest baked or lagged.
8. **Octopus bend and snake path** (7): only for bosses that have them.
9. **Screen-size levels** (9): build together with 7.
10. **Twist and toe roll**: bake offline, zero runtime.
