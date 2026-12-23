"""Example for kit/studio (by ChatGPT, smoother outline added). Open neck, hollow interior, two arched handles and spiral flutes."""
from formen import *
from math import pi
jade=material('Pfauenblau','087578',.25,.25)
brass=material('Messing','d6963e',.78,.23)
night=material('Dunkle Glasur','11313f',.36,.24)
profile=[(.12,.52,0),(.18,.51,0),(.31,.53,.012),(.62,.71,.036),(.98,.85,.042),
         (1.24,.86,.04),(1.48,.76,.033),(1.72,.54,.016),(1.87,.31,0),(2.09,.27,0),
         (2.31,.32,0),(2.38,.43,0),(2.45,.44,0),(2.45,.36,0),(2.34,.26,0),(2.09,.2,0),
         (1.81,.26,0),(1.62,.52,0),(1.21,.74,0),(.94,.73,0),(.53,.53,0),(.25,.39,0)]
rows=[]
for z,r,depth in smooth(profile):
    row=[]
    for j in range(144):
        a=tau*j/144
        d=r+depth*cos(18*a-4*z)
        row.append((d*cos(a),d*sin(a),z))
    rows.append(row)
loft('Keramik mit Innenwand',rows,jade,smooth=True)
turn('Fuß',[(0,.55),(.035,.59),(.1,.59),(.17,.5),(.2,.48)],night,bevel=.012)
for z,r,h in [(.065,.60,.024),(.185,.523,.018),(1.885,.318,.022),(2.062,.282,.013),(2.445,.455,.027)]:
    turn('Reif',[(z-h,r-.026),(z-h*.48,r),(z+h*.48,r),(z+h,r-.026),(z+h,r-.065),(z-h,r-.065)],brass,closed=True,bevel=.002)
for s in [-1,1]:
    def arc(t):
        u=1-t
        x=.26*u**3+3*1.12*t*u*u+3*1.27*t*t*u+.76*t**3
        z=2.04*u**3+3*2.35*t*u*u+3*1.64*t*t*u+1.38*t**3
        return s*x,0,z
    sweep('Henkel',[arc(i/32) for i in range(33)],[.05+.035*cos(pi*i/32)**6 for i in range(33)],brass,16,smooth=True)
