"""Matrici originali delle due serigrafie della sala. Coordinate sul foglio 900 × 1170."""
import os
from math import cos, sin, tau, radians, pi
from pathlib import Path
from random import Random
import sys
import subprocess
from tempfile import TemporaryDirectory

import numpy as np


def generate(folder, full=True):
    # Il Python esterno ha Pillow. Scrittura atomica anche con l'esportatore parallelo.
    with TemporaryDirectory(dir=folder) as temp:
        subprocess.run(["python", str(Path(__file__).resolve()), temp, "all" if full else "prints"], check=True)
        for file in Path(temp).glob("*.png"):
            file.replace(folder / file.name)


NIGHT, LAKE, SEA, MINT = "#0b2333", "#114657", "#188482", "#7ac6ad"
RED, FLAME, AMBER, PAPER = "#b92c28", "#f05930", "#ffae42", "#ffedbb"
VIOLET, DARK = "#613748", "#081626"
ZOOM = 4


def bez(a,b,c,d,steps=24):
    return [tuple((1-t)**3*p+3*t*(1-t)**2*q+3*t*t*(1-t)*r+t**3*s
                  for p,q,r,s in zip(a,b,c,d)) for t in (j/steps for j in range(steps+1))]


def arc(x,y,rx,ry,a,b,n=120):
    return [(x+rx*cos(t),y+ry*sin(t)) for t in (radians(a+(b-a)*i/n) for i in range(n+1))]


class Block:
    def __init__(self,color):
        self.im=Image.new("RGB",(900*ZOOM,1170*ZOOM),color)
        self.d=ImageDraw.Draw(self.im)
        self.local=lambda x,y:(x,y)

    def xy(self,pts):
        return [(round(x*ZOOM),round(y*ZOOM)) for x,y in (self.local(*p) for p in pts)]

    def poly(self,c,*pts):
        self.d.polygon(self.xy(pts),fill=c)

    def line(self,c,w,*pts):
        self.d.line(self.xy(pts),fill=c,width=max(1,round(w*ZOOM)),joint='curve')

    def bar(self,c,x,y,w,h,r=0):
        if not r:
            self.poly(c,(x,y),(x+w,y),(x+w,y+h),(x,y+h))
            return
        path=[]
        for i,(u,v) in enumerate(((w-r,h-r),(r,h-r),(r,r),(w-r,r))):
            path+=arc(x+u,y+v,r,r,i*90,i*90+90,16)
        self.poly(c,*path)

    def dot(self,c,x,y,r):
        if r>5:
            self.poly(c,*arc(x,y,r,r,0,360,max(64,int(1.7*r))))
        else:
            u,v=self.local(x,y)
            self.d.ellipse([(u-r)*ZOOM,(v-r)*ZOOM,(u+r)*ZOOM,(v+r)*ZOOM],fill=c)

    def sparkle(self,x,y,r,c=PAPER):
        self.poly(c,(x,y-r),(x+r*.135,y-r*.15),(x+.76*r,y),(x+r*.135,y+r*.15),
                  (x,y+r),(x-r*.135,y+r*.15),(x-.76*r,y),(x-r*.135,y-r*.15))

    def grain(self,seed):
        # Grana e piccole mancanze nella stesura dell'inchiostro.
        r=np.random.default_rng(seed)
        size=2048
        arr=np.array(self.im.resize((size,size),Image.Resampling.LANCZOS))
        y,x=np.indices((size,size),dtype='f')
        # Retino orientato, più visibile nei mezzitoni rossi.
        half=np.clip((np.cos(.92*x+.45*y)+np.sin(.71*y-.35*x)-.97)*2.1,0,1)
        fleck=r.standard_normal((size,size),dtype='f')
        pit=np.clip((fleck-2.21)*.78,0,1)
        mid=(arr[:,:,0].astype('f')-arr[:,:,1])>48
        mist=0
        for n in (82,300,860):
            mist=mist+np.asarray(Image.fromarray(r.standard_normal((n,n),dtype='f')).resize((size,size),Image.Resampling.BICUBIC))
        tone=(.99+.019*mist+.027*fleck-(.045+.08*mid)*half)
        for i in range(3):
            a=arr[:,:,i].astype('f')
            if i==0:
                a=.7*a+.3*np.roll(a,1,1)
            arr[:,:,i]=np.clip(a*tone+(.16*pit)*(240-a)+1.85*fleck,0,255)
        return Image.fromarray(arr)


