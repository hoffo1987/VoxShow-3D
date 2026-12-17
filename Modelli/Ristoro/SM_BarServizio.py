"""Sedute da banco, vassoi, servizio e accessori."""

from math import sin, cos, pi, tau
from pathlib import Path
import sys
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, DARK, BLACK, SILVER, GOLD, TEAL, IVORY,
                 RUST, PAPER, HONEY, WEAVE, FELT, OCHRE)
from loose import mark


def stool(m,x,y,angle,slot):
    # Piedistallo da bar con appoggiapiedi ad anello. Il fianco del cuscino
    # rientra in corrispondenza del cordoncino cucito.
    start=len(m.vertices)
    m.post(BLACK,x,y,[(0,20.87),(.71,21.43),(1.54,21.43)],36)
    m.post(DARK,x,y,[(1.51,21.51),(2.81,21.51),(4.33,20.41),(6.37,16.3),
                     (8.31,9.21),(10.7,6.51),(12.51,6.21)],36)
    m.wrap(GOLD,x,y,3.04,21.53,20.76,.86,36)
    m.post(SILVER,x,y,[(11,5.51),(14.31,5.61),(17.43,4.27),(61.81,4.27),
                       (65,6.74),(67,9.13)],24)
    m.post(TEAL,x,y,[(31.54,4.46),(57.71,4.46)],24)
    m.post(DARK,x,y,[(55.31,4.57),(58.41,5.37),(61,5.37),(63,6.41)],24)
    for h,r in ((6.71,15.11),(13,5.61),(34,4.77),(57.81,5.47),(63,6.43)):
        m.rim(GOLD,x,y,h,r,.51,28)
    for i in range(12):
        t=tau*i/12
        m.rod(TEAL,(x+4.41*cos(t),y+4.41*sin(t),34),
              (x+4.41*cos(t),y+4.41*sin(t),56.61),.61,8)
    m.wrap(GOLD,x,y,30,6.47,4.,5.81)
    for k in range(3):
        t=tau*k/3+.28
        m.rod(DARK,(x,y,30),(x+18*cos(t),y+18*sin(t),29),1.43)
    section=[]
    for j in range(10):
        a=j*tau/10
        r=18.41+1.51*cos(a)
        section.append([(x+r*cos(t),y+r*sin(t),29+1.51*sin(a))
                        for t in (tau*i/48 for i in range(48))])
    m.loft(GOLD,section,closed=True)
    m.post(NUT,x,y,[(65.81,9.87),(66.76,16.21),(69.61,20.41),(71,20.81)],40)
    m.post(slot,x,y,[(70.61,20.17),(71.26,21.36),(73.23,21.73),(74.12,21.24),
                     (75.33,21.64),(77.13,21.31),(79.11,19.74),
                     (79.81,17.1),(80.14,12.41),(80.1,5.41)],48)
    m.rim(NUT,x,y,74.18,21.43,.57,48)
    m.rim(GOLD,x,y,70.26,20.84,.51,48)
    for k in range(6):
        a=k*tau/6
        m.post(slot,x+9*cos(a),y+9*sin(a),[(80.01,1.31),(80.37,1.31),(80.61,.91)],12)
    for k in range(53):
        a=k*tau/53
        b=a+.076
        m.rod(OAK,(x+20.41*cos(a),y+20.41*sin(a),78.47),
                 (x+20.41*cos(b),y+20.41*sin(b),78.47),.13,6)
    # Schienale in legno curvato e rivestito sul lato della seduta.
    for s in (-1,1):
        m.pipe(GOLD,1.51,[(x+s*11,y-9,68),(x+s*14,y-15,68),
                     (x+s*15,y-18,71),(x+s*14,y-18,86),(x+s*13,y-17,94)],12)
    def back(slot,profile):
        sections=[]
        for j in range(33):
            a=-1.05+2.1*j/32
            sections.append([(x+r*sin(a),y-r*cos(a),h-4.1*a*a)
                             for r,h in profile])
        m.loft(slot,sections)
    back(NUT,[(23,90),(22,88),(19,88),(19,106),(21.64,106),(23,104)])
    back(slot,[(20,90),(17,89.41),(15.11,92),(14.76,103),
               (16,105.71),(19.34,106.11),(20.36,103.41)])
    # Tasselli curvati e passamaneria sul rivestimento posteriore.
    def pad_point(a,r,h):
        return x+r*sin(a), y-r*cos(a), h-4.1*a*a
    for i in range(9):
        a=(i-4)*.173
        rings=[]
        for j in range(5):
            t=a+.041*(j-2)
            rings.append([pad_point(t,r-abs(j-2)**2*.14,h) for r,h in
                         ((24.31,94),(23.66,92),(22.41,92),(22.41,103.41),
                          (23.66,103.41),(24.31,101.41))])
        m.loft(slot,rings)
    for h in (91.74,103.7):
        m.pipe(GOLD,.47,[pad_point(.05*k,23.16,h) for k in range(-16,17)],8)
    for s in (-1,1):
        for h in (92,101):
            m.rod(GOLD,pad_point(s*.92,22.64,h),pad_point(s*.92,23.74,h),1.04,14)
            m.rod(DARK,pad_point(s*.92,23.46,h),pad_point(s*.92,23.96,h),.61,6)
        for h in (70,84):
            m.post(DARK,x+14.41*s,y-18,[(h,1.88),(h+1.67,1.98)],12)
    m.yaw(start,x,y,angle)


