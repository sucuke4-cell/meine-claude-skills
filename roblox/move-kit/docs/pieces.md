# The pieces

Written by `tools/docs.py` from the code. Every cue may also use `at`, `when`, `each`, `place`, `as`, `color`, `stuff`, `from`, `to`.

## Airs

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `vortex` | A whirlwind that walks from the caster to the aim (or stands there: still). Whoever it takes goes round inside and is thrown out on top. | `radius = 6`, `tall = 22`, `time = 2.8`, `damage = 5`, `hold = 1.7`, `last = 14`, `still = false`, `bits = 14` | caught, done | stone |
| `rift` | A gate: a black hole with a turning rim, upright, on the floor or hanging in the sky (lie). Other cues can come out of it (from = rift.open). | `size = 9`, `time = 2.4`, `lie = "up"`, `high = 5`, `damage = 0`, `pull = 0` | open, shut | shadow |
| `well` | A black star that swallows light: draws everybody in, holds the nearest in a circle round it, then bursts (mark burst). | `radius = 17`, `size = 5`, `high = 7`, `time = 2.6`, `pull = 20`, `damage = 3`, `every = 0.3`, `hold = 1.5`, `last = 26`, `throw = 62` | open, caught, burst | shadow |
| `scatter` | Light the pieces fly away and roll down: petals, leaves, paper, coins, notes, splinters. way: burst (all round), fountain (up), whirl (round a place), rain of them = weather. | `what = "petal"`, `count = 34`, `way = "burst"`, `size = 1`, `speed = 26`, `time = 1.8`, `radius = 6`, `rainbow = false` | off | flower |
| `dash` | The caster is gone and stands somewhere else: goal = behind (the target), aim, over (up in the air above it) or back (where he came from). Leaves pictures of himself on the way. away = seconds nobody sees him in between. | `goal = "behind"`, `time = 0.16`, `damage = 0`, `push = 0`, `high = 14`, `ghosts = 5`, `away = 0` | gone, there | shadow |
| `weather` | Something falls over a whole place for a while: rain, snow, petals, embers, stars, paper, leaves; the sky above it closes. | `kind = "rain"`, `radius = 26`, `high = 26`, `time = 4`, `damage = 0`, `every = 0.5`, `rate = 1`, `sky = true` | on, off | water |
| `aura` | Power round the caster: a ring of flames, rays, rising sparks; grows, stays, breaks off. damage below 0 heals him. | `time = 2.6`, `size = 5`, `damage = 0`, `every = 0.4`, `rings = true` | full, off | storm |
| `afire` | A person burns, freezes, is poisoned or charged: sits on the body of everybody who was caught or touched, and goes with him. | `time = 3`, `damage = 3`, `every = 0.5`, `radius = 6`, `heal = false` | touch, off | fire |

## Basics

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `act` | The caster's body does something; `go` is the moment of the blow. | `pose = "throw"`, `hold = 0` | go, done | - |
| `carry` | Puts one of our shapes into the caster's hand for a while: sword, umbrella (brolly), a lantern staff (staff), an anvil on a stick. | `what = "sword"`, `size = 1`, `time = 2`, `glow = false` | off | - |
| `warn` | Shows on the floor where it will hurt, from the first frame, and fills up until it does. | `radius = 10`, `time = 0.7`, `shape = "circle"`, `wide = 8`, `follow = false` | full | - |
| `hunt` | A mark on the floor runs after the person one aimed at, for `time` seconds, no faster than `speed`, and then bites into the floor (mark lock, with the place). Let the big thing follow with when = \"hunt.lock\". show: ring, shadow, eye, or hand (a giant hand hangs above it). | `time = 1.4`, `speed = 22`, `radius = 7`, `show = "ring"`, `size = 8` | lock | stone |
| `harm` | Nothing you see: who stands there loses health or gets some back (damage below 0), once or every few moments. | `radius = 8`, `damage = 10`, `push = 0`, `lift = 0`, `every = 0`, `time = 0`, `high = 12`, `caster = false` | touch | - |
| `feel` | Camera and air for everybody near: shake, back/up/side, wide (lens), dark (held breath), tint. hour = 0 to 24: the sky goes to that time of day and comes back. | `shake = 0`, `back = 0`, `up = 0`, `side = 0`, `wide = 0`, `dark = 0`, `time = 0.4`, `tint = false`, `hour = false`, `reach = 80` | - | - |
| `sound` | One of your own sounds, heard from the place of the cue. id = \"rbxassetid://...\"; use when = \"blow.hit\" to put it exactly on the blow. wild = how much the pitch differs from time to time. | `id = ""`, `volume = 0.8`, `speed = 1`, `wild = 0.06`, `time = 3`, `reach = 160` | - | - |
| `film` | One short film shot (1 to 1.6 s) of the big moment; the camera stands still and lets things rise or fall. Only for moves one waits long for. | `angle = 60`, `far = 34`, `high = 9`, `look = 8`, `time = 1.3` | - | - |

