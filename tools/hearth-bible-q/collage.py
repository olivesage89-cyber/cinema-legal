import random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
random.seed(7)
W,H=1080,1920
import os
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')+'/'
ST=os.environ.get('STICKERS','/mnt/user-data/uploads/sage/').rstrip('/')+'/'   # folder holding "Arrows sticker/" (staged from the Mac)
HAND=A+'caveat-latin-700-normal.woff'
BOLD=A+'Inter-Bold.otf'
def paper(tone=(244,238,226)):
    n=np.random.default_rng(3).normal(0,6,(H,W,1)).astype(np.int16)
    a=np.clip(np.array(tone,dtype=np.int16)[None,None,:]+n,0,255).astype(np.uint8)
    im=Image.fromarray(a,'RGB').filter(ImageFilter.GaussianBlur(0.6))
    return im.convert('RGBA')
def cover(p,w,h):
    im=Image.open(p).convert('RGB'); s=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS); x=(im.width-w)//2; y=(im.height-h)//2
    return im.crop((x,y,x+w,y+h))
def shadowed(card,angle):
    pad=40; base=Image.new('RGBA',(card.width+pad*2,card.height+pad*2),(0,0,0,0))
    sh=Image.new('RGBA',card.size,(0,0,0,110)); base.paste(sh,(pad+8,pad+14),card.split()[3] if card.mode=='RGBA' else None)
    base=base.filter(ImageFilter.GaussianBlur(14)); base.alpha_composite(card.convert('RGBA'),(pad,pad))
    return base.rotate(angle,resample=Image.BICUBIC,expand=True)
def polaroid(p,w,h,caption=None):
    img=cover(p,w,h); b=26; card=Image.new('RGBA',(w+2*b,h+b+(110 if caption else b)),(252,250,246,255))
    card.paste(img,(b,b))
    if caption:
        d=ImageDraw.Draw(card); sz=54
        while True:
            f=ImageFont.truetype(HAND,sz); tw=d.textlength(caption,font=f)
            if tw<=card.width-40 or sz<=30: break
            sz-=2
        d.text(((card.width-tw)/2,h+b+18),caption,font=f,fill=(50,40,35))
    return card
def tape(canvas,x,y,angle,w=170):
    t=Image.new('RGBA',(w,52),(240,228,190,170)); d=ImageDraw.Draw(t)
    for i in range(0,w,9): d.line((i,0,i,52),fill=(255,255,255,25))
    canvas.alpha_composite(t.rotate(angle,expand=True,resample=Image.BICUBIC),(int(x-w/2),int(y-26)))
def sticker(canvas,path,x,y,size,angle=0,tint=None):
    s=Image.open(ST+path).convert('RGBA'); s.thumbnail((size,size))
    if tint:
        a=s.split()[3]; col=Image.new('RGBA',s.size,tint+(255,)); col.putalpha(a); s=col
    s=s.rotate(angle,expand=True,resample=Image.BICUBIC); canvas.alpha_composite(s,(int(x-s.width/2),int(y-s.height/2)))
