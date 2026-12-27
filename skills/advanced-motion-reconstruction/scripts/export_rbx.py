"""clips (world matrices of every part) -> Roblox KeyframeSequence .rbxmx for R6 and R15, no Blender needed.
clip = dict(kind, W (f,n,3,3), T (f,n,3), fps, loop, name, root=(yaw,x,z) start frame of the HumanoidRootPart, markers{name:frame}, priority)
Transform = C0^-1 . Part0^-1 . Part1 . C1 (R6: C0/C1 with the rotated axes of the stock rig, R15: axis-aligned joints)"""
import numpy as np, json; from rig import Rig; from scipy.spatial.transform import Rotation as R
PRI={'Idle':0,'Movement':1,'Action':2,'Action2':3,'Action3':4,'Action4':5}
RR=np.array([[0,0,1],[0,1,0],[-1,0,0]],float); RL=RR.T; RN=np.array([[-1,0,0],[0,0,1],[0,1,0]],float); RIG={k:Rig(k) for k in('R6','R15')}
def jrot(kind,name):
    if kind=='R15': return np.eye(3)
    return RR if 'Right' in name else RL if 'Left' in name else RN
def rest_height(kind):
    r=RIG[kind]; W,T=r.fk((0,0,0),np.repeat(np.eye(3)[None],r.n,0)); return -(T[:,1]-r.size[:,1]/2).min()
REST={k:rest_height(k) for k in RIG}
def rootcf(c,i=0):
    r=c.get('roots'); y,x,z=(c['root'] if r is None else r[i]); return R.from_euler('y',y).as_matrix(),np.array([x,REST[c['kind']],z])
def transforms(c,i):
    r=RIG[c['kind']]; W,T=c['W'][i],c['T'][i]; Hr,Ht=rootcf(c,i); o={}
    for k,n in enumerate(r.names):
        J=jrot(c['kind'],n)
        if k==0: Rr,p=Hr.T@W[0],Hr.T@(T[0]-Ht)
        else: P=r.par[k]; Rr=W[P].T@W[k]; p=W[P].T@(T[k]-T[P])-r.c0[k]+Rr@r.c1[k]
        o[n]=(J.T@Rr@J,J.T@p)
    return o
def back(c,i,tr):
    r=RIG[c['kind']]; Hr,Ht=rootcf(c,i); W=np.empty((r.n,3,3));T=np.empty((r.n,3))
    for k,n in enumerate(r.names):
        J=jrot(c['kind'],n); Rr=J@tr[n][0]@J.T; p=J@tr[n][1]
        if k==0: W[0]=Hr@Rr; T[0]=Ht+Hr@p
        else: P=r.par[k]; W[k]=W[P]@Rr; T[k]=T[P]+W[P]@(p+r.c0[k])-W[k]@r.c1[k]
    return W,T
def rbxmx(c,step=1):
    r=RIG[c['kind']]; n=iter(range(1,10**9)); out=[]; kids={k:[j for j in range(1,r.n) if r.par[j]==k] for k in range(r.n)}; mk={}; F=len(c['W'])
    for a,f in (c.get('markers') or {}).items(): mk.setdefault(int(round(f/step))*step,[]).append(a)
    tg=['X','Y','Z']+[f'R{i}{j}' for i in range(3) for j in range(3)]
    def pose(nm,M,p,w,ch): return f'<Item class="Pose" referent="RBX{next(n)}"><Properties><string name="Name">{nm}</string><CoordinateFrame name="CFrame">'+''.join(f'<{t}>{x:.5f}</{t}>' for t,x in zip(tg,[*p,*M.ravel()]))+f'</CoordinateFrame><token name="EasingDirection">0</token><token name="EasingStyle">0</token><float name="Weight">{w}</float></Properties>{ch}</Item>'
    for i in sorted(set(range(0,F,step))|{F-1}):
        t=transforms(c,i); rec=lambda k: pose(r.names[k],*t[r.names[k]],1,''.join(rec(j) for j in kids[k]))
        m=''.join(f'<Item class="KeyframeMarker" referent="RBX{next(n)}"><Properties><string name="Name">{a}</string><string name="Value"></string></Properties></Item>' for a in mk.get(i,[]))
        out.append(f'<Item class="Keyframe" referent="RBX{next(n)}"><Properties><string name="Name">Keyframe</string><float name="Time">{i/c["fps"]:.5f}</float></Properties>'+pose('HumanoidRootPart',np.eye(3),np.zeros(3),0,rec(0))+m+'</Item>')
    return ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4"><External>null</External><External>nil</External>'
      f'<Item class="KeyframeSequence" referent="RBX0"><Properties><string name="Name">{c["name"]}</string><bool name="Loop">{"true" if c.get("loop") else "false"}</bool><token name="Priority">{PRI[c.get("priority","Action")]}</token></Properties>'+''.join(out)+'</Item></roblox>')
def check(c):
    e=0
    for i in range(0,len(c['W']),3): W,T=back(c,i,transforms(c,i)); e=max(e,abs(W-c['W'][i]).max(),abs(T-c['T'][i]).max())
    return e
def save(c,folder):
    import os; os.makedirs(folder,exist_ok=True); e=check(c); assert e<1e-6,e; p=f"{folder}/{c['name']}.rbxmx"; open(p,'w').write(rbxmx(c)); return p
if __name__=='__main__':
    MK={'Hit1':15,'Hit2':38,'Hit3_Sweep':61,'Hit4_HighKick':85,'Hit5':106,'Hit6':116,'Slam':156,'End':199}; TV=np.load('fit/Ktravel.npy')[:216]
    r=RIG['R15']; Q=np.load('fit/Klock.npy'); WT=[r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()) for q in Q]; W=np.array([a for a,b in WT]);T=np.array([b for a,b in WT]); root=(np.pi,T[0,0,0],T[0,0,2])
    a=dict(kind='R15',name='KickKickSlam_R15',W=W[:216],T=T[:216],fps=60,loop=False,priority='Action2',root=root,markers=MK,travel=TV); z=np.load('fit/K6.npz')
    b=dict(kind='R6',name='KickKickSlam_R6',W=z['w'][:216],T=z['t'][:216],fps=60,loop=False,priority='Action2',root=(np.pi,z['t'][0,0,0],z['t'][0,0,2]),markers=MK,travel=TV)
    import pickle; pickle.dump([a,b],open('fit/clips_kick.pkl','wb')); print(REST,[ (check(c),save(c,'deliver/roblox')) for c in(a,b)])

    rows=''.join('\t'+', '.join(f'{v:.4f}' for v in TV[i:i+12])+',\n' for i in range(0,216,12))
    open('deliver/roblox/KickKickSlam_Travel.lua','w').write(f"""-- ModuleScript "KickKickSlam_Travel": how far (studs) the character moves FORWARD during the move, 60 values per second.
-- The animation itself stays in place; the script moves the HumanoidRootPart, then the standing foot does not slide.
-- use: root.CFrame = startCFrame * CFrame.new(0, 0, -Travel.offset(track.TimePosition))
local Travel = {{ Fps = 60, Total = {TV[-1]:.4f} }}
Travel.Values = {{
{rows}}}
function Travel.offset(t: number): number
	local v = Travel.Values
	local x = math.clamp(t * Travel.Fps, 0, #v - 1)
	local i = math.floor(x)
	local a, b = v[i + 1], v[math.min(i + 2, #v)]
	return a + (b - a) * (x - i)
end
return Travel
""")