def harbour_town(m,top,seed,n=44):
    rng=Random(seed)
    for i in range(n):
        x=rng.randint(0,899)
        h=rng.randint(7,33)+int(12*abs(cos(x/44)))
        y=top-h
        w=rng.randint(8,28)
        m.bar(NIGHT,x,y,w,h)
        m.poly(NIGHT,(x-3,y),(x+w*.48,y-rng.randrange(4,14)),(x+w+3,y))
        for a in range(3,w-3,6):
            for b in range(5,h-3,8):
                if rng.random()<.54:
                    m.bar(rng.choice((AMBER,PAPER,SEA)),x+a,y+b,2.4,3.8)


def stars(m,level,seed):
    rng=Random(seed)
    for _ in range(114):
        x,y=rng.uniform(12,885),rng.uniform(10,level)
        r=rng.uniform(.34,1.52)
        m.dot(rng.choice((MINT,AMBER,PAPER)),x,y,r)


def voice():
    m=Block(NIGHT)
    stars(m,750,14)
    # I solchi del disco si aprono sulle onde e sui tetti della città.
    for j in range(16):
        r=371+j*10
        m.line(SEA if j%5==1 else LAKE,2.8 if j%5==1 else 1.65,*arc(456,504,r,r,189,350,240))
    for j in range(42):
        t=tau*j/42
        m.line(AMBER if j%3==0 else MINT,3 if j%3==0 else 1.3,
               (456+345*cos(t),504+345*sin(t)),(456+361*cos(t),504+361*sin(t)))
    m.dot(AMBER,456,504,340)
    m.dot(NIGHT,456,504,334)
    m.dot(FLAME,456,504,325)
    for j in range(44):
        y=460+8.45*j
        w=(325**2-(y-504)**2)**.5
        m.bar(RED,456-w,y,w*2,min(j*.43+.7,8.5))
    for j in range(5):
        r=278-j*13
        m.line(AMBER,2.5 if j==0 else 1.4,*arc(456,504,r,r,0,360,360))
    for j in range(9):
        x=15+106*j
        y=597+54*sin(j*2.7)
        m.sparkle(x,y,7+5*cos(16*j),PAPER)
    for x,y,r in ((141,236,14),(772,207,22),(690,96,7),(632,311,16),(79,468,12),(270,412,8)):
        m.sparkle(x,y,r)
    # Una banda di frequenze e la città illuminata.
    rng=Random(72)
    for x in range(4,900,10):
        w=(.52+.48*sin(.024*x))**2
        h=24+120*w+67*rng.random()
        for k in range(int(h/9)):
            m.bar(SEA if k<14 else AMBER,x,905-k*9,6.6,6)
    harbour_town(m,937,11,90)
    for x,y in [(98,660),(812,726),(656,829),(224,790)]:
        m.poly(NIGHT,(x-10,y+148),(x,y),(x+10,y+148))
        m.line(AMBER,2,(x,y-8),(x,y+11))
        m.dot(FLAME,x,y-8,5)
        for k in range(3):
            m.bar(NIGHT,x-13-6*k,y+64+24*k,26+12*k,97)
            m.bar(MINT,x-9-6*k,y+66+24*k,16+12*k,2)
            for u in range(-2-k,3+k):
                m.bar(AMBER,x+5*u,y+72+24*k,2,11)
    for j in range(11):
        y=948+20*j
        m.line(SEA if j%3 else MINT,1.8+j*.42,*bez((-35,y+44),(261,y-172),(523,y+127),(935,y-66),80))
    # Cavo che disegna il ricciolo a destra della base.
    loop=bez((484,848),(569,1056),(811,1131),(994,1060),64)
    for c,w in ((DARK,26),(MINT,14),(LAKE,9)):
        m.line(c,w,*loop)
    m.bar(DARK,369,864,165,326)
    for x,w,c in ((382,136,LAKE),(389,39,PAPER),(428,22,AMBER),(468,40,SEA),(496,9,MINT)):
        m.bar(c,x,897,w,290)
    for y in (974,983,1122,1134):
        m.bar(NIGHT,379,y,136,5)
    m.bar(NIGHT,350,814,205,127,23)
    m.bar(AMBER,362,852,176,77,14)
    m.bar(PAPER,362,851,80,74,14)
    m.bar(LAKE,454,851,73,75,12)
    m.dot(DARK,450,860,82)
    m.dot(PAPER,450,860,71)
    m.dot(SEA,450,860,62)
    m.dot(NIGHT,450,860,54)
    m.dot(AMBER,450,860,35)
    m.dot(FLAME,450,860,26)
    m.line(NIGHT,8,(433,877),(467,843))
    # La testa ruota intorno alla vite, anche la griglia ha profondità apparente.
    c,s=cos(.26),sin(.26)
    m.local=lambda x,y:(450+c*x+s*(y-860),860-s*x+c*(y-860))
    m.bar(DARK,-241,116,482,665,163)
    m.bar(PAPER,-225,133,450,633,152)
    m.bar(MINT,-169,146,379,606,127)
    m.bar(SEA,-109,161,319,587,98)
    m.bar(LAKE,76,227,131,463,58)
    m.bar(DARK,-193,177,335,551,122)
    m.bar(MINT,-183,190,309,519,103)
    m.bar(PAPER,-183,192,261,512,102)
    for i in range(7):
        x=-127+34*i
        y=202+((i-3)**2)*3.1
        m.bar(NIGHT,x,y,17,295-y,8)
    for i in range(10):
        y=316+35*i
        pad=max(0,(i-7)**2)*3 if i>7 else 0
        m.bar(NIGHT,-189+pad,y,309-pad*2,22,10)
        m.bar(SEA,-169+pad,y+3,33,12,5)
        m.bar(LAKE,-126+pad,y+5,178,4)
        m.bar(DARK,141,y-3,55,22,10)
        m.bar(SEA,148,y-2,34,4)
    for i in range(7):
        x=-129+34*i
        m.bar(NIGHT,x,664,16,42-((i-3)**2)*3.1,6)
    m.bar(NIGHT,-59,152,55,584,19)
    m.bar(PAPER,-51,148,34,584,16)
    m.bar(AMBER,-26,154,10,570,5)
    m.bar(DARK,-91,438,119,63,20)
    m.bar(FLAME,-84,445,105,49,15)
    for i in range(-3,4):
        h=[33,19,24,10][abs(i)]
        m.bar(PAPER,-35+i*12,470-h/2,6,h,2)
    for x in (-211,210):
        m.dot(NIGHT,x,477,14)
        m.dot(AMBER,x,477,9)
        m.line(DARK,3,(x-4,481),(x+4,473))
    m.line(PAPER,4,*arc(-62,297,138,143,189,248))
    m.sparkle(-198,205,47)
    m.sparkle(193,235,21)
    m.sparkle(-194,717,23)
    return m.grain(316)

