"""Film of the three hits with sound. hits_film.py <work>: <work>/fr_<magic|fire|ice><0-3>.npy = 24 BGR frames each at 30 fps (strips.shoot), <work>/out = sfx_library.py build. Writes <work>/treffer_ton.mp4.
OFF .15: the preview player starts every effect .15 s late (player.js, dly). In a game it is 0."""
import numpy as np,soundfile as sf,subprocess; from PIL import Image,ImageDraw; import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../roblox/vfx-kit/tools/preview')); from strips import font
O=sys.argv[1].rstrip('/')+'/'; OFF=.15; R=48000; X={m:np.concatenate([np.load(f'{O}fr_{m}{k}.npy') for k in range(4)]) for m in ('magic','fire','ice')}
for m,x in X.items():
    b=x[:,::4,::4].astype(float).mean((1,2,3)); d=np.diff(b); print(m,'bright',b[:24].round().astype(int).tolist(),'jumps at',[round((i+1)/30,2) for i in np.argsort(-d[:28])[:5]])
Q=[(m,v) for v in (1,2) for m in X]; n=len(X['ice']); L=n/30; A=np.zeros((int(R*L*len(Q)),2))
h,w=X['ice'].shape[1:3]; e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h+80}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',O+'pic.mp4'],stdin=subprocess.PIPE)
for i,(m,v) in enumerate(Q):
    y,_=sf.read(f'{O}out/hits/hit_{m}_{v}.wav'); a=int(R*(i*L+OFF)); y=y[:int(R*(L-OFF))].copy(); y[-4800:]*=np.linspace(1,0,4800)[:,None]; A[a:a+len(y)]+=y
    c=Image.new('RGB',(w,80),(12,16,32)); ImageDraw.Draw(c).text((w//2,40),f'{m.upper()}   SOUND {v}',font=font(36),fill='white',anchor='mm'); c=np.asarray(c)
    for f in X[m]: e.stdin.write(np.concatenate([f[:,:,::-1],c]).tobytes())
e.stdin.close(); e.wait(); sf.write(O+'mix.wav',A,R)
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'pic.mp4','-i',O+'mix.wav','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',O+'treffer_ton.mp4'],check=True)
