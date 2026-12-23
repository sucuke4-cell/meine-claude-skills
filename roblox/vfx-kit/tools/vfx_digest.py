"""vfx_digest.py <model.json without .json>: one line per different layer of a model read by rbxm_read.py (texture, life, rate, size/opacity curves, colour, blend, burst attributes). For studying how an effect is built."""
import json,sys,re
from collections import Counter
def L(n): d=json.load(open(n+'.json')); return {int(k):v for k,v in d['inst'].items()},d['roots']
f=lambda x:('%.3g'%x)
def seq(s): 
    s=[(p[0],p[1],p[2] if len(p)>2 else 0) for p in s]
    if all(p[1]==s[0][1] and not p[2] for p in s): return f(s[0][1])
    return ' '.join(f(t)+':'+f(v)+('±'+f(e) if e else '') for t,v,e in (s if len(s)<9 else s[::max(1,len(s)//7)]+[s[-1]]))
def col(s):
    h=lambda c:'#'+''.join('%02x'%round(min(1,max(0,x))*255) for x in c)
    k=[(p[0],h(p[1:4])) for p in s]; return k[0][1] if len({c for _,c in k})==1 else ' '.join(f(t)+c for t,c in k[:6])
OR=['cam','camWorldUp','velPar','velPerp']; 
def pe(p):
    o=[]; g=p.get; a=lambda k,v:o.append(f'{k}={v}')
    a('tex',(re.findall(r'\d+',str(g('Texture')))or['-'])[-1]); 
    if g('FlipbookLayout'): a('flip',['','2x2','4x4','8x8','custom'][min(4,g('FlipbookLayout'))]+'/'+['loop','once','pingpong','random'][g('FlipbookMode',0)]+'@'+'-'.join(map(f,g('FlipbookFramerate',[1,1]))))
    a('life','-'.join(map(f,g('Lifetime')))); a('rate',f(g('Rate'))); 
    if not g('Enabled',True): o.append('OFF')
    a('spd','-'.join(map(f,g('Speed')))); a('size',seq(g('Size'))); a('tr',seq(g('Transparency'))); a('col',col(g('Color')))
    a('LE',f(g('LightEmission',0))); g('Brightness',1)!=1 and a('bri',f(g('Brightness'))); g('ZOffset') and a('z',f(g('ZOffset')))
    g('Orientation') and a('ori',OR[g('Orientation')]); any(g('RotSpeed',[0,0])) and a('rotS','-'.join(map(f,g('RotSpeed')))); any(g('Rotation',[0,0])) and a('rot','-'.join(map(f,g('Rotation'))))
    any(g('SpreadAngle',[0,0])) and a('spread',','.join(map(f,g('SpreadAngle')))); g('LockedToPart') and o.append('LOCK'); any(g('Acceleration',[0]*3)) and a('acc',','.join(map(f,g('Acceleration')))); g('Drag') and a('drag',f(g('Drag'))); g('TimeScale',1)!=1 and a('ts',f(g('TimeScale')))
    s=g('Squash'); s and any(x[1] for x in s) and a('squash',seq(s)); g('Shape') and a('shape',g('Shape')); g('ShapeStyle') and a('style',g('ShapeStyle')); g('ShapeInOut') and a('io',g('ShapeInOut')); g('EmissionDirection',1)!=1 and a('dir',g('EmissionDirection')); g('VelocityInheritance') and a('vinh',f(g('VelocityInheritance'))); g('LightInfluence',0) and a('LI',f(g('LightInfluence')))
    t=g('AttributesSerialize') or {}; t and a('attr',{k:(round(v,2) if isinstance(v,float) else v) for k,v in t.items()})
    return ' '.join(o)
def beam(p):
    g=p.get; return f"tex={(re.findall(r'[0-9]+',str(g('Texture')))or['-'])[-1]} w={f(g('Width0'))}>{f(g('Width1'))} curve={f(g('CurveSize0'))}/{f(g('CurveSize1'))} spd={f(g('TextureSpeed'))} len={f(g('TextureLength'))} mode={g('TextureMode')} seg={g('Segments')} LE={f(g('LightEmission'))} bri={f(g('Brightness',1))} z={f(g('ZOffset',0))} face={g('FaceCamera')} tr={seq(g('Transparency'))} col={col(g('Color'))}"
if __name__=='__main__':
    I,R=L(sys.argv[1]); skip={'Pose','Keyframe','IntValue','BodyPartDescription','Motor6D','AccessoryDescription','Weld','StringValue'}
    seen=Counter()
    def t(x,d):
        v=I[x]; c=v['cls']; p=v['props']; nm=p.get('Name')
        if c in skip: return
        if c=='ParticleEmitter':
            s=pe(p); seen[s]+=1
            if seen[s]>1: return
            print('  '*d+f'* {nm}: {s}')
        elif c=='Beam': print('  '*d+f'~ BEAM {nm}: '+beam(p))
        elif c in('Script','LocalScript','ModuleScript'): print('  '*d+f'{nm} [{c}] {len(p.get("Source",""))} chars')
        else:
            e=''
            if 'size' in p or 'Size' in p: e=' size='+str(p.get('size') or p.get('Size'))+f" mat={p.get('Material')} tr={p.get('Transparency')}"
            if c=='Attachment': e=' '+str([round(q,1) for q in p['CFrame']['pos']]) if any(p['CFrame']['pos']) else ''
            if c in('Sound','PointLight','SpotLight','BloomEffect','ColorCorrectionEffect','Highlight','Trail','Decal','SpecialMesh'): e=' '+str({k:q for k,q in p.items() if k not in('Name','AttributesSerialize','Tags','Capabilities','SourceAssetId','HistoryId','UniqueId','DefinesCapabilities')})[:420]
            print('  '*d+f'{nm} [{c}]{e}')
        [t(k,d+1) for k in v['kids']]
    [t(x,0) for x in R]
    dup=sum(1 for s in seen if seen[s]>1); print('unique emitters',len(seen),'of',sum(seen.values()))
