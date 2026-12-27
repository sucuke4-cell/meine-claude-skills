"""picture cost (behind, small view) of the built take against the smoothed solve. python buildcost.py KIND full.npz sm.npz a b step"""
import sys; AA=sys.argv; import refit; from refit import *; import refitall as RA; from mvfull import toworld; sys.argv=AA
if __name__=='__main__':
    k,f,s,a,b,st=AA[1],AA[2],AA[3],*map(int,AA[4:7]); z={n:np.load(f)[n] for n in np.load(f).files}; Z=loadz(k); import mvcam; mvcam.worldcam(k,float(np.load(f'fit/fy0_{k}.npy'))); Gx=z['G'].copy(); Gx[:,1]+=float(z.get('f0',0)); G1=toworld(Gx,Z['psi'],Z['pos']); sm=np.load(s); G2=toworld(sm['G'][:len(sm['fr'])],Z['psi'][:len(sm['fr'])],Z['pos'][:len(sm['fr'])]); S=MV(k,Z); f0=int(Z['fr'][0]); o=[]
    for i,im in frames(k,range(a,b+1,st)): S.at(im,i,RA.u_(k,i)); o.append((i,*S.ch(G2[i-f0]),*S.ch(G1[i-f0])))
    o=np.array(o); print('smoothed %.3f+%.3f  built %.3f+%.3f'%tuple(o[:,1:].mean(0))); d=o[:,3:].sum(1)-o[:,1:3].sum(1); w=np.argsort(-d)[:8]; print('worst',[(int(o[i,0]),round(d[i],2)) for i in w])
