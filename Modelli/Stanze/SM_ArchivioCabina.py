"""Scaffalatura per copie positive da 35 mm. Scatole stampate su tre piani e schedario a otto cassetti."""
from pathlib import Path
from math import cos, sin, tau, degrees
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

black, iron, silver, brass = "MI_Tela","MI_Metallo","MI_Alluminio","MI_Ottone"
teal, grey, oak, walnut, light = "MI_Petrolio","MI_Parete","MI_Legno","MI_Noce","MI_Opale"
paper, led, red, glass = "MI_Avorio","MI_Schermo","MI_InOnda","MI_Smalto"
front = (90,0,0)


def build(name):
    m=Model()

    def panel(mat,x,y,z,w,h,d,r=0,b=0):
        m.box(mat,(x,y,z),(w,h,d),r,b,3,front)

    def knob(mat,x,y,z,r,d,n=16):
        m.rod(mat,(x,y,z),(x,y-d,z),r,n)


    m.box(iron,(0,1.2,5),(279,49,10),2,.5)
    panel(walnut,0,25.9,123,290,232,3,1,.4)
    for x in (-144,-72,0,72,144):
        m.box(oak,(x,0,123),(3.8,53,230),1.2,.53)
        panel(brass,x,-26.3,124,.59,223,.68)
    for z in (10,71,124,177,230):
        m.box(walnut,(0,0,z),(291.8,54,3.8),1.52,.62)
        panel(oak,0,-26.91,z,291.7,3.17,.73,.32,.16)
        if z>72:
            panel(light,0,-23,z-2.24,285,1.1,1.92,.4,.21)
            # Profili a C delle lampade e mensole triangolari ripiegate sui
            # montanti. I due rivetti restano raggiungibili dal corridoio.
            panel(teal,0,-24.12,z-2.44,286,1.34,.49)
            panel(brass,0,-24.28,z-3.04,286,.32,.54)
            for x in (-108,-36,36,108):
                for sign in (-1,1):
                    edge=x+sign*33.54
                    panel(iron,edge,-17,z-8.04,1.23,12.41,12.27)
                    panel(brass,edge,-23.26,z-8.04,1.41,12.59,.48)
                    panel(iron,edge-sign*2.08,-17,z-3.24,4.52,1.36,11.86)
                    for d in (4.11,12.74):
                        knob(black,edge,-23.44,z-d,.42,.29,8)
                    for y in (-21,-13):
                        m.loft(brass,[[(edge-sign*a,y+t,z-d) for a,d in
                                ((.49,3.8),(4.33,3.8),(.49,11.38))]
                                for t in (sign*.32,-sign*.32)],False)
    # Paraluce delle etichette superiori.
    panel(teal,0,-25,237.4,291.8,11.8,6,1.4,.51)
    for j in range(4):
        x=72*j-108
        panel(iron,x,-28,237.4,53,8.86,1,.89,.31)
        panel(brass,x,-28.61,237.4,51,7.23,.54,.67,.22)
        panel(black,x,-28.91,237.4,50,6.35,.27,.54,.1)
        # Bussole di fissaggio e fondo arretrato visibile nelle fughe.
        panel(black,x,-20.4,41,68.49,57.45,3)
        for sign in (-1,1):
            knob(brass,x+29*sign,-27.92,237.4,1.12,.64)
            knob(iron,x+29*sign,-28.45,237.4,.53,.27,6)
        for k in range(2):
            z=26.23+k*28.62
            panel(teal,x,-24,z,67.63,27.87,5,1.61,.6)
            panel(iron,x,-26.7,z+3.1,26,6.6,1.61,.7,.25)
            panel(paper,x,-27.5,z+3.1,23,4.54,.4,.27,.1)
            for s in (-1,1):
                knob(silver,x+9*s,-26,z-5,1.18,4.8)
                knob(iron,x+9*s,-26.44,z-5,2.1,.42,12)
                knob(brass,x+9*s,-26.77,z-5,1.68,.54,12)
                # Clip di ritegno laterale per la scheda estraibile.
                panel(brass,x+11.5*s,-27.72,z+3.1,.54,4.83,.24)
                # Bocchetta rientrante della maniglia, fascette sui due
                # attacchi, vite della placchetta e risvolto inferiore.
                knob(iron,x+12.29*s,-27.42,z+3.1,.42,.35,8)
                panel(brass,x+12.29*s,-27.8,z+3.1,.53,.12,.13)
                m.rod(silver,(x+s*7.7,-30.36,z-5),(x+s*8.46,-30.36,z-5),.951,12)
                panel(iron,x+s*24.4,-26.55,z-10.2,12.5,.51,.38)
            panel(iron,x,-26.54,z-5,17.4,4.82,.47,1.81)
            panel(brass,x,-27.46,z+.21,23.41,.63,.94)
            panel(teal,x,-27.31,z+.19,21,.27,1.42)
            u=x+27.1
            knob(iron,u,-26.42,z+5.23,1.84,.36)
            knob(silver,u,-26.71,z+5.23,1.46,.48)
            panel(black,u,-27.23,z+5.23,.42,1.76,.11)
            knob(black,u,-27.22,z+5.68,.46,.17,12)
            m.collar(iron,(u,-27.19,z+5.23),(0,1,0),1.18,.99,.14,16)
            m.rod(brass,(x-10,-30.45,z-5),(x+10,-30.45,z-5),.88,16)
    # Lamiera stampata, coperchio ribattuto, fascia e portacartellino.
    for i,number in enumerate((5,3,6,4,0,5,4,3,4,6,0,5)):
        x=72*(i%4)-108
        z=72.9+53*(i//4)
        if not number:
            # Fermalibri in lamiera piegata. Il pattino poggia all'esterno
            # dell'ultima costa e un tirante lo irrigidisce sotto la maniglia.
            for u,sign in ((x-30.38,-1),(x+28.75,1)):
                m.box(iron,(u,-3,z+13),(29,26,.42),2.61,.12,2,(90,0,90))
                m.box(iron,(u+sign*1.35,-3,z+.26),(3.09,29,.52),.84)
                m.box(brass,(u,-15.73,z+20),(2.34,9.82,.54),.86,.18,1,(90,0,90))
                for y in (-10,6):
                    m.rod(silver,(u,y,z+17.7),(u+sign*2.35,y,z+.37),.31,7)
            for j in range(7):
                xx=x-26.2+j*8.46
                h=(37,44,43,41,43,39,42)[j]
                yy=-18-(j*5%7)
                mat=(iron,grey,walnut,teal)[(j+i)%4]
                # Cartellina in fibra con dorso tondo, due piatti indipendenti
                # e fascicoli di altezza variabile, separati da linguette.
                panel(mat,xx,yy+.58,z+h/2,7.96,h,1.29,.89,.54)
                for s in (-1,1):
                    m.box(mat,(xx+3.73*s,yy+18.19,z+h/2),(35.62,h,.46),.61,0,2,(90,0,90))
                    panel(black,xx+3.42*s,yy+.07,z+h/2,.21,h-1.6,.64)
                    panel(brass,xx+3.73*s,yy+18,z+1,.49,1.6,35.87)
                    knob(silver,xx+2.32*s,yy-.06,z+11.25,.34,.21,8)
                for q in range(4):
                    length=31.54+((q+j*2)%4)*.43
                    top=h-1.55-((q*3+j)%5)*.24
                    u=xx-2.49+q*1.66
                    panel(paper,u,yy+1+length/2,z+1+top/2,1.62,top,length)
                    if q<3:
                        panel(grey,u+.82,yy+17,z+h/2,.13,h-1.07,32)
                        panel((teal,iron,brass)[q],u+.82,yy+6+9*q,z+h-.58,.19,1.61,6.51)
                panel(iron,xx,yy-.12,z+h-9,6.69,11.71,.41,.53)
                panel(paper,xx,yy-.2,z+h-9,6.18,11,.5,.38,.16)
                # Rinforzo in tela sul dorso e scheda con codice di sezione.
                panel(iron,xx,yy-.13,z+2.36,7.14,2.46,.35)
                panel((teal,iron,red)[(j+i)%3],xx,yy-.49,z+h-5.06,5.7,1.44,.16)
                for b in range(3):
                    w=4.83-1.08*((b+j)%3)
                    panel(iron,xx-2.42+w/2,yy-.49,z+h-8.32-1.57*b,w,.39,.14)
                knob(black,xx,yy,z+7,1.49,.22)
                m.collar(brass,(xx,yy-.37,z+7),(0,1,0),1.53,1.11,.61,20)
                m.collar(silver,(xx,yy-.65,z+7),(0,1,0),1.42,1.24,.23,20)
                panel(brass,xx,yy-.26,z+h-1.73,6.74,.35,.48)
            continue
        for k in range(number):
            cx=x+2.6*sin(i+5*k)
            cy=-.9+.5*cos(i*4+k)
            h=z+7.82*k
            mat=(grey,silver,teal,iron)[(i+k//3)%4]
            # Un solo profilo tornito. Il piede dell'una si appoggia all'anello
            # superiore della successiva. Sul coperchio libero si vede il risvolto.
            band=brass if k==1 else silver
            section=[(23.62,0,mat),(24.13,.18,band),(24.39,.51,band),(24.39,.91,mat),
                     (24.19,1.13,mat),(24.19,5.86,iron),(23.98,6.09,iron),
                     (24.52,6.38,mat),(24.66,6.62,mat),(24.66,7.39,mat),
                     (24.39,7.73,mat),(23.81,7.82,mat)]
            if k==number-1:
                section.extend([(22.38,7.82,mat),(21.93,7.48,mat),(20.28,7.48,mat),
                                (19.9,7.72,mat),(19.36,7.72,mat),(18.94,7.51,mat)])
            sides=48
            base=len(m.faces)
            m.loft(mat,[[(cx+r*cos(tau*j/sides),cy+r*sin(tau*j/sides),h+d)
                         for j in range(sides)] for r,d,_ in section])
            for row,(_,_,metal) in enumerate(section[:-1]):
                for j in range(sides):
                    m.surface[base+sides*row+j]=metal,section[row+1][1]!=section[row][1]

            # Sede del sigillo, due chiusure elastiche a ribalta e perno
            # ribattuto. Il fulcro segue la circonferenza della custodia.
            phase=.113*sin(2.35*k+i)
            for sign in (-1,1):
                a=phase+sign*(.86+.04*(i%3))
                def fastener(slot,r,d,w,hh,t):
                    m.box(slot,(cx+r*sin(a),cy-r*cos(a),h+d),(w,hh,t),
                          min(w,hh)*.2,0,1,(90,0,degrees(a)))
                def pivot(r,u,d):
                    return (cx+r*sin(a)+u*cos(a),cy-r*cos(a)+u*sin(a),h+d)
                fastener(iron,24.24,4.5,4.11,4.49,.64)
                fastener(silver,24.63,5.73,3.13,2.52,.41)
                fastener(brass if (i+k)%3==0 else band,24.93,4.16,2.26,3.18,.48)
                fastener(iron,25.12,3.75,1.51,.49,.21)
                m.rod(iron,pivot(24.93,-1.81,5.44),pivot(24.93,1.81,5.44),.39,10)
                m.rod(silver,pivot(25,-1.38,2.64),pivot(25,1.38,2.64),.33,8)
                for u in (-1.47,1.47):
                    m.rod(silver,pivot(24.41,u,3.21),pivot(24.71,u,3.21),.28,7)
            if k==number-1:
                m.collar(band,(cx,cy,h+7.61),(0,0,1),12.71,12.16,.41,40)
                m.box(paper,(cx,cy,h+7.58),(15.44,8.31,.23),.86)
                m.box(teal,(cx,cy+2.18,h+7.72),(13.81,1.73,.14))
                for q in range(3):
                    m.box(iron,(cx-q,cy+.31-q*1.22,h+7.72),(12-2*q,.33,.13))

            # Etichetta e segni tipografici con la stessa curvatura della latta.
            def label(slot,offset,dz,w,height,depth,n=5):
                m.loft(slot,[[(cx+r*sin(a),cy-r*cos(a),h+dz+v*height/2)
                              for r,v in ((depth-.22,1),(depth,1),(depth,-1),(depth-.22,-1))]
                             for j in range(n+1) for a in [phase+(offset+w*(j/n-.5))/24.25]],False)
            label(paper,0,3.54,12.85,4.31,24.27,7)
            label((red,teal,iron)[(k+i)%3],-4.9,3.54,2.47,3.65,24.39,2)
            for b in range(2):
                label(iron,.9-b,4.36-b*1.35,7.72-b*2,.41,24.39,3)
            for q in range(4):
                label(iron,4.11+q*.5,3.05,.22+.13*((k+q+i)%2),1.51,24.39,1)
            label(band,-10.51,3.53,.81,4.75,24.29,1)
    m.collision((0,-1,121),(291,55,242))
    return m.finish(name, 130000)

if __name__ == "__main__":
    export_static(__file__,build)
