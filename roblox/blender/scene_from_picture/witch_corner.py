import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/../../../skills/bild-zu-3d/kit']
from kit3 import *; from scene_camera import TiltCamera
t=TiltCamera(1200,674,204,8); R=random.Random(4); H=t.height_from((605,512),(600,328),5.2); print('h,d',H)
F=lambda x,y,z=0:V(t.floor(x,y,z)); A=lambda x,y,d:V(t.at(x,y,d)); W=lambda x,y,X:V(t.at_x(x,y,X)); px=lambda d:V(t.at(700,200,d)).x-V(t.at(699,200,d)).x
bark=mat('#0d0912',.85,c2='#1b1420',scale=1.5,stretch=(3,3,.5),bump=.3); wood=mat('#7a5418',.55,c2='#b0803a',scale=2,stretch=(4,4,.5),bump=.08); dwood=mat('#5a1818',.6); purple=mat('#9a3cff',emit=2.6); white=mat('#cfd8d8',.5)
# ---- ground
gx=np.linspace(-1,1,140); gy=np.linspace(0,1,150); v=[]; 
for j in gy:
    for i in gx: y=-6+j**2.2*330; x=i*(60+y*1.25); far=max(0,min(1,(y-30)/60)); v.append((x,y,.10*noise.noise(V((x*.35,y*.35,0)))-.06+far*.4*noise.noise(V((x*.04,y*.04,3)))))
g=mesh(v,[(j*140+i,j*140+i+1,(j+1)*140+i+1,(j+1)*140+i) for j in range(149) for i in range(139)],mat('#1c3a1c',.95,c2='#3f6430',scale=2.5,bump=.6,spec=.1),smooth=True)
# rocky ground patch: an own sheet just above the grass with a ragged edge
P=[]; N=90
for i in range(N):
    a=i/N*6.2832; q=1+.10*noise.noise(V((math.cos(a)*3,math.sin(a)*3,1))); P.append((3+27*q*math.cos(a),4+15.0*q*math.sin(a)))
