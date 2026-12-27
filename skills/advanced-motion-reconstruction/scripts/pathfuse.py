"""new path (heading, place, height) for the solver file from loc3 -> fit/path_KIND.npz (psi,pos,fy,w). python pathfuse.py KIND l3.npy [floor correction]
world scale: the joints are 10 studs; the figure's own scale (feet on the floor) differs by k"""
import sys; GG_=sys.argv[:]; from mvcam import *; sys.argv=GG_
from scipy.ndimage import median_filter,gaussian_filter1d
STAND={'R15':(4494,4548),'R6':(4494,4547)}; LEAVE={'R15':4614,'R6':4613}   # standing on top of the wall; frame of the jump off it
RUNV=25.
def lq(y,w,hw=5,deg=2,seg=None):
    """weighted local quadratic smoothing"""
    n=len(y); o=np.zeros_like(y); t=np.arange(-hw,hw+1); g=np.exp(-.5*(t/(hw*.5))**2)
    for i in range(n):
        j=np.clip(i+t,0,n-1); ok=(i+t>=0)&(i+t<n); ok=ok&(seg[j]==seg[i]) if seg is not None else ok; u=w[j]*g*ok; A=np.stack([t**d for d in range(deg+1)],1).astype(float); B=A*u[:,None]; c=np.linalg.solve(A.T@B+np.diag([1e-9,1e-7,1e-5]),B.T@y[j]); o[i]=c[0]
    return o
def sharp(y,w,seg=None):
    """smooth where the motion is smooth, close to the measurement where it starts or stops suddenly (dash)"""
    a=lq(y,w,5,2,seg); b=lq(y,w,2,2,seg); from scipy.ndimage import maximum_filter1d; r=maximum_filter1d(median_filter(np.abs(b-a),3),7); g=np.clip((r-.03)/.05,0,1); g=gaussian_filter1d(g,1.); return a+(b-a)*g
def photo(k,K):
    """frames 4466-4624 (end of the climb, top of the wall, first run, take-off) measured with photo.py from both sides"""
    a,b=[np.load(f'fit/ph_{k}_{q}.npy') for q in 'fb']; D={}
    for r in np.concatenate([a,b]): D.setdefault(int(r[0]),[]).append(r[1:])
    f=np.array(sorted(D)); return f,np.array([np.average(np.array(D[i])[:,:4],axis=0,weights=np.exp(8*(np.array(D[i])[:,5]+np.array(D[i])[:,6]))) for i in f])
