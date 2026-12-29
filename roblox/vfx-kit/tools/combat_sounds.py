"""Which sound of the SoundKit (video-studio/shared/sfx_library) belongs to which fight effect: "sound!@delay*volume" (! = with its wind-up, otherwise the blow of the sound falls on the delay). combat_luau.py writes it into the module."""
SOUND = {k: v.split() for k, v in (l.split(' ', 1) for l in '''DustWhirl smoke_burst*.6
BurstSlam punch_heavy shockwave*.6
SoftStep land_soft
NovaPop star_shot explosion_small*.7
GaleDash dash_long wind_blast*.6
QuickSlam punch_light stone_break*.4
GrandEruption ground_slam smoke_burst@.1 explosion_big*.7
SnapHit parry*.7 punch_light
FeatherGuard shield_on wing_flap*.7
EmberCrumbs cast_light
HaloDrop holy_light
LongCut slash_heavy
PressureDome shield_on shockwave*.8
CloudKick kick smoke_burst*.5
RubyFlick slash_light
HeavyPalm punch_heavy cast_light@.02*.5
PalmBreak punch_heavy shockwave@.02*.6
SparkCrown shield_on parry*.5
RedSun fire_burst
CrimsonCore dark_burst
SunCore fire_burst holy_light*.4
ShatterField ice_break shield_on@.1*.6
ShardStorm frost_burst wind_blast*.7
EmberBlast explosion_small fire_burst*.6
BloodMoonRing slash_heavy slash_light@.05
RubySparks slash_hit
SilverSparks blade_clash
GoldRush blade_clash*.8 coins_many@.1*.8
Needle stab
RedNeedle stab
VioletNova dark_burst
WindClaws claw_rip
FireGate fire_burst shield_on*.5
TwinOrbit slash_light slash_light@.07
ShadowRain dark_burst arrow_hit@.2*.6 arrow_hit@.4*.6
DustTower ground_slam smoke_burst@.05*.7
PearlDome shield_on
RisingArcs uppercut
InkFlock dark_burst*.8 wing_flap wing_flap@.18*.8
CrossBreaker slash_hit slash_heavy
SlideBreaker shield_break ground_slam*.6
CrownBurst power_up*.7 shockwave*.6
WhiteNova holy_light shockwave*.7
FallingMoon slash_heavy ground_slam@.1*.7
ThinMoon slash_light
BrokenMoon slash_heavy glass_break@.08*.6
SilverMoon slash_heavy
MoonGate slash_heavy portal_open*.4
WideMoon slash_heavy wind_blast*.5
Geyser water_burst
GrandGeyser ground_slam*.8 water_burst@.05
LowGeyser water_burst*.8
StarPoint star_shot
TitanLanding ground_slam explosion_big*.5
RubyArc slash_light
BlueDome shield_on
GroundBreaker ground_slam stone_break@.05
BladeCage sword_draw slash_light@.06
PuffPunch punch_light smoke_burst*.5
TargetLock charge_ready
RedSpark punch_light
FlatCuts slash_light slash_light@.1*.9 slash_light@.2*.8
BladeRain arrow_hit arrow_hit@.08 arrow_hit@.17 slash_heavy*.6
BladeCrown sword_draw shield_on*.7
ScatterShot blaster_big stone_break@.05*.5
EmberDome fire_burst
FrostNova frost_burst
RubyBurst dark_burst*.8 hit_critical
ThrownNeedle bolt_whizz stab@.06
RedDrops slash_hit*.8
SpiralCut slash_heavy slash_light@.09
PopSparks hit_critical
RedCrystals ice_break stone_break*.7
ThunderCloud thunder_strike smoke_burst*.5
PearlShell shield_hit
AmberShell shield_hit
RubyBolt zap
GoldBolt zap
SapphireBolt zap
StormDisc zap wind_blast*.7
FlatDisc slash_light
CrimsonTwinCut slash_light slash_light@.07
CrimsonArc slash_light
CrossMoons slash_heavy slash_heavy@.06*.8
LandingRing land_heavy
DustRing land_heavy*.8
SmokeRing smoke_burst
TinyRing punch_light*.7
LateStar star_shot
FloorSwirl wind_blast*.7
FireBurst fire_burst
EmberBurst fire_burst*.7
DustFans land_heavy
ThornRing claw_rip shockwave*.6
BlackCross dark_burst slash_heavy*.7
SmallRing punch_light*.6
ArcSweep slash_heavy
AscendLevel power_up reward@.1*.6
BlinkDash dash_long teleport_in@.1*.6
CleanHit punch_heavy hit_critical*.6
DangerZone danger_near*.7
DomeGuard shield_on
GlacierBurst frost_burst ice_break@.04 stone_break*.5
KindlyGlow heal
PhaseStep dodge*.8 teleport_in@.2
PierceThrust stab slash_light*.6 shockwave@.02*.5
PowerGather charge_short!
SeekerOrb cast_light
SkySplitter slash_heavy ground_slam@.05 thunder_strike@.07*.5
SpinFinale finisher*.8
SpinGust slash_heavy wind_blast*.8
StarLance beam_fire beam_loop@.6*.8
ThunderFall thunder_strike ground_slam*.5
TwinCrescent slash_light slash_heavy@.11 punch_heavy@.12*.8
WarCry shockwave power_up*.4'''.splitlines())}
def row(name):   # {"slash_heavy", delay, volume, start at its blow}
    out = []
    for w in SOUND.get(name, []):
        w, _, v = w.partition('*'); w, _, t = w.partition('@'); out.append((w.rstrip('!'), float(t or 0), float(v or 1), not w.endswith('!')))
    return [r for r in out if r[2] > 0]
