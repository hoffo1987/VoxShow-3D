"""Cabina, binari portacavi e luci da lavoro a sospensione. Origine al pavimento."""
from pathlib import Path
from math import cos, sin, tau, pi
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

black, iron, silver, brass = "MI_Tela","MI_Metallo","MI_Alluminio","MI_Ottone"
teal, grey, oak, walnut, light = "MI_Petrolio","MI_Parete","MI_Legno","MI_Noce","MI_Opale"
paper, led, red, glass = "MI_Avorio","MI_Schermo","MI_InOnda","MI_Smalto"
front = (90,0,0)


def build(name):
    m=Model()

    # Foratura in due zone delimitate dai binari neri di servizio.
    for i in range(5):
        x=-240+120*i
        for j in range(6):
            y=(j-2.5)*116
            m.box(grey if i in (0,4) else "MI_Petrolio",(x,y,315),(119.42,115.39,7.5),1.3,.55)
            # Giunti in ombra e profilo a T sotto il pannello.
            m.box(black,(x,y-57.41,311.02),(119.42,2.09,1.31),.46)
            m.box(iron,(x,y-57.42,310.25),(118.97,.91,.62),.33)
            if i in (1,3) and j not in (1,4):
                # Setti a intradosso variabile. Il bordo del frassino visibile
                # di taglio segue il profilo e si arresta nei due pettini.
                for d in (-48,48):
                    m.box(iron,(x,y+d,309.2),(105,5.12,4.7),1.71,.78,3)
                for k in range(-5,6):
                    cx=x+k*9.41
                    drop=5.1+3.26*cos(k*.78)
                    for mat,s in ((walnut if k%2 else oak,0),(iron,1)):
                        rings=[]
                        for p in range(-5,6):
                            z=304.4-drop*cos(p*pi/10)**2
                            upper,lower=(310,z) if not s else (z+.37,z-.64)
                            w=1.42 if not s else 1.53
                            rings.append([(cx+d,y+10.14*p,h) for d,h in
                                          ((-w,upper),(w,upper),(w,lower),(-w,lower))])
                        m.loft(mat,rings,False)
            if i in (0,4) and j in (1,4):
                m.box(iron,(x,y,310.5),(79,72,3.8),4,1.35)
                m.box(black,(x,y,308.7),(74,66,2.1),2,.5)
                for k in range(-9,10):
                    m.box(silver,(x,y+k*3.24,307.29),(69,2.3,1),.47,.24,2,(28,0,0))
    for x in (-60,60):
        m.box(black,(x,0,310.34),(3.68,695,2.54),1.31,.42)
        m.box(silver,(x,0,309.04),(.78,693,.75),.26,.14)
    for x in (-177,181):
        m.box(iron,(x,0,308),(15,697,7),2,.5)
        for k in (-1,1):
            m.box(silver,(x+k*6,0,304),(1.4,697,2.78),.52,.24)
        for j in range(-2,3):
            y=j*141
            m.rod(iron,(x,y,305),(x,y,297),7.42,28)
            m.collar(brass,(x,y,297),(0,0,1),7.71,6.17,2.43,32)
            m.rod(light,(x,y,297),(x,y,296.5),5.87,32)
            m.collar(black,(x,y,296.01),(0,0,1),6.86,5.66,1.22,32)
            m.collar(silver,(x,y,295.38),(0,0,1),6.61,6.32,.42,32)
            for dx in (-8.93,8.93):
                m.rod(silver,(x,y+dx,304.5),(x,y+dx,302.01),.68,12)
                m.rod(black,(x,y+dx,302.09),(x,y+dx,301.96),.33,6)
    # Sospensioni parallele con griglia antiabbagliamento.
    for y,h in ((-161,279),(211,261)):
        m.box(iron,(-62,y,310),(305,8.35,4.2),3.29,1.17)
        for x in (-184,60):
            m.rod(silver,(x,y,307),(x,y,h),.31,8)
            m.rod(iron,(x,y,311),(x,y,302),2.52,20)
            m.rod(brass,(x,y,h),(x,y,h+9),1.48,20)
            for z in (h+5.82,h+7.61,304):
                m.collar(iron,(x,y,z),(0,0,1),1.83,1.22,.81,16)
        m.tube(black,[(-141,y,310,.67),(-141,y,298,.67),(-137,y,291,.67),
                      (-129,y,h+8,.67),(-129,y,h,.67)],10)
        m.box(teal,(-62,y,h),(298,18,8),6.4,1.3,5)
        m.box(silver,(-62,y,h-4),(292,15.17,2.22),5.4,.57,4)
        m.box(light,(-62,y,h-5),(289,12.5,2.73),4.3,.83,5)
        for k in range(-13,14):
            m.box(iron,(-62+10.27*k,y,h-5.67),(.51,13.61,2.38),.21,.12)
        for x in (-208,84):
            m.box(brass,(x,y,h),(1.43,15.76,7.57),.47,.26)
        for side in (-1,1):
            m.box(black,(-62,y+8.74*side,h+.36),(280,1.05,3.8),.49,.18)
            for k in range(-10,11):
                m.box(silver,(-62+k*13.21,y+9.26*side,h+.36),(9.67,.41,.69),.17)
    # Plenum sopra la lanterna. Tre bocche di ripresa a vortice con
    # raddrizzatori radiali, cono centrale e ghiera di ispezione.
    for mat,w,d,h,z,r in ((black,214,78,8,307,31),(walnut,212,76,6,304,30),
                           (brass,209,73,3,301.5,29),(iron,207,71,5,299.9,28)):
        m.box(mat,(-60,0,z),(w,d,h),r,.91,9)
    for x in (-125,-60,5):
        m.rod(black,(x,0,298),(x,0,296.5),28.3,72)
        for mat,ro,ri,h,z in ((silver,29.3,27.18,2.9,296.1),(iron,27.46,25.9,3.8,295.8),
                              (brass,26.9,26.18,1.22,294.2),(black,12.66,11.38,2.66,294.81)):
            m.collar(mat,(x,0,z),(0,0,1),ro,ri,h,64)
        for k in range(24):
            a=k*tau/24
            m.box(grey,(x+18.28*cos(a),18.28*sin(a),295.12),
                  (17.52,3.18,1.34),.59,.23,2,(27,0,15*k+21))
        for mat,r,h,z in ((iron,11.7,4.95,294.52),(silver,10.36,2.47,292.71),
                          (teal,9.42,1.84,291.66),(brass,1.83,.56,290.71)):
            m.rod(mat,(x,0,z+h*.5),(x,0,z-h*.5),r,48)
        for k in range(6):
            dx,dy=28.27*cos(k*pi/3),28.27*sin(k*pi/3)
            m.rod(black,(x+dx,dy,295.2),(x+dx,dy,294.43),.64,8)
    # Coppia di canaline e raccordi a gomito. Le fascette abbracciano
    # le linee di servizio e i pressacavi alla scatola di distribuzione.
    for s in (-1,1):
        for k,mat in enumerate((iron,silver,black,iron)):
            y=s*(64.7+3.32*k)
            m.tube(mat,[(x,y,z,1.38) for x,z in
                         ((-299,303),(-200,303),(-181,299),(-166,299),(-148,303),(-79,303),
                          (-51,303),(-38,303),(-22,303),(95,303),(123,298),(138,298))],12)
        for x in (-266,-215,-125,-76,23,84):
            m.box(iron,(x,69.64*s,307),(6.1,21,8.88),.92,.41)
            m.box(silver,(x,69.64*s,301.64),(3.4,19,1.42),.63,.32)
        m.box(teal,(136,69.6*s,301.38),(22,32,14),3,1.03)
        m.box(iron,(136,69.6*s,294.18),(20,30,2.7),2.6,.64)
    m.collision((0,0,313),(595,689,6))
    return m.finish(name, 166000)

if __name__ == "__main__":
    export_static(__file__,build)
