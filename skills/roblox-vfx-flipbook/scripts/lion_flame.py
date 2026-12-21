import slash_flipbook as pc
from math import sin,cos,pi,tau
def plume(layer,f,_):
 t=tau*f/16
 k=['Glow','Rim','Mid','Core'].index(layer)
 shapes=[]
 def blade(x,y,h,w,bend,phase,slant,sign=1,op='combine'):
  pts=[[],[]]
  for j in range(49):
   u=j/48
   wave=sin(phase-6*u+t)
   a=(1-u)
   c=x+slant*u+bend*(sin(u*4.6+phase-t)*u**.8+.32*sin(10*u-2*t)*u)
   r=w*sin(pi*u)**.63*a**.69*(1.23+.26*wave+.08*sin(17*u-2*t))
   for b in range(2):
    d=(2*b-1)*r
    pts[b].append([f%4*256+c+d,f//4*256+y-h*u+d*.13])
  shapes.append(dict(closed=True,op=op,knots=pts[0]+pts[1][::-1]))
 scale=[1.12,1,.72,.38][k]
 h=[187,181,150,107][k]+9*sin(t)
 blade(121+k*2,226,h,45*scale,20,1,29)
 blade(114,215,116+22*sin(t+.5)-k*12,26*scale,12,.7,-46+14*sin(t))
 blade(138,214,130+14*cos(t)-k*16,25*scale,12,3,48)
 blade(115,198,132+25*cos(t)-k*15,18*scale,12,2,-14)
 for i in range(6):
  q=(f/16+i*.371)%1
  s=(-1)**i
  if k<3:
   blade(126+s*(51+12*sin(i+q*4)),187-125*q,39*sin(q*pi)+1,7*scale*sin(q*pi),4,i,14*s)
 if k in (1,2):
  blade(116,180,54+11*sin(t),5.6,8,1,-11,op='subtract')
  blade(161,188,41,4,4,2,12,op='subtract')
 return shapes
pc.frame_subpaths=plume
pc.GLOW_BLUR=4
pc.main()
