# Sound cues for Rook 02 (frozen mall). Run: python3 episodes/rook02_mall/sound.py
# Rules: voice is king. Music ~18-20 dB under it, SFX >= 6 dB under it, wind/heli/engine are quiet BED sounds.
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'shared'))
from audio_kit import Mix, finalize
EP = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(EP, 'timeline.json')))
m = Mix(TL['total']+2.0); SC = {s['id']: s for s in TL['scenes']}
L = lambda s, k: SC[s]['lines'][k]['start']; S0 = lambda s: SC[s]['start']; SE = lambda s: SC[s]['end']; D = lambda s: SE(s)-S0(s)
LD = lambda s, k: SC[s]['lines'][k]['dur']
A=[110,130.81,164.81];F=[87.31,110,130.81];C=[130.81,164.81,196];G=[98,123.47,146.83];Dm=[73.42,87.31,110];E=[82.41,103.83,123.47];Em=[82.41,98,123.47]
CM=[[261.6,329.6,392],[196,246.9,293.7],[220,261.6,329.6],[174.6,220,261.6]]
for s in TL['scenes']:
    if s['card']: m.card(s['start'])
# a soft "ding" when each SURVIVAL TIP card slides in
for s in TL['scenes']:
    for li, _ in s.get('tips', []):
        t0 = s['lines'][li]['start']+0.3; m.add('SFX', t0, m.piano(1318.5, 1.2, 1), 0.035); m.add('SFX', t0+0.12, m.piano(1760, 1.2, 1), 0.03)
s='cold'; m.add('MUS',S0(s),m.drone(D(s),49,0.07)); m.add('MUS',S0(s)+1,m.shimmer(D(s)-1,0.02)); m.wind(S0(s)+2,D(s)-2,0.012)
m.crack(L(s,1)+3.0); m.crack(L(s,1)+5.0,0.1); m.pulse(L(s,2),L(s,4)-L(s,2),76,0.24); m.sting(L(s,2),0.3)
for k in range(9): m.click(L(s,3)+k*0.4,0.1)
m.rewind(L(s,4)+2.4)
s='arrival'; m.wind(S0(s)+2,L(s,2)-S0(s)-2,0.03); m.add('MUS',S0(s)+2,m.drone(L(s,2)-S0(s)-2,55,0.05)); m.steps(L(s,0)+0.2,5.8,0.42,0.14); m.steps(L(s,1),5.4,0.3,0.16)
m.buzz(L(s,2),1.9,0.015); m.clunk(L(s,2)+1.8,0.25); m.add('SFX',L(s,2)+2.3,m.thump(42,1.0,0.4)); m.sting(L(s,2)+2.3,0.3)
m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3),46,0.06)); m.meow(L(s,3)+3.5,0.12)
s='night1'; m.add('MUS',S0(s),m.drone(D(s),46,0.06)); m.wind(S0(s),D(s),0.01); m.steps(L(s,2)+0.1,2.5,0.36,0.14)
for k in range(3): m.add('SFX',L(s,2)+2.9+k*0.9,m.thump(90,0.25,0.12))
m.add('MUS',L(s,3),m.piano(261.6,3,0.12)); m.add('MUS',L(s,3)+0.6,m.piano(329.6,3,0.1)); m.purr(L(s,3)+0.5,SE(s)-L(s,3)-0.5,0.04)
s='exits'; m.progression(S0(s)+2,D(s)-2,[Am:=A,F,C,E],2.2,0.04,2,0.09)
for k in range(3): m.add('SFX',L(s,0)+k*LD(s,0)/3+0.4,m.thump(55,0.5,0.25))
for k in (1,3):
    t=L(s,k)+0.2; step=0.7 if k==1 else 2.1
    while t<L(s,k)+LD(s,k): m.scratch(t,1,0.06); t+=step
