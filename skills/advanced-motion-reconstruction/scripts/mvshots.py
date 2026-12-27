"""one-shot clips and one-segment loops cut out of the cleaned whole track (mv/full_KIND.npz), plus the cycle loops -> one clip list per rig.
python mvshots.py KIND -> mv/clips_KIND.pkl (clips in HumanoidRootPart space: root part at x=z=0, facing -z)"""
import sys,pickle,glob; from mvloops import *
def groups(kind):
    t=[tuple(x) for x in TL[kind]]; G=[]; i=0; cl=lambda k:'' .join(c for c in k.split('+') if c in 'WASD'); used={}
    def add(n,a,b,**k): used[n]=used.get(n,0)+1; G.append(dict(name=n if used[n]==1 else f'{n}_{used[n]}',a=a,b=b,**k))
    while i<len(t):
        a,b,n,k=t[i]; j=i
        if n=='Jump': 
            while j+1<len(t) and t[j+1][2]=='Jump': j+=1
            d=cl(k) or 'Up'; add(f'Jump_{d}',a,t[j][1],pr='Action')
        elif n=='Land': 
            while j+1<len(t) and t[j+1][2]=='Land' and t[j+1][3]==k: j+=1
            add('Land_'+(cl(k) or 'Up'),a,min(t[j][1]+4,t[j][1]+4),pr='Action')
        elif n=='Dash':
            while j+1<len(t) and t[j+1][2]=='Dash': j+=1
            d=cl(k); run=i>0 and t[i-1][2]=='Run'; add(('RunDash_' if run else 'Dash_')+d,a-1,t[j][1]+4,pr='Action')
        elif n=='Stop' : add('Stop',a,b,pr='Action')
        elif n=='Turn': add('Turn',a,b,pr='Movement')
        elif n=='Fall': add('Fall_'+(cl(k) or 'Up'),a,b,pr='Movement')
        elif n=='Fly': add('FlySeg_'+(k.replace('+','') or 'Hover'),a,b,pr='Movement')
        elif n=='Climb' and k=='' and a>4300: add('Climb_LedgeUp',a-62,b,pr='Action')
        elif n=='Crouch' and k=='Ct' : add('Crouch_Down',a-3,a+22,pr='Movement')
        i=j+1
    return G
def shots(kind):
    z=dict(np.load(f'mv/full_{kind}.npz')); f0=int(z['fr'][0]); f1=int(z['fr'][-1]); out=[]
    for g in groups(kind):
        if g['a']<f0 or g['b']>f1: print('skip',g['name']); continue
        s=slice(g['a']-f0,g['b']-f0+1); Q=z['G'][s].copy(); st=np.linalg.norm(np.diff(feats(kind,Q),axis=0),axis=1); y=-z['fy'][s]; out.append(dict(kind=kind,name=g['name'],Q=Q,fps=60.,loop=False,priority=g['pr'],speed=0.,src=(g['a'],g['b']),rise=float(y.max()-y[0]),travel=(z['pos'][s][-1]-z['pos'][s][0]).tolist(),rep=dict(frames=len(Q),step=(float(np.median(st)),float(st.max())))))
    return out
def finish(kind,c):
    W,T=world(kind,c['Q']); return dict(kind=kind,name=c['name'],W=np.array(W),T=np.array(T),fps=c['fps'],loop=c['loop'],priority=c['priority'],root=(0.,0.,0.),speed=c.get('speed',0.),src=c['src'],rep=c['rep'],rise=c.get('rise',0.),travel=c.get('travel'),dir=c.get('dir'))
if __name__=='__main__':
    kind=sys.argv[1]; C=[]
    for g in('Idle','Walk','Run','Sprint','Crouch','Climb','Fly'):
        p=f'mv/loops_{kind}_{g}.pkl'
        if os.path.exists(p): C+=pickle.load(open(p,'rb'))
    C+=shots(kind); O=[finish(kind,c) for c in C]; pickle.dump(O,open(f'mv/clips_{kind}.pkl','wb')); print(kind,len(O),[(o['name'],len(o['W']),round(float(o['rep']['step'][1]),2)) for o in O])
