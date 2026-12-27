"""original | smoothed solve | built take, behind view and small view. python builtview.py KIND full.npz sm.npz frames out [cols]"""
import sys; BB=sys.argv[:]; sys.argv=['bigw.py',BB[1],'[0]','1',BB[5],'-']
import cv2,numpy as np
exec(open('bigw.py').read().split('for i,o in frames')[0]); from mvfull import toworld as tw
z=np.load(BB[2]); s=np.load(BB[3]); G=z['G'].copy(); G[:,1]+=float(z['f0']) if 'f0' in z.files else 0; n=len(G); Z['fy']=Z['fy']+float(z['f0']); P=[]; f0=int(Z['fr'][0]); s0=int(s['fr'][0])
for i,o in frames(k,eval(BB[4])):
    j=i-f0; w=lambda g,j=j:tw(g[None],Z['psi'][j:j+1],Z['pos'][j:j+1])[0]; A1=draw(i,o,w(s['G'][i-s0])); A2=draw(i,o,w(G[j])); c=np.s_[270:690,430:770]; m=np.s_[:,90:320]; h=420
    r=np.hstack([o[c],A1[0][c],A2[0][c]]); q=np.hstack([o[18:246,868:1272][m],A1[1][m],A2[1][m]]); q=cv2.resize(q,(r.shape[1],int(q.shape[0]*r.shape[1]/q.shape[1])),interpolation=cv2.INTER_CUBIC); r=np.vstack([r,q]); cv2.putText(r,f'{i}',(6,30),0,1,(0,0,255),2); P.append(r)
n=int(BB[6]) if len(BB)>6 else 3; P+=[P[0]*0]*((-len(P))%n); cv2.imwrite(BB[5],np.vstack([np.hstack(P[j:j+n]) for j in range(0,len(P),n)]))