def boat(m):
    # Propaggine della prua e ponti aperti.
    m.poly(DARK,(292,851),(855,851),(818,903),(318,903))
    m.poly(RED,(323,891),(822,891),(815,900),(332,900))
    m.bar(MINT,305,836,518,15)
    m.poly(PAPER,(333,837),(359,782),(466,782),(505,724),(711,724),(742,781),(753,837))
    m.bar(NIGHT,357,787,387,33)
    m.bar(SEA,339,827,410,9)
    m.bar(NIGHT,493,733,223,31)
    for i in range(13):
        x=366+29*i
        m.bar(AMBER if i%4==0 else PAPER,x,791,22,22,2)
        m.bar(FLAME if i%4==0 else SEA,x,807,22,6)
        m.line(LAKE,1.9,(x,799),(x+22,799))
    for i in range(7):
        x=505+30*i
        m.bar(MINT if i<4 else PAPER,x,737,23,22,2)
        m.poly(SEA,(x,737),(x+12,737),(x,753))
    m.bar(LAKE,473,719,257,8)
    m.bar(PAPER,458,712,281,7)
    m.bar(NIGHT,372,778,387,6)
    m.bar(NIGHT,625,669,90,44)
    m.bar(PAPER,624,692,94,20)
    m.bar(NIGHT,601,661,137,8)
    m.bar(MINT,606,657,126,5)
    for x in (632,653,674,695):
        m.bar(PAPER,x,673,15,14)
    for x in (553,571):
        m.bar(RED,x,681,14,31)
        m.bar(NIGHT,x,681,14,9)
    for x,y in ((637,703),(670,703),(701,703),(385,771),(493,771)):
        m.dot(RED,x,y,10)
        m.dot(PAPER,x,y,6)
        m.dot(NIGHT,x,y,4)
    for x,y,e in ((305,837,342),(755,837,843),(367,774,469),(501,711,614)):
        for t in range(x,e,12):
            m.bar(NIGHT,t,y-17,2,17)
        m.bar(NIGHT,x,y-17,e-x,2.4)
    m.line(NIGHT,3,(598,713),(598,586))
    m.line(NIGHT,3,(558,622),(628,622))
    m.line(NIGHT,1.7,(470,709),(598,602),(645,660))
    m.poly(RED,(596,594),(596,615),(532,602))
    m.dot(AMBER,598,586,4)
    for i in range(17):
        m.dot(AMBER,352+i*26,867,3.8)
    m.poly(PAPER,(842,883),(872,871),(862,886),(901,882),(867,896),(790,907))
    m.poly(MINT,(323,882),(-1,845),(-1,884),(146,879),(74,896),(321,899))
    for x,y,w in ((162,892,222),(659,908,204),(613,915,178),(224,902,219)):
        m.bar(PAPER,x,y,w,4)


