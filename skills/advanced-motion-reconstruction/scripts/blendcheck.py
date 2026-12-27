"""opens the finished .blend and compares the posed boxes with the calculation. BLENDERPYTHON blendcheck.py file.blend clips.pkl KIND ["" Opponent_]"""
import sys,pickle,numpy as np,bpy; sys.path.insert(0,'.')
try: import numba
except ImportError:
    import types; nb=types.ModuleType('numba'); nb.njit=lambda *a,**k:(a[0] if a and callable(a[0]) else (lambda f:f)); sys.modules['numba']=nb
from rig import Rig
f,p,k=sys.argv[1:4]; bpy.ops.wm.open_mainfile(filepath=f); o_=(sys.argv[5] if len(sys.argv)>5 else "")+k; ob=bpy.data.objects[o_+'_Rig']; me=bpy.data.objects[o_+'_Body']; r=Rig(k); C=pickle.load(open(p,'rb')); CONV=np.array([[1,0,0],[0,0,-1],[0,1,0]],float); print(k,'actions',len(bpy.data.actions),'clips',len(C)); worst=(0,)
G=[g.name for g in me.vertex_groups]; vg=np.array([[g.group for g in v.groups][0] for v in me.data.vertices]); sc=bpy.context.scene
for c in C[::4]+C[-1:]:
    a=bpy.data.actions[c['name']]; ob.animation_data.action=a
    if hasattr(ob.animation_data,'action_slot') and len(a.slots): ob.animation_data.action_slot=a.slots[0]
    N=len(c['W'])
    for i in sorted({0,N//3,N//2,N-1}):
        x=i*60./c['fps']; sc.frame_set(int(x),subframe=x-int(x)); dg=bpy.context.evaluated_depsgraph_get(); e=me.evaluated_get(dg).to_mesh(); V=np.array([v.co for v in e.vertices])
        for j,n in enumerate(G): q=V[vg==j].mean(0); t=CONV@np.asarray(c['T'][i][r.idx[n]]); d=float(np.linalg.norm(q-t)); worst=max(worst,(d,c['name'],i,n))
print('largest distance of a part centre, studs:',worst)
