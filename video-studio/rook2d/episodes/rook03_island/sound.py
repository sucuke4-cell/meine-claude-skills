# Sound cues for Rook 03 (lighthouse island). Run: python3 episodes/rook03_island/sound.py
# Rules: voice is king. Music ~18-20 dB under it, SFX >= 6 dB under it, surf/wind/rain/engine are quiet BED sounds.
# Thunder is synced to the visual lightning flashes (same hash as scenes.js lightning(lt, seed)).
import json, sys, os, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'shared'))
from audio_kit import Mix, finalize
EP = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(EP, 'timeline.json')))
m = Mix(TL['total']+2.0); SC = {s['id']: s for s in TL['scenes']}  # v2 (remake): cues follow the v2 script lines
L = lambda s, k: SC[s]['lines'][k]['start']; S0 = lambda s: SC[s]['start']; SE = lambda s: SC[s]['end']; D = lambda s: SE(s)-S0(s)
LD = lambda s, k: SC[s]['lines'][k]['dur']
A=[110,130.81,164.81];F=[87.31,110,130.81];C=[130.81,164.81,196];G=[98,123.47,146.83];E=[82.41,103.83,123.47];Dm=[73.42,87.31,110]
CM=[[261.6,329.6,392],[196,246.9,293.7],[220,261.6,329.6],[174.6,220,261.6]]
def jhash(n): s = math.sin(n*127.1+311.7)*43758.5453; return s-math.floor(s)
def thunder_for(scene, seed, v=0.08, upto=None):
    """thunder right after every visual lightning flash of this scene (scenes.js: hash(floor(lt*3)+seed) > 0.94)"""
    end = upto if upto is not None else D(scene)
    for b in range(int(end*3)):
        if jhash(b+seed) > 0.94: m.thunder(S0(scene)+b/3+0.25, v)
for s in TL['scenes']:
    if s['card']: m.card(s['start'])
for s in TL['scenes']:   # soft "ding" when each SURVIVAL TIP card slides in
    for li, _ in s.get('tips', []):
        t0 = s['lines'][li]['start']+0.3; m.add('SFX', t0, m.piano(1318.5, 1.2, 1), 0.035); m.add('SFX', t0+0.12, m.piano(1760, 1.2, 1), 0.03)

