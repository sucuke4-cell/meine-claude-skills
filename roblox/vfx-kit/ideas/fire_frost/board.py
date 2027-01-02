from show import *; from strips import font; from PIL import Image,ImageDraw
import itertools
N=['fire','fireA','fireB','frost','frostA','frostB']; L=['HEUTE','A  Flammenzungen','B  Feuermähne','HEUTE','A  Eiszacken','B  Raureif']; V='r=5.9&yaw=20&pitch=5&at=0,3.45,0'; w,h=480,540; F=90
Q=[(s,'legendary',False,V,w,h,[2+(k*15+i)/30 for i in range(15)],'22,27,40') for s in N for k in range(6)]
# own folders per piece
import show
def piece(q):
    n=f"{q[0]}_{int(q[6][0]*100)}"; c,d=('#ff7a18','#3a0800') if 'fire' in q[0] else ('#5cc4ff','#0a2a5a'); new=q[0][-1] in 'AB'; json.dump(dict(name=q[0],color=c,dark=d,blocks=[dict(block='aura' if new else 'rim',style=q[0],level=q[1])]),open(f'm/{n}.r','w')); subprocess.run([sys.executable,'proto.py',f'm/{n}.r',f'm/{n}.json','--tex',f'm/{n}x'],capture_output=True,check=True); return shoot(f'm/{n}.json',f'm/{n}x',f'm/{n}',q[6],w,h,V,bg=q[7],cyc=1)
with ThreadPoolExecutor(4) as W: R=list(W.map(piece,Q))
P={s:sum(R[i*6:i*6+6],[]) for i,s in enumerate(N)}
def board(t):
    B=Image.new('RGB',(3*w+8,2*(h+44)),(12,16,32)); d=ImageDraw.Draw(B)
    for i,s in enumerate(N): x,y=i%3*(w+4),i//3*(h+44); B.paste(Image.fromarray(P[s][t][:,:,::-1]),(x,y)); d.text((x+w//2,y+h+6),('Feuer: ' if i<3 else 'Frost: ')+L[i],font=font(25),fill=(150,160,190) if i%3==0 else (255,255,255),anchor='ma')
    return B
board(40).save('feuer_frost_ideen.png')
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{3*w+8}x{2*(h+44)}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','feuer_frost_ideen.mp4'],stdin=subprocess.PIPE)
for t in range(F): e.stdin.write(np.asarray(board(t)).tobytes())
e.stdin.close(); e.wait()
# same measure as aura_styles.py
em=np.median([P[s][t] for s in N for t in range(0,90,9)],0)
import json as j
E=j.load(open('m/fire_200.json')); E['inst']={i:v for i,v in E['inst'].items() if v['cls']!='ParticleEmitter'}; j.dump(E,open('m/e.json','w')); em=shoot('m/e.json','m/fire_200x','m/e',[1],w,h,V,bg='22,27,40',cyc=1)[0].astype(int)
K={s:np.mean([cv2.GaussianBlur((np.abs(P[s][t].astype(int)-em).max(2)/255).astype(np.float32),(0,0),4.8) for t in range(5,90,20)],0).ravel() for s in N}
for a,b in (('fire','frost'),('fireA','frostA'),('fireA','frostB'),('fireB','frostA'),('fireB','frostB')): print(a,b,round(float(np.corrcoef(K[a],K[b])[0,1]),2))
