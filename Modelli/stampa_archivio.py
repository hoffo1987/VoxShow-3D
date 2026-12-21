"""Stampe originali delle custodie e finiture di tela, carta e sughero."""

from pathlib import Path
import math
import sys
import numpy as np
from PIL import Image, ImageDraw

from banco_ottico import field, metal, write
from finiture_scrivania import veneer
from catalogo_archivio import ATLAS, BOOKS, CASES, COVERS, FILES, SERIES, SIZE, TAPES
from serigrafia import typeface

PARCHMENT, VANILLA, INK, LAGOON, RUST, BRASS = (
    '#e7d2a7','#faebcc','#162b35','#166361','#b3422b','#efb866')


class Sheet:
    def __init__(self,w,h,bg):
        self.w,self.h=w,h
        self.im=Image.new('RGB',(w,h),bg)
        self.d=ImageDraw.Draw(self.im)

    def label(self,x,y,value,height,ink=INK,font='arialbd',width=None,anchor='mm'):
        face=typeface(font,int(height))
        if width and face.getlength(value)>width:
            face=typeface(font,max(9,int(height*width/face.getlength(value))))
        self.d.text((x,y),value,font=face,anchor=anchor,fill=ink)

    def wave(self,x,y,s,ink):
        for j,k in enumerate((.33,.68,1,.54,.88,.36,.19)):
            a=x+(j-3)*s*.203
            self.d.rounded_rectangle((a-.059*s,y-.5*k*s,a+.059*s,y+.5*k*s),
                                     max(1,int(s*.052)),fill=ink)


def cover(i):
    paper=Sheet(1496,1496,VANILLA)
    d=paper.d
    text=paper.label
    d.rectangle((24,24,1472,1472),outline=INK,width=4)
    d.rectangle((44,44,1452,193),fill=INK)
    paper.wave(142,119,89,BRASS)
    text(240,118,'V O X S H O W',58,VANILLA,'arialbd',470,'lm')
    text(1384,118,'NASTRO   /   0'+str(i+1),52,BRASS,'consolab',560,'rm')
    if not i:
        # Sole basso, sagoma del fanale e rimorchiatore su piani di colore.
        d.rectangle((44,216,1452,1082),fill='#e18b60')
        d.ellipse((671,300,1213,842),fill='#ffd887')
        for t in range(10):
            y=514+26*t
            d.line((56,y,1440,y),fill='#edac68',width=t+1)
        for k in range(3):
            y=720+k*58
            d.polygon([(44,y-63),(460,y-4),(838,y-52),(1122,y-14),(1452,y-65),
                       (1452,1082),(44,1082)],fill=('#57938c','#216c72',INK)[k])
        for j in range(60):
            x=59+(j*191)%1292
            y=808+(j*79)%269
            d.line((x,y,min(1444,x+30+(j*31)%220),y),fill=('#458686',BRASS,'#e6c5a5')[j%3],width=2+j%5)
        d.polygon([(44,861),(354,702),(635,791),(44,1008)],fill=INK)
        d.polygon([(235,767),(275,432),(364,432),(403,767)],fill=VANILLA)
        d.polygon([(263,550),(374,508),(384,586),(253,630)],fill=RUST)
        d.rectangle((252,369,389,456),fill=INK)
        d.rectangle((281,388,364,420),fill=BRASS)
        d.polygon([(219,377),(320,306),(422,377)],fill=INK)
        d.line((320,330,320,261),fill=INK,width=10)
        d.line((222,461,421,461),fill=INK,width=12)
        for j in range(7):
            x=501+124*j
            y=355+(j*191)%180
            d.line([(x-37,y-15),(x-12,y-11),(x,y),(x+18,y-18),(x+39,y-21)],fill=INK,width=7)
        d.polygon([(650,867),(1328,821),(1274,935),(770,955)],fill=VANILLA)
        d.polygon([(693,911),(1301,869),(1274,935),(770,955)],fill=RUST)
        d.rectangle((788,739,1211,838),fill=VANILLA)
        d.rectangle((875,648,1090,742),fill=INK)
        d.rectangle((893,672,1072,706),fill='#f8b86e')
        d.line((1005,648,1005,553),fill=INK,width=10)
        for k in range(8):
            x=816+k*48
            d.rectangle((x,768,x+29,800),fill=INK)
    else:
        d.rectangle((44,216,1452,1082),fill='#a63724')
        for k in range(9):
            r=399-k*31
            d.ellipse((748-r,642-r,748+r,642+r),outline='#ea8750',width=9)
        for k in range(2):
            for j in range(10):
                x=(105+j*31) if k==0 else (1391-j*31)
                h=(41,99,66,182,127,245,78,109,42,19)[j]
                d.rounded_rectangle((x-7,643-h,x+7,643+h),7,fill=BRASS)
        d.rectangle((723,862,772,1082),fill=INK)
        d.rounded_rectangle((514,512,982,941),119,outline=INK,width=27)
        d.rounded_rectangle((563,320,933,875),181,fill=INK,outline=BRASS,width=8)
        for j in range(9):
            y=404+j*47
            w=(87,123,143,147,147,147,143,128,95)[j]
            for a,b in ((748-w,726),(770,748+w)):
                d.rounded_rectangle((a,y-9,b,y+9),9,fill=VANILLA)
        d.ellipse((687,546,809,668),fill=BRASS)
        d.ellipse((701,560,795,654),fill=INK)
        paper.wave(748,607,55,VANILLA)
    text(748,1214,('IL TRAGHETTO','LA VOCE')[i],164,INK,'georgiab',1315)
    d.line((78,1333,1418,1333),fill=INK,width=4)
    text(84,1391,('EFFETTI  /  ESTERNI','DIALOGHI  /  STUDIO')[i],45,RUST,'arialbd',795,'lm')
    text(1407,1391,'38 cm/s    •    STEREO',42,INK,'consolab',554,'rm')
    return paper.im


