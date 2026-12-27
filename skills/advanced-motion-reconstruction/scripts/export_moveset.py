"""all moveset clips -> single .rbxmx files + one folder file per rig + table (CSV). python export_moveset.py"""
import pickle,csv,re,os; import numpy as np; import export_rbx as X
rows=[]
for k in('R6','R15'):
    C=pickle.load(open(f'mv/clips_{k}.pkl','rb')); seen=set(); parts=[]; n=0
    for c in C:
        c=dict(c)
        if c['loop']: c['W']=np.concatenate([c['W'],c['W'][:1]]); c['T']=np.concatenate([c['T'],c['T'][:1]])   # closing key = first key
        assert c['name'] not in seen,c['name']; seen.add(c['name']); X.save(c,f'deliver/roblox/{k}'); t=X.rbxmx(c); i=t.index('<Item class="KeyframeSequence"'); body=t[i:t.rindex('</roblox>')]; n+=1; parts.append(body.replace('referent="RBX',f'referent="C{n}_')); head=t[:i]
        r=c['rep']; rows.append([k,c['name'],'loop' if c['loop'] else 'one-shot',round((len(c['W'])-1)/c['fps'],3),c['priority'],round(float(c.get('speed') or 0),1) or '',f"{c['src'][0]}-{c['src'][1]}",round(c.get('rise') or 0,2) or '','' if r.get('slide') is None else round(float(r['slide']),2),round(float(r.get('jerk',0)),2) or '',r.get('mirrored_from','') or (r.get('mirror_pool') or [''])[0]])
    open(f'deliver/roblox/Moveset_{k}_ALL.rbxmx','w').write(head+f'<Item class="Folder" referent="ROOT"><Properties><string name="Name">Moveset_{k}</string></Properties>'+''.join(parts)+'</Item></roblox>'); print(k,len(C),os.path.getsize(f'deliver/roblox/Moveset_{k}_ALL.rbxmx')//1024,'KB')
w=csv.writer(open('deliver/roblox/clips.csv','w')); w.writerow(['rig','clip','type','seconds','priority','speed_studs_s','original_frames','root_rise_studs','foot_slide_%bodyheight','smoothness','side partly from mirrored clip']); w.writerows(rows)
import xml.dom.minidom,xml.etree.ElementTree as E
for k in('R6','R15'): t=E.parse(f'deliver/roblox/Moveset_{k}_ALL.rbxmx'); print(k,'parsed',len(t.findall('.//Item[@class="KeyframeSequence"]')),'refs unique',len({i.get('referent') for i in t.iter('Item')})==len(list(t.iter('Item'))))
