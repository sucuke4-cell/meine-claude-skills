"""reads the finished .rbxmx files back in and compares every pose with the calculated clip. python rbxcheck.py KIND [every n-th clip]"""
import sys,pickle,numpy as np,xml.etree.ElementTree as E; import export_rbx as X
k=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 3; C={c['name']:c for c in pickle.load(open(f'mv/clips_{k}.pkl','rb'))}; r=X.RIG[k]; tg=['X','Y','Z']+[f'R{i}{j}' for i in range(3) for j in range(3)]; worst=0; gap=0; n=0; loops=0
t=E.parse(f'deliver/roblox/Moveset_{k}_ALL.rbxmx'); S=t.findall('.//Item[@class="KeyframeSequence"]'); assert len(S)==len(C)
for s in S[::st]:
    nm=s.find('Properties/string[@name="Name"]').text; c=C[nm]; K=s.findall('Item[@class="Keyframe"]'); N=len(c['W']); assert len(K)==N+(1 if c['loop'] else 0),(nm,len(K),N); assert (s.find('Properties/bool[@name="Loop"]').text=='true')==bool(c['loop'])
    tm=np.array([float(q.find('Properties/float[@name="Time"]').text) for q in K]); gap=max(gap,np.abs(tm-np.arange(len(K))/c['fps']).max()); V=[]
    for i in(0,len(K)//2,len(K)-1):
        tr={}
        for p in K[i].iter('Item'):
            if p.get('class')!='Pose': continue
            f=p.find('Properties/CoordinateFrame'); v=[float(f.find(a).text) for a in tg]; tr[p.find('Properties/string[@name="Name"]').text]=(np.array(v[3:]).reshape(3,3),np.array(v[:3]))
        W,T=X.back(c,i%N,tr); worst=max(worst,np.abs(T-c['T'][i%N]).max()); V.append(tr)
    if c['loop']: loops+=1; a,b=V[0],V[-1]; assert max(np.abs(a[q][0]-b[q][0]).max() for q in a)<2e-5,nm
    n+=1
print(k,'clips read back',n,'of',len(S),'largest place difference studs %.6f'%worst,'time difference s %.6f'%gap,'loops with equal first and last key',loops)
