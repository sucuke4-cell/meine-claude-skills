"""camera path from the painted map: python loctrack.py KIND a b out.npy [geometry.npz]   rows: frame, h, psi, camx, camz, err, n points
prediction = last measured place + step of the old path; prior only as strong as needed when few lines are visible"""
import sys; CC=sys.argv[:]; from locate import *; import locate as L_
def setup(k): Z=loadz(k); C0=mainv(Z,0).C-np.r_[Z['pos'][0][0],0,Z['pos'][0][1]]; return Z,C0
def geom(f=None):
    if f and os.path.exists(f): g=np.load(f); return [float(g['s']),list(g['rings']),float(g['a0']),float(g['sq']),float(g['sr'])],float(g['pitch']),float(g['f'])
    return G0,P0,F0_
def rel(Z,C0,j): psi=Z['psi'][j]; c=R.from_euler('y',psi).as_matrix()@C0; return np.array([psi,c[0]+Z['pos'][j][0],c[2]+Z['pos'][j][1]])
if __name__=='__main__':
    k,a,b,out=CC[1],int(CC[2]),int(CC[3]),CC[4]; G,pitch,f=geom(CC[5] if len(CC)>5 else 'fit/map.npz'); Z,C0=setup(k); f0=int(Z['fr'][0]); air=Z['air']; O=[]; u=None; H0=float(np.load('fit/map.npz')['h_'+k]) if os.path.exists('fit/map.npz') else 7.15
    for i,im in frames(k,range(a,b+1)):
        j=i-f0; rr=rel(Z,C0,j); old=-Z['fy'][j]*(1.1 if air[j] else 0)+H0
        if u is None: u0=np.r_[old,rr[0],rr[1],rr[2]-1.03 if k=='R15' and a==0 else rr[2]]
        else:
            d=rr-pr_; dp=u[1]-pr_[0]; c,s=np.cos(dp),np.sin(dp); st=np.array([c*d[1]+s*d[2],-s*d[1]+c*d[2]]); u0=np.r_[u[0]+(old-ho_),u[1]+d[0],u[2:]+st]
            if not air[j]: u0[0]=H0
        sg=np.array([.02 if not air[j] else .6,np.radians(1.),.35,.35]); x,y=points(im,None,1600); q=u0; e=np.nan; n=0
        if len(x)>60:
            L,ok,_=local(x,y,pitch,f,640.,360.); L=L[ok]; w=weight(L,u0[0],f); n=len(L); o=least_squares(resid,u0,args=(L,w,G,u0,sg*np.sqrt(max(1,1))),x_scale=[.3,.02,.5,.5],max_nfev=40); q=o.x; e=float(np.mean(resid(q,L,w,G)**2))
        O.append([i,*q,e,n]); u=q; pr_=rr; ho_=old
        if (i-a)%200==0: np.save(out,np.array(O)); print(i,'h %.3f psi %.2f/%.2f'%(q[0],np.degrees(q[1]),np.degrees(rr[0])),'cam',q[2:].round(2),'old',rr[1:].round(2),'err %.2f n %d'%(e,n),flush=True)
    np.save(out,np.array(O)); print('done')
