# Sound cues for Rook 01. Run: python3 episodes/rook01_subway/sound.py
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'shared'))
from audio_kit import Mix, finalize
EP = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(EP, 'timeline.json')))
m = Mix(TL['total']+2.0); SC = {s['id']: s for s in TL['scenes']}
L = lambda s, k: SC[s]['lines'][k]['start']; S0 = lambda s: SC[s]['start']; SE = lambda s: SC[s]['end']; D = lambda s: SE(s)-S0(s)
A=[110,130.81,164.81];F=[87.31,110,130.81];C=[130.81,164.81,196];G=[98,123.47,146.83];Dm=[73.42,87.31,110];E=[82.41,103.83,123.47]
CM=[[261.6,329.6,392],[196,246.9,293.7],[220,261.6,329.6],[174.6,220,261.6]]
for s in TL['scenes']:
    if s['card']: m.card(s['start'])
# cold open: tension
s='cold'; m.add('MUS',S0(s),m.drone(D(s),49,0.07)); m.add('MUS',S0(s)+1,m.shimmer(D(s)-1,0.02)); m.pulse(L(s,1),L(s,5)-L(s,1),72,0.28)
m.buzz(S0(s),D(s)-3,0.012); m.sting(L(s,3),0.35)
for k in range(10): m.click(L(s,4)+k*0.62,0.12)
m.rewind(L(s,5)+2.2)
s='train'; m.progression(S0(s)+2,L(s,3)-S0(s)-2,[A,F,C,G],2.2,0.055,2,0.11); m.rumble(S0(s)+2,L(s,3)-S0(s)-1.5,0.05); m.chime(L(s,3)+0.6)
m.add('MUS',L(s,3),m.drone(SE(s)-L(s,3)+1,55,0.05))
s='platform'; m.add('MUS',S0(s),m.drone(D(s),55,0.06)); m.steps(L(s,0)+0.2,3.0); m.buzz(S0(s),L(s,4)-S0(s)+0.9,0.012)
m.rumble(L(s,3),4,0.07,38); m.clunk(L(s,4)+0.9); m.click(L(s,4)+1.6); m.sting(L(s,4)+0.9,0.35)
s='night1'; m.add('MUS',S0(s),m.drone(D(s),46,0.06))
t=S0(s)+0.8
while t<SE(s): m.drip(t,0.1); t+=2.2
s='hall'; m.add('MUS',S0(s),m.drone(D(s),49,0.06)); m.rain(S0(s)+2,D(s)-2,0.015); m.steps(L(s,0)+0.3,3.0)
m.pulse(L(s,1),L(s,4)-L(s,1),56,0.18); m.heartbeat(L(s,4),L(s,5)-L(s,4),0.2)
m.add('MUS',L(s,5)+3.5,m.piano(220,3,0.22)); m.add('MUS',L(s,5)+4.2,m.piano(261.6,3,0.18))
s='kiosk'; m.progression(S0(s)+2,D(s)-2,[Dm,F,C,A],2.0,0.045,2,0.1); m.steps(L(s,0)+0.3,3.0); m.steps(L(s,2)+0.2,2.2)
for r,n in enumerate([6,4,3]):
    for k in range(n): m.add('SFX',L(s,1)+1.8+r*1.0+k*0.1,m.piano(880+r*220,0.4,1),0.05)
