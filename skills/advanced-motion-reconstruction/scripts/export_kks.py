"""Kick-Kick-Slam -> Roblox files: attacker R15 / R6 (in place + travel table) and the opponent's reaction R15 / R6 (rigid tilt, knock-back and fall, everything in the root joint)
python export_kks.py   (needs fit/Klock.npy, fit/K6.npz, fit/Dworld.npy, fit/Ktravel.npy) -> deliver/roblox, fit/clips_kick.pkl"""
import pickle; from export_rbx import *
N=216; TV=np.load('fit/Ktravel.npy')[:N]; D=np.load('fit/Dworld.npy')[:N]
MK={'Hit1':14,'Hit2':37,'Hit3_Sweep':62,'Hit4_HighKick':85,'Hit5':104,'Hit6':114,'Slam':156,'End':199}
OFF=float(D[0,2]+TV[0])       # the opponent's own zero -> world of the attacker clip
r=RIG['R15']; Q=np.load('fit/Klock.npy')[:N]; WT=[r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()) for q in Q]; W=np.array([a for a,b in WT]); T=np.array([b for a,b in WT]); z=np.load('fit/K6.npz')
c=dict(fps=60,loop=False,priority='Action2',markers=MK,travel=TV)
a=dict(c,kind='R15',name='KickKickSlam_R15',W=W,T=T,root=(np.pi,T[0,0,0],T[0,0,2])); b=dict(c,kind='R6',name='KickKickSlam_R6',W=z['w'][:N],T=z['t'][:N],root=(np.pi,z['t'][0,0,0],z['t'][0,0,2]))
def opponent(kind):
    g=RIG[kind]; w,t=g.fk((0,0,0),np.repeat(np.eye(3)[None],g.n,0)); t=t.copy(); t[:,1]-=(t[:,1]-g.size[:,1]/2).min(); t[:,[0,2]]-=t[0,[0,2]]; back=max(t[k,2]+g.size[k,2]/2 for k in range(g.n) if t[k,1]<1.1); W=[];T=[]
    for i,(th,y,zz) in enumerate(D):
        M=R.from_euler('x',th).as_matrix(); p=np.array([0,0,back]); W.append(np.repeat(M[None],g.n,0)); T.append((t-p)@M.T+p+[0,y,zz+TV[i]-(D[0,2]+TV[0])])
    T=np.array(T); low=min((T[i,k,1]-np.abs(W[i][k][1])@g.size[k]/2) for i in range(N) for k in range(g.n)); print(kind,'opponent lowest point',round(float(low),3),'last pitch deg',round(float(np.degrees(D[-1,0])),1),'way back',round(float(T[-1,0,2]),2))
    return dict(kind=kind,name=f'KickKickSlam_Opponent_{kind}',W=np.array(W),T=T,fps=60,loop=False,priority='Action2',root=(0.,0.,0.),markers=MK,opponent=True)
o15,o6=opponent('R15'),opponent('R6'); d0=-(D[0,2]+TV[0]); print('distance attacker root -> opponent root at the start',{k['kind']:round(float(-k['root'][2]-TV[0]-d0),3) for k in(a,b)},'sideways',{k['kind']:round(float(k['root'][1]),3) for k in(a,b)})
pickle.dump([a,b,o15,o6],open('fit/clips_kick.pkl','wb'))
for k in(a,b,o15,o6): print(k['name'],'round trip error',check(k),save(k,'deliver/roblox'))
rows=''.join('\t'+', '.join(f'{v:.4f}' for v in TV[i:i+12])+',\n' for i in range(0,N,12)); s=open('deliver/roblox/KickKickSlam_Travel.lua').read(); i,j=s.index('local Travel = {'),s.index('Travel.Values = {'); e=s.index('}\n',j)
open('deliver/roblox/KickKickSlam_Travel.lua','w').write(s[:i]+f'local Travel = {{ Fps = 60, Total = {TV[-1]:.4f} }}\nTravel.Values = {{\n{rows}'+s[e:])
for k in(o15,o6): k['T']=k['T']+np.array([0,0,OFF])     # Blender file: both figures in one world
pickle.dump([a,b,o15,o6],open('fit/clips_kick_blend.pkl','wb')); print('opponent zero in the world',round(OFF,3))