v=[(3+(p[0]-3)*k/16,4+(p[1]-4)*k/16) for k in range(17) for p in P]; v=[(x,y,.09+.16*noise.noise(V((x*.5,y*.5,0)))+.05*noise.noise(V((x*1.7,y*1.7,5)))-(.25 if n>=16*N else 0)) for n,(x,y) in enumerate(v)]
mesh(v,[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(16) for i in range(N)],mat('#4f8278',.6,c2='#8fc0ac',scale=.9,bump=1.0,bscale=1.6,stretch=(.7,1.5,1),detail=9,spec=.45,lo=.4,hi=.62),smooth=True)
# ---- house: side wall on x = X
X=W(205,505,1).x if 0 else F(208,508).x; y0,y1=F(208,508).y,W(327,170,X).y-1.6; zE=W(130,152,X).z; print('wall',X,y0,y1,zE)
wall=mat('#6a86a4',.9,c2='#7893b0',scale=2,bump=.15); a,b=W(165,215,X),W(290,365,X); wy0,wz1,wy1=a.y,a.z,W(272,215,X).y; wz0=W(197,395,X).z; print('win',wy0,wy1,wz0,wz1)
def wl(ya,yb,za,zb): box((X-.35,(ya+yb)/2,(za+zb)/2),(.7,yb-ya,zb-za),wall,bev=0)
wl(y0,wy0,0,zE); wl(wy1,y1,0,zE); wl(wy0,wy1,0,wz0); wl(wy0,wy1,wz1,zE)
fr=mat('#d2e6e2',.5,emit=.22); m_=(wy0+wy1)/2
for ya,yb,za,zb in((wy0-.25,wy1+.25,wz1-.15,wz1+.3),(wy0-.25,wy1+.25,wz0-.35,wz0+.1),(wy0-.2,wy0+.12,wz0,wz1),(wy1-.12,wy1+.2,wz0,wz1),(m_-.12,m_+.12,wz0,wz1)): box((X+.12,(ya+yb)/2,(za+zb)/2),(.36,yb-ya,zb-za),fr)
box((X-1.1,m_,(wz0+wz1)/2),(.06,wy1-wy0+1.5,wz1-wz0+1.2),mat('#b9c873',emit=.75),bev=0)
for q,w in((.12,.55),(.42,.5),(.62,.9),(.95,.5)): box((X-.6,wy0+(wy1-wy0)*q,(wz0+wz1)/2),(.15,w,wz1-wz0),mat('#d8cfa8',emit=.55),rz=8)
box((X+.05,y0+.35,zE/2),(1.0,.75,zE),wood); box((X+.1,y0-.15,zE/2),(1.1,.28,zE),dwood); box((X+.05,y1-.35,zE/2),(1.0,.75,zE),wood)
# door leaf, opened into the picture on the left; warm light on it
D0=V((X-.25,y0-.35,0)); D1=F(55,480); d=D1-D0; L=d.length; ang=math.degrees(math.atan2(d.y,d.x)); Dv=d.copy(); zD=W(105,165,X).z
gd=mat('#0a7a2c',.28,spec=.8,c2='#0c8c34',scale=1.3,stretch=(3,3,.3)); box((D0.x+d.x/2,D0.y+d.y/2,zD/2+.1),(L,.35,zD-.2),gd,rz=ang); box((D0.x+d.x*.19,D0.y+d.y*.19,zD/2+.1),(.12,.42,zD-.2),dwood,rz=ang)
box((X-6.9,y0-3.6,.12),(13.6,12,.3),mat('#7a5a20',.5,c2='#9a7430',scale=1.2,stretch=(.4,5,1),bump=.05),bev=0)
box((X-7,y0+2.5,zE/2),(13,.3,zE),mat('#70500f',.8),bev=0); 
for k,(z,cs) in enumerate(((2.2,('#d0a020','#2a6aa0','#c0402a')),(4.2,('#2a8a4a','#d0a020')))):
    box((X-7.5,y0+1.6,z),(7,1.4,.2),wood)
    for i in range(9): box((X-10.6+i*.62,y0+1.5,z+.75),(.42,.9,1.2+.2*(i%3)),mat(cs[i%len(cs)],.6),ry=(-14 if i%4==3 else 0))
# roof: eave board and slope, ridge runs along y
e0,e1=y0-9,W(327,165,X+1.0).y; box((X+.75,(e0+e1)/2,zE+.1),(.35,e1-e0,.75),mat('#2f5a50',.8,c2='#3d6b5e',scale=2,bump=.2)); rf=mat('#07060f',.9,c2='#0e0b1c',scale=1.5,bump=.5,stretch=(1,3,3)); rise=7.5
mesh([(X+1.0,e0-1,zE+.35),(X+1.0,e1,zE+.35),(X-6.5,e1,zE+rise),(X-6.5,e0-1,zE+rise),(X+1.0,e0-1,zE-.0),(X+1.0,e1,zE-.0),(X-6.5,e1,zE+rise-.4),(X-6.5,e0-1,zE+rise-.4)],[(0,1,2,3),(7,6,5,4),(1,5,6,2),(0,3,7,4),(0,4,5,1)],rf)
X2=X-14.0; e2=y0-9.5; box(((X+X2)/2,(e2+y1)/2,zE-.1),(X-X2,y1-e2,.2),mat('#7a4a1c',.7),bev=0)
mesh([(X2-1,e0-1,zE+.35),(X2-1,e1,zE+.35),(X-6.5,e1,zE+rise),(X-6.5,e0-1,zE+rise),(X2-1,e0-1,zE),(X2-1,e1,zE),(X-6.5,e1,zE+rise-.4),(X-6.5,e0-1,zE+rise-.4)],[(3,2,1,0),(4,5,6,7),(1,2,6,5),(0,4,7,3),(0,1,5,4)],rf)
for ye in(y1-.2,e2+.2):
    box(((X+X2)/2,ye,zE/2),(X-X2,.4,zE),wall,bev=0); g_=.18; mesh([(X,ye-g_,zE),(X2,ye-g_,zE),(X-6.5,ye-g_,zE+rise-.6),(X,ye+g_,zE),(X2,ye+g_,zE),(X-6.5,ye+g_,zE+rise-.6)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)],wall)
