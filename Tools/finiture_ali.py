"""Tessuti, tavole e stampe in scala per i corridoi degli studi."""
from pathlib import Path
import math
import struct
import zlib

import numpy as np


def write_map(path, pixels):
    h,w,_ = pixels.shape
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    scan = b"".join(b"\0"+row.tobytes() for row in pixels)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))
                     +chunk(b"IDAT",zlib.compress(scan,3))+chunk(b"IEND",b""))


def noise(rng,u,v,nx,ny):
    g = rng.standard_normal((ny,nx),dtype=np.float32)
    def pair(t,n):
        i = np.floor(t).astype(np.int32)
        f = (t-i).astype(np.float32)
        return i%n,(i+1)%n,f*f*(3-2*f)
    a,b,p = pair(u*nx,nx)
    c,d,q = pair(v*ny,ny)
    return ((1-p)*g[c,a]+p*g[c,b])*(1-q)+((1-p)*g[d,a]+p*g[d,b])*q


def island(blue,w=2048,h=1024,second=False):
    """Quattro intarsi tessili, un filato più rigido per le linee e un velluto per i campi."""
    code=2*int(blue)+int(second)
    rng=np.random.default_rng(38006+code)
    u=(np.arange(w,dtype=np.float32)[None,:]+.5)/w
    v=(np.arange(h,dtype=np.float32)[:,None]+.5)/h
    x,y=u*302,v*157
    palette=np.array([(26,60,67),(39,107,111),(160,69,46),(211,124,69),
                      (237,209,162),(24,38,51),(103,161,150),(193,93,54)],np.float32)
    dye=np.full((h,w),(2,5,0,1)[code],np.int16)
    def paint(test,ink):
        dye[np.broadcast_to(test,(h,w))]=ink
    def disc(a,b,r,ink):
        paint((x-a)**2+(y-b)**2<r*r,ink)
    if code==0:
        # Gradinate e orbite per il salottino di lettura.
        disc(92,78,79,7)
        disc(87,78,56,3)
        disc(239,13,91,5)
        for k in range(6):
            r=np.hypot(x-104,y-62)
            paint((abs(r-45-k*8.6)<1.1)&(y<62)&(x<103),4)
            paint((x>191+k*11)&(x<198+k*11)&(y>94-k*5),6 if k%2 else 1)
        disc(91,83,27,4)
        paint((x>123)&(x<144)&(y>70),2)
    elif code==1:
        # Una tazzina vista dall'alto e i cerchi lasciati sul tavolo.
        wave=58+27*np.sin(x*.027-2)+.18*(x-140)
        paint(y<wave,7)
        for i in range(6):
            paint(abs(y-wave-5.3*i)<1.46,3 if i else 4)
        for a,b,r,c in ((227,54,46,2),(75,88,54,1),(75,88,34,4),(75,88,26,2),(233,47,19,3)):
            disc(a,b,r,c)
        paint(abs(np.hypot(x-232,y-48)-34)<1.36,4)
    elif code==2:
        # Modulazione di larghezza come i tasti di chiamata.
        for i in range(21):
            a=16+13.5*i
            d=np.hypot(x-a,np.maximum(0,abs(y-80)-42*(.5+.5*math.cos(.66*i))**.45))
            paint(d<5.4,(1,1,6,6,5,5)[i%6])
        disc(201,80,42,5)
        disc(202,79,33,0)
        disc(201,80,14,3)
    else:
        # Intreccio di curve sotto i due ventagli in feltro.
        disc(78,83,91,5)
        disc(209,62,70,0)
        for i in range(12):
            a=83 if i<6 else 210
            b=91 if i<6 else 61
            r=np.hypot(x-a,y-b)
            paint(abs(r-30-(i%6)*6)<(1.48 if i%2 else .81),6 if i%3 else 3)
        disc(84,91,18,3)
        paint((y>121)&(x>112),5)
        for i in range(3):
            paint((abs(y-130-i*6)<1.1)&(x>111),4)
    nap=noise(rng,u,v,38,21)
    pile=noise(rng,u,v,935,476)
    fiber=rng.standard_normal((h,w),dtype=np.float32)
    # La battuta segue la direzione del filo di ogni inserto.
    warp=np.sin(math.tau*(u*699+v*45))
    weft=np.sin(math.tau*(v*392+u*61))
    weave=np.where(dye%2,warp,weft)*.76+np.cos(math.tau*(v*260+u*483))*.37
    edge=(dye!=np.roll(dye,1,1)) | (dye!=np.roll(dye,1,0))
    tint=palette[dye]*(1+.036*nap+.055*pile+.06*fiber+.061*weave-.157*edge)[...,None]
    return tint,.23*weave+.18*fiber+.26*pile-.38*edge,135+12*pile+10*fiber+5*nap+4*(dye%2)