s='cold'; m.add('MUS',S0(s),m.drone(D(s),49,0.07)); m.rain(S0(s),D(s),0.016); m.wind(S0(s),D(s),0.016); thunder_for(s,2)
m.add('SFX',L(s,1)+3.2,m.thump(40,1.6,0.3)); m.rumble(L(s,1)+3.2,2.5,0.05,36)          # the roar from the sea
m.splash(L(s,2)+0.3,0.14); m.add('SFX',L(s,2)+0.3,m.thump(45,1.0,0.35)); m.water(L(s,2)+0.5,LD(s,2)+LD(s,3),0.035); m.sting(L(s,2),0.3)
m.pulse(L(s,3),LD(s,3),80,0.22)
for k in range(9): m.click(L(s,3)+k*0.4,0.1)
m.rewind(L(s,4)+2.4)
s='wreck'; m.surf(S0(s),D(s),0.02,5); m.wind(S0(s),D(s),0.014); m.engine(S0(s)+1,L(s,1)+1.2-S0(s)-1,0.04); m.cough(L(s,1)+0.2,3,0.12); thunder_for(s,7,0.06)
m.splash(L(s,1)+2.6,0.16); m.add('MUS',L(s,1)+2.6,m.drone(SE(s)-L(s,1)-2.6,46,0.06)); m.heartbeat(L(s,2),LD(s,2),0.15)
m.add('MUS',L(s,3)+1.0,m.piano(220,3,0.1)); m.add('MUS',L(s,3)+1.8,m.piano(261.6,3,0.08))
for k in range(int(LD(s,4)/0.9)): m.splash(L(s,4)+0.4+k*0.9,0.035,0.5)
s='shore'; m.surf(S0(s),D(s),0.022); m.wind(S0(s),D(s),0.01); m.add('MUS',S0(s),m.drone(D(s),46,0.05))
m.steps(L(s,0)+0.3,2.4,0.5,0.1); m.meow(L(s,0)+3.4,0.12); m.add('MUS',L(s,1)+3.5,m.shimmer(2.5,0.015))
m.creak(L(s,2)+0.3,0.08); m.whoosh(L(s,2)+5.0,0.04,1.0)
for k,x in enumerate([1.2,2.8,4.0,5.6,7.0,8.4]): m.click(L(s,3)+x,0.06)        # items laid out one by one
m.sting(L(s,4)+0.2,0.2)
s='water'; m.surf(S0(s),D(s),0.016); m.progression(S0(s)+2,D(s)-2,[A,F,C,G],2.4,0.045,2,0.1); m.gull(L(s,0)+1,0.025); m.gull(L(s,3)+3,0.02)
for k in range(4): m.clang(L(s,3)+2.0+k*0.5,0.04)
m.rain(L(s,4),LD(s,4),0.02)
for k in range(6): m.drip(L(s,4)+2+k*0.5,0.05)
m.meow(L(s,5)+2.4,0.1)
s='fire'; m.surf(S0(s),D(s),0.012); m.gull(S0(s)+1,0.02); m.progression(S0(s)+2,D(s)-2,[A,F,C,G],2.4,0.04,2,0.09)
for k in range(4): m.click(L(s,1)+0.8+k*0.5,0.06)                                  # lighter wheel: no spark
m.click(L(s,1)+6.4,0.12); m.add('SFX',L(s,1)+6.45,m.piano(2093,0.3,1),0.03)          # ...then it sparks
m.scratch(L(s,3)+1.0,6,0.03); m.scratch(L(s,3)+11.5,5,0.045)                          # pulling rope apart, knife splitting
m.add('SFX',L(s,3)+12.0,m.thump(90,0.3,0.12))
m.click(L(s,4)+7.0,0.12); m.crackle(L(s,4)+7.4,SE(s)-L(s,4)-7.4,0.035,5)            # lit from below -> fire to scene end
m.boil(L(s,5)+2.0,LD(s,5)+1.0,0.035); m.meow(L(s,6)+2.6,0.11)
s='food'; m.surf(S0(s),D(s),0.014); m.add('MUS',S0(s),m.drone(L(s,2)-S0(s),46,0.05))
for k in range(4): m.clang(L(s,0)+3.0+k*0.35,0.035)
m.add('SFX',L(s,1)+2.2,m.noise(int(0.8*48000),0.3)*np.exp(-np.linspace(0,5,int(0.8*48000))),0.02)   # the hiss
m.sting(L(s,1)+5.5,0.15); m.clunk(L(s,1)+LD(s,1)-1.4,0.12)                           # into the bin
m.progression(L(s,2),SE(s)-L(s,2),[C,G,A,F],2.4,0.045,2,0.1); m.water(L(s,2)+2,4,0.02)
for k in range(5): m.click(L(s,2)+5+k*0.6,0.05)                                        # picking mussels
m.splash(L(s,3)+9.5,0.05,0.5); m.scratch(L(s,4)+1.0,4,0.025)
m.splash(L(s,4)+5.0,0.07,0.5); m.crackle(L(s,4)+5.3,SE(s)-L(s,4)-5.3,0.03,4); m.meow(L(s,5)+1.0,0.1)
s='sun'; m.surf(S0(s),D(s),0.016); m.gull(L(s,0)+1.5,0.025); m.progression(S0(s)+2,L(s,2)-S0(s)-2,[C,G,A,F],2.4,0.045,2,0.1); m.steps(L(s,0)+0.3,3,0.42,0.1)
m.add('MUS',L(s,2),m.drone(LD(s,2)+LD(s,3),46,0.06)); m.heartbeat(L(s,2)+1,LD(s,2)-1,0.14)
m.progression(L(s,4),SE(s)-L(s,4),[F,C,G,A],2.4,0.045,2,0.1)
s='routine'; m.surf(S0(s),D(s),0.012); m.progression(S0(s)+2,D(s)-2,[C,G,A,F],2.0,0.05,2,0.11); m.clang(L(s,0)+2,0.04); m.scratch(L(s,2)+0.6,4,0.05)
for k in range(8): m.add('MUS',L(s,3)+k*0.35,m.piano([523.3,659.3,784,659.3][k%4],0.5,0.08))
m.splash(L(s,4)+1.2,0.05,0.6); m.steps(L(s,4)+1.4,1.2,0.18,0.08); m.splash(L(s,4)+4.2,0.05,0.6); m.steps(L(s,4)+4.4,1.2,0.18,0.08)
s='signal'; m.surf(S0(s),D(s),0.016); m.gull(L(s,0)+0.5,0.02); m.add('MUS',S0(s),m.drone(D(s),55,0.05)); m.horn(L(s,0)+1.2,2.6,0.04,82)
m.crackle(L(s,1)+1.2,SE(s)-L(s,1)-1.2,0.03,4); m.whoosh(L(s,1)+2.6,0.05,1.4); m.sting(L(s,3)+2.2,0.18)
s='lamp'; m.add('MUS',S0(s),m.drone(D(s),46,0.07)); m.clunk(L(s,0)+2.4,0.22); m.buzz(L(s,0)+2.4,2.0,0.012); m.add('MUS',L(s,1),m.shimmer(LD(s,1),0.02)); m.sting(L(s,1)+0.5,0.25)
m.steps(L(s,2)+0.2,LD(s,2),0.3,0.12); m.heartbeat(L(s,2)+1.5,LD(s,2)-1.5,0.13); m.sting(L(s,3)+2.4,0.3); m.scratch(L(s,4)+0.3,7,0.05); m.pulse(L(s,5),LD(s,5),70,0.16,False)
s='cut'; m.surf(S0(s),D(s),0.016); m.progression(S0(s)+2,L(s,1)-S0(s)-2,[A,F,C,G],2.4,0.04,2,0.09)
m.add('SFX',L(s,1)+1.6,m.thump(55,0.5,0.3)); m.splash(L(s,1)+1.6,0.05,0.5); m.heartbeat(L(s,1)+2,LD(s,1)+LD(s,2)-2,0.13)
m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3),46,0.05)); m.drip(L(s,3)+0.8,0.05); m.drip(L(s,3)+1.3,0.05); m.purr(L(s,4)+0.5,SE(s)-L(s,4)-0.5,0.035); m.meow(L(s,4)+2.2,0.1)
s='tide'; m.surf(S0(s),D(s),0.02,4.5); m.gull(L(s,0)+2,0.02); m.progression(S0(s)+2,L(s,1)-S0(s)-2,[C,G,A,F],2.4,0.045,2,0.1); m.steps(L(s,0)+3,4,0.5,0.08)
m.water(L(s,1)+1,LD(s,1)+LD(s,2)+LD(s,3),0.03); m.pulse(L(s,1)+0.5,L(s,4)-L(s,1)-0.5,100,0.2,False)
for k in range(int(LD(s,3)/0.32)): m.splash(L(s,3)+k*0.32,0.04,0.4)
m.progression(L(s,4),SE(s)-L(s,4),[F,C,G,A],2.4,0.045,2,0.1)
s='countdown'; m.add('MUS',S0(s),m.drone(D(s),46,0.06)); m.rain(S0(s),D(s),0.016); m.wind(S0(s),D(s),0.014); thunder_for(s,11,0.07)
for k in range(3): m.add('SFX',L(s,0)+3+k*1.3,m.thump(60,0.4,0.15))
m.buzz(L(s,1)+1.5,1.6,0.01)
for k in range(3): m.add('MUS',L(s,2)+k*1.9,m.piano([196,174.6,164.8][k],3,0.12))
s='flood'; m.add('MUS',S0(s),m.drone(D(s),44,0.07)); m.rain(S0(s),D(s),0.016); thunder_for(s,13,0.08)
m.splash(L(s,0)+1.8,0.16); m.add('SFX',L(s,0)+1.8,m.thump(42,1.0,0.35)); m.water(L(s,0)+2,L(s,3)-L(s,0)-2,0.04); m.pulse(L(s,1),L(s,3)-L(s,1),104,0.2,False)
m.steps(L(s,2)+0.4,LD(s,2)-0.4,0.26,0.14); m.wind(L(s,4),LD(s,4),0.02); m.surf(L(s,4),LD(s,4)+1,0.02,4)
s='deadline'; m.surf(S0(s),D(s),0.012); m.add('MUS',S0(s),m.drone(D(s),49,0.055)); m.clunk(L(s,0)+2.7,0.2); m.add('MUS',L(s,0)+2.8,m.shimmer(LD(s,0),0.02))
m.add('MUS',L(s,2),m.piano(196,3,0.1)); m.add('MUS',L(s,2)+1.2,m.piano(174.6,3,0.08)); m.sting(L(s,3)+0.3,0.22)
s='radio'; m.gull(S0(s)+1,0.02); m.surf(S0(s),D(s),0.01)
for k in range(6): m.click(L(s,0)+2.5+k*0.15+(k%2)*0.05,0.08)
m.radio(L(s,1),LD(s,1)+LD(s,2),0.022); m.progression(L(s,2)+1,SE(s)-L(s,2)-1,CM,2.2,0.045,1,0.12); m.purr(L(s,3)+1,SE(s)-L(s,3)-1,0.04)
s='wait'; m.surf(S0(s),D(s),0.012); m.progression(S0(s)+2,L(s,1)-S0(s)-2,[C,G,A,F],2.2,0.045,2,0.1); m.add('MUS',L(s,1),m.drone(SE(s)-L(s,1),46,0.06))
u=0.32; seq=[1,1,1,1,1,3,3,1,3,1,3,3,1,1,1,1,1,7]; on=[]; tt=0                       # same SOS timing as scenes.js sosOn()
for i,v in enumerate(seq):
    if i%2==0: on.append(tt)
    tt+=v*u
