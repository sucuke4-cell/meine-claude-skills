"""final check of every clip as it is exported: foot slide in the stances (% body height), floor, loop seam, smoothness, interpenetration. python qa_final.py -> deliver/docs/qa_clips.csv"""
import csv,os; from slidecheck import touch; from penet import *; from mvloops import soles,stances
from mvclean import feats
def qmat(k,c): return np.array(c['W']),np.array(c['T'])
def feat(W,T): return np.concatenate([W[:,:,:,1].reshape(len(W),-1),W[:,0].reshape(len(W),-1)*.7,((T-T[:,:1])*.5).reshape(len(W),-1)],1)
rows=[]; os.makedirs('deliver/docs',exist_ok=True)
for k in('R6','R15'):
    for c in pickle.load(open(f'mv/clips_{k}.pkl','rb')):
        W,T=qmat(k,c); F=feat(W,T); N=len(W); P,lo=soles(k,W,T); loop=c['loop']; G=np.concatenate([F[-2:],F,F[:2]]) if loop else F; st=np.linalg.norm(np.diff(G,axis=0),axis=1); jk=np.linalg.norm(np.diff(G,2,axis=0),axis=1) if len(G)>2 else np.zeros(1); seam=float(np.linalg.norm(F[-1]-F[0])) if loop else ''
        sl=''; gr=c['name'].split('_')[0] in('Walk','Run','Sprint','Crouch','Idle')
        if gr and loop and c.get('dir') is not None and 'stances' in c['rep']:
            o=touch(k,W,T,np.array(c['dir'])*c['speed']/c['fps'],True); sl=max([x[3] for x in o]) if o else ''
        pn=max(float(v.max()) for v in penet(k,W,T).values()); rows.append([k,c['name'],N,round(N/c['fps'],2),sl,round(float(lo.min()),3) if gr else '',round(seam,2) if loop else '',round(float(np.median(st)),2),round(float(st.max()),2),round(float(jk.max()),2),round(pn,2)])
w=csv.writer(open('deliver/docs/qa_clips.csv','w')); w.writerow(['rig','clip','frames','seconds','foot_slide_%height','lowest_sole_studs','seam_step','median_step','max_step','max_step_change','limb_in_body']); w.writerows(rows)
for r in rows:
    if (r[4]!='' and r[4]>1) or (r[5]!='' and r[5]<-.03) or r[10]>.15 or r[9]>1.: print(r)
for k in('R6','R15'): a=[r for r in rows if r[0]==k]; s=[r[4] for r in a if r[4]!='']; print(k,'clips',len(a),'slide max',max(s),'median',np.median(s),'max step change median',np.median([r[9] for r in a]),'max',max(r[9] for r in a),'limb in body max',max(r[10] for r in a))

for k in('R6','R15'):
    z=np.load(f'mv/full_{k}.npz'); from mvfull import toworld; W,T=world(k,toworld(z['G'],z['psi'],z['pos'])); air=z['air']; o=[x for x in touch(k,np.array(W),np.array(T),np.zeros(2),False) if not (air|z['climb'].astype(bool))[x[1]:x[2]+1].any()]; v=[x[3] for x in o]; print(k,'whole take: ground contacts',len(v),'mean length',round(float(np.mean([x[2]-x[1]+1 for x in o])),1),'frames, slide % body height median',round(float(np.median(v)),3),'p95',round(float(np.percentile(v,95)),2),'max',max(v))
