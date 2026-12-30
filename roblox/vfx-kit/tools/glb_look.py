#!/usr/bin/env python3
"""What is inside a GLB? python3 glb_look.py a.glb [b.glb ...]
Size, skins, joints, triangles, alpha modes, pictures, bones per mesh. Warns about the known import traps: bone and mesh with one name, meshes with one name, scale or rotation left on a mesh."""
import io, json, struct, sys
import numpy as np
from PIL import Image
DT={5121:np.uint8,5123:np.uint16,5126:np.float32,5125:np.uint32}
for f in sys.argv[1:]:
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); N=J['nodes']; bn=b[20+n+8:]
    joints={N[j].get('name') for s in J.get('skins',[]) for j in s['joints']}; mesh=[x.get('name') for x in N if 'mesh' in x]; A=J['accessors']
    print(f.split('/')[-1], round(len(b)/1e6,2),'MB skins',len(J.get('skins',[])),'joints',len(joints),'meshes',len(mesh)); print('  same name bone+mesh:',joints&set(mesh),'| double names:',[x for x in set(mesh) if mesh.count(x)>1])
    for x in N:
        if 'mesh' in x:
            m=J['meshes'][x['mesh']]; tri=sum(A[p.get('indices',p['attributes']['POSITION'])]['count']//3 for p in m['primitives']); ms=[J['materials'][p['material']] for p in m['primitives'] if 'material' in p]
            print('  ',x['name'],'mesh',m.get('name'),'tri',tri,'prims',len(m['primitives']),'glow' if any('emissiveTexture' in q for q in ms) else '',[q.get('alphaMode','') for q in ms], [k for k in ('scale','rotation') if k in x])
    for i in J.get('images',[]):
        v=J['bufferViews'][i['bufferView']]; o=v.get('byteOffset',0); im=Image.open(io.BytesIO(bn[o:o+v['byteLength']])); print('   img',i.get('name'),im.size,im.format,im.mode,v['byteLength']//1000,'kB')
    def acc(i): a=A[i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(bn,DT[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    if J.get('skins'):
        nm=[N[i].get('name') for i in J['skins'][0]['joints']]
        for m in J['meshes']:
            p=m['primitives'][0]['attributes']
            if 'JOINTS_0' not in p: print('   no bones:',m.get('name')); continue
            q,w=acc(p['JOINTS_0']),acc(p['WEIGHTS_0']); s={nm[k]:int(((q==k)&(w>.01)).sum()) for k in np.unique(q[w>.01])}; t=sorted(s.items(),key=lambda x:-x[1]); print('   bones of',m.get('name'),len(s),t[:8])
