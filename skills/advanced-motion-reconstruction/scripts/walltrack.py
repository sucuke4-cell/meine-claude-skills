"""frame by frame registration of the film on the wall; the wall picture grows sharper on the way. python walltrack.py -> fit/wallsharp.npz, fit/wallshift_{R6,R15}.npy (frame, dx, dy in studs, conf)"""
from wallsharp import *
class Mo:
    def __init__(s):
        z=np.load('fit/wallmap.npz'); s.M=cv2.resize(z['M'].astype(np.float32),(NX,NY),interpolation=cv2.INTER_CUBIC); s.W=np.full((NY,NX),1e-3,np.float32); s.B=np.zeros((NY,NX),np.float32); s.up()
    def up(s): s.g=hp(cv2.cvtColor(s.M.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32))
    def add(s,w,ok,q,k=1.):
        a=np.where(ok,(q/42.)**6,0).astype(np.float32)*k; new=ok&(q>s.B*1.25); s.W[new]=0; s.B=np.where(new,q,s.B); a=np.where(ok&(q>s.B*.85),a,0); s.M=(s.M*s.W[...,None]+w*a[...,None])/np.maximum(s.W+a,1e-9)[...,None]; s.W=np.minimum(s.W+a,12.); s.up()
def reg(M,im,v,K,fy,dx,dy,n=2):
    for _ in range(n):
        w,ok,q=un(im,v,K,fy,dx,dy)
        if ok.sum()<40000: return dx,dy,0.,w,ok,q
        ys,xs=np.nonzero(ok); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); m=cv2.erode(ok.astype(np.uint8),np.ones((25,25),np.uint8)).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),6)
        g=hp(cv2.cvtColor(w.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)).clip(-40,40)*m; r=M.g.clip(-40,40)*m; g=g[y0:y1,x0:x1]; r=r[y0:y1,x0:x1]
        F=np.fft.rfft2(g); G=np.fft.rfft2(r); c=np.fft.irfft2(np.conj(G)*F,s=g.shape); nn=np.sqrt((g*g).sum()*(r*r).sum())+1e-9; c/=nn; S=int(.35*RR); C=np.block([[c[-S:,-S:],c[-S:,:S+1]],[c[:S+1,-S:],c[:S+1,:S+1]]]); j=np.unravel_index(C.argmax(),C.shape); cf=float(C[j]); yy,xx=j
        def sub(a,b,e): d=a-2*b+e; return 0. if abs(d)<1e-9 else float(np.clip(.5*(a-e)/d,-.5,.5))
        sy=yy-S+(sub(C[yy-1,xx],C[yy,xx],C[yy+1,xx]) if 0<yy<2*S else 0); sx=xx-S+(sub(C[yy,xx-1],C[yy,xx],C[yy,xx+1]) if 0<xx<2*S else 0); dx,dy=dx-sx/RR,dy+sy/RR   # g(x)=r(x-s): the wall must move the other way
        if max(abs(sx),abs(sy))<.6: break
    return dx,dy,cf,w,ok,q
def run(k,a,b,M,o,upd,st=(0.,0.),step=1):
    Z=loadz(k); K=float(np.load(f'fit/path_{k}.npz')['K']); f0y=float(np.load(f'fit/fy0_{k}.npy')); dx,dy=st; vx=vy=0.
    for i,im in frames(k,range(a,b)):
        v=mainv(Z,i); fy=f0y+float(Z['fy'][i-int(Z['fr'][0])]); d=reg(M,im,v,K,fy,dx+vx,dy+vy)
        if d[2]>.25: vx,vy=.5*vx+.5*(d[0]-dx),.5*vy+.5*(d[1]-dy); dx,dy=d[0],d[1]; 
        if d[2]>.3 and upd and i%3==0: w,ok,q=un(im,v,K,fy,dx,dy); M.add(w,ok,q)
        o.append((i,dx,dy,d[2],float(np.median(d[5][d[4]])) if d[4].any() else 0))
        if i%40==0: print(k,i,'dx %.3f dy %.3f conf %.2f px %.1f'%o[-1][1:],flush=True)
if __name__=='__main__':
    M=Mo(); o=[]; run('R15',3500,4180,M,o,True); np.save('fit/wallshift_R15.npy',np.array(o)); np.savez('fit/wallsharp.npz',M=M.M,W=M.W,B=M.B); cv2.imwrite('out/z8.png',M.M.clip(0,255).astype(np.uint8))
    o=[]; run('R6',3500,4180,M,o,True); np.save('fit/wallshift_R6.npy',np.array(o)); np.savez('fit/wallsharp.npz',M=M.M,W=M.W,B=M.B); cv2.imwrite('out/z8.png',M.M.clip(0,255).astype(np.uint8))