m.heartbeat(L(s,2),LD(s,2),0.14)
s='food'; m.progression(S0(s)+2,D(s)-2,[C,G,A,F],2.4,0.045,2,0.1); m.steps(L(s,0)+0.2,3.2,0.36,0.14); m.creak(L(s,1)+0.1,0.08)
for k in range(12): m.add('SFX',L(s,1)+0.8+k*0.1,m.piano(1046,0.25,1),0.025)
m.drip(L(s,2)+1.2,0.06); m.add('MUS',L(s,4)+1.2,m.piano(392,1.2,0.1)); m.add('MUS',L(s,4)+1.5,m.piano(311,1.6,0.1))
s='water'; m.wind(S0(s),D(s),0.012); m.progression(S0(s)+2,D(s)-2,[F,C,G,A],2.4,0.045,2,0.1)
for k in range(5): m.clang(L(s,0)+0.3+k*0.4,0.05)
m.steps(L(s,0)+2.4,3.2,0.36,0.12); m.chime(L(s,3)+0.3,0.08)
s='camp'; m.progression(S0(s)+2,D(s)-2,[A,F,C,G],2.4,0.045,2,0.1); m.whoosh(L(s,1)+3.5,0.06); m.whoosh(L(s,1)+4.6,0.06); m.meow(L(s,3)+2.6,0.12)
s='heater'; m.progression(S0(s)+2,L(s,1)+3.6-S0(s)-2,[C,G,A,F],2.2,0.045,2,0.1); m.steps(L(s,0)+0.2,2.6,0.36,0.13)
m.click(L(s,1)+3.4,0.12); m.add('MUS',L(s,1)+3.6,m.drone(L(s,3)-L(s,1)-3.6,49,0.06)); m.sting(L(s,2)+0.4,0.2); m.steps(L(s,3)+0.1,3.1,0.36,0.13)
s='routine'; m.progression(S0(s)+2,D(s)-2,[C,G,A,F],2.0,0.05,2,0.11); m.steps(L(s,1)+0.1,LD(s,1),0.36,0.1); m.scratch(L(s,2)+0.2,4,0.05)
for k in range(8): m.add('MUS',L(s,3)+k*0.35,m.piano([523.3,659.3,784,659.3][k%4],0.5,0.08))
s='signal'; m.wind(S0(s),D(s),0.014); m.add('MUS',S0(s),m.drone(D(s),55,0.05)); m.steps(L(s,0)+0.4,6.2,0.4,0.12)
for g in range(2):
    for k in range(3): m.whistle(L(s,1)+g*1.3+k*0.43)
