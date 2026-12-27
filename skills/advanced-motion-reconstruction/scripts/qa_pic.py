"""how close is the finished motion to the film? Both views, measured camera. Every visible part of our model is shifted over the film until the face colours agree best: the shift is what is left as error.
Also: outline overlap (body without head) and share of body pixels with the same face colour. python qa_pic.py KIND [step] [full.npz] -> text; raw numbers in mv/qapic_KIND.npy"""
import sys; QP=sys.argv[:]; sys.argv=['x']; from loopcost import *; import refit,seecls,multiprocessing as mp; from mvfull import toworld; from mvclean import TL
RG=(14,9)
def one(a):
    i,im,q=a; o=[]; ov=[]; S.at(im,i,RA.u_(k,i))
    for n,(v,box) in enumerate(((S.main,refit.MBX),(S.small,refit.IBX))):
        x0,y0,w,h=box; p=(seecls.main if n==0 else seecls.small)(im[y0:y0+h,x0:x0+w]); lb,ib=refit.lab(S,q,v,box,1.,n==1); lb=np.asarray(lb); ib=np.asarray(ib); W,T=S.fk(q); T=np.array(T); hgt=v.f*5/np.linalg.norm(T[0]-v.C); r=RG[n]; P=np.pad(p,r); hd=S.rig.idx['Head']; H=cv2.dilate((ib==hd).astype(np.uint8),np.ones((5,5),np.uint8))>0
        if n==0: ig=s_ig(S,box); lb=np.where(ig,0,lb); 
        a_=(lb>0)&(lb<7)&(ib!=hd)&~H; near=cv2.dilate(a_.astype(np.uint8),np.ones((41,41),np.uint8))>0; b_=(p>0)&(p<7)&~H&near&(~ig if n==0 else True); ov.append(((a_&b_).sum()/max(1,(a_|b_).sum()),(p[a_&b_]==lb[a_&b_]).mean() if (a_&b_).any() else np.nan))
        for j in range(S.rig.n):
            if j==hd: continue
            y,x=np.nonzero((ib==j)&(lb>0)&(lb<6))
            if len(y)<(160 if n==0 else 60): continue
            l=lb[y,x]
            if len(y)>1500: z=np.random.default_rng(0).choice(len(y),1500,False); y,x,l=y[z],x[z],l[z]
            best=(-1,0,0)
            for dy in range(-r,r+1):
                for dx in range(-r,r+1):
                    t=(P[y+r+dy,x+r+dx]==l).mean()-.003*np.hypot(dx,dy)
                    if t>best[0]: best=(t,dx,dy)
            d=np.hypot(best[1],best[2]) if best[0]>=.35 else np.nan; o.append((i,n,j,d,100*d/hgt,best[0],best[1],best[2]))
    return o,(i,*ov[0],*ov[1])
def s_ig(S,box): x0,y0,w,h=box; return S.mM[y0:y0+h,x0:x0+w]>.5
if __name__=='__main__':
    k=QP[1]; st=int(QP[2]) if len(QP)>2 else 6; S,Z,G,F,IM=ctx(k); z=np.load(QP[3] if len(QP)>3 else f'mv/full_{k}.npz'); g=z['G'].copy(); g[:,1]+=float(z['f0']) if 'f0' in z.files else 0; Q=toworld(g,Z['psi'],Z['pos']); f0=int(Z['fr'][0]); fr=[i for i in range(319,5687,st)]; o=[]; ov=[]
    with mp.get_context('fork').Pool(4) as p:
        for a,b in p.imap(one,((i,im,Q[i-f0]) for i,im in frames(k,fr)),2): o+=a; ov.append(b)
    r=np.array(o); ov=np.array(ov); np.save(f'mv/qapic_{k}.npy',r); np.save(f'mv/qapic_ov_{k}.npy',ov)
    def s(m,n):
        e=r[m&(r[:,1]==n)]; g=e[~np.isnan(e[:,3])]; return 'found %3.0f%%  px median %.1f p90 %.1f  %%height median %.2f p90 %.2f'%(100*len(g)/max(1,len(e)),np.median(g[:,3]),np.percentile(g[:,3],90),np.median(g[:,4]),np.percentile(g[:,4],90)) if len(g) else '-'
    def u(m): return 'outline overlap big %.0f%% small %.0f%%  same colour big %.0f%% small %.0f%%'%tuple(100*np.nanmedian(ov[m][:,[1,3,2,4]],0))
    al=np.ones(len(r),bool); print(k,'ALL','| big:',s(al,0),'| small:',s(al,1),'|',u(np.ones(len(ov),bool)))
    for n in sorted({t[2] for t in TL[k] if t[2]}):
        m=np.zeros(len(r),bool); mo=np.zeros(len(ov),bool)
        for t in TL[k]:
            if t[2]==n: m|=(r[:,0]>=t[0])&(r[:,0]<=t[1]); mo|=(ov[:,0]>=t[0])&(ov[:,0]<=t[1])
        if m.any(): print(k,n,'| big:',s(m,0),'| small:',s(m,1),'|',u(mo))
    for n,j in S.rig.idx.items():
        if (r[:,2]==j).any(): print(k,n,'| big:',s(r[:,2]==j,0),'| small:',s(r[:,2]==j,1))
