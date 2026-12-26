"""python post.py <in> <out>  glow, soft edge darkness, a little grain, labels, end title. Pure 2D."""
import sys,os,glob,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter; from multiprocessing import Pool
FPS=24; LAB=[(.45,2.95,'01','CASTLE BUILDER'),(3.3,6.75,'02','CREATURE MAKER'),(7.25,10.4,'03','SWORD FIGHTS'),(12.1,14.4,'04','IMPACT + DUST'),(15.05,18.6,'05','CAMERA + LIGHT')]
def font(n,s): return ImageFont.truetype(n,s)
BIG=os.environ.get('F1'); SM=os.environ.get('F2')
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def spaced(d,xy,t,f,fill,sp,anchor='l'):
    w=sum(d.textlength(c,font=f)+sp for c in t)-sp; x=xy[0]-(w/2 if anchor=='m' else 0)
    for c in t: d.text((x,xy[1]),c,font=f,fill=fill); x+=d.textlength(c,font=f)+sp
    return w
def label(W,H,t):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); k=H/720; d=ImageDraw.Draw(L)
    for a,b,n,tx in LAB:
        if a<=t<b:
            i=ease((t-a)/.45); o=1-ease((t-b+.25)/.25); al=int(255*min(i,o)); x=int((56-26*(1-i))*k); y=int(612*k)
            d.text((x,y),n,font=font(BIG,int(40*k)),fill=(255,176,92,al)); d.rectangle((x+58*k,y+6*k,x+60*k,y+(6+36*i)*k),fill=(255,255,255,al)); spaced(d,(x+76*k,y+12*k),tx,font(SM,int(23*k)),(255,255,255,al),3*k)
    a=20.25
    if t>=a:
        i=ease((t-a)/.6); j=ease((t-a-.35)/.6); al=int(255*i)
        spaced(d,(W*.70,(300+14*(1-i))*k),'NEW SKILLS',font(BIG,int(66*k)),(255,255,255,al),4*k,'m'); w=170*k*j; d.rectangle((W*.70-w,392*k,W*.70+w,394*k),fill=(255,176,92,int(255*j))); spaced(d,(W*.70,(410+8*(1-j))*k),'ONE SHORT FILM',font(SM,int(25*k)),(255,226,196,int(255*j)),6*k,'m')
    return L
def one(a):
    f,out=a; i=int(f[-8:-4]); g=f'{os.path.dirname(f)}/../ink/{i:04d}.png'; inked=os.path.exists(g); im=cv2.imread(g if inked else f)[...,:3].astype('f4')/255; H,W=im.shape[:2]; k=H/720; t=i/FPS
    if not inked:
        lum=im.max(2); hot=im*np.clip((lum-.80)/.2,0,1)[...,None]**1.5; glow=sum(cv2.GaussianBlur(hot,(0,0),s*k)*w for s,w in((3,.40),(11,.32),(34,.28))); im=1-(1-im)*(1-np.clip(glow,0,1)*.75)
        y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; im*=(1-.26*np.clip((x*x*.8+y*y*.9)-.35,0,2))[...,None]
        im+=np.random.RandomState(i).normal(0,.008,(H,W,1)).astype('f4')
        fade=min(1,(t+.02)/.25)*min(1,(22.6-t)/.45); im*=fade
    L=label(W,H,t)
    if L.getbbox():
        l=np.asarray(L).astype('f4')/255; al=l[...,3:]*min(1,(22.6-t)/.45); sh=cv2.GaussianBlur(al[...,0],(0,0),7*k)[...,None]; im=im*(1-.55*np.clip(sh*1.6,0,1)); im=im*(1-al)+l[...,2::-1]*al
    cv2.imwrite(f'{out}/{i:04d}.png',(np.clip(im,0,1)*255+.5).astype('u1'))
if __name__=='__main__':
    cv2.setNumThreads(1); src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
    with Pool(4) as p: p.map(one,[(f,out) for f in sorted(glob.glob(src+'/*.png'))],chunksize=4)
