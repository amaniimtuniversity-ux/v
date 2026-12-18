from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
SRC='raw'; OUT='plate'; W,H=2800,1575
# name: (anchor, mode, fit-width)
SPEC={
 'sarabhai':        (0.50,'fit',0.60),
 'sarabhai_statue': (0.35,'cover',0),
 'kalam':           (0.22,'cover',0),
 'terls_launch':    (0.50,'fit',0.46),
 'terls1':          (0.50,'fit',0.52),
 'terls_loc':       (0.50,'fit',0.74),
 'thumba_beach':    (0.50,'cover',0),
 'rohini':          (0.50,'fit',0.80),
 'vssc_exhibit':    (0.45,'cover',0),
 'nikeapache':      (0.50,'fit',0.50),
 'sarabhai2':       (0.50,'fit',0.42),
}
def scrim(im):
    d=ImageDraw.Draw(im,'RGBA')
    for y in range(H-int(H*0.34),H):
        t=(y-(H-H*0.34))/(H*0.34); d.line([(0,y),(W,y)],fill=(4,8,18,int(190*t**1.5)))
    for y in range(0,int(H*0.16)):
        t=1-y/(H*0.16); d.line([(0,y),(W,y)],fill=(4,8,18,int(70*t)))
    return im
def cover(im,anchor):
    tw=im.width; th=int(tw*H/W)
    if th>im.height: th=im.height; tw=int(th*W/H)
    top=int((im.height-th)*anchor); left=int((im.width-tw)//2)
    return im.crop((left,max(0,top),left+tw,max(0,top)+th)).resize((W,H),Image.LANCZOS)
def fit(im,frac):
    bg=im.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(48))
    bg=ImageEnhance.Brightness(bg).enhance(0.26)
    tw=int(W*frac); th=int(tw*im.height/im.width)
    if th>int(H*0.82):
        th=int(H*0.82); tw=int(th*im.width/im.height)
    fg=im.resize((tw,th),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.8,percent=85,threshold=1))
    bg.paste(fg,((W-tw)//2,(H-th)//2))
    d=ImageDraw.Draw(bg,'RGBA')
    d.rectangle([(W-tw)//2-3,(H-th)//2-3,(W-tw)//2+tw+3,(H-th)//2+th+3],outline=(255,255,255,50),width=2)
    return bg
for name,(anchor,mode,frac) in SPEC.items():
    im=Image.open(f'{SRC}/{name}.jpg').convert('RGB')
    im=fit(im,frac) if mode=='fit' else cover(im,anchor)
    im=ImageEnhance.Color(im).enhance(1.06)
    im=ImageEnhance.Contrast(im).enhance(1.06)
    im=im.filter(ImageFilter.UnsharpMask(radius=1.6,percent=58,threshold=3))
    scrim(im).save(f'{OUT}/{name}.jpg',quality=93)
    print(name,mode)
files=sorted(SPEC); cols=4; rows=(len(files)+cols-1)//cols
sh=Image.new('RGB',(cols*350,rows*214),(10,10,14)); d=ImageDraw.Draw(sh)
for i,f in enumerate(files):
    t=Image.open(f'{OUT}/{f}.jpg'); t.thumbnail((340,192))
    sh.paste(t,((i%cols)*350+5,(i//cols)*214+5)); d.text(((i%cols)*350+7,(i//cols)*214+196),f,fill=(255,255,255))
sh.save('/tmp/plates67.jpg',quality=86); print('sheet')
