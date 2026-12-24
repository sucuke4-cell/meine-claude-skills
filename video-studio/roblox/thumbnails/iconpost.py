from PIL import Image,ImageFilter,ImageChops,ImageEnhance
im=Image.open('gulp_icon.png').convert('RGB')
g=im.point(lambda v:max(0,v-215)*4).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.12)); im=ImageChops.screen(im,g)
im=ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(2,45,2))
im.save('rain_catcher_icon_gulpmaw_v2.png'); print(im.size)
s=Image.new('RGB',(1500,1024),(24,26,32)); s.paste(im,(0,0)); y=0
for w in(256,150,64,48): s.paste(im.resize((w,w),3),(1050,y)); s.paste(im.convert('L').resize((w,w),3).convert('RGB'),(1320 if w<200 else 1050,y+(270 if w>200 else 0))); y+=w+(290 if w>200 else 20)
s.save('ic.png')
