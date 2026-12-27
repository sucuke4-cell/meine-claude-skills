"""whole take from the later solves. MVSRC=fit/sm_%s.npz python mvbuild2.py KIND
poses: fit/sm_KIND.npz (root frame); travel, heading, heights: absolute path measured on the painted floor and the wall (fit/path_KIND.npz, pathfuse.py).
The measured height of the feet stays (the original really floats a little in some steps): only soles that stand still on the floor are set exactly onto it, nothing goes below it."""
import sys,os; from mvfull import *; import contactfix; from kneeup import kneeup
def low2(kind,G): W,T=world(kind,G); return soles(kind,W,T)[1]
def go(kind):
    z=dict(np.load(f'fit/Zsolve_{kind}.npz')); P=np.load(f'fit/path_{kind}.npz'); s=np.load(MVSRC%kind); fr=s['fr'].astype(int); N=len(fr); assert (fr==z['fr'][:N]).all(); F0=float(np.load(f'fit/fy0_{kind}.npy')); k=1.
    for q in('G','psi','pos','fy','wl','climb','air','c'): z[q]=z[q][:N]
    z.update(fr=fr,psi=P['psi'][:N],pos=P['pos'][:N],fy=-P['h'][:N],top=24.38*float(P['K']),ref=z['ref']+np.array([0,0,F0])); z['climb']=z['climb'].astype(bool)|((fr>4440)&(fr<4494)); z['air']=~P['on'][:N].astype(bool)&~z['climb']
    psi,pos,air,climb=z['psi'],z['pos'],z['air'],z['climb']; name=[next((x[2] for x in TL[kind] if x[0]<=f<=x[1]),'') for f in fr]; gr=~air&~climb; i=np.arange(N); G=s['G'].copy(); G[:,1]-=F0
    G=repair(kind,G); G=headfix(kind,G,name); lo=low2(kind,G); body=np.linalg.norm(np.gradient(pos,axis=0),axis=1)*60
    def stance(G,h):
        W,T=world(kind,toworld(G,psi,pos)); P,lo=soles(kind,W,T); sp=np.linalg.norm(np.gradient(P,axis=0)[:,:,[0,2]],axis=2)*60; return [spans((lo[:,f]<h)&gr&(gaussian_filter1d(sp[:,f],1.)<np.maximum(3.,.5*body))) for f in(0,1)],P,lo
    # slow error of the body height: the standing soles have to lie on the floor
    for h in(.2,.15):
        ST,P,lo=stance(G,h); w=np.zeros(N); e=np.zeros(N)
        for f in(0,1):
            for a,b in ST[f]:
                for x in range(a,b+1):
                    if w[x]==0 or lo[x,f]<e[x]: e[x]=lo[x,f]; w[x]=1
        print(kind,'height of standing soles: frames',int(w.sum()),'median %.3f p5 %.3f p95 %.3f'%tuple(np.percentile(e[w>0],[50,5,95]))); g=lambda v:gaussian_filter1d(v,10.); m=np.clip(g(e*w)/(g(w)+.15),-.04,.04)*(1 if h==.15 else 0); G[:,1]-=m
    if os.environ.get('BODYDRIFT','0')=='1':
        import bodydrift as BD; from mvcam import mainv; import mvcam; Zc=mvcam.loadz(kind) if hasattr(mvcam,'loadz') else z; Qw=toworld(G,psi,pos); view=np.array([(lambda v:(pos[j]-np.array([v.C[0],v.C[2]])))(mainv(Zc,int(fr[j]))) for j in range(N)]); BD.report(kind,Qw,gr,'before'); b=BD.shift(kind,Qw,gr,view,sa=float(os.environ.get('SA','.12')),sp_=float(os.environ.get('SP','.05')),cap=float(os.environ.get('CAP','.35'))); Qw[:,0]+=b[:,0]; Qw[:,2]+=b[:,1]; BD.report(kind,Qw,gr,'after '); print(kind,'body shifted: median %.3f p95 %.3f max %.3f studs'%tuple(np.percentile(np.linalg.norm(b,axis=1),[50,95,100]))); G=toworld(Qw,psi,pos,-1)
    Wd=kneeup(kind,toworld(G,psi,pos),gr); Pn=contactfix.fix(kind,Wd,gr,.09,.045,6,.07); print(kind,'feet moved: p99 %.3f max %.3f studs'%tuple(np.percentile(np.linalg.norm(np.array(world(kind,Pn)[1])-np.array(world(kind,Wd)[1]),axis=2).max(1),[99,100]))); Pn=kneeup(kind,Pn,gr)
    G=toworld(Pn,psi,pos,-1); W,T=world(kind,G); L=low(kind,W,T)[...,1].min(-1); L[:,[j for q,j in FT[kind].rig.idx.items() if q.endswith('LowerLeg')]]+=float(os.environ.get('SHINTOL','.06')); y=L.min(1)*gr; bad=np.nonzero(y<-.02)[0]; print(kind,'below the floor > .02:',len(bad),[(int(fr[x]),FT[kind].rig.names[int(L[x].argmin())],round(float(y[x]),2)) for x in bad[::max(1,len(bad)//12)]])
    up=np.maximum(0,-y); up=np.maximum(up,gaussian_filter1d(np.maximum.reduce([np.roll(up,j) for j in range(-2,3)]),1.5)); G[:,1]+=up; lo=low2(kind,G); print(kind,'grounded frames with both feet higher than .15:',round(float((lo[gr].min(1)>.15).mean()),3)); z.update(G=G,c=s['c'].sum(1),f0=F0,k=k); np.savez(os.environ.get('OUTF','mv/full_%s.npz')%kind,**z)
if __name__=='__main__': go(sys.argv[1])