s='candles'; m.add('MUS',S0(s),m.drone(D(s),46,0.07)); m.add('MUS',L(s,0)+3.2,m.shimmer(SE(s)-L(s,0)-3.2,0.02)); m.sting(L(s,1),0.25)
m.pulse(L(s,2),LD(s,2),88,0.18,False); m.steps(L(s,2)+0.3,5.6,0.34,0.14); m.heartbeat(L(s,3),LD(s,3),0.16); m.sting(L(s,5),0.35); m.scratch(L(s,5)+0.6,6,0.05)
s='saving'; m.add('MUS',S0(s),m.drone(D(s),52,0.05)); m.scratch(L(s,0)+0.2,3,0.05); m.progression(L(s,1),L(s,3)-L(s,1),[Am,F,C,E],2.4,0.04,2,0.08)
m.add('MUS',L(s,4),m.piano(220,3,0.12)); m.add('MUS',L(s,4)+1,m.piano(261.6,3,0.1))
s='injury'; m.wind(S0(s),L(s,3)-S0(s),0.012); m.steps(L(s,0)+0.2,3.2,0.36,0.12); m.add('SFX',L(s,0)+3.8,m.thump(50,0.6,0.35)); m.crack(L(s,0)+3.8,0.1)
m.heartbeat(L(s,1),LD(s,1)+LD(s,2),0.15); m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3),46,0.05)); m.purr(L(s,3)+1,SE(s)-L(s,3)-1,0.035)
s='countdown'; m.add('MUS',S0(s),m.drone(D(s),46,0.06)); m.wind(S0(s),D(s),0.012)
for k in range(3): m.add('SFX',L(s,0)+k*1.3,m.thump(60,0.4,0.18))
m.click(L(s,2)+2.4,0.12)
for k in range(3): m.add('MUS',L(s,3)+k*1.9,m.piano([196,174.6,164.8][k],3,0.12))
s='roof'; m.add('MUS',S0(s),m.drone(L(s,1)-S0(s),49,0.07)); m.crack(L(s,0)+1.0); m.crack(L(s,0)+2.6); m.shatter(L(s,1)+0.1,0.14); m.rumble(L(s,1),3,0.06,38)
m.pulse(L(s,2),L(s,4)-L(s,2),100,0.2,False); m.steps(L(s,2),2.6,0.28,0.15); m.wind(L(s,3),LD(s,3),0.035); m.steps(L(s,3)+0.2,9,0.34,0.12)
m.add('MUS',L(s,4),m.drone(SE(s)-L(s,4),46,0.05))
s='hypo'; m.add('MUS',S0(s),m.drone(D(s),44,0.06))
for k in range(int(LD(s,0)/0.12)): m.click(L(s,0)+k*0.12,0.03)
m.heartbeat(L(s,1),LD(s,1)+LD(s,2),0.18); m.progression(L(s,3),SE(s)-L(s,3),[C,G,A,F],2.4,0.045,1,0.12); m.purr(L(s,3),SE(s)-L(s,3),0.045)
s='deadline'; m.add('SFX',L(s,0)+0.8,m.thump(36,2.0,0.45)); m.rumble(L(s,0)+0.8,3,0.06,34); m.wind(S0(s),D(s),0.012)
m.add('MUS',L(s,1),m.drone(SE(s)-L(s,1),46,0.06)); m.sting(L(s,3)+4.5,0.25)
s='mirror'; m.wind(S0(s),D(s),0.012); m.add('MUS',S0(s),m.drone(L(s,1)-S0(s),55,0.05))
for k in range(5): m.clang(L(s,0)+0.3+k*0.4,0.05)
m.heli(L(s,1),SE(s)-L(s,1)+8,0.025)
for k in range(8): m.add('SFX',L(s,2)+0.3+k*0.66,m.piano(2093,0.3,1),0.03)
m.progression(L(s,3),SE(s)-L(s,3)+2,CM,2.0,0.05,1,0.14)
s='drop'; m.heli(S0(s),L(s,1)+2-S0(s),0.03); m.whoosh(L(s,0)+3.8,0.08); m.add('SFX',L(s,0)+4.6,m.thump(70,0.4,0.25))
for k in range(6): m.add('SFX',L(s,1)+0.4+k*0.12,m.piano(1046,0.3,1),0.03)
m.radio(L(s,2),LD(s,2),0.02); m.progression(L(s,3),SE(s)-L(s,3),CM,2.0,0.05,1,0.14); m.meow(L(s,3)+1.4,0.12)
s='wait'; m.progression(S0(s)+2,L(s,1)-S0(s)-2,[C,G,A,F],2.2,0.045,2,0.1); m.add('MUS',L(s,1),m.drone(SE(s)-L(s,1),46,0.06)); m.steps(L(s,1)+3.4,1.8,0.36,0.1); m.sting(L(s,2)+0.6,0.2)
s='rescue'; m.engine(S0(s)+0.3,L(s,1)-S0(s),0.05); m.add('SFX',L(s,0)+2.5,m.thump(45,1.2,0.3)); m.steps(L(s,0)+0.4,3,0.32,0.13)
m.progression(L(s,1),L(s,3)-L(s,1),CM,2.0,0.055,1,0.15); m.steps(L(s,2)+0.2,4,0.34,0.12); m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3),49,0.06)); m.sting(L(s,4),0.3); m.scratch(L(s,4)+0.4,6,0.05)
s='tease'; m.progression(S0(s),D(s)+2,CM,2.0,0.055,1,0.15); m.steps(L(s,0)+0.2,5.4,0.4,0.1)
t=S0(s)+1
while t<SE(s): m.chirp(t,0.025); t+=1.7
for k in range(7): m.add('SFX',L(s,1)+0.2+k*LD(s,1)/7.5,m.piano(1318.5,0.6,1),0.03)
m.MUS*=0.55; m.SFX*=0.8  # quieter at the source (guard should rarely act)
fixes=finalize(m,os.path.join(EP,'narration.wav'),os.path.join(EP,'mix.wav'),limit_db=-9.0)
import numpy as np;print('auto-fixed windows:',len(fixes),'median dB',np.median([d for _,d in fixes]) if fixes else 0); scen=lambda t:next((x['id'] for x in TL['scenes'] if x['start']<=t<x['end']),'end')
from collections import Counter; print(Counter(scen(t) for t,_ in fixes).most_common())
