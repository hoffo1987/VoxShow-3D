"""Telaio, davanzale e meccanismo della tenda. Il vetro da 14 mm viene creato dalla mappa."""
from math import sin, cos, pi, tau
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from serramenti import (Joinery, finish_maps, OAK, NUT, CUT, FELT, LINER, BRASS, STEEL, DARK,
                        RUBBER, FRONT, CORD, GOLD, TEAL, STITCH, FACE, BORDER, STRIPE, TAPE)


HALF,HEIGHT=131.,122.
X=133.34


def surround(m,slot,section):
    corners=((-1,False),(-1,True),(1,True),(1,False))
    for k,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        first=len(m.faces)
        rings=[]
        # I quattro pezzi hanno isole UV separate, una fuga da 0,24 mm e tagli a 45°.
        for sx,top in (a,b):
            rings.append([(sx*(HALF-r-(.012 if k%2 else 0)),y,
                           61+(1 if top else -1)*(61-r-(0 if k%2 else .012))) for r,y in section])
        m.loft(slot,rings,False)
        if slot==NUT:
            m.grain(first,0 if k%2 else 2,k*.329+.017*section[0][0],1.61 if k%2 else 1.16)


def frame(m):
    # Sezione del coprifilo e del telaio in noce, simmetrica sui due lati.
    # Il filetto e il giunto d'ombra sono separati dalla battuta del vetro.
    half = [(-.16, -9.83), (-4.96, -9.83), (-5.14, -10.14), (-5.14, -10.94),
            (-5.06, -11.22), (-4.83, -11.42), (-4.54, -11.51), (-3.82, -11.51),
            (-3.7, -11.37), (-3.26, -11.37), (-3.14, -11.51), (-.34, -11.51),
            (.04, -11.42), (.27, -11.14), (.39, -10.87), (.39, -10.54),
            (.74, -10.54), (.74, -11.04), (.93, -11.51), (1.34, -11.8),
            (2.31, -11.8), (2.96, -11.61), (3.45, -11.13), (3.68, -10.52),
            (3.68, -4.46), (3.56, -4.11), (3.56, -1.6), (3.26, -1.22)]
    surround(m, NUT, half + [(r, -y) for r, y in reversed(half)])
    for sign in (-1, 1):
        def trim(slot, profile):
            section = [(r, sign*y) for r, y in profile]
            surround(m, slot, section if sign < 0 else section[::-1])

        trim(BRASS, [(-3.76, 11.34), (-3.68, 11.56), (-3.3, 11.56), (-3.21, 11.34)])
        trim(DARK, [(.27, 10.44), (.31, 10.8), (.78, 10.8), (.81, 10.44)])
        # Fermavetro sporgente e guarnizione elastica, arretrati rispetto alla cornice.
        trim(NUT, [(3.42, 4.18), (3.76, 4.18), (4.17, 4.03), (4.91, 3.06),
                   (5.03, 2.67), (5.03, 1.3), (3.42, 1.3)])
        trim(BRASS, [(4.91, 2.35), (5.08, 2.3), (5.08, 2.04), (4.91, 2.)])
        trim(RUBBER, [(3.09, 1.44), (5.19, 1.44), (5.48, 1.28), (5.62, 1.05),
                    (5.62, .68), (5.43, .672), (3.09, .672)])
        trim(DARK, [(3.608,8.48),(3.765,8.42),(3.82,8.20),(3.82,4.78),(3.73,4.56),(3.617,4.51)])
        trim(BRASS, [(3.803,6.45),(3.851,6.39),(3.851,6.22),(3.803,6.13)])
    m.mark('Telaio a mitra e fermavetri')
    # Battuta arretrata nel vano e viti sul coprifilo.
    for sign in (-1,1):
        for x in (-132.64,132.64):
            for z in (8,61,114):
                m.bolt(x,sign*11.54,z,.478,sign,x*.5+z*.91)
        for x in (-106,-50,0,50,106):
            m.bolt(x,sign*11.555,2.13,.34,sign,x*.5)
    m.mark('Viti dei montanti')
    first=len(m.faces)
    m.box(NUT, (0, -3.12, 1.43), (273.46, 39.66, 3.72), 2.23, .79, 10)
    m.box(NUT, (0, -4.32, -.7), (269.4, 33.25, 1.37), 1.73, .55, 8)
    m.box(BRASS, (0, -22.94, 1.13), (268.4, .16, .37), .069, .05, 5)
    m.box(BRASS, (0, 16.71, 1.13), (268.4, .17, .37), .07, .05, 5)
    # Battuta arretrata per il telo. Chiude la linea di luce visibile dal
    # corridoio senza attraversare l'orlo che si posa davanti alla battuta.
    m.box(NUT, (0, -10.52, 4.65), (256.4, 3.6, 3.12), .71, .34, 6)
    m.box(DARK, (0, -11.85, 6.26), (255.5, .76, .52), .27, .16, 5)
    m.grain(first,0,.382,1.596)
    for y in (-22.948,16.708):
        m.box(DARK,(0,y,.453),(267.2,.116,.135),.044,.022,3)
    for x in (-128.,128.):
        for dx in (-.68,.68):
            m.box(BRASS,(x+dx,-17.5,3.291),(.243,7.976,.045),.113,.016,5)
    m.mark('Davanzale in noce e battuta')


