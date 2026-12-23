from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
im=Image.open('test/k2_0.74.png').convert('RGB'); a=np.asarray(im).astype(np.float32)/255
a=a**.74; m=a.mean(2,keepdims=True); a=m+(a-m)*1.12; a=np.clip((a-.05)*1.12,0,1)
im=Image.fromarray((a*255).astype('uint8')).crop((40,60,1040,1838)).resize((1080,1920),Image.LANCZOS)
im=im.filter(ImageFilter.UnsharpMask(2,60,2)); a=np.asarray(im).astype(np.float32)
y,x=np.mgrid[0:1920,0:1080]; r=np.hypot((x-560)/760,(y-760)/1150); a*=np.clip(1.12-.55*np.clip(r-.45,0,1),.3,1.1)[...,None]
im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
def txt(s,cy,size,col):
    global im
    f=ImageFont.truetype('lilita.ttf',size); w=ImageDraw.Draw(im).textlength(s,font=f,features=None); p=((1080-w)/2,cy)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((p[0],p[1]+10),s,font=f,fill=(0,0,0,230),stroke_width=16,stroke_fill=(0,0,0,230)); sh=sh.filter(ImageFilter.GaussianBlur(9))
    im=Image.alpha_composite(im.convert('RGBA'),sh); ImageDraw.Draw(im).text(p,s,font=f,fill=col,stroke_width=9,stroke_fill=(10,6,6)); im=im.convert('RGB')
txt('THAT’S NOT',1130,176,(255,255,255)); txt('MOM.',1300,270,(255,62,48))
im.save('deliver/voice1_cover.jpg',quality=94)
