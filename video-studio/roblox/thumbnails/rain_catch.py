import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); from kit import *
from mathutils import Euler
Q=len(sys.argv)>1 and sys.argv[1]=='hi'
reset(); rnd=random.Random(2)
sky([(0,'9FD3EA'),(.3,'4F95CC'),(1,'1F4F94')],.9,cloud=(.22,.36,.52,1))
M=Matrix.Translation((-4.4,-1.2,-.0))@Euler((-.1,0,.42)).to_matrix().to_4x4()
dirU=V((.84,-.30,.36)).normalized()
Mi=M.inverted().to_3x3()
h=hero(M,armL=Mi@V((.78,-.45,.5)),armR=(-.75,-.2,.35),legL=(.12,-.12,-1),legR=(-.18,.25,-1),head=(-.12,.0,.38),mouth='grin',look=(.03,.03))
hand,_=h['L']
starter(Matrix.Translation(hand-dirU*2.3)@rotto(dirU)@Matrix.Rotation(.2,4,'Z'),R=3.0)
top=hand+dirU*4.0
C=V((4.75,-1.5,6.45)); n0=V((-.86,.1,-.50)).normalized()
big=mat('big','2E9DF0',.03,trans=.42,emit=.12,ior=1.33,coat=1)
drop(C,2.05,d=(-.74,.0,-.67),m=big,stretch=2.15,n=96)
ct=C+n0*2.0; F=rotto(n0).to_3x3()
for k in range(0):
    a=k/26*math.tau+rnd.uniform(-.1,.1); v=(F@V((math.cos(a),math.sin(a),-.15-rnd.random()*.5))).normalized()
    drop(ct+v*rnd.uniform(.9,2.4),rnd.uniform(.1,.27),d=-v,m=big,stretch=2.1,n=20)
    a=k/9*math.tau; drop(top+V((.9+1.5*math.cos(a),-.3+1.5*math.sin(a),.35+.5*math.cos(a)+rnd.random()*.5)),rnd.uniform(.12,.25),d=(-math.cos(a),-math.sin(a),-.9),m=big,stretch=1.6,n=24)
for i in range(70):
    y=rnd.uniform(-5,26); x=rnd.uniform(-16,22); z=rnd.uniform(1,20)
    if -.34<(x-.6)/(y+16.2)<.62 and z/(y+16)<.6 or y<2: continue
    drop(V((x,y,z)),rnd.uniform(.16,.34),d=(-.35,0,-1),stretch=2.6,n=16)
# ground
grass=mat('grass','63B84A',.8); path=mat('path','D9C7A2',.8)
box('g',(400,400,1),grass,0,loc=(0,150,-.5)); box('p',(26,120,.1),path,0,loc=(0,30,0))
stone=mat('stone','C4AF88',.8)
for i in range(120):
    box('st',(rnd.uniform(1.3,2.4),rnd.uniform(1.2,2),.12),stone,.05,2,loc=(rnd.uniform(-12,12),rnd.uniform(-7,40),.06+rnd.uniform(0,.05)))
