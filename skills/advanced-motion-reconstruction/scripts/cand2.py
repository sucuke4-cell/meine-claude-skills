"""finished take | raw solve next to the film, for a list of frames. python cand2.py KIND f1,f2,.. out.jpg [big]"""
import sys,subprocess,pickle; CC=sys.argv[:]; sys.argv=['x']; import numpy as np; from mvfull import toworld
k=CC[1]; F=[int(x) for x in CC[2].split(',')]; z=np.load(f'mv/full_{k}.npz'); g=np.load(f'fit/g9_{k}.npz'); G=z['G'].copy(); G[:,1]+=float(z['f0']) if 'f0' in z.files else 0; f0=int(z['fr'][0]); C={}
for q in F: i=q-f0; C[q]=[toworld(G[i:i+1],z['psi'][i:i+1],z['pos'][i:i+1])[0],g['Q'][q-int(g['fr'][0])]]
pickle.dump(C,open('out/c2.pkl','wb')); subprocess.run(['ve/bin/python','candview.py',k,'out/c2.pkl','out/c2.png']+(['1'] if len(CC)>4 else [])); import cv2; a=cv2.imread('out/c2.png'); s=min(1,1700/a.shape[1],2300/a.shape[0]); cv2.imwrite(CC[3],cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)); print(a.shape)