def fuse(k,O,F0):
    Z=loadz(k); n=len(Z['fr']); x0,z0,y0=Z['ref']; C0=np.array([-x0,-y0,-z0]); hc=-y0-F0; K=hc/7.15; psi=np.full(n,np.nan); cam=np.full((n,2),np.nan); h=np.full(n,np.nan); f=O[:,0].astype(int)-int(Z['fr'][0]); good=np.ones(len(O),bool)
    psi[f],cam[f],h[f]=O[:,2],O[:,3:5]*K,O[:,1]*K-hc; w=np.zeros(n); w[f]=np.where(good,1.,0.); w=np.where(median_filter(w,9)>0,w,0)
    M=lambda p:np.stack([np.cos(p)*C0[0]+np.sin(p)*C0[2],-np.sin(p)*C0[0]+np.cos(p)*C0[2]],1)
    P=cam-M(psi); i=np.nonzero(w>0)[0]
    # missing parts: old steps, turned and shifted so that both ends fit
    op,oP,oh=Z['psi'],Z['pos']*K,-Z['fy']; dp=np.interp(np.arange(n),i,psi[i]-op[i]); Pn=np.zeros((n,2)); Pn[0]=0; d=np.diff(oP,axis=0); c,s=np.cos(dp[1:]),np.sin(dp[1:]); st=np.stack([c*d[:,0]+s*d[:,1],-s*d[:,0]+c*d[:,1]],1); Pn[1:]=np.cumsum(st,0); off=np.stack([np.interp(np.arange(n),i,P[i,a]-Pn[i,a]) for a in(0,1)],1)
    m=w>0; psi=np.where(m,psi,op+dp); P=np.where(m[:,None],P,Pn+off); air=Z['air']|Z['climb']; rat=np.interp(np.arange(n),i,np.where(oh[i]>1.5,h[i]/np.maximum(oh[i],1.5),np.nan) if False else np.zeros(len(i))); hn=np.where(m,h,oh)
    fr=Z['fr'].astype(int); TOP=24.38*K; ex=np.zeros(n)
    if os.path.exists(f'fit/ph_{k}_f.npy') and os.path.exists(f'fit/ph_{k}_b.npy'):
        f_,V=photo(k,K); g=(f_>=4471)&(f_<=4620); f_,V=f_[g],V[g]; psi[f_],P[f_],hn[f_]=V[:,0],V[:,1:3],V[:,3]; m[f_]=True; ex[f_]=1
        st0,st1=STAND[k]; q=(fr>=st0)&(fr<=st1); c0=np.median(P[q],0); psi[q]=np.median(psi[q]); P[q]=c0   # standing: no drift
        for a_,b_ in((4462,st0),): r_=np.arange(a_,b_); u=(r_-a_)/(b_-a_); d0=c0-V[f_==st0,1:3][0]; P[r_]+=u[:,None]*u[:,None]*d0
    # robust smoothing: outliers against the median get no weight
    ww=np.where(m,1.,.15)
    for y in(psi,P[:,0],P[:,1],hn): e=np.abs(y-median_filter(y,7)); ww*=1/(1+(e/(4*np.median(e[m])+1e-4))**2)
    # height: take-off and landing are corners, no smoothing across them. levels: floor 0, top of the wall
    a0,b0=STAND[k][0],LEAVE[k]; lev=np.where((fr>=a0)&(fr<b0),TOP,0.); hn=np.where((fr>=a0)&(fr<b0),TOP,hn); st=np.abs(hn-lev)<.14; e=np.nonzero(np.diff(st.astype(int)))[0]+1; b=np.r_[0,e,n]
    for x,y in zip(b[:-1],b[1:]):
        if y-x<4 and x>0 and y<n: st[x:y]=st[x-1]
    seg=np.r_[0,np.cumsum(np.diff(st.astype(int))!=0)]; ww=np.maximum(ww,.02)
    S=np.stack([sharp(y,ww) if q else lq(y,ww,5) for q,y in enumerate((psi,P[:,0],P[:,1]))]+[lq(hn,np.where(m,1.,.15),4,2,seg)],1)
    if ex.any():   # on top of the wall there are few marks: place smoothed over a longer time (heading is sharp)
        i0,i1=STAND[k][1]-int(fr[0]),LEAVE[k]+2-int(fr[0]); r_=np.arange(i0,i1+1); sp=RUNV*K/60*(1-np.exp(-(r_-i0)/5.5)); p_=S[r_,0]; X=S[i0,1:3]+np.cumsum(sp[:,None]*np.stack([-np.sin(p_),-np.cos(p_)],1),0)   # it runs where it looks (true everywhere else in the film) with 25 studs/s
        er=S[i1,1:3]-X[-1]; med=np.median(np.linalg.norm(S[r_,1:3]-X,axis=1)); print(k,'run on the wall: closing error of the calculated way',er.round(2),'median distance to the measured places %.2f'%med); u=np.cumsum(sp)/sp.sum(); S[r_,1:3]=X+u[:,None]*er
    S[:,3]=np.where(st,lev,S[:,3]); return dict(psi=S[:,0],pos=S[:,1:3],h=S[:,3],on=st,w=w,K=K,h_raw=h,old_h=oh)
if __name__=='__main__':
    k=GG_[1]; O=np.load(GG_[2]); F0=float(np.load(f'fit/fy0_{k}.npy')) if os.path.exists(f'fit/fy0_{k}.npy') else .11; r=fuse(k,O,F0); np.savez(f'fit/path_{k}.npz',**r); m=r['w']>0; Z=loadz(k); print(k,'scale',round(r['K'],4),'measured',m.mean().round(3))
    b=np.nonzero(~m)[0]; g=[]; 
    for x in b: 
        if g and x-g[-1][1]<=3: g[-1][1]=x
        else: g.append([x,x])
    print('gaps',[(int(x),int(y)) for x,y in g if y-x>4])
    v=np.gradient(r['pos'],axis=0)*60
    for a,b_,n,q in TL[k]:
        if n in('Walk','Run','Sprint','Crouch') and b_-a>20: s=np.linalg.norm(v[a+14:b_-2],axis=1); print(n,q,a,'speed %.1f +- %.1f'%(np.median(s),s.std()),end=' | ')
    print()