def place(canvas,card,x,y): canvas.alpha_composite(card,(int(x-card.width/2),int(y-card.height/2)))
def wrap(d,text,f,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: out.append(cur); cur=w
    out.append(cur); return out
def write(canvas,text,x,y,size,font=HAND,color=(35,30,28),maxw=900,center=True,lh=1.12):
    d=ImageDraw.Draw(canvas); f=ImageFont.truetype(font,size); yy=y
    for ln in wrap(d,text,f,maxw):
        tw=d.textlength(ln,font=f); d.text((x-tw/2 if center else x,yy),ln,font=f,fill=color); yy+=int(size*lh)
    return yy
def note(text,w=760,size=66,fill=(255,247,170)):
    tmp=Image.new('RGBA',(w,10)); d=ImageDraw.Draw(tmp); f=ImageFont.truetype(HAND,size); lines=wrap(d,text,f,w-90)
    h=int(len(lines)*size*1.1)+110; card=Image.new('RGBA',(w,h),fill+(255,)); d=ImageDraw.Draw(card); yy=55
    for ln in lines:
        tw=d.textlength(ln,font=f); d.text(((w-tw)/2,yy),ln,font=f,fill=(40,32,25)); yy+=int(size*1.1)
    return card

import json, sys
from reader import render
S = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
PH = S.get('photos_dir', OUT)
def img(k, default):   # generated photo if present, else the stock fallback
    p = os.path.join(PH, k + '.jpg')
    return p if os.path.exists(p) else A + default
CAP = {'hook': 'me at 3am "just one more video"', 'q1': 'me trying to remember', 'q2': 'the friend who "reads daily"',
       'after': 'me after ' + S['book'] + ' ' + str(S['chapter'])}
CAP.update(S.get('captions', {}))
import os; os.makedirs(OUT, exist_ok=True)
# ---------- slide 1: hook ----------
c=paper()
place(c,shadowed(note(S.get('hook_note',"if you can't answer this Bible question, you shouldn't be on your phone"),840,72),2),540,400)
place(c,shadowed(polaroid(img('hook','m1.png'),640,640,CAP['hook']),-5),520,1180)
tape(c,500,820,-8)
sticker(c,'Arrows sticker/Asset 2.png',930,760,170,12)
sticker(c,'Arrows sticker/Asset 26.png',900,1650,170,-150)
c.convert('RGB').save(f'{OUT}/c1.jpg',quality=92)

# ---------- slide 2: question ----------
c=paper((236,231,222))
place(c,shadowed(note(S["question"],860,84,(255,255,255)),-2),540,330)
write(c,"(answer on the next slide)",540,560,48,color=(90,80,70))
place(c,shadowed(polaroid(img('q1','m2.png'),470,470,CAP['q1']),-7),320,940)
place(c,shadowed(polaroid(img('q2','m3.png'),430,430,CAP['q2']),6),740,1560)
tape(c,310,630,-12,150); tape(c,750,1270,10,150)
sticker(c,'Arrows sticker/Asset 8.png',900,760,160,15)
c.convert('RGB').save(f'{OUT}/c2.jpg',quality=92)

# ---------- slide 3: answer in Hearth ----------
c=paper()
sc,_=render(S["book"],S["chapter"],highlight=S["verses"],lead=S.get("lead",180))
sc=sc.crop((110,470,1100,2560))
mk=Image.new('L',sc.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,sc.width,sc.height),radius=70,fill=255)
sc=sc.convert('RGBA'); sc.putalpha(mk)
sc=sc.resize((int(sc.width*0.68),int(sc.height*0.68)),Image.LANCZOS)
place(c,shadowed(sc,3),580,1020)
tape(c,580,300,4,220)
write(c,S["ref"],80,190,110,center=False,color=(200,60,40))
sticker(c,'Arrows sticker/Asset 14.png',140,700,190,-10,tint=(200,60,40))
write(c,S["answer"],540,1760,64,color=(35,30,28))
place(c,shadowed(polaroid(img('after','m4.png'),300,300,CAP['after']),-8),880,1430)
tape(c,870,1205,-10,120)
c.convert('RGB').save(f'{OUT}/c3.jpg',quality=92)

# ---------- slide 4: Hearth ----------
c=paper((236,231,222))
lk=Image.open(A+'0-lock.png').convert('RGB').crop((0,0,1206,2622))
lk=lk.resize((int(lk.width*0.56),int(lk.height*0.56)),Image.LANCZOS).convert('RGBA')
mk=Image.new('L',lk.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,lk.width,lk.height),radius=50,fill=255); lk.putalpha(mk)
place(c,shadowed(lk,-4),610,1030)
tape(c,610,330,-6,220)
place(c,shadowed(note("i can't open TikTok until i read a chapter now",620,58,(255,247,170)),7),300,260)
sticker(c,'Arrows sticker/Asset 38.png',170,820,170,-20)
sticker(c,'Arrows sticker/Asset 23.png',160,1500,150,8,tint=(60,140,70))
write(c,"Hearth on the App Store",540,1790,58,font=BOLD,color=(35,30,28))
c.convert('RGB').save(f'{OUT}/c4.jpg',quality=92)

ims=[Image.open(f'{OUT}/c{i}.jpg') for i in range(1,5)]
s=Image.new('RGB',(360*4,640))
for k,i in enumerate(ims): s.paste(i.resize((360,640)),(k*360,0))
s.save(f'{OUT}/contact.jpg')