box((X2+.2,(e2+y1)/2,zE/2),(.4,y1-e2,zE),wall,bev=0); box((X-.2,(e2+y0-4.9)/2,zE/2),(.5,y0-4.9-e2,zE),wall,bev=0); box((X-.05,y0-4.9,zE/2),(.9,.6,zE),wood)
box((X-6.5,(e0-1+e1)/2,zE+rise+.05),(.7,e1-e0+1,.35),mat('#2f5a50',.8)); box((X-10.5,y0+1,zE+rise-1),(1.8,1.8,5),mat('#5a2a24',.9,c2='#7a3a30',scale=2.5,bump=.3)); box((X-10.5,y0+1,zE+rise+1.6),(2.2,2.2,.4),dwood)
box((*(F(235,520)[:2]),.16),(4.2,3.2,.16),mat('#6d8a4c',.8,c2='#8ba862',scale=1.4,bump=.5),rz=16)
# ---- cauldron
K=F(352,512); K.y+=1.0; kl,kr=A(238,375,K.y),A(447,375,K.y); kx=(kl.x+kr.x)/2+.22; r1=(kr.x-kl.x)/2*.93; zt=A(345,350,K.y).z; print('cauldron',kx,K.y,r1,zt); iron=mat('#030306',.3,spec=.35)
b=r1*.9; lathe((kx,K.y,0),[(.02,.02),(b*.4,.0),(b*.7,.3),(b*.92,.95),(b,1.75),(b*.96,2.5),(b*.86,zt-1.15),(b*.84,zt-1.05)],iron); lathe((kx,K.y,0),[(b*.8,zt-1.15),(r1*.97,zt-1.12),(r1,zt-1.05),(r1,zt-.05),(r1*.97,zt),(r1*.8,zt),(r1*.78,zt-.05),(r1*.78,zt-.5)],iron)
lathe((kx,K.y,zt-.12),[(0.001,.03),(r1*.4,.02),(r1*.79,0)],mat('#a8ff8c',emit=1.5)); lathe((kx,K.y,zt-.10),[(r1*.70,.02),(r1*.80,.03)],mat('#2cff10',emit=2.4))
for i in range(9): a=R.random()*6.28; q=R.random()*r1*.7; blob((kx+q*math.cos(a),K.y+q*math.sin(a),zt-.08),(.1+.14*R.random(),)*2+(.1,),mat('#c8ffb0',emit=1.7),amp=0,sub=2)
for x_,y_,s in((332,305,.13),(346,296,.06),(388,300,.08),(396,306,.13),(420,282,.06),(218,268,.05)): blob(A(x_,y_,K.y),(s,)*3,mat('#b8ffb0',emit=1.6),amp=0,sub=2)
# ---- player with umbrella (own block figure)
p=F(606,508); U=A(577,303,p.y); blk=mat('#0b0c10',.4); grn=mat('#1f4a22',.5); skin=mat('#d8c23a',.6); hair=mat('#d6d9dc',.7); q=p.x
for s in(-1,1): box((q+s*.34,p.y+s*.25,1.0),(.62,.85,2),blk,rx=s*8)
box((q,p.y,3.0),(1.35,.95,2),blk); box((q,p.y-.02,3.95),(1.25,1.1,.22),hair); box((q-.85,p.y+.1,3.0),(.42,.7,1.9),blk); box((q+.1,p.y-.5,2.0),(.3,.3,.7),skin,ry=14); box((q+.95,p.y+.35,3.7),(.6,.7,1.6),blk,rx=50); box((q+.5,p.y-.55,2.1),(.1,.1,2.2),grn,ry=-8); box((q+.7,p.y-.5,2.0),(.1,.1,2.4),grn,ry=-4)
box((q,p.y,4.6),(1.1,1.1,1.1),blk,bev=.2)
for i in range(80): a=R.random()*6.28; z=R.random(); box((q+.55*math.cos(a),p.y+.55*math.sin(a),4.25+z*1.1),(.26,.2,.85),hair if i%3 else blk,rz=math.degrees(a),ry=20+18*R.random(),top=.2)
wl_,wr_=A(460,305,p.y),A(693,300,p.y); ux=(wl_.x+wr_.x)/2; ur=(wr_.x-wl_.x)/2; zt2=A(580,256,p.y).z; zr=wl_.z-.1; og=mat('#ff6414',.5,emit=.62); print('umbrella',ux,ur,zr,zt2)
prof=lambda s:(ur*s, zr+(zt2-zr)*(1-s**1.7)); n=8; v=[(ux,p.y,zt2)]; f=[]
for k in range(1,7):
    r_,z=prof(k/6)
    for i in range(n*4): a=(i/4+.5)*6.2832/n; loc=i%4/4; sag=1-.07*math.sin(math.pi*loc)*(k/6); chord=math.cos(math.pi/n)/math.cos((loc-.5)*6.2832/n); v.append((ux+r_*chord*math.cos(a),p.y+r_*chord*math.sin(a),z+.16*(k/6)**3*math.sin(math.pi*loc)))
