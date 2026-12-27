"""finds a twisted or wrong limb that averages hide. Every visible part of our figure: share of its pixels whose colour is NOT in the film within a few px (forward), and film pixels of a colour we do not show there (backward, given to the nearest part). python qa_limb.py KIND [step] [full.npz] -> mv/qalimb_KIND.npy (frame, view, part, size, forward, backward)"""
import sys; QP=sys.argv[:]; sys.argv=['x']; from loopcost import *; import refit,seecls,multiprocessing as mp; from mvfull import toworld; from mvclean import TL
TOL=(7,4)
def one(a):
    i,im,q=a; o=[]; S.at(im,i,RA.u_(k,i))
    for n,(v,box) in enumerate(((S.main,refit.MBX),(S.small,refit.IBX))):
        x0,y0,w,h=box; p=(seecls.main if n==0 else seecls.small)(im[y0:y0+h,x0:x0+w]); lb,ib=refit.lab(S,q,v,box,1.,n==1); lb=np.asarray(lb).copy(); ib=np.asarray(ib); ig=S.mM[y0:y0+h,x0:x0+w]>.5 if n==0 else np.zeros(lb.shape,bool); hd=S.rig.idx['Head']
        near=cv2.dilate(((lb>0)&(lb<6)&(ib!=hd)).astype(np.uint8),np.ones((25,25),np.uint8))>0; own=(lb>0)&(ib!=hd)&(ib>=0); _,ix=cv2.distanceTransformWithLabels((~own).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lut=np.zeros(ix.max()+1,int); lut[ix[own]]=ib[own]; nst=lut[ix]
        F_=np.zeros(S.rig.n); B_=np.zeros(S.rig.n); N=np.bincount(ib[own&~ig],minlength=S.rig.n)[:S.rig.n]
        for c in range(1,6):
            a_=cv2.morphologyEx(((lb==c)&(ib!=hd)&~ig).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0; b_=cv2.morphologyEx(((p==c)&near&~ig).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0; da=cv2.distanceTransform((~a_).astype(np.uint8),cv2.DIST_L2,3); db=cv2.distanceTransform((~b_).astype(np.uint8),cv2.DIST_L2,3)
            m=a_&(db>TOL[n]); F_+=np.bincount(ib[m],minlength=S.rig.n)[:S.rig.n]; m=b_&(da>TOL[n]); B_+=np.bincount(nst[m],minlength=S.rig.n)[:S.rig.n]
        for j in range(S.rig.n):
            if j!=hd: o.append((i,n,j,N[j],F_[j],B_[j]))
    return o
def runs(k,r,st,idx,top=25,out=True):
    """limbs = groups of parts; value = bad pixels / size of the whole figure in that view"""
    grp={}
    for n,j in idx.items():
        if n=='Head': continue
        g=('L ' if 'Left' in n else 'R ' if 'Right' in n else '')+('leg' if 'Leg' in n or 'Foot' in n else 'arm' if 'Arm' in n or 'Hand' in n else 'torso'); grp.setdefault(g,[]).append(j)
    fr=np.unique(r[:,0]); al=[]
    for v in(0,1):
        e=r[r[:,1]==v]; tot=np.array([e[e[:,0]==f,3].sum() for f in fr])
        for g,js in grp.items():
            m=np.isin(e[:,2],js); s=np.array([(e[m&(e[:,0]==f)][:,4:].sum()) for f in fr])/np.maximum(tot,1); sm=np.array([np.median(s[max(0,j-1):j+2]) for j in range(len(s))]); R_=[]
            if out: print(f'{k} view {v} {g:6} median {100*np.median(s):.1f} %  p90 {100*np.percentile(s,90):.1f}  p99 {100*np.percentile(s,99):.1f}')
            for j in np.nonzero(sm>.015)[0]:
                if R_ and fr[j]-R_[-1][1]<=3*st: R_[-1][1]=int(fr[j]); R_[-1][2]=max(R_[-1][2],round(100*float(sm[j]),1)); R_[-1][3]+=100*float(sm[j])*st
                else: R_.append([int(fr[j]),int(fr[j]),round(100*float(sm[j]),1),100*float(sm[j])*st])
            al+=[(round(x[3]),x[0],x[1],x[2],'big' if v==0 else 'small',g) for x in R_]
    al.sort(reverse=True)
    if out:
        for x in al[:top]: print('  sum %4d  frames %d-%d  worst %.1f %%  %s %s'%x)
    return al
if __name__=='__main__':
    k=QP[1]; st=int(QP[2]) if len(QP)>2 else 4; S,Z,G,F,IM=ctx(k); z=np.load(QP[3] if len(QP)>3 else f'mv/full_{k}.npz'); g=z['G'].copy(); g[:,1]+=float(z['f0']) if 'f0' in z.files else 0; Q=toworld(g,Z['psi'],Z['pos']); f0=int(Z['fr'][0]); fr=[i for i in range(319,5687,st)]; o=[]
    with mp.get_context('fork').Pool(3) as p:
        for a in p.imap(one,((i,im,Q[i-f0]) for i,im in frames(k,fr)),2): o+=a
    r=np.array(o,float); np.save(f'mv/qalimb_{k}.npy',r); runs(k,r,st,S.rig.idx,40)
