"""02 · Lettura. Pagine incurvate con due fenditure di vetro fra i risvolti."""

import sys
from math import pi, tau, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, INK,
                   across, along, span, sweep, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # I lembi scorrono uno sotto l'altro. La costa rettilinea è rivolta
    # alla libreria, il taglio libero si inarca in direzione dello studio.
    pages = ((-432,232,41,12,FELT),(-315,202,79,16,NUT),
             (-192,285,45,19,INK),(47,157,-61,14,CLAY),
             (157,153,-38,17,FELT),(270,98,51,13,NUT))
    for k,(x,w,bow,d,mat) in enumerate(pages):
        def paper(t):
            y = -157+304*t+(k%3)*3
            a = x+bow*sin(pi*t)
            b = x+w+.68*bow*sin(pi*t)+12*cos(pi*t)
            return along(y,a,b,6+d*.31,d+5*sin(pi*t))
        sweep(m,mat,paper,67,1.56,2.52)
        # Dorso in legno incurvato con l'opalina nascosta nel sottosquadro.
        def binding(t):
            h = d+6.46*sin(pi*t)
            return span(paper(t),.882,.998,h,h+2.7)
        sweep(m,OAK if k in (0,4) else NUT,binding,62,1.17)
        if k in (1,3,5):
            sweep(m,LIGHT,lambda t:span(binding(.07+t*.86),.71,.89,
                  d+8.74*sin(pi*(.07+.86*t))+.92),57,.59,back=9.)

    # La piega sopra la poltrona prosegue senza giunti fino alla lampada.
    for i in range(10):
        def tier(t):
            y = -151+221*t-i*1.35
            u = -404+i*10+38*sin(pi*t-.22)
            return along(y,u,u+6.3,14+i*.42+5*sin(pi*t))
        sweep(m,OAK if i in (0,4,7) else NUT,tier,70,.89)

    def fold(t):
        y = -96+171*t
        x = -167+62*sin(t*pi*.96)-17*t
        h = 2+25*sin(pi*t)**.84
        return along(y,x-h,x+h,27,34)
    sweep(m,DARK,fold,84,1.33,1.91)
    sweep(m,OPAL,lambda t:span(fold(.039+.912*t),.071,.86,28.7,34.4),84,1.28,3.8,back=25)
    sweep(m,GOLD,lambda t:span(fold(.048+.916*t),.912,.953,34.27),65,.51,back=25)

    # Sul margine esterno due spessori di vetro sfalsati.
    def bookmark(t):
        h = 10+28*sin(pi*t)
        x = 263+44*t+9*sin(t*tau)
        return along(-109+218*t,x-h,x+h,29.3,23.89)
    sweep(m,NUT,bookmark,95,2,2.35)
    for i in range(2):
        def lamp(t):
            k = .08+i*.452
            return span(bookmark(.02+i*.068+t*.874),k,k+.356,31.9-i*2.7)
        sweep(m,OPAL,lamp,71,1.49,2.64,back=22)

    def desk(t):
        y = 110+9*cos(t*pi)
        return across(-302+234*t,y-15,y+16,33,23)
    sweep(m,DARK,desk,42,1.68)
    for k in range(5):
        sweep(m,OPAL,lambda t:span(desk(.028+k*.192+t*.171),.29,.74,31.65,26.8),
              17,1.71,1.02,back=22)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