for rep in range(int(LD(s,0)/tt)+1):
    for a_ in on:
        if rep*tt+a_<LD(s,0): m.click(L(s,0)+rep*tt+a_,0.05)                       # switch click per flash
m.steps(L(s,2)+0.2,2.0,0.36,0.1); m.sting(L(s,2)+LD(s,2)*0.55,0.18)
s='rescue'; m.surf(S0(s),D(s),0.014); m.horn(L(s,0)+1.0,2.4,0.08); m.engine(L(s,0)+2,L(s,2)-L(s,0)-2,0.035); m.gull(L(s,0)+4,0.02)
m.progression(L(s,1),L(s,2)-L(s,1),CM,2.0,0.055,1,0.15); m.meow(L(s,1)+3,0.1); m.steps(L(s,2)+0.2,LD(s,2),0.3,0.12)
m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3),49,0.06)); m.sting(L(s,3)+0.5,0.2); m.scratch(L(s,4)+0.4,7,0.05)
s='tease'; m.surf(S0(s),D(s)+2,0.014); m.progression(S0(s),D(s)+2,CM,2.0,0.055,1,0.15); m.engine(S0(s),3,0.025)
t=S0(s)+1.5
while t<SE(s): m.gull(t,0.015); t+=5.5
for k in range(6): m.add('SFX',L(s,1)+0.2+k*LD(s,1)/6.5,m.piano(1318.5,0.6,1),0.03)
m.MUS*=0.5; m.SFX*=0.7; m.BED*=0.75  # quieter at the source (guard should rarely act)
fixes=finalize(m,os.path.join(EP,'narration.wav'),os.path.join(EP,'mix.wav'),limit_db=-9.0)
import numpy as np;print('auto-fixed windows:',len(fixes),'median dB',np.median([d for _,d in fixes]) if fixes else 0); scen=lambda t:next((x['id'] for x in TL['scenes'] if x['start']<=t<x['end']),'end')
from collections import Counter; print(Counter(scen(t) for t,_ in fixes).most_common())
