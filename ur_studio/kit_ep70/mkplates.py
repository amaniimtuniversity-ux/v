from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
SRC='raw'; OUT='plate'; W,H=2800,1575
# name: (vertical anchor, fit-instead-of-cover)
SPEC={
 'ramanujan':   (0.42, True),
 'ramanujan_cam':(0.50, False),
 'hardy':       (0.50, True),
 'trinity':     (0.50, False),
 'wren':        (0.42, False),
 'house':       (0.50, False),
 'erode':       (0.45, False),
 'sarangapani': (0.50, False),
 'statue':      (0.45, False),
 'rogers400':   (0.50, True),
}
SRCMAP={'ramanujan':'ramanujan1','rogers_gh':'rogers_gh','rogers400':'rogers400','larsemann_map':'larsemann_map','aurora_polar':'aurora_polar','starlink':'starlink2','cme':'cme2','pslv':'pslv2','corridor':'risk_corridor','dart':'dart2','tunguska':'tunguska2','bennu':'bennu2'}
def border(im):
    d=ImageDraw.Draw(im,'RGBA'); d.rectangle([0,0,W-1,H-1],outline=(255,255,255,26),width=6); return im
def scrim(im):
    d=ImageDraw.Draw(im,'RGBA')
    for y in range(H-int(H*0.34), H):
        t=(y-(H-H*0.34))/(H*0.34)
        d.line([(0,y),(W,y)], fill=(4,8,18,int(190*t**1.5)))
    for y in range(0,int(H*0.16)):
        t=1-y/(H*0.16)
        d.line([(0,y),(W,y)], fill=(4,8,18,int(70*t)))
    return im
def cover(im, anchor):
    tw=im.width; th=int(tw*H/W)
    if th>im.height: th=im.height; tw=int(th*W/H)
    top=int((im.height-th)*anchor); left=int((im.width-tw)/2)
    return im.crop((left,max(0,top),left+tw,max(0,top)+th)).resize((W,H),Image.LANCZOS)
def fit(im):
    bg=im.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(48))
    bg=ImageEnhance.Brightness(bg).enhance(0.30)
    tw=int(W*0.88); th=int(tw*im.height/im.width)
    if th > int(H*0.90):                 # portrait / square: fit by height
        th=int(H*0.90); tw=int(th*im.width/im.height)
    fg=im.resize((tw,th),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2))
    bg.paste(fg,((W-tw)//2,(H-th)//2))
    d=ImageDraw.Draw(bg,'RGBA'); d.rectangle([(W-tw)//2-2,(H-th)//2-2,(W-tw)//2+tw+2,(H-th)//2+th+2],outline=(255,255,255,60),width=2)
    return bg
import os
ONLY=set(os.environ.get('ONLY','').split(',')) - {''}
for name,(anchor,isfit) in SPEC.items():
    if ONLY and name not in ONLY: continue
    src=f'{SRC}/{SRCMAP.get(name,name)}.jpg'
    import os as _os
    if not _os.path.exists(src): src=src.replace('.jpg','.png')
    im=Image.open(src).convert('RGB')
    im=fit(im) if isfit else cover(im,anchor)
    im=ImageEnhance.Color(im).enhance(1.07)
    im=ImageEnhance.Contrast(im).enhance(1.05)
    im=im.filter(ImageFilter.UnsharpMask(radius=1.6,percent=48,threshold=3))
    scrim(im).save(f'{OUT}/{name}.jpg',quality=93)
    print(name,(W,H))
files=sorted(SPEC); cols=4; rows=(len(files)+cols-1)//cols
sh=Image.new('RGB',(cols*350,rows*214),(10,10,14)); d=ImageDraw.Draw(sh)
for i,f in enumerate(files):
    t=Image.open(f'{OUT}/{f}.jpg'); t.thumbnail((340,192))
    sh.paste(t,((i%cols)*350+5,(i//cols)*214+5))
    d.text(((i%cols)*350+7,(i//cols)*214+196),f,fill=(255,255,255))
sh.save('/tmp/plates70b.jpg',quality=86); print('sheet /tmp/plates64.jpg')