def ferry():
    m=Block(FLAME)
    rng=Random(81)
    m.bar(RED,0,0,900,175)
    m.bar(VIOLET,0,0,900,85)
    m.bar(AMBER,0,410,900,374)
    for j in range(16):
        m.bar(FLAME,0,410+j*8,900,7-j*.42)
    for j in range(26):
        x,y=rng.uniform(-140,865),rng.uniform(48,348)
        w=rng.uniform(27,245)
        m.poly(AMBER if y>180 else FLAME,(x,y),(x+w,y-4),(x+w*.91,y+1),(x+w*.25,y+3))
    # Tre anelli richiamano i solchi della prima tavola.
    for j in range(3):
        m.line(AMBER,2.4-j*.55,*arc(610,388,237+j*14,237+j*14,0,360,360))
    m.dot(PAPER,610,388,216)
    for x,y,w in ((370,362,157),(598,225,323),(755,315,192),(200,435,340),(670,412,302)):
        m.poly(AMBER,(x,y),(x+w,y-6),(x+w*.88,y+3),(x+w*.11,y+3))
    # Gabbiani in prospettiva sulla rotta del battello.
    for x,y,r in ((557,380,29),(735,168,38),(375,229,50),(434,278,23),(626,328,52),(521,157,24)):
        for side in (-1,1):
            a=side*r
            m.poly(NIGHT,*bez((x,y),(x+.28*a,y-.42*r),(x+.71*a,y-.28*r),(x+a,y-.19*r)),
                   *bez((x+a,y-.19*r),(x+.6*a,y-.22*r),(x+.24*a,y-.18*r),(x,y+.14*r)))
    # Profili delle creste che scendono al lago.
    def crags(color,pts,lit=None):
        path=[]
        for (x,y),(u,v) in zip(pts,pts[1:]):
            n=max(1,int((u-x)/5))
            path.extend((x+(u-x)*i/n,y+(v-y)*i/n+rng.uniform(-4,4)) for i in range(n))
        m.poly(color,*path,pts[-1],(920,770),(-5,770))
        if lit:
            for a,(x,y) in enumerate(pts[1:-1],1):
                if pts[a-1][1]>y<pts[a+1][1]:
                    for i in range(7):
                        dy=rng.uniform(18,110)
                        m.poly(lit,(x+4*i,y+6*i),(x+7*i+4,y+11*i+5),
                               (x+dy*.32,y+dy+10*i),(x+1*i,y+5+5*i))
    crags("#d45639",[(-10,376),(156,485),(331,368),(423,497),(509,460),(590,512),(748,384),
                     (777,403),(862,311),(921,395)],AMBER)
    crags(VIOLET,[(-5,311),(168,468),(321,507),(424,548),(475,523),(590,610),
                  (731,497),(784,507),(885,413),(925,403)],"#a74b43")
    crags(LAKE,[(-5,396),(155,488),(222,586),(383,613),(550,684),(716,623),(901,497)],SEA)
    crags(SEA,[(-10,606),(134,551),(269,644),(447,707),(616,691),(908,592)])
    harbour_town(m,743,324, 80)
    m.bar(NIGHT,0,737,900,433)
    m.bar(SEA,0,746,900,185)
    for j in range(218):
        y=rng.uniform(749,1159)
        x=rng.uniform(-95,900)
        w=rng.uniform(8,165)
        h=rng.uniform(1,4)*(1+(y-747)/462)
        m.poly(rng.choice((LAKE,SEA,MINT if y<974 else DARK)),(x,y),(x+w*.58,y-h/2),
               (x+w,y),(x+w*.37,y+h),(x+w*.21,y+h*.68))
    for j in range(77):
        y=747+5.52*j
        x=596+rng.uniform(-58,58)
        w=rng.uniform(10,60)+(y-747)*.26
        m.poly(rng.choice((PAPER,AMBER,FLAME)),(x-w,y+1),(x-w*.4,y-2),(x+w,y-1),
               (x+w*.7,y+3+j*.063),(x-.19*w,y+5+j*.06))
    # Faro a fasce, balconata di ghisa e vetri della lanterna.
    m.poly(PAPER,(206,313),(206,341),(750,526))
    for i in range(3):
        m.line(AMBER,1.6,(221,343+i*4),(433,402+i*6))
    for j in range(6):
        y=382+69*j
        w=47+5*j
        c=RED if j%2==1 else PAPER
        m.poly(c,(180-w,y),(180+w,y),(185+w,y+69),(175-w,y+69))
        m.poly(VIOLET if j%2 else LAKE,(180-w,y),(183-w*.13,y),(179-w*.1,y+69),(175-w,y+69))
        m.poly(FLAME if j%2 else AMBER,(180-w*.1,y),(195-w*.1,y),(194-w*.1,y+69),(179-w*.1,y+69))
        if j%2==0:
            m.bar(NIGHT,203,y+24,12,27,5)
    m.poly(NIGHT,(115,355),(245,355),(223,392),(137,392))
    m.bar(NIGHT,97,352,166,12)
    m.bar(NIGHT,134,281,92,74)
    m.bar(AMBER,153,287,68,56)
    for x in (151,172,198,219):
        m.bar(NIGHT,x,283,4,69)
    m.poly(NIGHT,(113,279),(180,225),(247,279))
    m.bar(DARK,120,278,120,8)
    m.poly(RED,(177,230),(200,251),(224,274),(170,274))
    m.bar(NIGHT,178,180,4,51)
    m.dot(NIGHT,180,215,8)
    m.line(NIGHT,3,(148,200),(213,200))
    for x in range(102,262,13):
        m.bar(NIGHT,x,326,2.6,29)
    for y in (325,339):
        m.bar(NIGHT,101,y,158,3)
    m.sparkle(190,313,28)
    boat(m)
    # Strapiombo, tetto della casa del guardiano e vegetazione in controluce.
    m.poly(DARK,(-8,752),(71,725),(229,742),(267,799),(295,842),(354,865),(392,927),
           (451,945),(511,1021),(572,1057),(695,1190),(-8,1190))
    for i in range(23):
        x=rng.uniform(60,472)
        y=784+max(0,(x-226)*.92)+rng.uniform(4,100)
        m.poly(LAKE,(x,y),(x+31,y+4),(x-25,y+118),(x-54,y+136))
    m.poly(PAPER,(-1,632),(40,589),(110,649),(110,737),(-1,762))
    m.poly(RED,(-22,628),(38,575),(126,640),(118,654),(38,594),(-14,639))
    m.bar(NIGHT,11,654,23,59)
    m.bar(NIGHT,65,677,23,59)
    for i in range(26):
        x=i*15
        y=842+x*.68
        h=rng.uniform(44,211) if x>100 else rng.uniform(27,88)
        m.bar(NIGHT,x-2,y-h,4,h)
        for k in range(13):
            w=(k+2)*rng.uniform(.8,2.7)
            yy=y-h+k*h/14
            m.poly(NIGHT,(x,yy-h*.18),(x+w,yy),(x-w,yy+5))
    # Cresta di pini in primo piano e filari di cipressi lungo il sentiero sul promontorio.
    for i in range(20):
        x=i*31+rng.randint(-9,9)
        y=898+x*.49
        h=rng.uniform(46,102)+115*(1-x/604)
        m.bar(DARK,x-3,y-h,6,h+19)
        for k in range(14):
            w=(k+1)*rng.uniform(.8,2.4)
            yy=y-h+k*h/14
            m.poly(DARK,(x,yy-h*.14),(x+w,yy),(x-w,yy+5))
            m.poly(SEA if k%4==0 else LAKE,(x,yy-h*.14),(x+w,yy),(x+w*.48,yy-3))
    for j in range(11):
        x=923-j*18
        y=1112+6*j
        h=rng.uniform(64,127)*(1-.05*j)
        m.poly(DARK,(x-10,y),(x-7,y-.69*h),(x,y-h),(x+8,y-.7*h),(x+14,y))
        m.line(SEA,1.8,(x-8,y-.21*h),(x-6,y-.66*h),(x,y-h))
    m.poly(DARK,(673,1180),(766,1132),(890,1081),(926,1022),(931,1180))
    return m.grain(317)