m2=n*4; f=[(0,1+i,1+(i+1)%m2) for i in range(m2)]+[(1+(k-1)*m2+i,1+k*m2+i,1+k*m2+(i+1)%m2,1+(k-1)*m2+(i+1)%m2) for k in range(1,6) for i in range(m2)]; mesh(v,f,og)
for i in range(n): a=(i+.5)*6.2832/n; stick((ux+ur*math.cos(a),p.y+ur*math.sin(a),zr),(ux+ur*1.04*math.cos(a),p.y+ur*1.04*math.sin(a),zr-.05),.07,mat('#ff9a7a',emit=.3)); [stick((ux+prof(k/6)[0]*math.cos(a),p.y+prof(k/6)[0]*math.sin(a),prof(k/6)[1]+.01),(ux+prof((k+1)/6)[0]*math.cos(a),p.y+prof((k+1)/6)[0]*math.sin(a),prof((k+1)/6)[1]+.01),.022,mat('#c84a08',.5,emit=.2)) for k in range(6)]
stick((ux,p.y,3.2),(ux,p.y,zt2+.35),.07,og); blob((ux,p.y,zt2+.42),(.15,)*3,mat('#ff8a3a',.4,emit=.4),amp=0,sub=3)
# ---- rain field with neon frame
c=[F(345,287),F(817,285),F(728,247),F(462,247)]; mesh([(*q_[:2],.35) for q_ in c],[(0,1,2,3)],mat('#142a86',.5,emit=.35,alpha=.8))
for i in range(4): a,b=c[i],c[(i+1)%4]; z=V((0,0,.5)); d=b-a; o=box((a+b)/2+z,(d.length+.9,.9,.5),purple,rz=math.degrees(math.atan2(d.y,d.x)))
# ---- bushes, spikes
leaf=mat('#3c3350',.9,c2='#a07440',scale=5.5,kind='vor',bump=1.0,lo=.45,hi=.9,spec=.15); leafg=mat('#33463a',.9,c2='#96964a',scale=6,kind='vor',bump=1.0,lo=.4,hi=.85,spec=.15)
def bush(x_,yb,w,h,m,sd,dep=.8): g=F(x_,yb); s=w*px(g.y)/2; blob((g.x,g.y+s*dep*.8,h*px(g.y)*.36),(s,s*dep,h*px(g.y)*.66),m,sd,.28,5)
bush(520,415,105,80,leafg,1); bush(478,395,85,70,leafg,2); bush(1070,448,230,110,leaf,3); bush(1160,440,150,90,leaf,4); bush(955,395,110,70,leaf,5); bush(870,318,110,40,leaf,6); bush(965,310,110,45,leaf,7)
for i in range(26): x_,yb=(R.uniform(680,725),325) if i<5 else (R.uniform(1030,1130),R.uniform(320,350)) if i<18 else (R.uniform(335,380),R.uniform(243,250)); g=F(x_,yb); k=px(g.y); hh=(18+22*R.random())*k; stick(g,(g.x+R.uniform(-8,8)*k,g.y,hh),4*k,mat('#4a3a72',.6),0.01,5)
# ---- trees
def tree(x_,yb,h,w,sd,br=5,lean=0,dist=None):
    q=random.Random(sd); g=F(x_,yb) if dist is None else V((A(x_,yb,dist).x,dist,0)); k=px(g.y); top=V((g.x+lean*k,g.y,h*k)); stick(g-V((0,0,1)),top,w*k/2,bark,w*k*.4,8)
    for i in range(br): f_=.5+.5*(i+1)/br; o=g.lerp(top,f_); s=(-1)**i; l=h*k*q.uniform(.22,.4); stick(o,o+V((s*l*.8,q.uniform(-.4,.4)*l,l*.75)),w*k*.22,bark,w*k*.12,7)