def tapestries(blue):
    halves=[island(blue,second=i) for i in (0,1)]
    return tuple(np.concatenate(pair,axis=0) for pair in zip(*halves))


def oak(size=2048):
    # Sedici tavole da 187,5 x 18,75 cm. Ogni tavola ha un cuore e un verso.
    rng=np.random.default_rng(36481)
    u = (np.arange(size,dtype=np.float32)[None,:]+.5)/size
    v = (np.arange(size,dtype=np.float32)[:,None]+.5)/size
    row = (16*v).astype(int)
    grain = noise(rng,u,v,8,189)
    wide = noise(rng,u,v,3,61)
    bend = noise(rng,u,v,2,43)
    center = rng.uniform(-.24,1.24,(16,1)).astype(np.float32)[row[:,0]]
    shift = rng.uniform(-.15,1.15,(16,1)).astype(np.float32)[row[:,0]]
    depth = v*16-row-center+.064*bend+.016*grain
    ray = np.hypot(depth,.28+.36*(u-shift)**2)
    rings = 26.2*ray+wide*.46+grain*.16
    dark = np.maximum(0,np.cos(math.tau*rings))**8
    pores = noise(rng,u,v+.00092*bend,48,1500)
    thin = noise(rng,u,v+.001*bend,15,825)
    flecks = noise(rng,u,v,212,1824)
    specks = np.maximum(0,pores-.66)*np.maximum(0,flecks+.67)
    curl = np.exp(-156*(u-shift)**2-52*depth**2)
    value = (1-.19*curl+.047*wide+.028*bend+.018*grain+.036*thin-.083*dark+
             .027*pores-.12*specks+.025*flecks)
    tones = rng.uniform(.902,1.09,(16,1)).astype(np.float32)[row[:,0]]
    tint = (value*tones)[...,None]*np.array([198,146,101],np.float32)
    return tint,.07*thin+.053*pores-.152*specks-.126*dark-.35*curl,119+6*grain+9*thin+18*specks+9*dark