def fibre(folder):
    sys.path.insert(0,str(Path(__file__).parent/"Personaggi"))
    from superfici import field,write
    x,y,f=field(1024,1024,482)
    grains=f(1024,1024)
    tow=.49*f(112,842)+.43*f(848,121)
    pits=np.maximum(0,(grains+.68*tow)-2.15)
    a=.932+.041*tow+.017*f(72,79)+.026*grains-.099*pits
    write(folder,"Cartone",(a,a,a),.118*tow+.072*grains-.059*pits,.49+.061*tow+.033*grains)


def walnut(folder):
    # Otto posizioni di taglio sulla stessa tavola. Pori lunghi e piccole deviazioni della fibra.
    from superfici import field,write
    x,y,f=field(4096,2048,606)
    g=y+.012*f(6,7)+.0027*f(17,31)+.009*np.sin(8*x+np.sin(16*y))
    for u,v,r in ((.727,.051,.041),(.533,.312,.058),(.09,.844,.027),(.852,.686,.043)):
        dx,dy=(x-u)*.54,y-v
        g+=.71*dy*np.exp(-(dx*dx+dy*dy)/r**2)
    pores=np.maximum(0,f(383,1794)-1.21)
    fine=f(61,1880)
    streak=f(9,343)
    phase=116.8*g+.485*np.sin(48*g)+.068*streak+.022*fine
    late=np.maximum(0,np.cos(2*pi*phase))**4
    glow=np.sin(2*pi*phase)
    a=np.maximum(.17,.976+.105*streak+.069*fine+.086*f(6,87)+.131*glow-.211*late-.218*pores)
    write(folder,"NoceCornice",(.159*a,.056*a**1.21,.021*a**1.29),
          -.141*pores+.068*fine+.023*streak-.108*late,.487+.094*pores-.052*streak+.033*late,False)


