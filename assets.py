"""Build original Norulab tiles, backgrounds and independent pixel references for FMC."""
import argparse
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

# Chaque chiffre est dessiné dans l’atelier sur sept segments arrondis.
SEGMENTS = ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg', 'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')
ROWS = {
    'time': dict(w=49, h=72, gap=20, y=188, ink='#244142', paper='#F8EDD3', sep=':'),
    'date': dict(w=17, h=24, gap=12, y=275, ink='#244142', paper='#F8EDD3', sep='-'),
    'dim': dict(w=31, h=46, gap=14, y=208, ink='#A9BBAD', paper='#000000', sep=':'),
}
CASES = ['2026-12-04T10:08:00','2026-12-04T10:09:00','2028-02-28T23:59:00','2028-02-29T00:00:00','2028-12-31T23:59:00','2029-01-01T00:00:00']

def segment(number, row):
    w, h = row['w']*4, row['h']*4
    img = Image.new('RGB', (w,h), row['paper']); draw = ImageDraw.Draw(img)
    t = round(w * .15); l, r = round(w*.14), round(w*.85); top, mid, bottom = t, h//2, h-t-1
    p = [(l,top,r,top), (r,top,r,mid), (r,mid,r,bottom), (l,bottom,r,bottom), (l,mid,l,bottom), (l,top,l,mid), (l,mid,r,mid)]
    for key in SEGMENTS[number]:
        x,y,xx,yy=p[ord(key)-ord('a')]; off=t//2
        draw.rounded_rectangle((x-off,y-off,xx+off,yy+off),radius=off,fill=row['ink'])
    return img.resize((w//4,h//4), Image.Resampling.LANCZOS)

def left(row):
    return (466 - row['w']*4 - row['gap'])//2

def separator(image, row):
    draw=ImageDraw.Draw(image); cx=left(row)+2*row['w']+row['gap']//2; y=row['y']; h=row['h']
    if row['sep']=='-':
        draw.rounded_rectangle((cx-4,y+h//2-1,cx+3,y+h//2+1),1,row['ink']); return
    radius=max(2,row['w']//12)
    for cy in [y+h//3, y+2*h//3]:
        draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=row['ink'])

from math import sin,cos,pi
from PIL import ImageFilter
names={
'quai-08':('Quai 08','#141a1f','#fff3d4','#ff5e30',184),
'balise':('Balise','#021e2b','#ddfffb','#36e4d1',183),
'magnetique':('Magnetique','#efe8d7','#162932','#ff5826',183),
'motel-59':('Motel 59','#170c27','#ff78bc','#65ffde',183),
'ligne-de-fuite':('Ligne Fuite','#10092c','#ffefcc','#ff6799',118)}
slug=sys.argv[1]
name,bg,fg,accent,y=names[slug]
ROWS['time'].update(w=67,h=100,gap=32,y=y,ink=fg,paper=bg)
ROWS['date'].update(w=18,h=26,gap=12,y=300 if y==183 else (72 if y==184 else 75),ink=accent,paper=bg)
ROWS['dim']['ink']=accent if slug!='magnetique' else '#d0825d'
def digit(number,row):
    if row!=ROWS['time']:return segment(number,row)
    w,h=row['w'],row['h']
    if slug=='magnetique':
        pic=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(pic)
        bits=[0x7b6f,0x2c97,0x73e7,0x73cf,0x5bc9,0x79cf,0x79ef,0x7249,0x7bef,0x7bcf][number]
        for j in range(15):
            x=4+j%3*20;y0=1+j//3*20
            on=bits&(1<<(14-j))
            d.ellipse((x,y0+1,x+18,y0+19),'#b2a896')
            d.ellipse((x,y0,x+18,y0+18),fg if on else '#dfd6c6')
        return pic
    pic=segment(number,row);d=ImageDraw.Draw(pic)
    if slug=='quai-08':d.rectangle((0,48,w,51),'#010304')
    if slug=='motel-59':
        glow=pic.filter(ImageFilter.GaussianBlur(5))
        return Image.blend(glow,pic,.8)
    if slug=='ligne-de-fuite':
        return pic.transform(pic.size,Image.Transform.AFFINE,(1,.09,-4,0,1,0),Image.Resampling.BICUBIC,fillcolor=bg)
    return pic
def main(work):
    work.mkdir(parents=True,exist_ok=True)
    main_bg=Image.new('RGB',(466,466),bg); dim_bg=Image.new('RGB',(466,466),'black')
    d=ImageDraw.Draw(main_bg)
    if slug=='quai-08':
        for x in [71,237]:
            d.rounded_rectangle((x,161,x+158,306),14,'#030609',outline='#7e827a',width=2)
            d.rounded_rectangle((x+5,168,x+153,299),10,bg)
            d.line((x,234,x+158,234),'black',4)
        for i in range(-5,6):
            d.line((233+i*17,349,233+i*17,366 if i%5==0 else 357),accent,5)
    elif slug=='balise':
        for r in [168,186,225]:d.ellipse((233-r,233-r,233+r,233+r),outline='#125166',width=2)
        d.pieslice((39,39,427,427),282,326,'#075564')
        d.ellipse((299,100,311,112),accent)
        for i in range(60):
            a=pi*i/30
            d.line([(233+sin(a)*r,233+cos(a)*r) for r in (198 if i%5==0 else 208,220)],accent,4 if i%5==0 else 2)
        d.rectangle((75,176,393,290),bg)
    elif slug=='magnetique':
        for i in range(21):
            for j in range(21):
                x,y0=23+20*i,23+20*j
                if (x-233)**2+(y0-233)**2<215**2 and not (61<x<404 and 165<y0<341):
                    d.ellipse((x,y0,x+16,y0+16),accent if (i+j)%11==0 else '#d7cdb9')
    elif slug=='motel-59':
        for r in [207,217]:d.ellipse((233-r,233-r,233+r,233+r),outline=accent if r==217 else fg,width=3)
        for x,y0 in [(158,117),(315,80),(155,353),(324,350)]:
            for i in range(4):
                a=pi*i/4;r=27 if i%2==0 else 12
                d.line([(x+t*sin(a),y0+t*cos(a)) for t in (-r,r)],accent,3)
        d.line((95,164,373,124),fg,4)
        d.line((99,353,172,341),fg,3)
    else:
        for i in range(11):
            a=pi*i/10
            d.arc((132,225,334,427),180+i*6,360-i*6,accent,2)
        for x in range(-6,7):d.line((233+x*20,328,233+x*78,466),'#792ed9',2)
        for y0 in (329,339,357,382,421):d.line((0,y0,466,y0),'#792ed9',2)
        d.polygon([(0,244),(62,281),(113,264),(202,329),(0,329)],'#443686')
        d.polygon([(466,233),(393,287),(356,255),(286,329),(466,329)],'#642597')
        d.polygon([(157,351),(184,320),(282,320),(309,351),(318,365),(313,388),(153,388),(148,365)],bg,outline='#56eaff',width=3)
        d.polygon([(167,349),(186,326),(280,326),(299,349)],'#40276e',outline='#9482ea')
        for x in [160,261]:
            for i in range(3):d.rectangle((x,356+i*6,x+43,359+i*6),accent)
        d.rectangle((219,364,247,373),fg)
    assets={}
    for name,row in ROWS.items():
        separator(dim_bg if name=='dim' else main_bg,row)
        assets[name]=[digit(i,row) for i in range(10)]
        for i,img in enumerate(assets[name]): img.save(work/f'{name}-{i}.png')
    main_bg.save(work/'main.png'); dim_bg.save(work/'aod.png')
    for index,date in enumerate(CASES):
        for mode,background in [('main',main_bg),('aod',dim_bg)]:
            img=background.copy()
            for name in (['time','date'] if mode=='main' else ['dim']):
                row=ROWS[name]; text=(date[5:7]+date[8:10]) if name=='date' else (date[11:13]+date[14:16]); x=left(row)
                for n,ch in enumerate(text):
                    if n==2: x+=row['gap']
                    img.paste(assets[name][int(ch)], (x,row['y'])); x+=row['w']
            img.save(work/f'ref-{mode}-{index}.png')
            if index==0: img.resize((270,270),Image.Resampling.LANCZOS).save(work/f'thumb-{mode}.png')
    (work/'layout.json').write_text(json.dumps({'name':name,'slug':slug,'rows':{k:{**v,'x':left(v)} for k,v in ROWS.items()},'cases':CASES}))
main(Path(sys.argv[2]))
