"""Small optional geometry tools. Blender +Z up, front seen from -Y."""
import bpy,bmesh
from math import sin,cos,tau,radians
from mathutils import Vector

def material(name,hexcolor,metal=0.,rough=.35,glow=0.):
    def linear(channel):
        c=int(channel,16)/255
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    h=hexcolor.lstrip('#')
    rgb=tuple(linear(h[i:i+2]) for i in [0,2,4])
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    for key,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*rgb,1)),('Emission Strength',glow)]:p[key].default_value=v
    return m

def mesh(name,verts,faces,mat,bevel=0.,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces);data.update()
    bm=bmesh.new();bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj)
    data.materials.append(mat)
    if smooth:
        for f in data.polygons:f.use_smooth=True
    if bevel:
        mod=obj.modifiers.new('Kantenlicht','BEVEL');mod.width=bevel;mod.segments=3
        mod.harden_normals=True
        obj.modifiers.new('Normalen','WEIGHTED_NORMAL')
    return obj

def loft(name,sections,mat,caps=True,closed=False,**kw):
    """Join matching ordered rings. closed connects last ring to first, e.g. a hollow rim."""
    n=len(sections[0]);m=len(sections)
    if n<3 or m<2 or any(len(r)!=n for r in sections):raise ValueError('Querschnitte prüfen')
    faces=[]
    for i in range(m if closed else m-1):
        a,b=i*n,((i+1)%m)*n
        for j in range(n):
            k=(j+1)%n
            faces.append((a+j,a+k,b+k,b+j))
    if caps and not closed:faces.extend([tuple(range(n-1,-1,-1)),tuple(range((m-1)*n,m*n))])
    return mesh(name,[p for row in sections for p in row],faces,mat,**kw)

def turn(name,profile,mat,segments=64,**kw):
    """Profile rows are (height,radius), axis +Z."""
    return loft(name,[[(r*cos(tau*j/segments),r*sin(tau*j/segments),h) for j in range(segments)] for h,r in profile],mat,**kw)

def smooth(points,steps=5):
    """Round curve through all points (Catmull-Rom), any number of values per point. Without it a turned body looks angular."""
    out=[]
    for i in range(len(points)-1):
        a,b,c,d=[points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for s in range(steps):
            t=s/steps
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-w)*t*t+(3*q-p-3*r+w)*t**3) for p,q,r,w in zip(a,b,c,d)))
    return out+[tuple(points[-1])]

def sweep(name,points,radii,mat,segments=12,**kw):
    """Transport a circular section along a polyline. Avoid coincident points and 180 degree reversals."""
    pts=list(map(Vector,points))
    if len(pts)!=len(radii) or len(pts)<2 or min(radii)<=0:raise ValueError('Radius oder Pfad prüfen')
    rings=[];u=None
    for i,p in enumerate(pts):
        tangent=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]
        if tangent.length<1e-8:raise ValueError('Entartete Tangente')
        tangent.normalize()
        if u is None or abs(tangent.dot(u))>.9999:u=tangent.orthogonal()
        u=(u-tangent*tangent.dot(u)).normalized()
        v=tangent.cross(u)
        rings.append([p+radii[i]*(u*cos(tau*j/segments)+v*sin(tau*j/segments)) for j in range(segments)])
    return loft(name,rings,mat,**kw)

def pixel(x,y,depth,width,height,scale=100.,tilt=0.):
    """Unproject one observed pixel for a frontal orthographic camera with elevation in degrees."""
    a=radians(tilt)
    return ((x-width/2)/scale,-depth/scale,(height/2-y+sin(a)*depth)/(scale*cos(a)))