for k in range(24): m.add('SFX',L(s,2)+2.4+k*0.06,m.piano(1046,0.25,1),0.03)
s='camp'; m.progression(S0(s)+2,D(s)-2,[A,F,C,E],2.4,0.045,2,0.1); m.steps(L(s,0)+0.2,3.0); m.creak(S0(s)+2.2,0.08)
t=S0(s)+2
while t<SE(s): m.drip(t,0.1); t+=1.6
s='routine'; m.progression(S0(s)+2,D(s)-2,[A,F,C,G],2.0,0.045,2,0.1); m.scratch(L(s,1)+0.2,4,0.05); m.steps(L(s,2)+0.2,2.8)
for k in range(3): m.add('SFX',L(s,3)+k*1.2,m.thump(60,0.4,0.25))
s='cat'; m.add('MUS',S0(s),m.drone(L(s,3)-S0(s)+1,49,0.06))
for k in range(10): m.clunk(L(s,0)+0.2+k*0.22,0.08)
m.heartbeat(L(s,1),L(s,3)-L(s,1),0.28); m.steps(L(s,1)+0.4,2.2,0.36,0.18); m.sting(L(s,2),0.25); m.meow(L(s,3)+1.4); m.meow(L(s,4)+0.4,0.16)
m.progression(L(s,3)+0.5,SE(s)-L(s,3)-0.5,[C,G,A,F],2.4,0.05,2,0.12); m.purr(L(s,5),SE(s)-L(s,5))
s='friends'; m.progression(S0(s)+2,D(s)-2,[C,G,A,F],2.2,0.05,2,0.12); m.meow(L(s,0)+3.6,0.15); m.purr(L(s,2),SE(s)-L(s,2))
s='dark'; m.add('MUS',S0(s),m.drone(D(s),46,0.06)); m.buzz(L(s,0),2.2,0.03); m.clunk(L(s,0)+2.2); m.click(L(s,1)+0.2); m.click(L(s,3)+0.1)
for k in range(3): m.add('MUS',L(s,2)+k*2.4,m.piano([220,196,174.6][k],3,0.16))
m.rumble(L(s,4),5,0.05,35)
s='away'; m.add('MUS',S0(s),m.drone(D(s),52,0.06)); m.add('MUS',L(s,1),m.shimmer(SE(s)-L(s,1),0.015))
for k in range(3): m.add('SFX',L(s,3)+k*1.07,m.thump(60,0.4,0.2))
s='notes'; m.add('MUS',S0(s),m.drone(D(s),49,0.07)); m.add('MUS',L(s,1),m.shimmer(L(s,5)-L(s,1),0.02)); m.steps(L(s,0)+0.2,3.8)
m.sting(L(s,3),0.25); m.sting(L(s,4)+0.2,0.45)
s='search'; m.add('MUS',S0(s),m.drone(D(s),55,0.06)); m.pulse(L(s,1),L(s,2)-L(s,1),66,0.18,False); m.steps(L(s,1),L(s,2)-L(s,1)); m.steps(L(s,2)+0.1,2.3); m.sting(L(s,2)+2.4,0.3); m.steps(L(s,3)+0.3,4.2,0.42,0.16)
s='flood'; m.rumble(S0(s)+2,L(s,2)-S0(s)-2,0.08,36); m.rain(S0(s)+2,L(s,2)-S0(s)-2,0.02); m.add('MUS',S0(s),m.drone(D(s),55,0.06))
m.pulse(L(s,1),L(s,4)-L(s,1),96,0.22,False); m.water(L(s,1),L(s,4)-L(s,1)+1,0.025); m.steps(L(s,2)+0.3,1.9,0.3,0.18)
m.add('MUS',L(s,4)+2.4,m.piano(220,3,0.22))
s='hunger'; m.add('MUS',S0(s),m.drone(D(s),46,0.06))
for k in range(4): m.add('MUS',S0(s)+2.5+k*4.5,m.piano([220,207.7,196,174.6][k],4,0.14))
for k in range(3): m.add('SFX',L(s,3)+k*1.13,m.thump(60,0.4,0.22))
m.heartbeat(L(s,4),SE(s)-L(s,4),0.22)
s='lights'; m.add('MUS',S0(s),m.drone(D(s),46,0.07)); m.add('MUS',L(s,1),m.shimmer(SE(s)-L(s,1),0.025))
for k in range(18): m.click(L(s,1)+k/4,0.12)
for k in range(10): m.add('SFX',L(s,2)+0.8+k*0.11,m.thump(220,0.06,0.04))
m.heartbeat(L(s,3),L(s,5)-L(s,3),0.25); m.sting(L(s,5),0.35); m.steps(L(s,5),3.2,0.25,0.2)
s='door'; m.add('MUS',S0(s),m.drone(D(s),49,0.06)); m.steps(L(s,0)+0.3,4.7); m.steps(L(s,1)+0.1,2.1); m.creak(L(s,2)); m.meow(L(s,2)+1.2,0.15); m.steps(L(s,2)+0.2,1.8)
m.progression(L(s,2)+0.5,SE(s)-L(s,2),[C,G],2.4,0.045,2,0.11)
s='shaft'; m.add('MUS',S0(s),m.drone(D(s),55,0.06)); m.pulse(L(s,1),L(s,5)-L(s,1),80,0.18,False)
for k in (1,4):
    t=L(s,k)+0.333
    while t<SC[s]['lines'][k]['start']+SC[s]['lines'][k]['dur']: m.clang(t,0.18); t+=1.333
m.clang(L(s,5)+0.3,0.22); m.creak(L(s,5)+1.0,0.15); m.add('MUS',L(s,5)+1.2,m.shimmer(SE(s)-L(s,5),0.04))
s='outside'; t=L(s,0)+0.333
while t<L(s,0)+2.2: m.clang(t,0.18); t+=1.333
m.whoosh(L(s,0)+2.2,0.25,1.2); m.progression(L(s,1),SE(s)-L(s,1),CM,2.0,0.055,1,0.16); m.scratch(L(s,2)+0.2,4,0.05)
t=L(s,1)+1
while t<SE(s): m.chirp(t,0.035); m.chirp(t+0.15,0.025); t+=1.3
m.steps(L(s,4)+2.5,3.5,0.36,0.18)
s='tease'; m.add('MUS',S0(s),m.drone(D(s)+2,46,0.07)); m.sting(L(s,1)+0.4,0.4); m.scratch(L(s,1)+0.4,5,0.07)
for k,f in enumerate([261.6,329.6,392,523.3]): m.add('MUS',L(s,2)+k*0.18,m.piano(f,2.5,0.2))
fixes=finalize(m,os.path.join(EP,'narration.wav'),os.path.join(EP,'mix.wav'))
import numpy as np;print('auto-fixed windows:',len(fixes),'median dB',np.median([d for _,d in fixes]) if fixes else 0); scen=lambda t:next((x['id'] for x in TL['scenes'] if x['start']<=t<x['end']),'end')
from collections import Counter; print(Counter(scen(t) for t,_ in fixes).most_common())
