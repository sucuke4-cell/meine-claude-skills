from show import *; from strips import font; from PIL import Image,ImageDraw
N=['fireM','iceA','iceB']; L=['Feuer (passt schon)','Eis 1: Gletscher','Eis 2: Eissturm']; w,h=620,720; V='r=6.0&yaw=20&pitch=5&at=0,3.75,0'
SKIN,COAT,PANTS=[.86,.66,.52],[.17,.20,.28],[.11,.12,.16]
def paint(f,bare=False):
    d=json.load(open(f)); I=d['inst']
    for i,v in list(I.items()):
        p=v.get('props',{}); n=p.get('Name',''); s=p.get('size') or [0]*3
        if bare and v['cls']=='ParticleEmitter': del I[i]
        elif v['cls']=='Part' and p.get('Transparency',0)<.5 and p.get('CFrame'): p['Color3uint8']=SKIN if 'Head' in n else PANTS if p['CFrame']['pos'][1]<1.9 else COAT
    json.dump(d,open(f,'w'))
def piece(q):
    s,k,y,bg,ph=q; n=f'{s}_b{k}_{y}_{ph}_{bg[:2]}'; c,d=('#ff7a18','#3a0800') if 'fire' in s else ('#5cc4ff','#0a2a5a'); json.dump(dict(name=s,color=c,dark=d,phone=bool(ph),blocks=[dict(block='aura',style=s,level='legendary')]),open(f'm/{n}.r','w')); subprocess.run([sys.executable,'proto.py',f'm/{n}.r',f'm/{n}.json','--tex',f'm/{n}x'],capture_output=True,check=True); shutil.copy(f'm/{n}.json',f'm/{n}_c.json'); paint(f'm/{n}.json')
    return shoot(f'm/{n}.json',f'm/{n}x',f'm/{n}',[3+(k*15+i)/30 for i in range(15)] if y==20 and not ph and bg[:2]=='22' else [3.1],w,h,V.replace('yaw=20',f'yaw={y}'),bg=bg,cyc=1)
D='150,190,225'; Q=[(s,k,20,'22,27,40',0) for s in N for k in range(6)]; X=[(s,0,y,b,p) for s in N[1:] for y,b,p in ((75,'22,27,40',0),(200,'22,27,40',0),(20,D,0),(20,D,1),(20,'22,27,40',1))]
with ThreadPoolExecutor(4) as W: R=list(W.map(piece,Q+X))
P={s:sum(R[i*6:i*6+6],[]) for i,s in enumerate(N)}; x=[r[0] for r in R[18:]]; cv2.imwrite('c.jpg',cv2.resize(np.vstack([np.hstack(x[:5]),np.hstack(x[5:])]),None,fx=.58,fy=.58,interpolation=3))
def board(t):
    B=Image.new('RGB',(3*w+8,h+52),(12,16,32)); d=ImageDraw.Draw(B)
    for i,s in enumerate(N): B.paste(Image.fromarray(P[s][t][:,:,::-1]),(i*(w+4),0)); d.text((i*(w+4)+w//2,h+10),L[i],font=font(28),fill=(150,160,190) if i==0 else (255,255,255),anchor='ma')
    return B
board(50).save('eis_beispiele.png')
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{3*w+8}x{h+52}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','eis_beispiele.mp4'],stdin=subprocess.PIPE)
for t in range(90): e.stdin.write(np.asarray(board(t)).tobytes())
e.stdin.close(); e.wait()
paint('m/fireM_b0_20_0_22_c.json'); shutil.copy('m/fireM_b0_20_0_22_c.json','m/e.json'); paint('m/e.json',True); em=shoot('m/e.json','m/fireM_b0_20_0_22x','m/e',[1],w,h,V,bg='22,27,40',cyc=1)[0].astype(int)
K={s:np.mean([cv2.GaussianBlur((np.abs(P[s][t].astype(int)-em).max(2)/255).astype(np.float32),(0,0),6) for t in range(5,90,20)],0).ravel() for s in N}
for s in N[1:]: print('fire vs',s,round(float(np.corrcoef(K['fireM'],K[s])[0,1]),2))
for s in N[1:]: d=[float(np.abs(a.astype(int)-b).mean()) for a,b in zip(P[s],P[s][1:])]; print(s,'step median %.2f max %.2f at %d'%(np.median(d),max(d),int(np.argmax(d))))
