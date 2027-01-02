import sys,os,json,subprocess,shutil; sys.path.insert(0,os.path.abspath('../../tools/preview'))
from strips import shoot; from concurrent.futures import ThreadPoolExecutor; import cv2,numpy as np
def one(q):
    st,lv,ph,view,w,h,t,bg=q; n='_'.join(map(str,(st,lv,ph,abs(hash((view,bg,w)))%999))); c,d=('#ff7a18','#3a0800') if 'fire' in st else ('#5cc4ff','#0a2a5a'); new=st[-1] in 'ABM'
    json.dump(dict(name=st,color=c,dark=d,phone=ph,blocks=[dict(block='aura' if new else 'rim',style=st,level=lv)]),open(f'm/{n}.r','w')); shutil.rmtree(f'm/{n}',1); r=subprocess.run([sys.executable,'proto.py',f'm/{n}.r',f'm/{n}.json','--tex',f'm/{n}x'],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-900:]); sys.exit(1)
    return shoot(f'm/{n}.json',f'm/{n}x',f'm/{n}',t,w,h,view,bg=bg,cyc=1)
def many(Q):
    os.makedirs('m',exist_ok=True)
    with ThreadPoolExecutor(4) as W: return list(W.map(one,Q))
if __name__=='__main__':
    V='r=5.6&yaw=20&pitch=5&at=0,3.2,0'; P=many([(s,'legendary',False,V,400,480,[2.6],'22,27,40') for s in ('fire','fireA','fireB','frost','frostA','frostB')]); cv2.imwrite('a.jpg',np.vstack([np.hstack([p[0] for p in P[:3]]),np.hstack([p[0] for p in P[3:]])]))
