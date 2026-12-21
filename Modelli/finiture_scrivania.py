"""Impiallacciatura, acetato e pannelli dell'amplificatore d'ascolto."""

from math import cos, sin, radians
from pathlib import Path
import sys

from banco_ottico import field, write, metal, walnut


def veneer(folder):
    """Tranciato tangenziale, un campione di 160 × 80 cm per l'intero piano."""
    import numpy as np
    x,y,noise=field(4096,2048,540)
    v=y+.006*noise(4,5)+.003*noise(11,14)+.008*np.sin(7*x+1.6*np.cos(11*y))
    # Le linee di crescita si aprono sul dorso e si stringono intorno ai nodi.
    for a,b,w,h in ((.22,.81,.19,.107),(.73,.31,.285,.136),(.167,.437,.103,.071),
                    (.814,.745,.125,.088),(.427,.152,.219,.149),(.483,.61,.143,.066)):
        d=(x-a)/w
        g=(y-b)/h
        v+=h*(.57+.26*g)*np.exp(-d*d-g*g)
    fiber=noise(64,2011)
    pore=np.maximum(0,noise(536,1876)-1.05)
    season=61*v+.087*noise(8,117)+.031*fiber+.48*np.sin(35*v+1.1*x)
    ring=np.maximum(0,np.cos(6.283*season))**5
    streak=noise(9,280)
    value=1+.1*noise(4,25)+.06*streak+.057*fiber-.154*pore-.26*ring
    value=np.maximum(.17,value+.112*np.sin(6.283*season)+.052*np.sin(18.84*season))
    write(folder,'Canaletto',(.254*value,.095*value**1.21,.039*value**1.39),
          .058*fiber-.141*pore+.017*streak-.085*ring,.498+.06*pore+.025*fiber-.042*streak,False)


def amber(folder):
    import numpy as np
    x,y,noise=field(1024,1024,541)
    cloud=noise(13,17)+.54*noise(23,21)+.275*noise(54,58)+.124*noise(125,132)
    honey=np.clip(.28+.71*cloud,.02,1)
    speck=noise(1024,1024)
    t=.82+.135*noise(7,7)+.043*speck
    write(folder,'Acetato',(t*(.031+.621*honey),t*(.009+.215*honey**2),
                            t*(.004+.028*honey**2)),.009*speck,.495+.011*speck)


def panel():
    from serigrafia import Plate, GOLD, IVORY, TEAL
    p=Plate((4096,2048),'#18242d',(2048,2048),(128,128))
    p.box(0,11.4,26.,8.12,'#144348')
    p.line(-11.48,14.78,1.59,14.78,.022,GOLD)
    for x,label in ((-8.32,'S'),(-1.62,'D')):
        p.label(x,9.447,label,.304,GOLD)
    for x,title,left,right in ((-10,'SORGENTE','1','2'),(-6.46,'SEGNALE','M','S'),(-3.04,'LIVELLO','−','+')):
        p.label(x,8.392,title,.266)
        p.label(x-.94,8.945,left,.236,GOLD)
        p.label(x+.94,8.945,right,.236,GOLD)
    p.mark(3.355,14.758,.626)
    p.label(5.334,14.78,'VOXSHOW',.423,IVORY)
    p.label(4.74,8.344,'VOLUME',.312)
    for j in range(41):
        a=radians(-135+6.75*j)
        def point(r):
            return 4.74+r*sin(a),11.5+r*cos(a)
        p.line(*point(2.435),*point(2.68 if j%4==0 else 2.568),.039,IVORY if j<37 else GOLD)
        if j%8==0:
            p.label(*point(2.917),('∞','48','30','18','6','0')[j//8],.294,GOLD,'consolab')
    p.label(9.833,14.787,'M A  —  0 2',.362,GOLD)
    p.label(9.833,11.523,'CUFFIE',.34)
    p.label(9.83,8.386,'ASCOLTO',.272)
    p.label(.017,8.39,'RETE',.271)
    p.line(8,14.294,11.66,14.294,.029,GOLD)
    # Pannello posteriore visto dal retro.
    for x,title in ((7,'INGRESSI   /   LINEA'),(-2,'USCITE   /   BILANCIATE'),(-9,'ALIMENTAZIONE')):
        p.label(x,6.728,title,.354,GOLD)
        p.line(x-2.95,6.31,x+2.95,6.31,.024,IVORY)
    for x,side in ((9,'S'),(5,'D'),(0,'S'),(-4,'D')):
        p.label(x,1.53,side,.37)
    p.label(-9,2.211,'24 V       2 A',.319,IVORY,'consolab')
    p.line(-9.28,2.27,-8.72,2.27,.033,IVORY)
    for x in (-9.28,-9.065,-8.85):
        p.line(x,2.155,x+.13,2.155,.033,IVORY)
    p.label(-9,1.49,'VS–054–0207',.319,GOLD,'consolab')
    # Le impressioni delle matite usano il margine destro, oltre i due pannelli.
    from PIL import Image
    for x,bg,grade in ((13.75,TEAL,'2B'),(14.75,'#d79856','HB')):
        stamp=Plate((1152,96),bg,(576,48),(128,128))
        stamp.label(0,0,'V O X    •    S T U D I O        /        '+grade,.254,
                    '#ffe1a0' if grade=='2B' else '#532b21')
        p.sheet.paste(stamp.sheet.transpose(Image.Transpose.ROTATE_90),
                      (2048+round(128*x)-48,1024-576))
    return p.sheet


if __name__=='__main__':
    folder=Path(sys.argv[1])
    metal(folder)
    if sys.argv[2]=='eyewear':
        amber(folder)
    else:
        from finiture_pc import hide
        from serigrafia import instruments, maps
        walnut(folder)
        hide(folder)
        veneer(folder)
        maps(folder,(('Ascolto',panel()),('Quadrante',instruments())))
