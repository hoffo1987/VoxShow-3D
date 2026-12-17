"""Tessuti delle ali. Un rapporto lungo 9 metri per campata, fibra in scala reale."""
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


def runner(wine,w=4096,h=1024):
    # Le linee di ordito e le ombre del punto d'ago continuano alla cucitura.
    rng = np.random.default_rng(36122 if wine else 36121)
    u = (np.arange(w,dtype=np.float32)[None,:]+.5)/w
    v = (np.arange(h,dtype=np.float32)[:,None]+.5)/h
    x,y = (u-.5)*900,(v-.5)*192
    a,b = np.abs(x),np.abs(y)
    tau = math.tau
    main,shade,selvedge,trim,rope,pearl = ([
        (102,41,52),(124,50,53),(51,33,40),(38,89,87),(206,141,76),(239,198,134)] if wine else [
        (36,83,82),(51,100,95),(20,46,51),(172,73,43),(211,147,73),(235,207,149)])
    color = np.empty((h,w,3),np.float32)
    color[:]=main
    relief = np.zeros((h,w),np.float32)
    def dye(mask, rgb, rise=.1):
        m = np.broadcast_to(mask,relief.shape)
        color[m]=rgb
        relief[m]=rise
    def stripe(distance, half, rgb=rope, height=.15):
        dye(np.abs(distance)<half,rgb,height)
    # Damasco tono su tono, a rombi o ad anelli.
    z = ((x+45)%90)-45
    if wine:
        r = np.hypot(z,((y+22.5)%45)-22.5)
        dye((r<20)&(r>17),shade)
        dye((np.abs(z)+np.abs(y)<43)&(a<42),main)
    else:
        d = np.abs(((x+18)%36)-18)+np.abs(((y+18)%36)-18)
        stripe(d-18,.59,shade)
        dye(d<1.6,shade)
    # Cimosa in velluto e viali a due filetti. Il motivo si apre
    # perpendicolarmente alla porta per segnare il punto di svolta.
    swing = np.where(a<94, .5+.5*np.cos(math.pi*a/94),0)
    lane = b+np.zeros_like(x)-swing*7
    dye(b>74,selvedge,.22)
    dye((b>75)&(b<86),trim,.42)
    stripe(b-94,.75,rope)
    stripe(b-89.8,.34,pearl)
    stripe(b-85.7,.76,rope)
    stripe(b-74,.67,rope)
    stripe(lane-61.5,.57)
    stripe(lane-65,.29,pearl)
    # Fregio a losanghe a sinistra e fori da pellicola a destra.
    motif = np.abs(((x+15)%30)-15)
    diamonds = motif*.53+np.abs(b-80.1)
    if wine:
        slots = np.maximum(np.abs(((x+5)%10)-5)/3.03,np.abs(b-80)/2.6)
        dye(slots<1,selvedge,.18)
        dye(slots<.72,rope,.28)
    else:
        stripe(diamonds-3.85,.44,pearl)
        dye(diamonds<1.98,selvedge)
        stripe(b-80.1,.35,rope)
    # Due onde ai lati, come un segnale che parte dal centro della campata.
    p = (a-218)/145
    for i in range(3):
        curve = 54-i*4-(11+3*i)*np.exp(-p*p*3.1)*(1+np.cos(p*6))
        stripe(np.where((a>82+i*13)&(a<368-i*13),b-curve,100),.48 if i==1 else .85,
               rope if i==1 else shade)
    # Rosone in asse con ogni studio, differenziato nei raggi e nei colori.
    radius = np.hypot(x,y)
    angle = np.arctan2(y,x)
    dye(radius<48,main)
    stripe(radius-46.5,.72,shade)
    stripe(radius-40,.49)
    stripe(radius-36,1.53,trim)
    medallion=radius-24.7-5.8*np.cos(angle*(8 if wine else 6))
    stripe(medallion,.84,shade)
    star = (a**.68+b**.68)
    dye(star<8.83,trim,.41)
    stripe(star-8.94,.37,rope)
    stripe(radius-11.8,.84,pearl)
    dye(radius<6,rope,.52)
    for k in (0,1,2):
        dye((np.abs(a-(54+7*k))+b)<(4.2-k),rope if k!=1 else trim)
    fuzz = rng.standard_normal((h,w),dtype=np.float32)
    tufts = noise(rng,u,v,1140,230)
    nap = noise(rng,u,v,58,18)
    grain = np.sin(tau*(u*1610+v*37))*.39+np.cos(tau*v*428)*.38
    wear = np.exp(-(y/37)**2)
    color *= (1+.036*nap+.041*tufts+.047*fuzz+.035*grain+.064*wear)[...,None]
    return color,relief+.26*grain+.13*fuzz+.18*tufts,134+12*tufts+10*fuzz+6*nap-13*wear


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
    for name in ("Ristoro","Cabina","Feltro"):
        layers = maps(acoustic() if name=="Feltro" else runner(name=="Cabina"))
        for suffix,pixels in zip(("Tinta","Rilievo","Ruvido"),layers):
            write_map(path/f"T_Ali{name}_{suffix}.png",pixels)


if __name__=="__main__":
    generate(Path(__file__).resolve().parents[1]/"Saved"/"Modelli")
