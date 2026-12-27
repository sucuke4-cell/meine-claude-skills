"""green broken glass of the slam, drawn after the film floor seen from above (median of 12 frames, webcmp.py): straight rays with thin tips, short crooked rungs, panes that are bright on one side. returns lines, panes, black patches (20 x 20 studs)"""
import cv2,numpy as np
def glass(N=2048,seed=6,rays=29):
    g=np.random.default_rng(seed); k=N/20; S=16; C=N/2; P=lambda p:np.round((C+np.asarray(p)*k)*S).astype(np.int32); web=np.zeros((N,N),np.uint8); fil=np.zeros((N,N),np.float32)
    y,x=((np.mgrid[:N,:N]/N-.5)*20).astype(np.float32); rr=np.hypot(x,y); th=np.arctan2(y,x); no=lambda c,s:cv2.resize(np.random.default_rng(s).uniform(0,1,(c,c)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
    pol=lambda a,r:np.stack([np.cos(a)*r,np.sin(a)*r],-1)
    def stroke(p,w,v=255):      # p points, w widths in studs
        d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; q=np.stack([-d[:,1],d[:,0]],1)*np.asarray(w)[:,None]/2; cv2.fillPoly(web,[P(np.r_[p+q,(p-q)[::-1]])],int(v),cv2.LINE_AA,4)
    rough=lambda n,a=.22:1+a*np.interp(np.linspace(0,1,n),np.linspace(0,1,7),g.normal(0,1,7))
    an=np.sort(np.linspace(0,2*np.pi,rays+1)[:-1]+g.normal(0,.070,rays)); end=g.uniform(3.3,4.75,rays); st=np.where(g.random(rays)<.72,g.uniform(.30,.62,rays),g.uniform(1.0,1.9,rays))
    for i in range(rays):
        u=np.linspace(0,1,26); r=st[i]+(end[i]-st[i])*u; a=an[i]+g.normal(0,.03)*u+np.r_[0,np.cumsum(g.normal(0,.0016,25))]; w=g.uniform(.065,.125)*rough(26,.16)*np.clip(.35+3*u,0,1)*np.clip((1-u)*3.2,0,1)**.8; stroke(pol(a,r),w)
        if g.random()<.35: s0=g.uniform(.2,.5); a2=a+g.choice([-1,1])*.075/np.maximum(r,.9); q=slice(int(26*s0),int(26*min(1,s0+g.uniform(.25,.5)))); stroke(pol(a2,r)[q],w[q]*.45)
    for i in range(rays):
        j=(i+1)%rays; a1=an[i]; a2=an[j]+2*np.pi*(j==0); s_=np.linspace(0,1,9); top=min(end[i],end[j])*g.uniform(.78,.95); lev=[]; r=top
        while r>1.0:
            if r==top or g.random()<.66: lev.append(r)
            r-=g.uniform(.38,1.05)
        if g.random()<.5: lev.append(g.uniform(.72,1.05))
        for r in lev:
            t_=g.normal(0,.075); over=g.uniform(0,.10)*(g.random()<.4); c_=pol(a1+(a2-a1)*(s_*(1+over)),r*(1+t_*(s_-.5))*np.cos((a2-a1)/2)/np.cos((a2-a1)*(s_-.5))+g.normal(0,.010,9)); w=g.uniform(.055,.100)*rough(9,.25)
            if g.random()<.22: c_,w=c_[:g.integers(4,7)],w[:g.integers(4,7)]; m=min(len(c_),len(w)); c_,w=c_[:m],w[:m]*np.linspace(1,.3,m)      # broken off rung
            stroke(c_,w)
        lv=sorted(lev); lv=[.55]+lv; gap=.07*(a2-a1); u_=np.clip(np.mod(th-a1,2*np.pi)/(a2-a1),0,1)
        for r0,r1 in zip(lv[:-1],lv[1:]):
            v=g.choice([.1,.4,.7,1.,1.]); 
            if v<=0: continue
            q=[a1+gap,a2-gap]; m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,[P(np.r_[pol(np.linspace(q[0],q[1],8),r0*1.02),pol(np.linspace(q[1],q[0],8),r1*.965)])],255,cv2.LINE_AA,4); side=u_ if g.random()<.5 else 1-u_; along=np.clip((rr-r0)/(r1-r0),0,1); along=along if g.random()<.45 else 1-along; fil=np.maximum(fil,m/255.*v*np.clip(.10+.80*side**1.3+.55*along-.10,0,1))      # bright at one edge, fades to the other
        if g.random()<.13:
            r0=g.uniform(1.6,2.6); s0=g.uniform(.1,.35)
            for h in range(g.integers(3,5)): stroke(pol(a1+(a2-a1)*np.linspace(s0,s0+g.uniform(.3,.5),6),r0+.10*h+np.linspace(0,.09,6)),np.full(6,.034)*np.linspace(1,.5,6),235)
    stre=cv2.remap(cv2.GaussianBlur(np.tile(np.random.default_rng(3).uniform(0,1,(64,720)).astype(np.float32),(1,3)),(0,0),1.3)[:,720:1440].copy(),((th+np.pi)/(2*np.pi)*719).astype(np.float32),(rr*3.2).astype(np.float32),cv2.INTER_LINEAR); stre=np.clip((stre-.5)*3.2+.5,0,1)      # streaks along the rays inside the panes
    wob=lambda im:cv2.remap(im,(((x+.028*(no(70,21)-.5)+.05*(no(24,22)-.5))/20+.5)*N).astype(np.float32),(((y+.028*(no(70,23)-.5)+.05*(no(24,24)-.5))/20+.5)*N).astype(np.float32),cv2.INTER_LINEAR)
    ln=cv2.GaussianBlur(wob((web/255.).astype(np.float32)),(0,0),1.2); ln*=np.clip(.45+1.0*no(14,8),.25,1.05)
    core=np.clip(np.exp(-((rr-1.25)/.85)**2)*np.clip(no(22,10)*2.4-.55,0,1)+.80*np.exp(-((rr-2.75)/1.05)**2)*np.clip(no(17,31)*2.6-1.0,0,1),0,1)      # patchy glow around the crater
    smo=np.maximum(cv2.GaussianBlur(wob(fil),(0,0),2.4)*(.60+.75*stre)*np.clip(.55+1.1*no(20,9),.35,1.3),.95*core*(.35+.65*stre)); hole=np.clip((rr-.42-.50*no(30,13))/.40,0,1); black=np.clip(no(19,41)*3.4-1.75,0,1)*np.clip((3.7-rr)/.8,0,1); smo=smo*(1-.9*black); return np.clip(ln*(.15+.85*hole),0,1).astype(np.float32),np.clip(smo*hole,0,1).astype(np.float32),np.maximum(black,.8*np.exp(-(rr/.8)**4)).astype(np.float32)
if __name__=='__main__':
    l,s,_=glass(); n=2048; a=int(n/2-4.6*n/20); b=int(n/2+4.6*n/20); o=np.zeros((b-a,b-a,3),np.float32)+np.array([42,34,28.]); k=np.maximum(l,s*.8)[a:b,a:b,None]; o=o*(1-k)+np.array([85,225,45.])*k; im=cv2.resize(o.astype(np.uint8),(930,930)); cv2.imwrite('out/tr4.jpg',np.hstack([cv2.imread('out/web_side.png'),im]))