def prints(unit=1024):
    """Quattro fondali originali di produzione. Atlante 2 x 2 con bordi al vivo."""
    from PIL import Image, ImageDraw
    w,h = unit*3//2,unit
    atlas = np.zeros((2*h,2*w,3),np.float32)
    for k in range(4):
        rng = np.random.default_rng(922+k)
        top,bottom,moon,far,mid,near,accent = [
            ("12263e","ec9160","fff0c1","91778c","415272","132c42","ff7043"),
            ("14334e","70c7c3","ffe5a7","418995","21566d","102e49","faab64"),
            ("181936","f58966","ffdb97","855974","513655","212139","f44d46"),
            ("12243e","7399bd","f0c992","405675","233d65","101932","d55439")][k]
        def rgb(code):
            return np.array(tuple(bytes.fromhex(code)),np.float32)
        t = np.linspace(0,1,h)[:,None]**.88
        sky = (rgb(top)*(1-t)+rgb(bottom)*t).astype(np.uint8)
        im = Image.fromarray(np.repeat(sky[:,None,:],w,axis=1))
        d = ImageDraw.Draw(im)
        def xy(p):
            return tuple(round(v*h/1000) for v in p)
        def poly(mat,*pts):
            d.polygon([xy(p) for p in pts],fill="#"+mat)
        def line(mat,a,b,n=2):
            d.line([xy(a),xy(b)],fill="#"+mat,width=max(1,round(n*h/1000)))
        def dot(mat,x,y,r):
            d.ellipse((xy((x-r,y-r)),xy((x+r,y+r))),fill="#"+mat)
        for i in range(112):
            x,y=rng.uniform(0,1500),rng.uniform(0,430)
            dot("faebdb",x,y,rng.uniform(.5,2.1))
        sx,sy,sz=[(1010,466,189),(345,320,141),(905,456,238),(705,372,222)][k]
        dot(moon,sx,sy,sz)
        for i in range(16):
            u,v = rng.uniform(0,1500),rng.uniform(260,538)
            line("ffd6ae",(u,v),(u+rng.uniform(25,126),v),rng.uniform(.8,2.7))
        for j,c in enumerate((far,mid,near)):
            y = 606+83*j
            if k in (0,1):
                pts=[(x,y-float(rng.uniform(42,196))-.00023*(x-740)**2) for x in range(-60,1600,80+j*64)]
                if j==2:
                    pts=[(-20,659),(0,577),(244,601),(409,740),(630,794),
                         (1100,729),(1333,557),(1550,469)]
                poly(c,*pts,(1600,1000),(-60,1000))
                for (a,b),(e,f) in zip(pts,pts[1:]):
                    if b<f and j<2:
                        poly((mid,near)[j],(a,b),(e,f),(e-48,f+65))
            else:
                for x in range(-90,1550,73+j*25):
                    top_y = y-float(rng.uniform(72,282))
                    if (k==3 and 444<x<949) or (k==2 and 660<x<1100):
                        top_y+=127
                    poly(c,(x,top_y),(x+84+j*29,top_y),(x+84+j*29,920),(x,920))
                    if x%4:
                        line(c,(x+32,top_y+1),(x+32,top_y-55),6)
                    for a in range(3):
                        for b in range(7):
                            if rng.random()<.54:
                                py=top_y+25+24*b
                                line(moon,(x+10+a*22,py),(x+19+a*22,py),6)
        poly(mid,(0,735),(1500,735),(1500,1000),(0,1000))
        for i in range(260):
            y=rng.uniform(741,1000)
            x=rng.uniform(-70,1500)
            ink=moon if abs(x-sx)<(y-662)*.39 else (far,near)[i%2]
            line(ink,(x,y),(x+rng.uniform(13,93),y),rng.uniform(1,5))
        if k==0:
            poly(near,(0,723),(230,680),(614,852),(823,1040),(0,1040))
            poly(moon,(189,720),(234,409),(286,409),(335,722))
            for y in (456,555):
                poly(accent,(222-(y-456)*.15,y),(295+(y-456)*.15,y),
                     (302+(y-456)*.15,y+50),(215-(y-456)*.15,y+50))
            poly(near,(207,341),(258,298),(319,341),(319,411),(207,411))
            dot(moon,262,377,24)
            for x in (216,308):
                line(near,(x,338),(x,425),8)
            poly(near,(623,325),(843,298),(860,330),(754,356),(664,352),(621,340),(573,339),(554,294),(577,293))
            poly(accent,(581,333),(845,305),(857,325),(769,343),(699,345))
            line(near,(663,285),(813,267),13)
            for x in (709,789):
                line(near,(x,279),(x+9,325),6)
            line(near,(867,268),(876,365),7)
        if k==1:
            for a,b,r in ((920,734,283),(1194,808,163),(539,847,104)):
                poly(moon,(a,b-r),(a,b-27),(a-r*.57,b-27))
                poly(accent,(a+11,b-r*.78),(a+11,b-27),(a+r*.41,b-27))
                poly(near,(a-r*.54,b-16),(a+r*.47,b-16),(a+r*.32,b+12),(a-r*.45,b+12))
        if k==2:
            for i in range(3):
                x,y=384+i*322,637-45*i
                line(near,(x,y),(x,802),14)
                dot(moon,x,y,13)
            poly(near,(0,811),(1500,620),(1500,670),(0,893))
            line(accent,(0,804),(1500,613),8)
            line(moon,(0,815),(1500,624),4)
        if k==3:
            for x in (247,1244):
                line(near,(x,207),(x,782),20)
                line(near,(x-55,241),(x+55,241),12)
            line(near,(251,223),(761,402),5)
            line(near,(761,402),(1244,223),5)
            for i in range(6):
                x=154+i*135
                poly(accent,(x,978),(x+193,837),(x+214,843),(x+48,990))
        # Ultimo piano di stampa, dettagli a china sui quattro bozzetti.
        if k==0:
            for z in (354,395,406):
                line(accent,(190,z),(335,z),5)
            for x in range(193,338,16):
                line(near,(x,396),(x,421),4)
            for x in range(649,823,22):
                dot(moon,x,323-(x-649)*.11,4)
            for i in range(46):
                x=rng.uniform(0,464)
                y=rng.uniform(784,980)
                poly(mid,(x,y),(x+31,y-32),(x+54,y-33),(x+77,y))
        if k==1:
            for i in range(37):
                x,y=rng.uniform(860,1420),rng.uniform(140,365)
                line(moon,(x-8,y-7),(x,y),3)
                line(moon,(x,y),(x+13,y-4),3)
            for j in range(2):
                for i in range(26):
                    y=703+77*j+4*i
                    x=268+16*i+231*j
                    line(moon,(x,y),(x+64,y),3)
        if k==2:
            for i in range(23):
                x=72*i
                y=879-0.144*x
                line(near,(x,y-8),(x+7,y+117),11)
                line(accent,(x,y+26),(x+71,y+11),3)
            for x in (322,917,1099):
                y=781-.13*x
                poly(near,(x,y),(x+25,y-31),(x+94,y-31),(x+136,y))
                poly(accent,(x+29,y-4),(x+38,y-24),(x+83,y-24),(x+104,y-4))
                dot(moon,x+127,y,7)
        if k==3:
            for i in range(11):
                x=330+i*88
                y=222+.342*(504-abs(761-x))
                line(near,(x,y),(x,y+18),3)
                dot(moon,x,y+21,7)
            for x in (364,1204):
                line(near,(x,766),(x,432),13)
                line(near,(x,432),(x+65,432),10)
                dot(moon,x+69,433,16)
        a,b = (k%2)*w,(k//2)*h
        atlas[b:b+h,a:a+w] = np.asarray(im)
    speck = np.random.default_rng(857).standard_normal((2*h,2*w),dtype=np.float32)
    return atlas+speck[...,None]*2.2,speck*.019,128+speck*3


def acoustic(size=1024):
    # Fibra pressata con microfori sfalsati e bordo compresso.
    rng=np.random.default_rng(36347)
    u=(np.arange(size,dtype=np.float32)[None,:]+.5)/size
    v=u.T
    speck=rng.standard_normal((size,size),dtype=np.float32)
    spots=noise(rng,u,v,16,24)
    a,b=(u*60+.5*((v*60).astype(int)%2))%1-.5,(v*60)%1-.5
    radius=np.hypot(a,b)
    hole=np.clip((.217-radius)*15,0,1)
    rim=np.clip(1-abs(radius-.246)*22,0,1)
    lint=noise(rng,u,v,89,542)
    value=224+6*spots+12*lint+12*speck-147*hole+9*rim
    return np.stack((value,value,value),-1),.16*lint+.077*speck-.94*hole+.11*rim,122+8*lint+5*speck+52*hole


def surface(key,size=1024):
    """Trame da un metro. Ogni finitura ha il proprio rilievo fisico e una risposta alla luce."""
    rng=np.random.default_rng(3680+sum(map(ord,key)))
    u=(np.arange(size,dtype=np.float32)[None,:]+.5)/size
    v=u.T
    t=math.tau
    grit=rng.standard_normal((size,size),dtype=np.float32)
    cloud=noise(rng,u,v,9,13)
    if key=="Frassino":
        # Taglio di quarto con raggi e pori allungati.
        bend=noise(rng,u,v,3,14)
        fine=noise(rng,u,v,7,301)
        streaks=noise(rng,u,v+.007*bend,19,733)
        p=v+.014*bend+.003*cloud
        line=np.maximum(0,np.sin(t*(p*59+.22*fine)))**6
        rays=noise(rng,u,v,104,642)
        pores=np.maximum(0,streaks-.72)*np.maximum(0,rays+.8)
        shade=235-23*line+6*cloud+9*fine+6*streaks-31*pores
        height=.066*streaks+.029*grit-.23*pores-.15*line
        rough=122+21*line+16*pores+6*fine
    elif key=="Maglia":
        # Due strati di rete in rilievo per altoparlanti, sottomensole e controsoffitto.
        weft=np.sin(t*(u*171+v*86))
        warp=np.sin(t*(u*171-v*86))
        loop=np.cos(t*u*171)
        crossing=np.maximum(weft+.32*loop,warp-.32*loop)
        shade=166+58*crossing+6*cloud+9*grit
        height=.39*crossing+.063*grit
        rough=141-21*crossing+6*grit
    elif key=="Lino":
        warp=noise(rng,u,v,434,16)
        weft=noise(rng,u,v,15,401)
        beat=np.sin(t*(u*281+v*3))+.9*np.cos(t*(v*256+u*4))
        fold=np.where(np.sin(t*(u*96-v*128))>0,warp,weft)
        shade=217+8*cloud+12*beat+10*fold+12*grit
        height=.144*beat+.08*grit+.107*fold
        rough=129+7*cloud+11*fold+8*beat
    elif key=="Anodizzato":
        fine=noise(rng,u,v,6,951)
        scan=noise(rng,u,v,22,337)
        cut=np.minimum(0,scan+1.24)
        shade=235+9*fine+4*grit+11*cut+3*cloud
        height=.081*fine+.035*grit+.069*cut
        rough=114+14*fine+8*scan+7*grit+7*cloud
    elif key=="Lacca":
        orange=noise(rng,u,v,420,460)
        dust=noise(rng,u,v,114,127)
        shade=245+3*cloud+4*orange+3*grit
        height=.088*orange+.042*dust+.033*grit
        rough=123+9*orange+6*dust+4*cloud
    else:
        raise ValueError(key)
    return np.stack((shade,shade,shade),axis=-1),height,rough


def maps(surface):
    color,height,rough = surface
    def encode(arr):
        return np.clip(np.rint(arr),0,255).astype(np.uint8)
    x = (np.roll(height,1,1)-np.roll(height,-1,1))*.29
    y = (np.roll(height,1,0)-np.roll(height,-1,0))*.29
    normal = np.stack((x,y,np.ones_like(x)),axis=-1)
    normal *= 127/np.linalg.norm(normal,axis=-1,keepdims=True)
    return encode(color),encode(128+normal),encode(np.repeat(rough[:,:,None],3,axis=2))


def generate(path):
    path.mkdir(exist_ok=True,parents=True)
    for name,builder in (("Ristoro",lambda: tapestries(False)),("Cabina",lambda: tapestries(True)),
                         ("Feltro",acoustic),("Rovere",oak),("Stampe",prints),
                         *((key,lambda k=key:surface(k)) for key in ("Maglia","Frassino","Anodizzato","Lacca","Lino"))):
        layers = maps(builder())
        for suffix,pixels in zip(("Tinta","Rilievo","Ruvido"),layers):
            write_map(path/f"T_Ali{name}_{suffix}.png",pixels)


if __name__=="__main__":
    generate(Path(__file__).resolve().parents[1]/"Saved"/"Modelli")
