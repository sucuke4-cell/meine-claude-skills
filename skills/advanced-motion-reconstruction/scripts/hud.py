import cv2,numpy as np,glob,json
from multiprocessing import Pool
K={'Q':(35,32),'W':(85,32),'F':(136,32),'Sh':(217,32),'A':(35,82),'S':(85,82),'D':(136,82),'Ct':(217,82),'Sp':(334,82)}
def rd_(f):
    im=cv2.imread(f); o=[]
    for h in(0,1):
        a=im[:,h*220:(h+1)*220].astype(int); k=''
        for n,(x,y) in K.items():
            X,Y=x//2,(y)//2; p=a[Y-8:Y+9,max(0,X-9):X+10].reshape(-1,3); r=((p[:,2]>190)&(p[:,1]<130)).mean(); k+=(n+'+') if r>.35 else ''
        lab=(a[8:26,130:205].min(-1)>215).astype(np.uint8); o.append((k,lab))
    return o
if __name__=='__main__':
    F=sorted(glob.glob('frames/hud/*.jpg'))
    with Pool(2) as p: D=p.map(rd_,F,64)
    # label clustering
    T=[]; L=[]
    for h in(0,1):
        cur=[]
        for d in D:
            l=d[h][1].astype(float); best=-1;bi=None
            for i,t in enumerate(T):
                s=(l*t).sum()/(np.sqrt((l*l).sum()*(t*t).sum())+1e-6)
                if s>best: best,bi=s,i
            if best<.8: T.append(l); bi=len(T)-1
            cur.append(bi)
        L.append(cur)
    cv2.imwrite('out/labels.png',np.vstack([np.hstack([np.full((18,30),(i*37)%200,float),t*255]) for i,t in enumerate(T)]))
    print(len(T)); json.dump(dict(L=L,K=[[d[h][0] for d in D] for h in(0,1)]),open('hud.json','w'))
    for h in(0,1):
        s=0; out=[]
        for i in range(1,len(D)+1):
            if i==len(D) or (L[h][i],D[i][h][0])!=(L[h][s],D[s][h][0]):
                if i-s>3: out.append(f"{s}-{i-1}:{L[h][s]}[{D[s][h][0].strip('+')}]")
                s=i
        print('R6 ' if h==0 else 'R15',' '.join(out))