def gear(m):
    # Carter a C con coperchio anteriore amovibile. Tamburi collegati da un albero.
    m.box(DARK,(0,-11.93,124.44),(270.1,.42,5.51),.18,.087,4)
    m.box(STEEL,(0,-14.13,127.015),(270.29,4.69,.325),.45,.097,4)
    m.box(DARK,(0,-16.453,124.39),(269.21,.268,5.51),.113,.037,3)
    for x in (-106,-53,0,53,106):
        m.box(TEAL,(x,-12.63,124.568),(5.5,.987,4.37),.368,.191,4)
        for dx in (-2.016,2.016):
            m.bolt(x+dx,-13.159,123.066,.299,-1,dx*28,STEEL)
    m.mark('Carter del binario e staffe')
    m.rod(STEEL,(-135.05,-14.18,124.79),(135.05,-14.18,124.79),.42,8)
    for x in (-106,-53,0,53,106):
        for dx in (-1.398,1.398):
            m.collar(DARK,(x+dx,-14.18,124.79),(1,0,0),1.539,.406,.288,36)
            m.collar(BRASS,(x+dx,-14.18,124.79),(1,0,0),1.56,1.425,.167,36)
        m.rod(TEAL,(x-1.29,-14.18,124.79),(x+1.29,-14.18,124.79),.932,24)
        m.tube(CORD,[(x-1.136+.0188*k,-14.18+1.031*cos(tau*k/12),124.79+1.031*sin(tau*k/12),.113)
                     for k in range(121)],7)
        m.rod(CORD,(x+1.12,-13.149,124.79),(x+1.12,-13.149,122.34),.108,10)
    m.mark('Albero quadro e cinque avvolgitori')
    a=len(m.faces)
    m.box(NUT,(0,-17.072,124.57),(269.343,5.369,1.092),.693,.321,7,FRONT)
    m.grain(a,0,.61,1.856)
    for z,width in ((122.818,.154),(123.202,.061),(126.51,.18)):
        m.box(BRASS,(0,-17.614,z),(267.06,width,.106),width*.451,.022,4,FRONT)
    m.box(TEAL,(0,-17.641,124.882),(10.51,2.186,.163),.974,.068,8,FRONT)
    for i,h in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        m.box(BRASS,((i-3)*.51,-17.744,124.882),(.229,1.32*h,.077),.109,.021,5,FRONT)
    for t in (-1,1):
        m.bolt(t*4.039,-17.729,124.882,.249,-1,18*t)
        m.bolt(t*131.45,-17.644,124.882,.495,-1,36*t)
    m.mark('Fascia e intarsio del cassonetto')
    for t in (-1,1):
        m.box(BRASS,(135.05*t,-14.423,124.582),(5.447,6.533,1.035),.47,.193,6,(0,90,0))
        m.tube(DARK,[(x*t,-14.16,124.79,r) for x,r in
                     ((135.45,1.411),(135.729,1.419),(135.845,1.234))],32)
        m.collar(BRASS,(135.847*t,-14.16,124.79),(1,0,0),1.066,.732,.092,32)
        m.rod(BRASS,(135.832*t,-14.16,124.79),(135.967*t,-14.16,124.79),.511,6)
    m.mark('Terminali e bussola di registro')