def label(key,w,h):
    kind=key.rstrip('0123456789')
    i=int(key[len(kind):] or '0')
    if kind=='art':
        return cover(i)
    if kind=='book':
        title,color=BOOKS[i]
        bg=COVERS[color]
        ink=VANILLA if color not in (2,4) else INK
        sheet=Sheet(h,w,bg)
        sheet.label(h*.49,w*.486,title,80,ink,('georgiab','arialbd','timesbd')[i%3],h*.664)
        sheet.wave(87,w/2,58,ink)
        sheet.label(h-98,w/2,f'{i+1:02}',67,ink,'georgia')
        for x in (161,178,h-183):
            sheet.d.line((x,17,x,w-17),fill=ink,width=3)
        return sheet.im.transpose(Image.Transpose.ROTATE_270)
    if kind=='tape':
        sheet=Sheet(w,h,PARCHMENT if i%3==0 else VANILLA)
        accent=(LAGOON,RUST,INK)[i%3]
        sheet.d.rectangle((0,0,w,168),fill=accent)
        sheet.label(w/2,83,f'{i+1:02}',85,VANILLA,'arialbd')
        panel=Sheet(643,w,VANILLA if i%3 else PARCHMENT)
        panel.label(326,w/2,TAPES[i],70,INK,'arialbd',586)
        sheet.im.paste(panel.im.transpose(Image.Transpose.ROTATE_270),(0,181))
        for y in (836,850,937):
            sheet.d.line((14,y,w-14,y),fill=accent,width=4)
        sheet.label(w/2,895,'38 cm/s',31,INK,'consolab')
        sheet.wave(w/2,1004,75,accent)
        return sheet.im
    if kind=='file':
        sheet=Sheet(w,h,VANILLA)
        d=sheet.d
        accent=(LAGOON,RUST,INK,INK,LAGOON)[i%5]
        d.rectangle((12,12,w-12,h-12),outline=accent,width=4)
        d.rectangle((13,14,w-13,135),fill=accent)
        sheet.wave(74,76,51,BRASS)
        sheet.label(198,74,'STUDIO',37,VANILLA)
        sheet.label(w/2,262,f'{i+1:02}',163,accent,'arialbd')
        sheet.label(w/2,402,FILES[i].upper(),43,INK,'arialbd',280)
        for y in (361,449,530,616):
            d.line((28,y,w-28,y),fill=accent,width=3)
        sheet.label(w/2,494,('VOCI','RIPRESE')[i//5],34,accent,'consolab')
        sheet.label(w/2,574,f'FASC. {i*12+1:03} – {i*12+12:03}',30,INK,'consolab',264)
        x=60
        for k in range(36):
            width=2+(k*17+3*i+k*k)%6
            d.rectangle((x,643,x+width-1,689),fill=INK)
            x+=width+2
        return sheet.im
    if kind=='case':
        sheet=Sheet(w,h,VANILLA)
        sheet.d.rectangle((11,11,w-11,h-11),outline=LAGOON,width=4)
        sheet.label(w/2,93,CASES[i],66,INK,'georgiab')
        sheet.label(w/2,182,'ARCHIVIO   /   '+('A','B','C','D')[i],40,RUST,'consolab')
        return sheet.im
    if kind=='door':
        sheet=Sheet(w,h,'#17383c')
        sheet.d.rectangle((10,10,w-10,h-10),outline=BRASS,width=3)
        sheet.label(w/2,97,('V O C I','R U L L I')[i],83,VANILLA,'georgiab')
        sheet.label(w/2,185,'STUDIO    /    0'+str(i+1),33,BRASS,'consolab')
        return sheet.im
    if kind=='service':
        sheet=Sheet(w,h,PARCHMENT)
        sheet.label(w/2,56,'VOXSHOW     /     ARCHIVIO',44,INK)
        sheet.d.line((26,108,w-26,108),fill=INK,width=5)
        sheet.label(w/2,157,'MOBILE     VS – 056 – 01',37,INK,'consolab')
        sheet.label(w/2,207,'24 V     /     4 ×  8 W',31,INK,'consolab')
        return sheet.im
    sheet=Sheet(w,h,INK if kind!='roll' else VANILLA)
    fg=BRASS if kind!='roll' else RUST
    if kind=='index':
        title=f'0{i+1}     /     '+SERIES[i]
    elif kind=='roll':
        title=f'NASTRO   •   0{i+1}'
    else:
        sheet.wave(104,h/2,90,BRASS)
        title='        VOXSHOW'
    sheet.label(w/2,h/2,title,54 if kind!='badge' else 73,fg,'arialbd',w-55)
    return sheet.im


def printing(folder):
    # Le tre mappe vengono composte per fasce per contenere la memoria di lavoro.
    ink=Image.new('RGB',(SIZE,SIZE),VANILLA)
    for key,(x,y,w,h) in ATLAS.items():
        tile=label(key,w,h)
        assert tile.size==(w,h)
        ink.paste(tile,(x,y))
    rng=np.random.default_rng(562)
    rough=Image.new('L',ink.size)
    normal=Image.new('RGB',ink.size)
    for y in range(0,SIZE,256):
        block=(0,y,SIZE,y+256)
        rgb=np.array(ink.crop(block),dtype='f')
        grain=rng.standard_normal(rgb.shape[:2],dtype='f')
        tint=rgb*(1+.024*grain[:,:,None])
        ink.paste(Image.fromarray(np.clip(tint,0,255).astype('u1')),block)
        height=.021*grain+rgb.mean(axis=2)*.00057
        dz,dx=np.gradient(height)
        n=np.stack((127.5-127*dx,127.5+127*dz,255-62*(dx*dx+dz*dz)),axis=2)
        normal.paste(Image.fromarray(np.clip(n,0,255).astype('u1')),block)
        rough.paste(Image.fromarray(np.clip(126+9*grain,0,255).astype('u1')),block)
    for kind,image in (('Tinta',ink),('Rilievo',normal),('Ruvido',rough.convert('RGB'))):
        image.save(folder/f'T_Catalogo_{kind}.png',compress_level=2)


def surfaces(folder):
    x,y,f=field(1024,1024,565)
    grain=f(1024,1024)
    # Tela da legatoria. I fili di ordito e trama si scavalcano a punti alterni.
    u,v=x*154+.053*f(58,14),y*166+.063*f(13,54)
    a,b=np.sin(math.pi*u),np.sin(math.pi*v)
    z=.078*np.cos(2*math.pi*u)+.076*np.cos(2*math.pi*v)+.135*a*b
    z+=.039*grain+.019*f(117,19)
    t=.94+.315*z+.026*f(14,15)
    write(folder,'TelaArchivio',(t,t,t),z,.5+.03*grain-.276*z)
    cork=f(327,319)
    pores=np.maximum(0,-f(127,149)-1.14)
    t=np.maximum(.17,.91+.109*cork-.28*pores+.13*f(35,47)+.067*grain)
    write(folder,'Sughero',(.384*t,.163*t**1.3,.047*t),.072*cork-.241*pores,.51+.038*grain)


if __name__=='__main__':
    dest=Path(sys.argv[1])
    metal(dest)
    veneer(dest)
    surfaces(dest)
    printing(dest)
