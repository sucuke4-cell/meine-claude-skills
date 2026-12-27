import sys; from fitT import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; import json
def load(kind,parts='gabcdefijklm'):
    D={}
    import os
    for p in parts:
        f=f'mv/{kind}_{p}.npy'
        if os.path.exists(f):
            for r in np.load(f): 
                i=int(r[0])
                if i not in D or r[-1]<D[i][-1]: D[i]=r
    import glob
    for f in sorted(glob.glob(f'mv/{kind}_h_*.npy')):
        for r in np.load(f): D[int(r[0])]=r
    for f in sorted(glob.glob(f'mv/{kind}_p_*.npy'))+sorted(glob.glob(f'mv/{kind}_q_*.npy')):
        for r in np.load(f): D[int(r[0])]=r
    E={}
    for f in sorted(glob.glob(f'mv/cl_{kind}_*.npy')+glob.glob(f'mv/lib_{kind}_*.npy')):   # climbing: small camera at 76 deg
        for r in np.load(f):
            i=int(r[0])
            if i not in E or r[-2]<E[i][-1]: E[i]=r[:-1]
    D.update({i:r for i,r in E.items() if climbing(kind,i)})
    for f in sorted(glob.glob(f'mv/{kind}_c_[0-9]*.npy')):
        for r in np.load(f): D[int(r[0])]=r
    return D
def climbing(kind,i): return 3593<=i<=3650 or 3772<=i<=4508 if kind=='R6' else 3545<=i<=3650 or 3772<=i<=4508
if __name__=='__main__':
    kind,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; D=load(kind); fr=[i for i in range(a,b+1) if i in D]; F=Fitter(kind); nm=F.rig.idx; TL=json.load(open('timeline_moveset.json'))[kind]
    P=['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'] if kind=='R6' else ['LowerTorso','UpperTorso','LeftUpperArm','RightUpperArm','LeftUpperLeg','RightUpperLeg','LeftLowerLeg','RightLowerLeg','LeftLowerArm','RightLowerArm']
    fig,ax=plt.subplots(len(P)+1,1,figsize=(24,2.1*(len(P)+1)),sharex=True); WT=[F.fk(D[i][1:-4]) for i in fr]
    for x,p in zip(ax,P):
        k=nm[p]; e=np.array([R.from_matrix(W[k]).as_euler('YXZ',degrees=True) for W,T in WT]); [x.plot(fr,np.where(abs(e[:,j])>120,np.nan,e[:,j]),c,lw=1) for j,c in enumerate('bgr')]; x.set_ylabel(p); x.grid()
    r=np.array([D[i][1:4] for i in fr]); [ax[-1].plot(fr,r[:,j]-np.median(r[:,j]),c) for j,c in enumerate('bgr')]; ax[-1].plot(fr,[D[i][-1]/200-1 for i in fr],'k:'); ax[-1].grid()
    for x in ax: [x.axvline(t[0],color='m') for t in TL if a<=t[0]<=b]
    for t in TL:
        if a<=t[0]<=b: ax[0].text(t[0],ax[0].get_ylim()[1],f'{t[2]} {t[3]}')
    plt.tight_layout(); plt.savefig(out,dpi=60)