## Beasts

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `fist` | A giant hand from the sky. mode slam (a fist falls), palm (flat, squashes), flick (a finger snaps somebody away), swat (sweeps from the side), clap (two hands), snatch (comes down, closes round one person, carries him up and throws him down). | `mode = "slam"`, `size = 9`, `wait = 0.55`, `stay = 0.8`, `damage = 34`, `push = 52`, `lift = 40`, `claws = false`, `hold = 1.7` | show, hit, gone, caught, drop | stone |
| `arms` | Tentacles shoot out of the floor round the aim, sway, and strike down one after the other (mode strike), or wind round one person and shake him (mode hold). | `mode = "strike"`, `count = 6`, `size = 15`, `radius = 9`, `thick = 2.4`, `time = 2.2`, `damage = 12`, `last = 20`, `push = 26`, `hole = true` | up, strike, caught, gone | ink |
| `serpent` | A long storm eel comes out of the floor behind the caster, rises in a bow over him, dives through the aim and vanishes in the floor. Bites, throws, leaves a spout. | `size = 4`, `speed = 62`, `damage = 34`, `push = 52`, `high = 21`, `links = 17`, `loops = 1` | up, bite, gone | storm |
| `shark` | A fin cuts through the ground as if it were water, races to the aim, then the shark jumps out with open mouth and falls back in. | `size = 5`, `time = 0.95`, `damage = 36`, `push = 34`, `high = 9` | jump, bite, gone | water |
| `giant` | A colossus rises behind the caster and does what the caster does (pose), ten times as big. Made of any stuff; half clear if you like (ghost), with horns or a sword. | `size = 5`, `pose = "slam"`, `rise = 0.7`, `stay = 0.9`, `damage = 40`, `push = 60`, `lift = 44`, `radius = 12`, `ghost = 0`, `sword = false`, `horns = false` | up, hit, gone | stone |
| `twin` | Copies of the caster's own body, with his real clothes, that move exactly as he moves: a row beside him (beside), a circle round the aim (round) or one giant behind him (giant). They leap and strike at the end (mark strike). | `mode = "beside"`, `count = 4`, `size = 1`, `time = 1`, `skin = false`, `clear = 0.15`, `damage = 12`, `push = 30`, `stay = 0.35` | up, strike, gone | shadow |
| `guards` | Small guards of any stuff climb out of the floor, run to the aim, strike and crumble. | `count = 5`, `size = 1`, `speed = 30`, `damage = 8`, `push = 18`, `sword = true` | up, strike, gone | stone |
| `eye` | A great eye opens in the sky, looks about, finds the target and stares: everything it looks at is burnt (stare) or only marked. | `size = 10`, `high = 20`, `time = 2.6`, `stare = true`, `damage = 8`, `every = 0.2` | open, look, shut | crystal |

