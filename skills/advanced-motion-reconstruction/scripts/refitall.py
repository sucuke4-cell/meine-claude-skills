"""refit of the whole take with the measured cameras: python refitall.py KIND a b out.npz [src.npz]. chunks of 24 frames, inside a chunk every frame also starts from its neighbour"""
import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA; import time
LB=0
CP=np.load('fit/campath.npy')
TUN={'R6':np.zeros(4),'R15':np.zeros(4)}   # (tried: an own small-camera offset in the tunnel; it only hid a body that sits further forward)
def u_(k,i): w=float(np.clip((i-3238)/16,0,1)*np.clip((3496-i)/16,0,1)); return BASE+[CP[0 if k=='R6' else 1][i],0,0,0]+TUN[k]*w
def chunk(a):
    k,L=a; S=MV(k,Z); o=[]; pv=pp=None; hist=[]
    for i,img in L:
        q0=Z['Gw'][int(i-Z['fr'][0])]; S.at(img,i,u_(k,i)); c0=S.ch(q0); ex=[]
        if pv is not None: ex.append(pv)
        if pp is not None: ex.append(S.retract(pv,.8*S.diff(pv,pp)))
        r=solve(S,q0,0,ex); lim=max(1.35,1.2*np.median(hist[-10:]) if len(hist)>3 else 0)
        if r[0]>(lim if LB else 2.4):
            r2=solve(S,r[1],70,(),i)
            if r2[0]<r[0]*.97: r=r2
        q,_=S.fit([r[1]],levels=((.5,1.1,3),(.5,.9,4))); c=S.ch(q)
        if sum(c)<r[0]: r=(sum(c),q,c)
        pp,pv=pv,r[1]; hist.append(r[0]); o.append((i,r[1],r[2],c0))
    return o
if __name__=='__main__':
    K,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; Z=loadz(K,sys.argv[5] if len(sys.argv)>5 else None); b=min(b,int(Z['fr'][-1])); t=time.time(); D={}
    def gen():
        L=[]
        for i,im in frames(K,range(a,b+1)):
            L.append((i,im))
            if len(L)==24: yield K,L; L=[]
        if L: yield K,L
    def save(): f=sorted(D); np.savez(out,fr=np.array(f),Q=np.array([D[i][0] for i in f]),c=np.array([D[i][1] for i in f]),c0=np.array([D[i][2] for i in f]))
    with mp.get_context('fork').Pool(4) as p:
        for n,o in enumerate(p.imap(chunk,gen(),1)):
            for i,q,c,c0 in o: D[i]=(q,c,c0)
            x=np.array([c for _,_,c,_ in o]).mean(0); y=np.array([c for _,_,_,c in o]).mean(0); print(K,o[0][0],'old %.2f+%.2f new %.2f+%.2f'%(*y,*x),round((time.time()-t)/60,1),'min',flush=True)
            if n%5==0: save()
    save(); print('done')
