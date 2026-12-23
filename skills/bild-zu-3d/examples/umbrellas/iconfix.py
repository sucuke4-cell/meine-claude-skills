from PIL import Image
import numpy as np
I=dict(lava="ember_wing",lotus="lotus_light",deep="deep_sea",time="clockwork",wood="forest_spirit",drencher="drencher_brolly",wreck="wreck_brolly",rime="rime_brolly",moor="moor_brolly",glacier="glacier_brolly")
S=Image.new('RGB',(5*200,400),(70,120,190))
for k,(n,u) in enumerate(I.items()):
    im=Image.open(f'icons/{n}.png').convert('RGBA'); a=np.array(im); print(n,'opaque share',(a[...,3]>40).mean().round(2)); ys,xs=np.where(a[...,3]>90); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); im.thumbnail((244,244),Image.LANCZOS); o=Image.new('RGBA',(256,256)); o.paste(im,((256-im.width)//2,(256-im.height)//2)); o.save(f'up/umb_{u}.png'); t=o.resize((190,190)); S.paste(t,(k%5*200+5,k//5*200+5),t)
    Image.open(f'game/{n}_glow.png').convert('RGB').resize((512,512),Image.LANCZOS).save(f'up/glow_{u}.png')
S.save('icons.jpg',quality=90)