def espresso(m,x,y,angle,slot):
    # Piccola tazza con rosetta nel caffè, piattino e cucchiaino.
    start=len(m.vertices)
    m.post(IVORY,x,y,[(106,5),(106.41,6.76),(107.61,9.24),(107.86,9.31),
                      (108.17,8.93),(106.97,5.27),(106.81,3.74)],32)
    m.wrap(GOLD,x,y,107.94,9.33,9.01,.24,32)
    cup = len(m.vertices)
    m.mug(x,y,106.81,slot,41,True,n=26)
    for i in range(5 if slot==TEAL else 0):
        h=2.57-i*.34
        for s in (-1,1):
            m.pipe("MI_Camoscio",.23,[(x,y+1.76-i*.74,111.81),
                  (x+s*h*.52,y+2.47-i*.77,111.81),
                  (x+s*h*.81,y+1.93-i*.75,111.81),
                  (x+s*h*.76,y+1.41-i*.75,111.81)],6)
    if slot==TEAL:
        m.rod("MI_Camoscio",(x,y-2.71,111.84),(x,y+2.31,111.84),.21,6)
    else:
        for i in range(3):
            s=1-i*.26
            ring=[(x+s*2.47*sin(t)**3,y+s*(1.97*cos(t)-.81*cos(t*2)-.33*cos(t*3)-.14*cos(t*4)),
                  111.81+i*.11) for t in (-tau*j/32 for j in range(32))]
            m.loft(("MI_Camoscio","MI_Corteccia","MI_Camoscio")[i],[[(u,v,h-.19) for u,v,h in ring],ring],False)
    spoon = len(m.vertices)
    m.rod(SILVER,(x-6.41,y-3.84,107.46),(x+8.81,y-6.11,108.81),.41,10)
    m.loft(SILVER,[[(x-5.31+r*2.11*cos(a),y-4.14+r*1.41*sin(a),z)
                    for a in (i*tau/16 for i in range(16))]
                   for r,z in ((.41,107.5),(1,108.31),(.97,108.42),(.48,107.72))])
    m.yaw(start,x,y,angle)
    mark(m, start, "il piattino", "Ceramic", .16, "plate", end=cup, surface=106.81)
    mark(m, cup, "la tazzina di caffè", "Ceramic", .135, "hull", end=spoon)
    mark(m, spoon, "il cucchiaino", "Metal", .024, "hull")


