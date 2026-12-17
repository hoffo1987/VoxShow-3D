"""Foglie nervate a due falde, getti nuovi e fioriere di tre misure."""
import random
from mathutils import Vector
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
from banco_ala import Joinery
from comune import export_static

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


def build(name):
    m = Joinery()
    rng = random.Random(386)
    # Ogni coppia di facce condivide il taglio della foglia lungo la nervatura.
    leaves=[]
    def shoot(x,y,z,angle,length,span,rise,wide,kind):
        u=Vector((cos(angle),sin(angle),0))
        v=Vector((-u.y,u.x,0))
        up=Vector((0,0,1))
        foot=Vector((x,y,z))
        root=foot+u*(span*.34)+up*length
        m.tube("MI_Stelo",[(*foot,.62),(*(foot+up*(.58*length)+u*(.081*span)),.54),(*root,.42)],7)
        curl=rng.uniform(-.46,.46)
        spine=[]
        profile=[]
        for i in range(13):
            a=i/12
            p=root+up*(rise*a+span*.21*sin(pi*a))+u*(span*(.29*a+.37*a*a))+v*(span*curl*a*a)
            w=.21+wide*(sin(pi*a)**(.64 if kind=='MI_Foglia' else .94))*(.91+.26*a)
            w*=1+.043*sin(25*a+angle)
            tilt=up*(.26+.73*a)-u*(1.36-a)
            spine.append((*p,.12+.31*(1-a)))
            edge=v+(up*.78+u*.44)*curl*cos(pi*a)
            profile.append([p-edge*w+tilt*(.19*w),p-tilt*.23,p+edge*w+tilt*(.19*w),
                            p+edge*w*.97+tilt*(.218*w+.17),p+tilt*.15,p-edge*w*.97+tilt*(.218*w+.17)])
        # La tangente iniziale determina il verso delle sezioni.
        normal=(profile[0][1]-profile[0][0]).cross(profile[0][2]-profile[0][0])
        if normal.dot(profile[1][1]-profile[0][1]) < 0:
            profile=[list(reversed(row)) for row in profile]
        leaves.append((len(m.vertices),len(profile)))
        m.loft(kind,profile)
        m.tube("MI_Costa",spine[:9],5)

    def bloom(x,y,z,lean):
        # Strelitzia. Lo stelo piega sotto il peso della spata orizzontale.
        m.tube('MI_Stelo',[(x,y,50,.92),(x+3*lean,y+2,91,.83),
                            (x+12*lean,y+8,z-26,.68),(x+17*lean,y+11,z,.58)],7)
        x+=17*lean
        y+=11
        m.tube('MI_Germoglio',[(x-3*lean,y,z-1,2.1),(x+4*lean,y,z,3.8),
                               (x+11*lean,y,z+.7,2.62),(x+23*lean,y,z+3.1,.14)],10)
        for k in range(5):
            a=.21+.29*k
            r=15+3*sin(k*2)
            u=x+lean*(4.4-k*.84)
            m.tube((R,A,'MI_Ocra',A,R)[k],[(u,y,z,1.52),(u+lean*r*.35*cos(a),y+k-2,z+r*.3,2.5),
                    (u+lean*r*cos(a),y+k-2,z+r*sin(a)+7,1.25),
                    (u+lean*r*1.35*cos(a),y+k-3,z+r*sin(a)+10,.11)],7)
        m.tube(L,[(x,y,z,1.41),(x+lean*9,y+2,z+5,1.37),(x+lean*20,y+2,z+6,.14)],7)

    for i,x in enumerate((-35,225,-221)):
        width=(326,165,108)[i]
        y=478
        m.slab(K,x,y,8,width-8,22,14.98,6,.86)
        m.slab(W,x,y,32,width,25,36,9,1.07)
        m.rim(B,x,y,49.94,width,25,9,2,2.98,8,True)
        m.slab('MI_Torba',x,y,50,width-3,21,.78,7)
        m.rim(O,x,y,15,width+.17,25.17,9,.71,2.83,6,True)
        for j in range(int((width-20)/5)):
            m.panel(O,x-width*.5+11.7+j*5,465.1,33,1.56,1.51,30,.63,0,2)
        # Cespugli separati davanti alle campate. I getti bassi nascondono i fusti.
        for j in range(int(width/43)):
            cx=x-width/2+(j+.5)*width/int(width/43)
            height=(82,44,114,61,72,97,51)[(j+4*i)%7]
            for k in range(7):
                low=k<3
                size=rng.uniform(6,23) if low else height*rng.uniform(.53,1.04)
                span=rng.uniform(14,32) if low else rng.uniform(23,48)
                angle=(.26,1.65,2.89,.34,2.7,.87,2.13)[k]+rng.uniform(-.13,.13)
                # Il ciuffo si apre verso i lati e sale al centro.
                shoot(cx+rng.uniform(-6,6),-476,50,angle,size,span,
                      rng.uniform(11,24) if low else rng.uniform(25,60),rng.uniform(6,13),
                      rng.choice(['MI_Lamina','MI_Foglia','MI_Germoglio']))
    for x,z,sign in [(-209,135,1),(-118,161,-1),(152,154,1),(241,139,-1)]:
        bloom(x,-473,z,sign)
    for t,(x,y,r,h) in enumerate(((373,187,31,53),(372,-303,34,69),(-393,263,24,51))):
        for q,z0,z1 in ((K,.51,7),(B,7,9.4)):
            m.turn(q,x,-y,[(z0,r*.68),(z1,r*.69)],32)
        waist=(.84,.93,.74)[t]
        clay=(R,T,C)[t]
        m.turn(clay,x,-y,[(9.4,r*.67),(10,r*.72),(12,r*waist),(h-6,r),(h-4,r),
                          (h,r*.996),(h+1,r*.96),(h+.91,r*.89),(h-7,r*.86)],48)
        # Tre vasi diversi. Coste coniche, smalto a fasce, baccellatura.
        if t==1:
            for j in range(5):
                z=h-12-j*2.85
                rr=r*(waist+(1-waist)*(z-12)/(h-18))
                m.collar((B,L,W,L,B)[j],(x,y,z),(0,0,1),rr+.37,rr-.62,1.37,48)
        else:
            for j in range(32 if not t else 24):
                a=tau*j/(32 if not t else 24)
                m.rod(clay,(x+r*waist*cos(a),y+r*waist*sin(a),12.03),
                      (x+r*cos(a),y+r*sin(a),h-6),.83 if not t else 1.48,7)
        m.turn('MI_Torba',x,-y,[(h-7,r*.87),(h-3,r*.88)],32)
        m.collar(B,(x,y,h-4),(0,0,1),r+.31,r-.5,1.67,48)
        for j in range(18):
            a=j*2.4
            rr=r*(.44+.32*sin(j*6.13)**2)
            cx,cy=x+rr*cos(a),y+rr*sin(a)
            m.turn((W,'MI_Torba',O)[j%3],cx,-cy,[(h-3.1,1.77),(h-2.36,1.62),(h-2.01,.92)],6)
        for j in range(25):
            a=j*2.399
            shoot(x+r*.27*cos(a),y+r*.27*sin(a),h-4,a,rng.uniform(7,22)+j*3.89,
                  rng.uniform(24,43)-.37*j,rng.uniform(15,35)+j*.66,rng.uniform(6,12),
                  ('MI_Foglia','MI_Germoglio','MI_Lamina','MI_Foglia')[j%4])
    obj=m.finish(name,81500)
    data=obj.data
    uv=data.uv_layers.active
    coords={}
    for start,count in leaves:
        for i in range(count):
            for j,u in enumerate((.018,.5,.982,.982,.5,.018)):
                # Sui bordi anche lo spessore ha la propria coordinata UV.
                coords[start+6*i+j]=(u+.007*(j>=3),.015+.97*i/(count-1))
    for loop in data.loops:
        if loop.vertex_index in coords:
            uv.data[loop.index].uv=coords[loop.vertex_index]
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