T0=W(1,1,-1) if 0 else None
g=V((A(322,300,24).x,24,0)); k=px(24); stick(g-V((0,0,1)),A(312,107,24),22*k,bark,15*k,9); stick(A(317,150,24),A(338,97,24),9*k,bark,6*k,9); stick(A(330,192,24),A(372,162,24),9*k,bark,6*k,9)
g=F(1168,345); k=px(g.y); stick(g,A(1185,150,g.y),18*k,bark,15*k,9); 
for i,(x_,h) in enumerate(((388,48),(415,38),(493,52),(505,46),(685,55),(692,45),(727,50),(738,42),(880,48),(1035,45))): tree(x_,240,h,7,i,5,dist=112)
g=F(925,262); g=V((A(912,240,70).x,70,0)); k=px(70); top=A(918,130,70); stick(g-V((0,0,1)),A(910,160,70),17*k,bark,10*k,9); O=A(910,162,70)
for x_,y_ in((855,118),(885,75),(900,70),(934,58),(952,65),(985,97),(975,122),(870,130),(960,140)): e=A(x_,y_,70+R.uniform(-6,6)); m1=O.lerp(e,.5)+V((0,0,-3*k)); stick(O,m1,6*k,bark,4*k,7); stick(m1,e,4*k,bark,2.6*k,7)
blob(A(919,101,72),(19*k,)*3,mat('#f0e2ff',emit=3.2),amp=0,sub=4)
for i,(x_,y_) in enumerate(((930,110),(942,118),(955,129),(960,139),(950,151),(928,161),(882,179),(864,186),(856,193),(852,201),(862,209),(850,216))): blob(A(x_,y_,64),(13*px(64),13*px(64),2.2*px(64)),mat('#d25cff',emit=1.5),amp=0,sub=3)
# ---- far village: mushroom houses, lamps, crystals, fence
def hut(x_,yb,w,h,d,c): g=V((A(x_,yb,d).x,d,0)); k=px(d); stick(g,g+V((0,0,h*.55*k)),w*.33*k,mat('#a9a4b8',.8,emit=.16),w*.3*k,20); lathe(g+V((0,0,h*.5*k)),[(w*.5*k,0),(w*.42*k,.14*h*k),(w*.2*k,.36*h*k),(.05,.56*h*k)],mat(c,.6,emit=.28)); blob(g+V((w*.12*k,-w*.33*k,h*.27*k)),(3.4*k,)*3,mat('#ffe27a',emit=2.4),amp=0,sub=2)
hut(640,232,50,48,120,'#6a2ab8'); hut(785,228,62,48,130,'#7a34b0'); hut(822,230,66,54,110,'#4a2a9a'); hut(757,229,40,34,140,'#5a2aa8'); hut(452,233,46,30,125,'#6a2ab8')
for x_,yt,yb in((778,186,240),(826,192,238),(711,196,235),(748,200,232),(547,205,233)): d=92; g=A(x_,yt,d); k=px(d); stick((g.x,d,0),g,1.6*k,bark); box(g+V((0,0,2*k)),(8*k,8*k,8*k),mat('#ffe9a0',emit=3.4))
for i in range(34): x_=R.uniform(395,480) if i<17 else R.uniform(600,745); d=150; g=A(x_,215,d); k=px(d); stick((g.x,d,0),(g.x+R.uniform(-6,6)*k,d,R.uniform(34,62)*k),R.uniform(5,9)*k,mat('#1fb4d8',.3,emit=.55),.02,5)
for i in range(16): d=135; g=A(R.uniform(490,610),R.uniform(196,222),d); blob(g,(1.3*px(d),)*3,mat('#d060ff',emit=2.4),amp=0,sub=2)
a,b=A(740,238,95),A(1200,282,46); 
for off in(0,.9): stick((a.x,95,.3+off),(b.x+8,40,.3+off),.10,mat('#20141c',.8))
pa=[(A(742,238,100).x,100),(A(800,238,104).x+4,104),(60,40),(44,36)]; mesh([(x,y,.42) for x,y in pa],[(0,3,2,1)],mat('#4a3038',.8,c2='#5e4048',scale=.6,stretch=(.3,4,1),bump=.2))
box((58,58,.5),(26,.8,.5),purple,rz=-4)
# ---- villager with bobble hat behind the bush
g=F(1003,335); k=px(g.y); hz=A(1010,272,g.y); blob(hz,(24*k,24*k,22*k),mat('#c89a78',.7),amp=0,sub=4); lathe(hz+V((0,0,-1*k)),[(27*k,0),(27*k,9*k),(20*k,24*k),(.02,31*k)],mat('#2e1c9a',.8)); blob(hz+V((3*k,0,33*k)),(9*k,)*3,mat('#8a88a0',.9),amp=.1,sub=3); box((hz.x,g.y,A(1000,310,g.y).z),(56*k,28*k,58*k),mat('#1f1470',.8)); box((hz.x-44*k,g.y,A(965,308,g.y).z),(12*k,)*3,mat('#c89a78',.7))
stick((hz.x-22*k,g.y+1,0),A(985,150,g.y+1),4*k,bark)
# ---- moon, clouds, rain
md=800; mo=A(433,50,md); k=px(md); o=lathe((0,0,0),[(.001,0),(40*k,0)],mat('#d9cfe6',emit=.82)); o.matrix_world=M.Translation(mo)@(V((0,0,8))-mo).to_track_quat('Z','Y').to_matrix().to_4x4()
for dx,dy,r in((-16,-27,8),(-17,5,4.5),(5,3,6)): q=A(433+dx,50+dy,md-6); o=lathe((0,0,0),[(.001,0),(r*k,0)],mat('#6f6880',emit=.4)); o.matrix_world=M.Translation(q)@(V((0,0,8))-q).to_track_quat('Z','Y').to_matrix().to_4x4()
rm=mat('#cbb8ff',emit=.8,alpha=.4)
for i in range(260): d=R.uniform(35,120); x_=R.gauss(590,130) if i<200 else R.uniform(960,1200); y_=R.uniform(0,262); q=A(x_,y_,d); stick(q,q+V((.03*d*.1,0,R.uniform(14,32)*px(d))),.55*px(d),rm,.12*px(d),4,False)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; L=w.node_tree.links.new; n.clear()
def N_(t_,**k):
    o=n.new('ShaderNode'+t_)
    for a_,b_ in k.items(): setattr(o,a_,b_)
    return o