def labels(folder):
    # Le due schede sono lette da dietro. Il campo stampato misura 14 × 7 cm.
    im=Image.new("RGB",(2048,2048),"#f3deaf")
    d=ImageDraw.Draw(im)
    for i,title in enumerate(["La voce","Il traghetto"]):
        y=i*1024
        def letters(x,z,s,sz,face="arialbd",c=NIGHT):
            font=ImageFont.truetype(str(Path(os.environ["WINDIR"])/"Fonts"/(face+".ttf")),sz)
            d.text((x,z+y),s,font=font,fill=c,anchor="lm")
        d.rectangle((66,y+65,1982,y+959),outline=NIGHT,width=5)
        d.rectangle((90,y+89,1958,y+935),outline=NIGHT,width=2)
        d.rectangle((90,y+89,1958,y+263),fill=NIGHT)
        letters(154,178,"V O X S H O W     /     S T A M P E   D ' A R C H I V I O",50,c=PAPER)
        letters(1604,179,"N.   0"+str(i+1),69,c=AMBER)
        letters(144,470,title,201,"georgiai")
        d.line((160,y+628,1882,y+628),fill=RED,width=5)
        letters(160,715,"CICLO   I      /      SCENE DAL LAGO",51,c=RED)
        letters(159,835,"Serigrafia su carta di cotone     •     300 g/m²",56,"georgia")
        letters(1501,720,"ESEMPLARE",42)
        letters(1512,843,"07 / 25",93,"georgiai")
        for j,c in enumerate([RED,FLAME,AMBER,SEA,LAKE,NIGHT]):
            d.rectangle((1460+70*j,y+444,1521+70*j,y+526),fill=c)
    rng=np.random.default_rng(413)
    grey=rng.standard_normal((2048,2048),dtype='f')
    a=np.asarray(im).astype('f')
    Image.fromarray(np.clip(a+grey[:,:,None]*5,0,255).astype('u1')).save(folder/"T_Edizione_Tinta.png")
    h=grey*.044+a[:,:,0]*.00071
    norm=np.stack(((np.roll(h,1,1)-np.roll(h,-1,1))*.5,(np.roll(h,1,0)-np.roll(h,-1,0))*.5,
                   np.ones_like(h)),axis=2)
    Image.fromarray((127.5+127.5*norm/np.linalg.norm(norm,axis=2,keepdims=True)).astype('u1')).save(folder/"T_Edizione_Rilievo.png")
    Image.fromarray((132+grey*8).astype('u1')).convert('RGB').save(folder/"T_Edizione_Ruvido.png")


if __name__=="__main__":
    from PIL import Image,ImageDraw,ImageFont
    folder=Path(sys.argv[1])
    atlas=Image.new("RGB",(4096,2048))
    atlas.paste(voice(),(0,0))
    atlas.paste(ferry(),(2048,0))
    atlas.save(folder/"T_Studio_Stampa.png",compress_level=3)
    if sys.argv[2]=="all":
        fibre(folder)
        labels(folder)
        walnut(folder)
