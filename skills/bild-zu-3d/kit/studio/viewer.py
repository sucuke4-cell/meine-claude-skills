"""One-file WebGL 2 model viewer for Blender 5.3. Evaluates visible geometry at the current frame."""
import base64, html, math, struct
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TYPES={'MESH','CURVE','SURFACE','FONT'}
def objects():
    for obj in bpy.context.scene.objects:
        if obj.type not in TYPES or obj.hide_render or obj.get('studio_only'): continue
        if any(c.hide_render for c in obj.users_collection) and obj.users_collection: continue
        yield obj

def surface(mat, warnings):
    if not mat: return ((.36,.38,.42),0,(0,0,0),None,None)
    node=next((x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if mat.node_tree else None
    if node is None:
        warnings.add('Diffuse Ersatzfarbe für '+mat.name)
        return (tuple(mat.diffuse_color[:3]),0,(0,0,0),None,None)
    p=node.inputs
    def attribute(socket):
        if not socket.is_linked: return None
        src=socket.links[0].from_node
        name=getattr(src,'attribute_name','') or getattr(src,'layer_name','')
        if not name: warnings.add('Komplexer Shader oder Bildtextur vereinfacht bei '+mat.name)
        return name or None
    base_attr=attribute(p['Base Color'])
    glow_attr=attribute(p['Emission Color'])
    base=tuple(p['Base Color'].default_value[:3])
    metal=p['Metallic'].default_value
    strength=p['Emission Strength'].default_value
    if p['Alpha'].default_value<.99 or p['Transmission Weight'].default_value>.01 or p['Alpha'].is_linked:
        warnings.add('Transparenz im HTML vereinfacht bei '+mat.name)
    if base_attr is None and p['Base Color'].is_linked: base=tuple(mat.diffuse_color[:3])
    if not glow_attr and p['Emission Color'].is_linked: strength=0
    return base,metal,tuple(c*strength for c in p['Emission Color'].default_value[:3]),base_attr,(glow_attr,strength) if glow_attr else None

def make(dst,title,samples=10):
    warnings=set()
    dg=bpy.context.evaluated_depsgraph_get()
    coords=[]; normals=[]; faces=[]; parts=[]; attrs=[]; mats={}
    for obj in objects():
        ob=obj.evaluated_get(dg)
        me=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        if me is None: continue
        try:
            me.calc_loop_triangles()
            if not len(me.loop_triangles):continue
            base=len(coords)
            mat=ob.matrix_world.copy()
            norm=mat.to_3x3().inverted_safe().transposed()
            coords.extend(mat@v.co for v in me.vertices)
            normals.extend((norm@v.normal).normalized() for v in me.vertices)
            for tri in me.loop_triangles:
                if tri.area<1e-14:continue
                ma=me.materials[tri.material_index] if tri.material_index<len(me.materials) else None
                if ma not in mats:mats[ma]=surface(ma,warnings)
                col,metal,em,cname,gl=mats[ma]
                corners=[]
                for idx,loop in zip(tri.vertices,tri.loops):
                    def read(name,default):
                        if not name:return default
                        attr=me.color_attributes.get(name)
                        if attr is None:
                            warnings.add('Farbattribut fehlt bei '+obj.name)
                            return default
                        return tuple(attr.data[loop if attr.domain=='CORNER' else idx].color[:3])
                    rgb=read(cname,col)
                    glow=tuple(c*gl[1] for c in read(gl[0],(0,0,0))) if gl else em
                    no=(norm@me.corner_normals[loop].vector).normalized()
                    corners.append((no,rgb,metal,glow))
                attrs.append(corners)
                faces.append(tuple(base+j for j in tri.vertices))
            parts.append(obj.name)
        finally:ob.to_mesh_clear()
    if not faces:raise ValueError('Keine darstellbaren Dreiecke vorhanden')
    if not all(math.isfinite(x) for v in coords for x in v):raise ValueError('Ungültige Koordinaten')
    lo=Vector([min(v[j] for v in coords) for j in range(3)])
    hi=Vector([max(v[j] for v in coords) for j in range(3)])
    center=(lo+hi)/2
    radius=max((p-center).length for p in coords)
    if radius<1e-8:raise ValueError('Modell ohne Ausdehnung')
    scale=5.81/radius
    coords=[(p-center)*scale for p in coords]
    b=BVHTree.FromPolygons(coords,faces,all_triangles=True)
    samples=max(1,min(32,samples))
    ao=[]
    for p,n in zip(coords,normals):
        if n.length<.05:ao.append(1.0);continue
        r=n.orthogonal().normalized();t=n.cross(r);occ=0.
        for k in range(samples):
            x=2.39996323*k;h=math.sqrt((k+.5)/samples)
            ray=n*h+(r*math.cos(x)+t*math.sin(x))*math.sqrt(1-h*h)
            d=b.ray_cast(p+n*.007,ray,1.3)[3]
            if d is not None:occ+=(1-d/1.3)**2
        ao.append(1-.72*occ/samples)
    def unit(x):return max(0,min(255,round(255*x)))
    out=bytearray()
    for tri,corners in zip(faces,attrs):
        for i,(no,rgb,metal,glow) in zip(tri,corners):
            out.extend(struct.pack('<3h3b3B3e2B',*(round(c*4000) for c in coords[i]),
                *(round(c*127) for c in no),*(unit(math.sqrt(max(0,c))) for c in rgb),
                *(min(65000,max(0,c)) for c in glow),unit(metal),unit(ao[i])))
    assert len(out)==len(faces)*60
    page=Path(__file__).with_name('viewer.html').read_text(encoding='utf-8-sig')
    assert page.count('__VERTS__')==1
    page=page.replace('__VERTS__',base64.b64encode(out).decode('ascii')).replace('__FLOOR__',str(round((hi.z-lo.z)*scale*.505,4))).replace('__NAME__',html.escape(title))
    with Path(dst).open('x',encoding='utf-8') as fp:fp.write(page)
    return dict(objekte=len(parts),dreiecke=len(faces),groesse_xyz=list(hi-lo),hinweise=sorted(warnings))

if __name__=='__main__':
    import sys,argparse
    p=argparse.ArgumentParser()
    p.add_argument('--html',required=True);p.add_argument('--name',default='Modell')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    print(make(args.html,args.name))
