"""poses from one path version to the next. python convz.py KIND oldZ.npz in.npz out.npz  -> also prints the frames whose place changed"""
import sys,numpy as np; A=sys.argv[:]; from mvfull import toworld
k,zo,i,o=A[1:5]; a=np.load(zo); b=np.load(f'fit/Zsolve_{k}.npz'); z=dict(np.load(i)); j=(z['fr']-a['fr'][0]).astype(int); G=toworld(z['Q'],a['psi'][j],a['pos'][j],-1); z['Q']=toworld(G,b['psi'][j],b['pos'][j]); np.savez(o,**z)
d=np.linalg.norm(a['pos']-b['pos'],axis=1); t=np.degrees(abs(a['psi']-b['psi'])); h=abs(a['fy']-b['fy']); m=(d>.06)|(t>.4)|(h>.05); f=a['fr'][m].astype(int); g=np.split(f,np.nonzero(np.diff(f)>1)[0]+1); print(k,'changed',len(f),[(int(x[0]),int(x[-1])) for x in g if len(x)]); np.save(f'fit/changed_{k}.npy',f)
