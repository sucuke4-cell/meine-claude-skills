from PIL import Image,ImageFilter,ImageChops,ImageEnhance
N={1:'catch_the_rain',2:'boss_gulpmaw',3:'ember_wing'}
s=Image.new('RGB',(1640,1000),(24,26,32)); b=Image.new('RGB',(1280,2170))
for i,n in N.items():
    im=Image.open(f'h{i}.png').convert('RGB')
    g=im.point(lambda v:max(0,v-205)*4).filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*.22)); im=ImageChops.screen(im,g)
    im=ImageEnhance.Color(im).enhance(1.10).filter(ImageFilter.UnsharpMask(2,45,2))
    im.save(f'rain_catcher_{i}_{n}.jpg',quality=93); print(im.size)
    y=(i-1)*330; x=0
    for w in(560,384,160): s.paste(im.resize((w,w*9//16),3),(x,y)); x+=w+20
    s.paste(im.convert('L').resize((384,216)).convert('RGB'),(x,y)); b.paste(im.resize((1280,720),3),(0,(i-1)*725))
s.save('sizes.png'); b.save('big.png')
