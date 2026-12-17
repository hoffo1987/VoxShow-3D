"""Corpo illuminante centrale a due anelli. Filo, tenditori, canale e vetro opale."""
import sys
from math import cos, sin, tau
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

nickel, graphite, black = "MI_Ottone","MI_Metallo","MI_Tela"
opal, walnut = "MI_Opale","MI_Noce"


def build(name):
    m=Model()

    def ring(mat,radius,z,width,height,bevel):
        r=width*.5
        h=height*.5
        path=[(r,-h+bevel),(r,h-bevel),(r-.32*bevel,h-.32*bevel),(r-bevel,h),
              (-r+bevel,h),(-r+.32*bevel,h-.32*bevel),(-r,h-bevel),(-r,-h+bevel),
              (-r+.32*bevel,-h+.32*bevel),(-r+bevel,-h),(r-bevel,-h),(r-.32*bevel,-h+.32*bevel)]
        m.loft(mat, [[((radius+d)*cos(j*tau/128),(radius+d)*sin(j*tau/128),z+v)
                      for j in range(128)] for d,v in path], closed=True)

    # La sospensione finisce sopra la linea di vista dell'ultima fila.
    for ri,(radius,z) in enumerate(((243,-119),(164,-141))):
        ring(graphite,radius,z+8,28,12,2.38)
        ring(nickel,radius,z+11,29.3,1.9,.61)
        ring(walnut,radius,z+6.5,29.1,5.6,.59)
        ring(black,radius,z+1,28,4,1.1)
        ring(opal,radius,z-1.6,22,6,2.5)
        ring(opal,radius,z+14,21,3.8,1.33)
        # Fermavetri e giunti fra i settori. Lo sfalsamento fra gli anelli
        # distribuisce i tiranti sulle centine delle due conchiglie.
        for j in range(16):
            a=tau*(j+.5*ri)/16
            u,v=cos(a),sin(a)
            x,y=radius*u,radius*v
            m.box(graphite,(x,y,z+1.6),(30.8,1.8,5.2),.73,.34,2,(0,0,a*360/tau))
            for s in (-13,13):
                m.rod(nickel,(x+u*s,y+v*s,z-1.5),(x+u*s,y+v*s,z+.1),.7,8)
            if j%4: continue
            px,py=x*.83,y*.83
            m.rod(graphite,(px,py,-64),(px,py,0),5,16)
            m.rod(nickel,(px,py,-66),(px,py,-62),3.7,16)
            m.rod(graphite,(px,py,-64),(x,y,z+14),.84,10)
            m.rod(nickel,(x,y,z+13),(x,y,z+19),3.7,12)
            m.rod(graphite,(x,y,z+17),(x,y,z+21),2.3,12)
            if j==0:
                m.tube(black,[(px+9,py,-46,1.3),(px+7,py,-70,1.3),
                              (x-12,y,z+28,1.3),(x-8,y,z+13,1.3)],10)
    m.collision((0,0,-122),(434,434,34))
    return m.finish(name,53000)


if __name__ == "__main__":
    export_static(__file__,build)