def trays(m):
    # Cassettina bassa con bustine di zucchero e salviette ripiegate.
    start = len(m.vertices)
    m.box(NUT,(62,271,107.13),(36,24,2.26),1.14,.42)
    for s in (-1,1):
        m.box(OAK,(62+17.36*s,271,110.81),(1.31,24,7),.41,.21)
        m.box(OAK,(62,271+s*11.51,110.81),(34,1.31,7),.41,.21)
    m.box(NUT,(62,271,111.61),(1.42,22,6.83),.54,.21)
    for i in range(18):
        m.box(PAPER,(70,271,108.52+i*.54),(13.61,19,.56),.31,.11,2,(0,0,3*cos(i)))
    m.box(DARK,(70,271,118.61),(1.14,21,1.14),.41,.19)
    m.rod(GOLD,(70,260,118.5),(70,260,110.42),.51)
    m.rod(GOLD,(70,282,118.5),(70,282,110.42),.51)


    for x in (47,77):
        for h in (109.31,112.13):
            m.pin(x,258.9,h,.51,31)
    # Il fermo tiene le salviette a destra. Il vano dello zucchero
    # rimane vuoto per consentire di sfilare le bustine una per volta.
    boxes = [((62,271,107.13), (36,24,2.26)),
             ((44.64,271,110.81), (1.31,24,7)),
             ((62,271,111.61), (1.42,22,6.83)),
             ((70.7,271,113.58), (17.18,22,10.64))]
    for side in (-1, 1):
        boxes.append(((62,271+side*11.51,110.81), (34,1.31,7)))
    mark(m, start, "il portazucchero", "Wood", .54, "box", boxes=boxes)
    for i in range(12):
        start = len(m.vertices)
        y=261.65+i*1.70
        slot=(RUST,IVORY,TEAL)[i%3]
        m.box(slot,(54,y,116.02),(12.71,1.32,15.46),.46,.21,2)
        m.box(DARK,(54,y,123.75),(13,.54,1.16))
        m.front(IVORY if slot!=IVORY else TEAL,54,y-.42,120,7.17,.71,.64)
        mark(m, start, "la bustina di zucchero", "Food", .012, "box", pull=(0,0,20))
    # Scontrino doppio e matita, al riparo dal vassoio.
    start=len(m.vertices)
    m.box(NUT,(96,287,106.61),(22.41,27.61,1.22),1.47,.31)
    m.box(PAPER,(96,287,107.67),(20,25.61,1.11),.41,.21)
    m.box(GOLD,(96,299,108.31),(10,2.41,1.33),.47,.21)
    for j in range(8):
        m.box(DARK,(94,296-2.61*j,108.26),(14.61,.123,.14))
        if j<4:
            m.box(TEAL,(91,295.11-2.61*j,108.27),(7.81+1.61*sin(j*3),.31,.16))
            m.box(NUT,(100,295.11-2.61*j,108.27),(2.47,.31,.16))
    pencil = len(m.vertices)
    m.rod(RUST,(100,277,108.87),(105,293,108.87),.53,6)
    m.rod(GOLD,(104.6,291.71,108.87),(105,293,108.87),.59,10)
    m.tube(OAK,[(100,277,108.87,.54),(99.41,275.11,108.87,.16)],6)
    m.rod(DARK,(99.53,275.51,108.87),(99.32,274.84,108.87),.17,6)
    m.yaw(start,96,287,-11)
    mark(m, start, "il portaconto", "Wood", .24, "tray", end=pencil, surface=108.25)
    mark(m, pencil, "la matita", "Wood", .014, "hull")


def biscuits(m):
    # Biscotti al cacao e mandorle sul piatto, già offerti agli ospiti.
    x,y=22,285
    plate = len(m.vertices)
    m.post(TEAL,x,y,[(106,7.44),(106.41,8.44),(108.44,13.61),
                      (109,13.44),(106.84,8.47)],32)
    m.rim(IVORY,x,y,108.71,13.54,.21)
    for i in range(23):
        a=tau*i/23
        q=8.5+.6*cos(4*a)
        u,v=x+q*cos(a),y+q*sin(a)
        h=106.86+.415*(q-5.27)
        m.post(("MI_Terra","MI_FibraSecca","MI_Pelle")[i%3],u,v,
               [(h-.11,.14),(h+.15,.197),(h+.29,.11)],6)
    mark(m, plate, "il piatto dei cantucci", "Ceramic", .4, "plate", surface=106.84)
    for k in range(3):
        start=len(m.vertices)
        u,v,h=x,y+4.91*(k-1),106.81
        # Cantucci con spaccatura lungo la crosta, mandorle affioranti e un capo intinto.
        for start_x,end_x,tint in ((-6.1,-3.15,"MI_Toppa"),(-3.31,5.88,"MI_FibraSecca" if k!=1 else "MI_Terra")):
            layers=[]
            for j in range(9):
                f=j/8
                radius=(1-.18*(2*f-1)**6)*(.993+.036*sin(k+4*j))
                section=[]
                for l in range(16):
                    a=l*tau/16
                    height=max(.11,1.31+1.93*sin(a))
                    section.append((u+start_x+f*(end_x-start_x),v+radius*2.17*cos(a),
                                    h+.06+radius*height+.049*cos(l*3+k)))
                layers.append(section)
            m.loft(tint,layers)
        for j in range(7):
            w=v+.85*cos(j+1.64*k)
            a=j*1.21-2.11
            m.box("MI_Pelle",(u+a,w,h+2.99-.14*abs(w-v)),(1.48,.93,.49),
                  .44,.21,3,(12,7,23*j+14*k))
            m.rod("MI_Terra",(u+a,v-.3,h+3.19),(u+a+.43,v-.46,h+3.26),.112,6)
        m.yaw(start,u,v,-5+4*k)
        mark(m, start, "il cantuccio", "Biscuit", .031, "hull")