## Blasts

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `blow` | A heavy blow into the ground. The stuff decides what flies: fire burns, ice splinters, stone only breaks the floor. | `size = 22`, `radius = false`, `damage = 30`, `push = 46`, `stay = 2.6`, `high = 1`, `stones = 9`, `flat = false`, `shake = 1`, `pure = false` | hit | stone |
| `surge` | A wave that spreads on the ground, all round or in a fan (arc). Fire burns on behind it, water runs, ice and stone stand up for a moment. float = seconds: whoever it touches hangs in the air so long (ghost fire). | `radius = 30`, `time = 0.85`, `arc = 360`, `tall = 7`, `damage = 18`, `push = 38`, `lift = 24`, `burn = 1.2`, `float = 0` | edge, caught | fire |
| `splash` | A liquid is hit: a sheet flies up all round, its rim tears into ropes, a column shoots up, drops fall, the floor stays wet. | `size = 14`, `high = 1`, `damage = 0`, `push = 0`, `wet = 3` | hit | water |

## Drops

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `fall` | Something heavy falls out of the sky: anchor, bathtub, anvil, cauldron, rock1, skull, sword. Its shadow grows, it lands, jolts, stays, sinks away. | `what = "anchor"`, `size = 3.4`, `high = 62`, `wait = 0.35`, `time = 0.5`, `stay = 1.4`, `damage = 38`, `push = 44`, `radius = 0`, `fire = false`, `chain = true`, `tilt = 9` | hit, gone | stone |
| `swing` | A great pendulum swings down from the sky, through the aim and up again, several times: anchor or blade on a chain. | `what = "anchor"`, `size = 2.6`, `high = 30`, `wide = 52`, `times = 2`, `beat = 1.15`, `damage = 26`, `push = 62`, `across = false` | hit, gone | iron |
| `change` | Somebody's whole body turns to another stuff for a while (stone, gold, ice, ink, shadow ...), then back: a shell runs up from the feet. place = self or target. | `time = 2.5`, `run = 0.35`, `clear = 0` | done, back | gold |

## Earth

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `erupt` | Things shoot out of the floor and stay a while. form: row (from the caster to the aim, bigger and bigger), crown (one big, others lean out round it), field, wall (across the way, really blocks), ring (a cage round the spot, holds), stairs (steps one can walk up), blades (a fan like a hand). | `form = "crown"`, `size = 9`, `count = 0`, `radius = 9`, `time = 0.45`, `stay = 1.5`, `damage = 22`, `push = 12`, `lift = 40`, `hold = 0`, `grow = false`, `solid = false` | up, down, caught | ice |
| `topple` | A row of tall slabs stands up and falls over one after the other. mode dominoes (the last one hits hard) or bridge (planks unroll from the caster to the aim; one can walk on it). | `mode = "dominoes"`, `size = 11`, `wide = 6`, `time = 0.9`, `stay = 1.6`, `damage = 26`, `push = 30`, `what = "stoneblock"` | stand, land, last | stone |

## Lines

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `ray` | A thick beam of light from the hands (or from cue.mark) to the aim: loads up, breaks out, burns the spot, thins out. | `width = 4`, `load = 0.5`, `time = 1.4`, `damage = 7`, `every = 0.15`, `push = 14` | out, hit, done | storm |
| `breath` | A cone blown out of the mouth or the hands: flames, frost, poison, ink, storm. Lies on whatever it reaches. | `far = 26`, `wide = 9`, `time = 1.6`, `damage = 5`, `every = 0.2`, `push = 8` | done | fire |
| `bolt` | Lightning out of the sky, one or several. judge = a turning ring of signs hangs over the target first. | `count = 1`, `gap = 0.16`, `spread = 7`, `wait = 0.3`, `judge = false`, `high = 60`, `size = 12`, `damage = 24`, `push = 20` | hit, last | storm |
| `cuts` | Many fast cuts through one place, then a last big one. The blade itself is never seen. | `count = 10`, `time = 0.7`, `size = 13`, `damage = 5`, `last = 22`, `push = 34` | cut, last | light |
| `crescent` | A blade of light that flies over the floor and cuts a furrow. Upright, level or slanted (tilt in degrees). | `size = 10`, `speed = 70`, `tilt = 78`, `damage = 22`, `push = 30`, `count = 1`, `gap = 0.18`, `through = true` | go, land | storm |
| `rip` | The floor tears open from the caster to the aim, light or fire comes up out of the gap, then it closes again. | `wide = 5`, `time = 0.45`, `stay = 1.4`, `damage = 24`, `lift = 46`, `long = 0` | open, shut | lava |

