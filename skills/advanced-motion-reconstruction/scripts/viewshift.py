"""is the small camera of the film late or early against the big one? cost of each view alone for poses shifted by -2..2 frames. python viewshift.py KIND [step]"""
import sys; VS=sys.argv[:]; import refit; from refit import *; import refitall as RA; from mvfull import toworld; import mvcam
if __name__=='__main__':
    k=VS[1]; st=int(VS[2]) if len(VS)>2 else 9; z=np.load(f'mv/full_{k}.npz'); Z=loadz(k); mvcam.worldcam(k,float(np.load(f'fit/fy0_{k}.npy'))); G=z['G'].copy(); G[:,1]+=float(z['f0']) if 'f0' in z.files else 0; f0=int(z['fr'][0]); S=MV(k,Z); o=[]
    for i,im in frames(k,range(330,5670,st)):
        if 760<i<785: continue
        S.at(im,i,RA.u_(k,i)); r=[]
        for d in(-2,-1,0,1,2): j=i-f0; q=toworld(G[j+d:j+d+1],Z['psi'][j:j+1],Z['pos'][j:j+1])[0]; r.append(S.ch(q))   # pose of another frame, place and direction of this one
        o.append(r)
    o=np.array(o); mv=o[:,[0,4]].sum((1,2))-2*o[:,2].sum(1)>.6
    for v,n in((0,'big'),(1,'small')):
        m=o[mv][:,:,v].mean(0); a,b,c=m[1],m[2],m[3]; print(k,n,'n',int(mv.sum()),m.round(3),'best shift %.2f'%(.5*(a-c)/(a-2*b+c)))
        w=o[mv][:,:,v]; best=w.argmin(1)-2; print('   best shift per frame',{int(x):int((best==x).sum()) for x in(-2,-1,0,1,2)})