def drawcord(m):
    # Il punto di presa resta esterno al telo da 263 cm per tutta la corsa.
    m.box(DARK,(X,-14.24,123.348),(2.766,4.195,3.015),.498,.307,6)
    for t in (-1,1):
        m.collar(BRASS,(X+t*.603,-15.31,121.834),(0,0,1),.501,.229,.335,28)
        # Due capi intrecciati. La torsione ha passo costante lungo il tiro.
        for strand in range(3):
            path=[]
            for n in range(487):
                h=n/486
                phi=tau*(h*39+strand/3)
                x=X+t*(.603-.386*h*h)+.087*cos(phi)
                path.append((x,-15.31-.179*h+.087*sin(phi),122.-h*50.26,.092))
            m.tube(CORD,path,6)
        for z in (117.5,119.):
            m.tube(BRASS,[(X+t*.604,-15.327,z+h,r) for h,r in
                          ((-.464,.217),(-.37,.336),(-.252,.39),(.25,.39),(.376,.342),(.464,.219))],20)
    m.mark('Cordone a tre capi e fermi')
    m.box(NUT,(X,-11.71,84),(3.68,9.8,.78),.88,.29,5,FRONT)
    for z in (80.53,87.47):
        m.bolt(X,-12.175,z,.446,-1,z)
    m.tube(DARK,[(X,y,84,r) for y,r in
                 ((-11.97,1.088),(-12.54,1.09),(-13.18,.62),(-14.35,.62))],24)
    m.collar(BRASS,(X,-15.452,84),(0,0,1),1.422,1.05,1.35,40)
    m.collar(RUBBER,(X,-15.452,84),(0,0,1),1.07,.845,1.62,40)
    for z in (83.54,84.46):
        m.collar(DARK,(X,-15.452,z),(0,0,1),1.435,1.375,.07,40)
    m.mark('Guida con boccola')
    def turned(slot,profile):
        m.tube(slot,[(X,-15.49,z,r) for z,r in profile],40)
    n=len(m.faces)
    turned(NUT,[(65.45,.64),(65.617,.872),(65.847,1.072),(66.324,1.18),(66.665,1.18),
                (67.376,1.115),(68.44,.935),(69.61,.78),(70.36,.71),(70.937,.766),
                (71.347,.848),(71.749,.772),(72.03,.643),(72.23,.431)])
    m.grain(n,2,.232,.483)
    for z,r in ((66.35,1.194),(71.292,.853)):
        turned(BRASS,[(z-.179,r-.035),(z-.13,r+.02),(z+.12,r+.02),(z+.178,r-.044)])
    for z,r in ((67.5,1.109),(67.91,1.04),(68.34,.969)):
        turned(TEAL,[(z-.069,r-.026),(z-.054,r+.029),(z+.041,r+.021),(z+.072,r-.031)])
    turned(BRASS,[(64.886,.493),(65.421,.656),(65.542,.7)])
    m.collar(BRASS,(X,-15.49,64.511),(0,1,0),.902,.539,1.038,36)
    # Impugnatura a goccia, profilo ellittico chiuso a sezione variabile.
    rings=[]
    for j in range(80):
        a=tau*j/80
        radius=.284+.126*(1-cos(a))/2
        w=1.697-.368*cos(a)
        x,z=X+w*sin(a),60.149+4.263*cos(a)
        dx,dz=w*cos(a)+.368*sin(a)**2,-4.263*sin(a)
        h=(dx*dx+dz*dz)**.5
        rings.append([(x-dz/h*radius*cos(b),-15.49-radius*sin(b),z+dx/h*radius*cos(b))
                      for b in (tau*k/14 for k in range(14))])
    m.loft(BRASS,rings,closed=True)
    m.tube(NUT,[(X+dx,-15.49,56.721,r) for dx,r in
                ((-1.424,.478),(-1.184,.611),(-.813,.64),(0,.57),(.813,.64),(1.184,.611),(1.424,.478))],24)
    m.mark('Tirante tornito e anello a goccia')


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        finish_maps(fabric_folder,name)
    m=Joinery(sections)
    frame(m)
    gear(m)
    drawcord(m)
    return m.done(name,135000)


if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