## Liquids

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `pool` | A puddle that spreads, bubbles and stays: hurts, heals (damage below 0) or only looks wet. | `radius = 9`, `time = 4`, `damage = 4`, `every = 0.5`, `bubbles = 7`, `push = 0` | full, dry | lava |
| `wave` | A great wave rises behind the caster and rolls through the aim; whoever is hit is carried along. | `wide = 34`, `tall = 15`, `time = 1.7`, `far = 0`, `damage = 26`, `push = 62` | up, crash | water |
| `drain` | A whirlpool opens in the floor and pulls everybody to its middle; at the end it shuts with a spout (mark shut). plug = true: first a rubber plug as big as a car is torn out on its chain. | `radius = 14`, `time = 2.6`, `damage = 4`, `every = 0.3`, `pull = 26`, `last = 20`, `lift = 44`, `plug = false` | open, shut | water |
| `pour` | A great pot (or bathtub) hangs in the sky, tips over and pours its load on the aim. | `what = "cauldron"`, `size = 6`, `high = 17`, `time = 1.3`, `damage = 6`, `every = 0.2`, `radius = 6` | land, done | lava |

## Shells

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `bubble` | A round shell. mode prison: closes round the person at the aim, lifts and carries him, bursts. mode shield: stands round the caster and throws others back. | `mode = "prison"`, `size = 8`, `hold = 2.2`, `rise = 9`, `time = 3`, `damage = 0`, `last = 18`, `push = 34` | caught, pop | water |
| `block` | Whoever stands there freezes into a block (ice, crystal, stone, gold) and is broken out at the end. | `radius = 5`, `hold = 2.2`, `damage = 8`, `last = 22`, `size = 1` | caught, crack | ice |
| `cage` | Bars shoot up in a circle and close over the head like an umbrella. Holds everybody inside. | `radius = 6`, `tall = 11`, `hold = 2.6`, `damage = 6`, `last = 16`, `bars = 10` | caught, shut, open | iron |
| `tether` | A line from the caster (or up out of the floor: roots = n) to the person: chain, vine, rope or bolt. pull = drags him over, else it holds him. | `kind = "chain"`, `roots = 0`, `reach = 45`, `out = 0.22`, `hold = 1.6`, `pull = true`, `damage = 8`, `last = 10`, `size = 1` | caught, back | iron |
| `grasp` | Hands reach out of the floor. mode many: small ones hold everybody by the legs. mode one: a giant hand closes round one person, lifts him and throws him down. | `mode = "one"`, `radius = 7`, `size = 5`, `count = 9`, `hold = 2`, `damage = 10`, `last = 26`, `claws = false` | caught, drop | stone |

## Shots

| piece | what one sees | settings and their usual value | marks | made of |
|---|---|---|---|---|
| `shot` | Flies from the hand (or from cue.mark) to the aim. path: straight, arc, home (bends after the target), ring (hangs round the caster first), rain (falls from the sky), fan (spreads out). what = one of our shapes. | `what = false`, `speed = 95`, `path = "straight"`, `count = 1`, `gap = 0.12`, `size = 2`, `high = 14`, `spread = 8`, `wait = 0.7`, `damage = 20`, `push = 26`, `radius = 4.5`, `burst = 7`, `trail = false` | go, land, last | fire |
| `swarm` | Many small things with one will: bird, petal, sword, paper, coin, leaf, note, fish ... mode: burst (fly up and away), gather (come from everywhere to the spot), orbit (circle round the spot), stream (a river to the aim), volley (hang in the sky, then shoot down one after another). | `what = "bird"`, `mode = "stream"`, `count = 26`, `size = 1.4`, `time = 1.6`, `radius = 8`, `damage = 6`, `every = 0.3`, `push = 0`, `high = 4` | full, land, last | shadow |
| `toss` | Light things thrown up that sail down slowly: petals, leaves, coins, notes, paper, stars. No harm. | `what = false`, `count = 40`, `size = 0.9`, `spread = 14`, `up = 10`, `time = 3.4`, `fall = 9` | up | flower |