def citrus(m,leaves):
    # Agrume da interno nella giara di terracotta sulla testata del banco.
    x,y=311,356
    rng=Random(17037)
    m.post(RUST,x,y,[(106,11.31),(108,12.41),(111,12.41),
                     (132,17.71),(137,17.94),(137.41,16.61),(130,16)],32)
    m.wrap(IVORY,x,y,133,18,17.41,1.71,32)
    m.wrap(TEAL,x,y,135,18.16,17.44,2.21,32)
    m.rim(IVORY,x,y,137,17.41,.71)
    m.rim(TEAL,x,y,113,13.07,.63)
    m.post('MI_Torba',x,y,[(132,16.74),(134,16.84)],28)
    for k in range(24):
        t=tau*k/24
        m.rod(RUST,(x+13.11*cos(t),y+13.11*sin(t),114),
              (x+17.54*cos(t),y+17.54*sin(t),132.21),.67,8)
    m.tube(OAK,[(x,y,133,3.13),(x+2,y,146,2.54),(x-3,y+1,174,2.11),
                (x+1,y+1,196,1.42),(x-1.67,y+1.67,211.11,.67)],12)
    for k in range(14):
        t=2.4*k
        radius=23.71-8*(k/12)**2 if k<13 else 4.7
        bx=x+radius*cos(t)
        by=y+radius*sin(t)
        h=166+3.81*min(k,12)
        trunk=2-(h-167)*5/28 if h<=195 else -3+(h-195)*4/22
        m.tube(OAK,[(x+trunk,y+1,h-21,1.14),(x+.76*radius*cos(t),y+.76*radius*sin(t),h-8,.87),
                   (bx,by,h,.38)],8)
        if k%2==0:
            # Il rametto termina nel calice. Quest'ultimo resta sul frutto.
            m.rod(OAK,(bx,by,h),(bx,by,h-2.63),.33,7)
            start = len(m.vertices)
            m.post('MI_Stelo',bx,by,[(h-3.41,1.91),(h-2.44,.63)],10)
            m.post("MI_Sepalo",bx,by,[(h-12.14,.91),(h-11.71,2.26),(h-10.43,3.84),
                      (h-8,4.61),(h-6.67,4.49),(h-4.77,3.91),(h-3.63,2.71),
                      (h-3,1.83),(h-3.22,.81)],20)
            for i in range(5):
                a=tau*i/5
                m.rod("MI_Stelo",(bx,by,h-2.93),(bx+1.92*cos(a),by+1.92*sin(a),h-3.14),.25,6)
            mark(m, start, "l’arancia del banco", "Food", .24, "ellipsoid")
        # Foglie piegate sulla nervatura centrale.
        for j in range(8):
            a=t+j*2.4
            l=rng.uniform(11,19)
            rise=rng.uniform(-7,13)
            rings=[]
            for f,w in ((0,.66),(.34,3.61),(.63,3.14),(.94,.79),(1,.61)):
                ring=[]
                for b,c in ((-1,-1),(0,-.41),(1,-1),(1,-.38),(0,.31),(-1,-.38)):
                    ring.append((bx+l*f*cos(a)-w*b*sin(a),
                                 by+l*f*sin(a)+w*b*cos(a),h+rise*f+4*sin(f*pi)+c*w*.24))
                rings.append(ring)
            leaves.append(len(m.vertices))
            m.loft(('MI_Foglia','MI_Lamina','MI_Germoglio')[j%3],rings)
            if j%2==0:
                m.pipe('MI_Costa',.17,[ring[4] for ring in rings],6)


def build(name):
    m=Bar()
    stool(m,19,201,-8,WEAVE)
    stool(m,99,201,11,FELT)
    espresso(m,19,254,-13,TEAL)
    espresso(m,99,258,37,IVORY)
    trays(m)
    biscuits(m)
    leaves=[]
    citrus(m,leaves)
    obj=m.finish(name,89000)
    uv=obj.data.uv_layers.active
    coords={start+i*6+j:(u,v) for start in leaves
            for i,v in enumerate((.015,.34,.63,.94,.985))
            for j,u in enumerate((.018,.5,.982,.982,.5,.018))}
    for loop in obj.data.loops:
        if loop.vertex_index in coords:
            uv.data[loop.index].uv=coords[loop.vertex_index]
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
