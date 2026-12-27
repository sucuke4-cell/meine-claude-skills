"""how deep hands and feet go into the wall: the film take against the loop. python wallsee.py KIND"""
import sys; WS=sys.argv[:]; sys.argv=['x']; from mvclimb import *
if __name__=='__main__':
    k=WS[1]; z=np.load(f'mv/full_{k}.npz'); f0=int(z['fr'][0]); C={c['name']:c for c in pickle.load(open(f'mv/loops_{k}_Climb.pkl','rb'))}
    for d,n in(('W','Climb_Up'),('S','Climb_Down'),('A','Climb_Left'),('D','Climb_Right')):
        a,b=SEG[d][:2]; c=C[n]; wl=c['rep']['wall_z']; X=z['G'][a-f0+8:b-f0-4]
        for nm,Q in(('film take',X),('loop',c['Q'])):
            P=tips(k,Q); print(n,nm,{x:(round(float(p[:,:,2].min()-wl),2),'frame',int(p[:,:,2].min(1).argmin()),'share >.05 in',round(float((p[:,:,2].min(1)<wl-.05).mean()),2)) for x,p in P.items()})