tc=N_('TexCoord'); sx=N_('SeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0]); mz=N_('Math',operation='ADD'); L(sx.outputs[2],mz.inputs[0]); mz.inputs[1].default_value=.10
dx=N_('Math',operation='DIVIDE'); dy=N_('Math',operation='DIVIDE'); L(sx.outputs[0],dx.inputs[0]); L(mz.outputs[0],dx.inputs[1]); L(sx.outputs[1],dy.inputs[0]); L(mz.outputs[0],dy.inputs[1]); cx=N_('CombineXYZ'); L(dx.outputs[0],cx.inputs[0]); L(dy.outputs[0],cx.inputs[1]); mp=N_('Mapping'); mp.inputs['Scale'].default_value=(.42,.95,1); mp.inputs['Location'].default_value=(1.7,.3,0); L(cx.outputs[0],mp.inputs[0]); no=N_('TexNoise'); no.inputs['Scale'].default_value=1.15; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.52; no.inputs['Distortion'].default_value=.25; L(mp.outputs[0],no.inputs['Vector'])
r=N_('ValToRGB'); e=r.color_ramp.elements; e[0].position=.42; e[0].color=lin('#0c0a34'); e[1].position=.62; e[1].color=lin('#a49cbc'); x_=e.new(.51); x_.color=lin('#5a5378'); L(no.outputs[0],r.inputs[0])
fr_=N_('MapRange'); fr_.inputs[1].default_value=.0; fr_.inputs[2].default_value=.13; L(sx.outputs[2],fr_.inputs[0]); mx=N_('MixRGB'); mx.inputs[1].default_value=lin('#15104a'); L(fr_.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[2])
b1=N_('Background'); L(mx.outputs[0],b1.inputs[0]); b2=N_('Background'); b2.inputs[0].default_value=lin('#7a74b8'); b2.inputs[1].default_value=.55; lp=N_('LightPath'); ms=N_('MixShader'); L(lp.outputs['Is Camera Ray'],ms.inputs[0]); L(b2.outputs[0],ms.inputs[1]); L(b1.outputs[0],ms.inputs[2]); ou=N_('OutputWorld'); L(ms.outputs[0],ou.inputs[0])
# ---- lights
s=lamp((0,0,50),'#a99cff',.6,.05,'SUN'); s.rotation_euler=(V((20,-60,-60))).to_track_quat('-Z','Y').to_euler()
lamp((kx,K.y,zt+1.3),'#5cff6a',70,.7); lamp((kx+3.5,K.y-4.5,6.5),'#5cffa0',640,1.5,spec=.15); lamp((ux-3,18,7),'#8affa0',120,1.5,spec=.1); lamp((X-3.2,y0-4.0,6.4),'#ffc060',420,.6); lamp((X+1.2,y0-3.2,4.0),'#ffc030',10,.35); q9=V((D0.x+Dv.x*.45,D0.y+Dv.y*.45,4.4))+V((-Dv.y,Dv.x,0)).normalized()*1.1; lamp(q9,'#ffb400',34,.3); lamp((X+1.6,m_,(wz0+wz1)/2),'#ffd890',30,.5,spec=.2); lamp((ux+.5,p.y-1.6,zr-.4),'#fff0e0',26,.3)
lamp(A(560,262,75),'#7a4cff',1800,3,spec=.2); lamp(A(800,205,88),'#ffc870',2200,2); lamp(A(919,101,68),'#d8b8ff',3500,2); lamp((11,10,10),'#8a78ff',480,2,spec=.2)
v_=sys.argv[-3]; sc=float(sys.argv[-2]); sm=int(sys.argv[-1]); b=t.blender()
if v_=='orig': cam((0,0,8),lens=b['lens'],rotx=b['rotation_x']); W_,H_=1200,674
elif v_=='oben': cam((20,-16,25),(-7,16,2),26); W_,H_=1200,674
else: cam((-1.5,3.2,4.2),(-8.5,16,3.2),24); W_,H_=1200,674
render(os.environ.get('OUT','.')+f'/w_{v_}.exr',int(W_*sc),int(H_*sc),sm)
