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


def island(blue,w=2048,h=1024):
    # Campi di lana intarsiati, con pelo più corto sulla battuta delle sedute.
    rng = np.random.default_rng(36210+int(blue))
    u = (np.arange(w,dtype=np.float32)[None,:]+.5)/w
    v = (np.arange(h,dtype=np.float32)[:,None]+.5)/h
    x,y = u*302,v*157
    palette = np.array([(41,76,78),(42,100,103),(168,87,56),(205,133,81),
                        (213,189,145),(32,51,60),(96,139,133)],np.float32)
    dye = np.full((h,w),0 if blue else 2,dtype=int)
    if blue:
        radius=np.hypot(x-85,y-181)
        dye[radius<114]=5
        dye[(radius>118)&(radius<120)]=6
        dye[(radius>130)&(radius<135)]=6
        dye[np.hypot(x-224,y-41)<63]=1
        dye[np.hypot(x-219,y-55)<33]=3
        dye[(y<30)&(x<120)]=1
        for i in range(7):
            dye[(np.abs(y-45-5*i)<.67)&(x<70+i*11)]=4
    else:
        curve = y-12-48*np.cos((x-103)/61)
        dye[curve<0]=3
        dye[np.hypot(x-68,y-73)<41]=4
        dye[(curve>60)&(x<172)]=0
        dye[(curve>92)&(x<172)]=1
        dye[(np.hypot(x-293,y-164)<90)]=5
        for i in range(8):
            dye[np.abs(curve-14-4*i)<.76]=3 if i%4 else 4
    border = np.maximum(0,np.abs(x-151)-123)
    rim = 28-np.hypot(border,np.maximum(0,np.abs(y-78.5)-50.5))
    dye[rim<2.6]=5 if blue else 2
    dye[(rim<3.6)&(rim>2.9)]=6 if blue else 3
    nap = noise(rng,u,v,38,21)
    pile = noise(rng,u,v,835,464)
    fiber = rng.standard_normal((h,w),dtype=np.float32)
    weave = np.sin(math.tau*(u*825+v*15))*.7+np.cos(math.tau*v*416)*.52
    edge = (dye!=np.roll(dye,1,1)) | (dye!=np.roll(dye,1,0))
    tint = palette[dye]*(1+.036*nap+.055*pile+.06*fiber+.07*weave-.19*edge)[...,None]
    return tint,.24*weave+.18*fiber+.32*pile-.45*edge,135+12*pile+10*fiber+5*nap


def oak(size=2048):
    # Sedici tavole da 187,5 x 18,75 cm. Ogni tavola ha un cuore e un verso.
    rng=np.random.default_rng(36007)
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
    rings = 23.4*ray+wide*.43+grain*.14
    dark = np.maximum(0,np.cos(math.tau*rings))**8
    pores = noise(rng,u,v+.00092*bend,48,1500)
    thin = noise(rng,u,v+.001*bend,15,825)
    flecks = noise(rng,u,v,212,1824)
    specks = np.maximum(0,pores-.66)*np.maximum(0,flecks+.67)
    value = (1+.045*wide+.028*bend+.018*grain+.036*thin-.083*dark+
             .027*pores-.12*specks+.025*flecks)
    tones = rng.uniform(.87,1.095,(16,1)).astype(np.float32)[row[:,0]]
    tint = (value*tones)[...,None]*np.array([202,148,104],np.float32)
    return tint,.07*thin+.053*pores-.152*specks-.126*dark,129+6*grain+9*thin+18*specks+9*dark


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
        a,b = (k%2)*w,(k//2)*h
        atlas[b:b+h,a:a+w] = np.asarray(im)
    speck = np.random.default_rng(857).standard_normal((2*h,2*w),dtype=np.float32)
    return atlas+speck[...,None]*2.2,speck*.019,128+speck*3


def acoustic(size=1024):
    # Feltro pressato su un pannello microforato da 80 cm.
    rng = np.random.default_rng(36123)
    u = (np.arange(size,dtype=np.float32)[None,:]+.5)/size
    v = u.T
    speck = rng.standard_normal((size,size),dtype=np.float32)
    spots = noise(rng,u,v,16,27)
    a,b = (u*80)%1-.5,(v*80)%1-.5
    hole = np.clip((.207-np.hypot(a,b))*14,0,1)
    lint = noise(rng,u,v,92,431)
    value = 218+7*spots+11*lint+12*speck-138*hole
    return np.stack((value,value,value),-1),.14*lint+.064*speck-.94*hole,132+8*lint+6*speck+41*hole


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
    for name,builder in (("Ristoro",lambda: island(False)),("Cabina",lambda: island(True)),
                         ("Feltro",acoustic),("Rovere",oak),("Stampe",prints)):
        layers = maps(builder())
        for suffix,pixels in zip(("Tinta","Rilievo","Ruvido"),layers):
            write_map(path/f"T_Ali{name}_{suffix}.png",pixels)


if __name__=="__main__":
    generate(Path(__file__).resolve().parents[1]/"Saved"/"Modelli")