pud=mat('puddle','5FB4E8',.03,coat=1)
0 and lathe('pud',[(0,.14),(1,.13),(1,.1)],pud,40,Matrix.Translation((-1.5,-.8,0))@Matrix.Diagonal((3.4,2.2,1,1)))
def house(x,y,rot,col,roof,w=9,hh=9,door='D8433B'):
    R=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,'Z')
    c=mat('h'+col,col,.7); rf=mat('r'+roof,roof,.7); tr=mat('white','F7F5EF',.5); win=mat('win','FFE08A',.3,emit=1.3); dr=mat('d'+door,door,.5)
    box('h',(w,8,hh),c,.15,2,loc=(0,0,hh/2),M=R)
    v=[(-w/2-.5,-4.7,hh),(w/2+.5,-4.7,hh),(w/2+.5,4.7,hh),(-w/2-.5,4.7,hh),(-w/2-.5,0,hh+4),(w/2+.5,0,hh+4)]
    o=mesh('rf',v,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],rf,False); o.matrix_world=R
    box('ch',(1.4,1.4,3.2),mat('brick','A8513F',.8),.08,2,loc=(w*.3,1,hh+3.4),M=R)
    for wx,wz in((-w*.25,hh*.72),(w*.25,hh*.72),(w*.25,hh*.28)):
        box('wf',(2.3,.3,2.5),tr,.06,2,loc=(wx,-4.05,wz),M=R); box('wi',(1.8,.3,2),win,.03,2,loc=(wx,-4.12,wz),M=R)
        box('wb',(.14,.3,2),tr,0,loc=(wx,-4.2,wz),M=R); box('wb',(1.8,.3,.14),tr,0,loc=(wx,-4.2,wz),M=R)
    box('df',(2.3,.3,4),tr,.06,2,loc=(-w*.25,-4.05,2),M=R); box('do',(1.8,.3,3.7),dr,.05,2,loc=(-w*.25,-4.15,1.85),M=R)
for i,(c,r,d) in enumerate((('F4EBDD','4B5266','D8433B'),('4F86D9','3F465A','FFC21F'),('E8574C','4B5266','F4EBDD'))): house(-20+i*2.2-6*(i==0),12+i*11.5,1.1,c,r,9.5,9,d)
for i,(c,r,d) in enumerate((('F6C644','4B5266','2E63B8'),('F29AB2','3F465A','2F8F6B'),('F4EBDD','4B5266','D8433B'),('5EC2B0','4B5266','D8433B'))): house(25-i*2.2,10+i*11.5,-1.1,c,r,9.5,9,d)
for i,(c,r) in enumerate((('4F86D9','4B5266'),('F6C644','3F465A'),('F4EBDD','4B5266'))): house(-11+i*10.5,62,0,c,r,10,9)
# water tower (sell point)
tb=mat('tb','2F74D0',.4,coat=.3); ts=mat('tsd','3A4157',.5); T=V((-30,64,0))
for a in range(4): 
    s=V((3*(1 if a in(0,1) else -1),3*(1 if a in(0,2) else -1),0)); cyl('tl',T+s*1.25,T+s+V((0,0,15)),.35,ts)
lathe('tk',[(0,14.5),(5,14.5),(5.2,15),(5.2,22),(5,22.4),(0,22.4)],tb,40,Matrix.Translation(T)); lathe('tw',[(5.35,17.6),(5.35,19.4),(5.2,19.4)],mat('white','F7F5EF',.5),40,Matrix.Translation(T))
lathe('tc',[(6,22.4),(0,26.5)],mat('troof','E2463F',.5),40,Matrix.Translation(T))
for x,y,s in((9.5,50,.8),(-9.5,52,.75)):
    cyl('tr',(x,y,0),(x,y,5*s),.6*s,mat('bark','8A5A36',.8))
    for k in range(4): lathe('lf',[(0,-1)]+[(math.sin(t),-math.cos(t)) for t in [i/12*math.pi for i in range(1,12)]]+[(0,1)],mat('leaf','4AA548',.8),20,Matrix.Translation((x+rnd.uniform(-1.5,1.5)*s,y+rnd.uniform(-1,1)*s,(6.2+k*.9)*s))@Matrix.Scale(2.6*s-.25*k,4))
light('SUN',(-14,-22,30),(0,0,0),3.6,(1,.95,.86),angle=.06)
light('AREA',(10,-14,5),(0,0,4),500,(.75,.88,1),10); light('AREA',(-6,9,10),(-2,0,5),900,(.8,.95,1),5)
cam((.6,-16.2,1.5),(.35,0,5.15),32,dof=14.6,f=.7)
render(sys.argv[2],*( (1920,1080,64) if Q else (640,360,20)),look='AgX - High Contrast' ,exp=.35)
