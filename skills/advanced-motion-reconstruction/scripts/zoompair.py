import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA; from refitall import u_; import fullvid as FV
k=AA[1]; Z=loadz(k); r=np.load(AA[4]); D=dict(zip(r['fr'].tolist(),r['Q'])); S=FV.dress(FV.Scene([(FV.FT[k],None)])); P=[]
for i,o in frames(k,eval(AA[2])):
    q=D[i]; fy=max(-1000,float(Z['fy'][int(i-Z['fr'][0])])); v=mainv(Z,i); a=cv2.resize(FV.u8(S.frame([q],v,(1280,720),1,fy,4.,(0,0),True,None))[330:630,460:700],(720,900),interpolation=cv2.INTER_CUBIC); b=cv2.resize(o[330:630,460:700],(720,900),interpolation=cv2.INTER_CUBIC); P.append(cv2.resize(np.hstack([b,a]),None,fx=.72,fy=.72,interpolation=3)); cv2.putText(P[-1],str(i),(6,24),0,.8,(0,0,255),2)
cv2.imwrite(AA[3],np.hstack(P))
