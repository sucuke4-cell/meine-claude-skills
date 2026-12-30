#!/usr/bin/env python3
"""Does move_check.py still find what it should? Draws seven small films (one good, six with a planted fault or trap) and compares. Run it after every change to move_check.py: python3 move_check_selftest.py"""
import numpy as np, cv2, os, subprocess, sys
import tempfile
TMP=tempfile.TemporaryDirectory(); S=TMP.name+'/'; C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'move_check.py')
rng=np.random.default_rng(1); BG=cv2.GaussianBlur((rng.random((270,480,3))*90).astype('uint8'),(0,0),2)
def film(name,f,n=90):
    d=S+name; os.makedirs(d,exist_ok=True)
    for i in range(n): cv2.imwrite(f'{d}/{i:03d}.png',f(i/30))
def base(t,shake=0):
    x=BG.copy(); return x
def good(t,scale=1,freeze=False,cut=False,vanish=False,wait=0):
    x=BG.copy(); h=1.0+0
    if .3<t<h: r=6+20*(t-.3) if not wait else 8; cv2.circle(x,(240,200),int(r),(40,140,250),2)
    if t>=h:
        a=t-h; R=int(95*scale*(1-np.exp(-a*14))); top=200-int(R*1.7); 
        if cut: top=-10
        life=1 if a<.5 else max(0,1-(a-.5)/1.1)
        if freeze: life=1
        if vanish: life=1 if a<.8 else 0
        if life>0:
            for k in range(14):
                q=(0 if freeze and a>.4 else a*3); r=max(1,int(R*.42*life*(.6+.4*np.sin(k*7.1)))); cx=240+int(R*.7*np.sin(k*2.3+q*.2)); cy=int(top+R*.3+(200-top-R*.3)*((k*.618)%1)); cv2.circle(x,(cx,cy),r,(30,60+10*k,200),-1)
        if a<.08: cv2.circle(x,(240,150),int(40*scale),(255,255,255),-1)
    return x
T={'good':(good,[]),'small':(lambda t:good(t,.3),['SIZE','TALL']),'frozen':(lambda t:good(t,freeze=True),['ENDING']),'cut':(lambda t:good(t,cut=True),['CUT OFF']),'vanish':(lambda t:good(t,vanish=True),['VANISH']),
 'shake':(lambda t:cv2.warpAffine(good(t),np.float32([[1,0,6*np.sin(t*50) if t>1 else 0],[0,1,4*np.cos(t*43) if t>1 else 0]]),(480,270),borderMode=cv2.BORDER_REFLECT),[]),
 'strobe':(lambda t:np.full((270,480,3),255,'uint8') if 1<t<2 and int(t*30)%4<2 else good(t),['FLICKER'])}
ok=1
for k,(f,want) in T.items():
    film(k,f); r=subprocess.run([sys.executable,C,S+k,'--hit','1.0'],capture_output=True,text=True); got=[l[4:14].strip() for l in r.stdout.split('\n') if l.startswith('FIX')]
    g=[l[5:14].strip() for l in r.stdout.split('\n') if l.startswith('FIX')]; good_=set(want)<=set(g) and (want or not g); ok&=bool(good_); print('PASS' if good_ else 'FAIL',k,'want',want,'got',g); 
    if not good_: print(r.stdout,r.stderr[-800:])
sys.exit(0 if ok else 1)
