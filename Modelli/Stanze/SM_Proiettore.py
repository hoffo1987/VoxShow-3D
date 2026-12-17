"""Proiettore a pellicola 35 mm. Fronte verso −Y, piano di scorrimento X=43 cm."""

import sys
from math import atan2, cos, sin, tau, hypot, ceil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

enamel, paint, iron, black = "MI_Petrolio", "MI_Parete", "MI_Metallo", "MI_Tela"
brass, satin, wood, oak = "MI_Ottone", "MI_Alluminio", "MI_Noce", "MI_Legno"
white, display, glass, red = "MI_Opale", "MI_Schermo", "MI_Smalto", "MI_InOnda"
front, side = (90,0,0), (90,0,90)


def screw(m, center, axis, r=.57, slot=satin):
    # Impronta incassata con smusso. Il bordo esterno è tornito, la sede
    # ha sei fianchi piani e il fondo è più basso della testa.
    from mathutils import Vector
    w=Vector(axis)
    u=Vector((0,0,1)) if w.z==0 else Vector((1,0,0))
    v=w.cross(u)
    rings=[]
    for i,(d,q) in enumerate(((-.23,.99),(.12,1),(.38,.87),(.39,.52),
                              (.22,.42),(.04,.42))):
        c=Vector(center)+w*(d*r)
        ring=[c+(u*cos(a)+v*sin(a))*(q*r) for a in (j*tau/12 for j in range(12))]
        if i>=3:
            for j in range(1,12,2):
                ring[j]=(ring[j-1]+ring[(j+1)%12])*.5
        rings.append(ring)
    base=len(m.faces)
    m.loft(slot,rings)
    for i in range(24,60):
        m.surface[base+i]=slot if i<36 else black,False
    cap=m.faces.pop()
    m.surface.pop()
    c=len(m.vertices)
    m.vertices.append(Vector(center)+w*(.04*r))
    for j,k in zip(cap,cap[1:]+cap[:1]):
        m.face((c,j,k),black)


def cable(m, points, radius, slot=black):
    knots = [points[0],*points,points[-1]]
    path = []
    for i in range(len(points)-1):
        for j in range(5):
            t = j/5
            v = [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
                 for a,b,c,d in zip(*knots[i:i+4])]
            path.append((*v,radius))
    m.tube(slot,[*path,(*points[-1],radius)],10)


def contour(u,v,w,h,radii,steps=6):
    # Quattro raggi indipendenti per spalle, appoggio inferiore e risvolti.
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        r = radii[j]
        for k in range(steps+1):
            a = (j+k/steps)*tau/4
            yield u+sx*(w/2-r)+r*cos(a), v+sy*(h/2-r)+r*sin(a)


def plinth(m):
    # Piedini antivibranti con controdado fra piattello e pressofusione.
    for x in (-30,30):
        for y in (-32,46):
            m.tube(black,[(x,y,h,r) for h,r in ((0,6.1),(.48,6.8),(2.3,6.8),(2.97,5.75))],22)
            m.rod(satin,(x,y,2.88),(x,y,4.7),4.3,6)
            m.rod(iron,(x,y,4.51),(x,y,5.94),6.31,18)
    m.box(iron,(0,7,7.23),(79,101,5.64),11,1.52,5)
    m.box(satin,(0,7,9.12),(79.28,101.24,1.04),11.13,.37,5)
    m.box(enamel,(0,7,10.6),(77.9,99.87,2.76),10,1.02,5)
    for x in (-31,31):
        for y in (-33,47):
            screw(m,(x,y,11.98),(0,0,1),1.29)
    # Colonna scatolata, piede svasato, lato posteriore rientrante.
    levels = [(11.5,6.9,68,85,11),(12.48,6.9,68,85,11),(13.8,7.28,66,82.5,10),
              (17.85,8.5,57.4,74,8),(20.3,8.97,55,72.2,7),(27,9,54,72,7),
              (72,5,50,64,7),(78,5,50.7,64,7),(81,5.4,54,65,8),
              (84.11,5.5,61,72,9),(85.32,5.5,62,73,9)]
    m.loft(enamel,[[(x,y,z) for x,y in contour(0,cy,w,d,[r]*4)] for z,cy,w,d,r in levels])
    for mat,y,w,h,t in ((black,-27.1,36,57,1.48),(paint,-27.91,34.46,55.3,1.4)):
        m.box(mat,(0,y,51.25),(w,h,t),3.7,.49,4,front)
    m.box(iron,(0,-28.61,68),(26,6.9,.76),2.86,.24,4,front)
    for x in (-10,10):
        m.rod(satin,(x,-28.95,68),(x,-31.2,68),1.84,16)
    m.box(wood,(0,-31.47,68),(24.8,3.54,2.88),1.58,.95,4,front)
    for j in range(11):
        z = 31+j*2.28
        m.box(black,(0,-28.58,z),(25.7,1.34,.4),.6,steps=3,rotation=front)
        m.box(iron,(0,-28.92,z+.28),(24.96,1.24,.31),.48,.13,1,(57,0,0))
    for x in (-14,14):
        for z in (26.8,75.2):
            screw(m,(x,-28.6,z),(0,-1,0),.7,iron)
    # Portelli di servizio con piastra forata, cerniere e nervature.
    for s in (-1,1):
        for mat,x,w,h,t in ((black,25.79,47,51,3.21),(iron,27,45.23,49.51,1.57)):
            m.box(mat,(s*x,8,50),(w,h,t),4,.62,3,side)
        for j in range(13):
            y = -9.8+j*2.96
            m.box(black,(s*27.77,y,47),(1.57,32.4,.36),.71,steps=2,rotation=side)
            m.box(enamel,(s*28.18,y-.48,47.3),(.64,1.41,31.43),.27,.14,1,
                  (0,0,24*s))
        for y in (-11,27):
            for z in (28.8,70.68):
                screw(m,(s*27.78,y,z),(s,0,0),.68)
        m.box(satin,(s*26.9,7,21.98),(51,2.16,1.56),1,.38,3,side)
    # Sommità della colonna e ralla graduata per l'alzo della macchina.
    m.box(iron,(0,5.5,86.08),(65,80,3.6),9,1.16,4)
    m.box(wood,(0,5.5,88.21),(65.5,80.5,1.9),9,.62,4)
    m.box(satin,(0,5.5,89.41),(65.2,80.2,1.12),9,.39,4)
    m.tube(iron,[(0,5,z,r) for z,r in ((89.91,28.5),(91.24,28.5),(92,27.3),
                                          (94.25,24.2),(97.5,24.2),(99.5,27.2),(102,27.2))],48)
    m.rod(brass,(0,5,94.45),(0,5,95.54),24.8,48)
    for j in range(44):
        a = j*tau/44
        m.rod(satin,(24.16*cos(a),5+24.16*sin(a),95.52),
              (24.16*cos(a),5+24.16*sin(a),97.47 if j%4==0 else 96.58),.14,6)
    m.box(iron,(0,8,102),(63.4,112,6.6),9,1.83,5)
    for x in (-27,27):
        m.box(satin,(x,8,104.7),(4.9,107,3.8),2.3,1.2,3)


def body(m):
    # La sezione perpendicolare al banco ottico cambia da una campata
    # all'altra. La spalla sinistra è asimmetrica per alloggiare la turbina.
    def cover(slot, sections):
        m.loft(slot,[[(x,-d,z) for x,z in contour(cx,cz,w,h,(r*.67,r,6,6))]
                     for d,cx,cz,w,h,r in sections])
    cover(enamel,[(-70,-2,134,59,53,13),(-68.55,-2,134.5,64,58,14),
                  (-65,-2,136,68,63,16),(-59,-2,136.3,69,63.6,16),
                  (-17,-2,136.3,69,63.6,16),(-11,-1.7,136.6,68.3,63,16),
                  (3.5,-1,136.5,65,60,14),(5.5,-1,136.3,63.83,58,14)])
    m.box(black,(-1,-6,135),(62,57,2.95),9,1.11,4,front)
    cover(satin,[(6.71,-1,136,63,58,13),(7.13,-1,136,64.6,59.2,13),
                 (8.55,-1,136,64.6,59.2,13),(8.85,-1,136,63.6,58.4,13)])
    cover(paint,[(8.4,-1,136,63,58,13),(9.3,-1,136,64.54,59.1,13),
                 (12,-.5,136,65.72,60.27,14),(39,.4,136,63.92,60.27,14),
                 (44,1,136,62,58.67,14),(48,1.8,136,58,56.12,12),
                 (49.3,2,136,56.3,54.1,12)])
    m.box(black,(2,-49.4,136),(55.2,52.4,2.27),8.36,.98,5,front)
    m.box(enamel,(2,-50.68,136),(54.4,51.48,2.46),8.33,.87,5,front)
    # Impugnatura del portobiettivo e viti sul frontale.
    for x in (-20.63,24.63):
        for z in (115.87,156.1):
            screw(m,(x,-51.91,z),(0,-1,0),.94)
    m.box(iron,(-16.99,-52.17,135.17),(9.66,30.18,1.79),4.4,.68,5,front)
    for z in (123.68,146.74):
        m.rod(satin,(-17,-52,z),(-17,-55.65,z),2.35,22)
        m.rod(brass,(-17,-55.5,z),(-17,-56.92,z),1.69,16)
    m.rod(wood,(-17,-55.94,123.1),(-17,-55.94,147.2),1.48,22)
    # Flangia superiore ed estrazione aria, maniglia con due attacchi fusi.
    m.box(black,(0,39.4,168.12),(40,49.66,1.52),5.4,.52,4)
    m.box(iron,(0,39.4,168.77),(38.9,48.69,1.55),5.15,.54,4)
    for i in range(14):
        y = 19.8+i*3
        m.box(black,(0,y,169.5),(31.2,2.09,.47),1,steps=3)
        m.box(enamel,(0,y+.73,169.94),(30.61,.91,1.15),.41,.2,1,(-22,0,0))
    for y in (-38,-13.5):
        m.box(iron,(1,y,166.3),(14.6,8.54,2.39),3.13,.92,3)
        m.box(satin,(1,y,169.15),(7.41,6.15,6.5),2.27,1.21,3)
        for x in (-4.35,6.35):
            screw(m,(x,y,167.48),(0,0,1),.64)
    m.box(iron,(1,-25.75,172.27),(7.45,30.58,4.28),2.95,1.88,4)
    m.box(wood,(1,-25.75,172.3),(7.85,18.48,4.58),2.28,1.91,5)
    m.box(oak,(1,-25.75,174.59),(1.12,17.4,.31),.5,.12,3)


def optics(m):
    # La sezione torna all'interno del barilotto. Le lamelle concentriche
    # assorbono i riflessi ai bordi e lasciano visibile solo la pupilla.
    def lens(path, n=64, closed=True):
        base = len(m.faces)
        m.loft(iron,[[(10+r*cos(j*tau/n),-d,139+r*sin(j*tau/n)) for j in range(n)]
                     for d,r,_ in path],closed=closed)
        for i,(d,r,mat) in enumerate(path if closed else path[:-1]):
            # Una spalla piana sulla canna richiede uno spigolo netto, mentre
            # la lente mantiene la normale continua su tutta la curvatura.
            for j in range(n):
                m.surface[base+i*n+j] = mat, not closed or d!=path[(i+1)%len(path)][0]
        if not closed:
            m.surface[-1] = path[-1][2], True
    lens([(51,18.42,iron),(52.58,18.96,iron),(53.54,18.92,satin),
          (54,18.33,satin),(54.14,16.91,black),(54.14,16.25,iron),
          (55.9,15.92,iron),(56.4,15.36,brass),(56.4,14.55,brass),
          (57.55,14.55,black),(57.55,13.83,black),(64.96,13.83,satin),
          (65.42,14.67,satin),(66.89,14.67,satin),(67.2,14.27,iron),
          (67.2,12.95,iron),(70.64,12.95,brass),(70.64,13.94,brass),
          (71.56,13.94,iron),(72.3,14.72,iron),(80.1,14.72,iron),
          (80.77,14.01,brass),(81.68,14.01,brass),(82.07,13.47,black),
          (82.55,13.47,iron),(83.1,14.38,iron),(84,14.86,iron),
          (89.84,15.29,iron),(90.73,15.15,satin),(91.47,14.62,satin),
          (91.6,14.12,black),(91.39,13.66,iron),(91.31,12.96,iron),
          (91.02,12.52,brass),(90.82,12.01,black),(90.31,12.01,black),
          (90.2,11.63,iron),(89.57,11.63,black),(89.52,11.29,black),
          (88.97,11.29,iron),(88.87,10.96,iron),(87.19,10.82,black),
          (86.73,10.38,black),(85,10.38,black),(85,9.85,black),
          (84.14,9.85,black),(84.01,9.45,iron),(75,9.12,black),(51,9,iron)])
    lens([(83.2,9.74,glass),(85.31,10.69,glass),(86.13,10.8,glass),
          (86.86,10.16,glass),(87.5,8.52,glass),(87.94,6.99,iron),
          (88.03,6.74,glass),(88.17,6.13,glass),(88.34,4.87,black),
          (88.4,4.27,glass),(88.47,3.54,glass),(88.5,2.4,white)],64,False)
    for i in range(8):
        a = (i+.5)*tau/8
        screw(m,(10+17.6*cos(a),-54.03,139+17.6*sin(a)),(0,-1,0),.64,iron)
        screw(m,(10+13.29*cos(a),-91.27,139+13.29*sin(a)),(0,-1,0),.34,satin)
    # Due ghiere distinte. Cannelure larghe per la focale e impronta fine
    # obliqua per il fuoco, realizzate nel profilo e non applicate a rilievo.
    for d,length,r,rise,twist,n in ((57.72,6.97,14.01,.92,0,40),(72.64,7.14,14.83,.56,.035,84)):
        levels = [(0,r-.36,0),(.32,r,.72),(.72,r,1),(length-.72,r,1),
                  (length-.32,r,.72),(length,r-.36,0),(length,r-1,0),(0,r-1,0)]
        rings = []
        for y,base,k in levels:
            ring = []
            for j in range(n*3):
                a = j*tau/(n*3)+twist*y/length
                q = base+(rise*k if j%3 else 0)
                ring.append((10+q*cos(a),-d-y,139+q*sin(a)))
            rings.append(ring)
        start=len(m.faces)
        m.loft(iron,rings,closed=True)
        for k in (5,7):
            for j in range(n*3):
                m.surface[start+k*n*3+j]=iron,False
    for j in range(52):
        a = j*tau/52
        x,z = 10+12.96*cos(a),139+12.96*sin(a)
        m.rod(satin,(x,-67.59,z),(x,-69.98 if j%4==0 else -68.56,z),.119,6)
    m.box(red,(10,-66.15,153.66),(.97,1.31,.31),.42,.12,3)
    # Stabilizzatore sotto il teleobiettivo con doppia asta di guida.
    for x in (4.52,15.48):
        m.rod(satin,(x,-50.32,116.8),(x,-83.9,116.8),1.52,20)
        m.rod(iron,(x,-82.63,116.8),(x,-84.28,116.8),1.79,18)
        screw(m,(x,-84.27,116.8),(0,-1,0),.87)
    m.box(iron,(10,-81.9,119),(18.66,7.62,5.51),2.71,1.32,3,front)
    m.box(satin,(10,-81.9,123),(8.64,2.92,2.16),.95,.48,3)
    m.rod(iron,(10,-81.9,122.46),(10,-81.9,125.85),2.76,18)


def ventilation(m):
    # Turbina assiale sulla fiancata opposta al percorso della pellicola.
    y,z = 34.6,134
    m.box(black,(-36.13,y,z),(56,48.31,2.91),10.75,1.24,5,side)
    m.box(iron,(-37.45,y,z),(54.73,46.84,2.12),10.12,.84,5,side)
    m.rod(black,(-38.29,y,z),(-38.96,y,z),21.23,48)
    m.collar(enamel,(-39.52,y,z),(1,0,0),21.13,18.88,2.07,48)
    m.collar(satin,(-40.55,y,z),(1,0,0),20.31,19.83,.49,48)
    m.collar(black,(-40.31,y,z),(1,0,0),19.09,18.05,1.67,48)
    for j in range(17):
        a = tau*j/17
        rings = []
        for k in range(6):
            r = 4.84+2.81*k
            b = a+.58*(k/5)**1.4
            rings.append([(x,y+r*cos(b+db),z+r*sin(b+db)) for x,db in
                          ((-39.1,.092),(-39.19,.13),(-40.75,-.088),(-40.68,-.13))])
        m.loft(iron,[list(reversed(ring)) for ring in rings])
    m.tube(enamel,[(-x,y,z,r) for x,r in ((38.64,5.6),(41,5.6),(42.17,4.59))],28)
    for r in (6.6,9,11.4,13.8,16.2,18.6):
        m.collar(satin,(-41.58,y,z),(1,0,0),r+.15,r-.15,.42,44)
    for i in range(5):
        a = tau*i/5
        m.rod(iron,(-41.98,y+4.4*cos(a),z+4.4*sin(a)),
              (-41.02,y+19.18*cos(a),z+19.18*sin(a)),.52,10)
    m.rod(satin,(-42,y,z),(-42.54,y,z),3.7,26)
    m.rod(iron,(-42.49,y,z),(-42.72,y,z),2.98,24)
    screw(m,(-42.68,y,z),(-1,0,0),1.04,brass)
    for dy in (-21.45,21.45):
        for dz in (-17.36,17.36):
            screw(m,(-38.47,y+dy,z+dz),(-1,0,0),.82)
    # Portello di ispezione laterale con vetrino e scatto a leva.
    for mat,x,w,h,d in ((black,-33.16,33,45,3.95),(enamel,-34.71,31.11,43.04,2.79)):
        m.box(mat,(x,-26,134.35),(w,h,d),5.74,1.11,4,side)
    m.collar(satin,(-36.66,-26,143),(1,0,0),9.78,8.46,1.36,36)
    m.rod(black,(-36,-26,143),(-37.25,-26,143),8.56,36)
    m.tube(glass,[(-x,-26,143,r) for x,r in ((37.21,7.89),(37.86,6.7),(38.04,4.7))],36)
    for j in range(5):
        m.box(iron,(-36.05,-26,118.84+2.57*j),(22.42,1.54,.59),.72,steps=2,rotation=side)
    for dy in (-11.81,11.81):
        for z in (116.76,152.4):
            screw(m,(-36.07,-26+dy,z),(-1,0,0),.72)
    for z in (121.3,143.84):
        m.box(iron,(-32.68,-8.92,z+4.1),(8.3,9.52,4.27),1.81,.68,3,side)
        m.rod(brass,(-34.69,-8.92,z),(-34.69,-8.92,z+8.23),1.31,18)
        m.rod(iron,(-34.69,-8.92,z+3.46),(-34.69,-8.92,z+4.82),1.42,18)
    m.rod(iron,(-33.8,-41.24,135),(-38.47,-41.24,135),2.11,20)
    m.box(satin,(-38.17,-41.24,131),(3.36,11.52,1.72),1.5,.69,4,side)
    screw(m,(-39,-41.24,135),(-1,0,0),.94,iron)
    # Tubo di aspirazione secondario fra il banco e il basamento.
    cable(m,[(-26,22,70),(-33,22,70),(-39,21,76),(-41,20,88),
             (-41,15,99),(-38,10,106),(-31,8,109)],2.61)
    for x,y,z in ((-32,22,70),(-34,9,108)):
        m.rod(satin,(x-1.11,y,z),(x+2.1,y,z),3.18,20)



# Raggi con segno. La pellicola passa sulle due facce opposte del tenditore.
guides = [(2,188,-18),(-22,165,-3.4),(-16,154,4.35),(-30,151,-4.96),
          (-30,127,-4.96),(-14,117,6.1),(-23,101,-3.34),(0,93,4),(-4,64,-13)]


def transport(m):
    # Le flange delle bobine, asset separati, girano fra X=40 e X=46.
    # Fuselli torniti, bloccaggio a quarto di giro e bracci portamozzo.
    for y,z,s in ((2,188,1),(-4,64,-1)):
        m.box(iron,(30.61,y,z-s*21),(21.72,53.42,8.56),8.43,1.71,5,side)
        m.box(paint,(34.94,y,z-s*21),(18.26,51.61,3.8),8.41,1.46,5,side)
        m.box(enamel,(36.84,y,z-s*24),(11.74,28.96,1.1),5.57,.45,4,side)
        for t in (15,32):
            screw(m,(37.39,y,z-s*t),(1,0,0),1.27)
        m.tube(iron,[(x,y,z,r) for x,r in ((32,8.78),(37.4,8.78),(38.11,7.9),(38.4,5.83))],36)
        m.rod(satin,(38.23,y,z),(39.11,y,z),5.32,28)
        m.rod(black,(39,y,z),(39.82,y,z),3.97,24)
        m.rod(satin,(39.61,y,z),(47.6,y,z),1.5,24)
        m.tube(brass,[(x,y,z,r) for x,r in ((46.11,3.23),(46.42,3.61),(47.43,3.61),
                                             (48.2,2.77),(48.44,2.37))],28)
        m.box(iron,(48.83,y,z),(1.83,6.12,1.7),.83,.56,4,side)
        screw(m,(49.67,y,z),(1,0,0),.61)
    # Piastra del movimento con risalto per la croce di Malta e sportello.
    m.box(iron,(32.71,-19.25,133.7),(47.74,63.74,4.14),9,1.23,5,side)
    m.box(enamel,(34.76,-19.25,133.7),(46,62.1,2.85),8.16,1.08,5,side)
    m.box(iron,(34.17,-10,109.7),(38,45,4.52),8,1.69,5,side)
    m.box(satin,(36.45,-10,109.7),(36.33,43.32,1.8),7.51,.61,4,side)
    for j,(y,z,signed) in enumerate(guides[1:-1],1):
        # I due orli di contenimento restano all'esterno della larghezza utile.
        r = abs(signed)-.044
        m.rod(iron,(34.18,y,z),(39.5,y,z),r+.83,26)
        m.rod(brass,(39.18,y,z),(39.91,y,z),r*.84,24)
        m.tube(satin,[(x,y,z,q) for x,q in (
            (39.65,.66*r),(40.42,.66*r),(40.61,r+.46),(40.85,r+.67),
            (41.12,r+.67),(41.23,r),(44.77,r),(44.88,r+.67),(45.19,r+.67),
            (45.37,r+.44),(45.45,r-.04),(45.46,r*.65))],28)
        m.rod(iron,(45.39,y,z),(45.78,y,z),r*.82,26)
        if j in (2,3,4,5):
            for i in range(10):
                a = tau*i/10
                dy, dz = .65*r*cos(a),.65*r*sin(a)
                m.rod(black,(45.67,y+dy,z+dz),(45.86,y+dy,z+dz),.095*r,10)
            # Corona di riscontro del sincronismo. I due dischi della finestra
            # hanno un riferimento solidale alla battuta sul passaggio del film.
            m.collar(brass,(45.79,y,z),(1,0,0),r*.93,r*.83,.24,28)
            m.box(white,(45.93,y,z+.874*r),(.69,.31,.16),.14,steps=1,rotation=side)
        m.tube(brass,[(45.71,y,z,.49*r),(46.26,y,z,.48*r),(46.54,y,z,.4*r)],18)
        screw(m,(46.48,y,z),(1,0,0),.28*r,satin)
    # Pressore e otturatore. Due colonnine tengono la slitta apribile
    # separata dal tratto verticale di pellicola a Y=-34,96.
    m.box(iron,(39.91,-38.81,139),(6.37,12.41,16.76),1.97,.94,4,side)
    m.box(brass,(44.3,-35.61,139),(1.17,10.19,6.61),.42,.24,3,side)
    m.box(satin,(48.31,-38.81,139),(5.27,11.44,1.21),1.84,.46,4,side)
    for dz in (-3.75,3.75):
        screw(m,(48.88,-38.81,139+dz),(1,0,0),.69,iron)
    m.box(black,(48.95,-38.81,139),(3.04,3.02,.37),1.17,.14,4,side)
    m.box(white,(49.17,-38.81,139),(1.46,1.11,.16),.42,.062,3,side)
    for y in (-33,-27):
        m.rod(satin,(39.26,y,133.1),(39.26,y,144.9),.77,14)
    m.box(iron,(42.37,-30.17,139),(8.64,9.43,11.42),1.38,.67,4,side)
    m.box(satin,(42.82,-34.69,139),(.42,8.62,5.33),.17,.13,2,side)
    m.box(enamel,(47.94,-29.97,139),(7.63,8.54,1.08),1.23,.37,4,side)
    m.rod(iron,(48.26,-30,139),(49.13,-30,139),2.79,24)
    m.rod(brass,(48.99,-30,139),(50.04,-30,139),2.16,24)
    m.box(iron,(50.16,-28.43,139),(6.63,1.33,1.24),.61,.39,3,side)
    screw(m,(50.76,-30,139),(1,0,0),.64)
    # Motore indipendente, con riduttore, giunto e tendicinghia.
    y,z = 31,130
    m.box(black,(32.81,37,134.37),(52.47,48.47,2.54),8.77,.91,4,side)
    m.box(enamel,(34.07,37,134.37),(50.63,46.94,1.96),8.37,.81,4,side)
    m.tube(iron,[(x,y,z,r) for x,r in ((34.71,14.61),(36.37,14.61),(37.24,13.61),
                                       (39.09,12.82),(39.81,12.66),(40.56,11.98))],40)
    m.collar(satin,(40.44,y,z),(1,0,0),11.89,10.76,1.08,44)
    for j in range(16):
        a = tau*j/16
        m.rod(satin,(40.47,y+5.33*cos(a),z+5.33*sin(a)),
              (40.47,y+10.98*cos(a),z+10.98*sin(a)),.52,8)
    m.rod(enamel,(40.46,y,z),(41.61,y,z),6.12,32)
    m.rod(brass,(41.53,y,z),(42.01,y,z),4.77,28)
    m.rod(black,(41.99,y,z),(42.23,y,z),4.13,28)
    for j in range(3):
        a = tau*j/3
        screw(m,(42.22,y+2.9*cos(a),z+2.9*sin(a)),(1,0,0),.61)
    for j in range(8):
        m.box(iron,(35.02,52,119.7+2.88*j),(10.53,1.46,.65),.65,steps=2,rotation=side)
    for h in (123,129,135,141):
        m.rod(brass,(34.77,60,h),(37.23,60,h),1.27,16)
    cable(m,[(36.76,60,123),(40,60,123),(41.8,58,118),(41,47,110),
             (39,30,106),(38,16,104),(36,9,101),(32,5,100)],.84)
    cable(m,[(36.76,60,129),(41,60,129),(44,58,122),(44,51,111),
             (42,43,106),(39,29,100),(38,14,96),(35,5,95)],.76,iron)
    for j in range(4):
        m.rod(satin,(34.97,16+j*11.41,152.86),(36.51,16+j*11.41,152.86),1.25,16)
    cable(m,[(36.87,60,141),(42,60,141),(42,55,148),(40,45,151),
             (36.25,39,153),(35.94,27.41,153),(36.03,16,153),(38,12,151),
             (38,10,144),(35,5,143)],.72)
    cable(m,[(36.74,60,135),(41.9,60,135),(42.37,55.25,142),
             (41.31,46.1,148),(37.19,36,149),(36,27,149),(35.74,16,149),
             (37,10,140),(35,6,137)],.54,iron)


def film(m):
    # Tangenti comuni e archi di avvolgimento nel piano YZ.
    angles = []
    for (y,z,r),(u,v,s) in zip(guides,guides[1:]):
        dy, dz = u-y,v-z
        d = hypot(dy,dz)
        c = (r-s)/d
        k = (1-c*c)**.5
        angles.append(atan2(dz*c + dy*k,dy*c - dz*k))
    path = []
    for i,(y,z,r) in enumerate(guides):
        a,b = angles[max(0,i-1)],angles[min(i,len(angles)-1)]
        sweep = (b-a)%tau if r<0 else -((a-b)%tau)
        count = max(1,ceil(abs(sweep)*10))
        for j in range(count+1 if sweep else 1):
            t = a+sweep*j/count
            path.append((y+r*cos(t),z+r*sin(t)))
    # Un'unica superficie nastriforme chiusa, con perforazioni passanti.
    # Si campiona lo sviluppo lungo la tangente: 4,75 mm tra due denti.
    from mathutils import Vector
    lengths=[0]
    for (y,z),(u,v) in zip(path,path[1:]):
        lengths.append(lengths[-1]+hypot(u-y,v-z))
    count=round(lengths[-1]/.475)
    centers=[]
    k=0
    for i in range(2*count+1):
        d=(i//2+(.604 if i%2 else 0))*lengths[-1]/count
        while k+2<len(path) and lengths[k+1]<d:
            k+=1
        t=(d-lengths[k])/(lengths[k+1]-lengths[k])
        centers.append(tuple(a+(b-a)*t for a,b in zip(path[k],path[k+1])))
    base=len(m.vertices)
    for i,(y,z) in enumerate(centers):
        a,b=centers[max(0,i-1)]
        u,v=centers[min(i+1,2*count)]
        w=.027/hypot(u-a,v-b)
        for x in (41.25,41.36,41.64,44.36,44.64,44.75):
            for s in (-1,1):
                m.vertices.append(Vector((x,y+s*w*(v-b),z-s*w*(u-a))))

    def solid(i,j):
        return 0<=i<2*count and 0<=j<5 and (j%2==0 or i%2==0)
    for i in range(2*count):
        for j in range(5):
            if not solid(i,j):
                continue
            p=base+12*i+2*j
            lower=(p,p+12,p+14,p+2)
            m.face(lower[::-1],black,True)
            m.face(tuple(v+1 for v in lower),black,True)
            for k,(di,dj) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if not solid(i+di,j+dj):
                    a,b=lower[k],lower[(k+1)%4]
                    m.face((a,b,b+1,a+1),black,False)


def console(m):
    # Plancia posteriore ribassata, labbro di protezione e visiera per il display.
    for slot,y,w,h,t in ((black,69.94,58.8,52.46,3.8),(satin,71.94,58.28,51.58,2.38),
                         (iron,73.41,57.31,50.43,2.13),(enamel,74.55,55.72,48.76,1.56)):
        m.box(slot,(-2,y,134.37),(w,h,t),6.37,.68,5,front)
    for x in (-25.78,21.78):
        for z in (114.24,154.5):
            screw(m,(x,75.32,z),(0,1,0),.74)
    m.box(black,(-6,75.41,144),(31,16.36,1.88),2.56,.74,4,front)
    m.box(satin,(-6,76.26,144),(28.92,13.87,.67),1.37,.21,4,front)
    m.box(black,(-6,76.56,144),(28.41,13.23,.38),1.26,.15,4,front)
    m.box(display,(-6,76.67,144),(27,12,.26),.91,.094,4,front)
    m.box(iron,(-6,76.92,152.36),(32.4,4.83,1.09),.86,.42,3)
    for x in (-21.74,9.74):
        m.box(iron,(x,76.09,144.23),(1.2,15.77,3.08),.53,.39,3,front)
    # Encoder zigrinato con scala graduata, spia accensione e tasto di arresto.
    x,z = 17.12,141.98
    m.rod(black,(x,75.14,z),(x,75.91,z),6.43,42)
    m.rod(satin,(x,75.85,z),(x,76.64,z),4.99,38)
    m.tube(iron,[(x,y,z,r) for y,r in ((76.44,4.11),(77.13,4.39),(79.94,4.39),
                                        (80.45,3.94),(80.69,3.51))],36)
    m.rod(satin,(x,80.52,z),(x,80.81,z),3.29,32)
    m.rod(iron,(x,80.76,z),(x,81,z),2.72,32)
    for j in range(32):
        a = j*tau/32
        dx,dz = 4.38*cos(a),4.38*sin(a)
        m.rod(iron,(x+dx,77.13,z+dz),(x+dx,79.91,z+dz),.18,7)
        if j<20 or j>28:
            k = 6.24 if j%4==0 else 5.85
            m.rod(satin,(x+5.33*cos(a),75.93,z+5.33*sin(a)),
                  (x+k*cos(a),75.93,z+k*sin(a)),.105,6)
    m.rod(white,(x+1.01,81,z+1.41),(x+1.39,81,z+1.98),.22,8)
    m.rod(black,(x,75.22,152.3),(x,76.24,152.3),1.86,22)
    m.tube(red,[(x,y,152.3,r) for y,r in ((76.18,1.31),(76.77,1.18),(77.13,.77))],20)
    m.rod(satin,(x,75.28,128.44),(x,76.32,128.44),4.08,32)
    m.rod(black,(x,76.12,128.44),(x,77.53,128.44),3.47,32)
    m.tube(iron,[(x,y,128.44,r) for y,r in ((77.09,2.62),(78.71,2.62),(79.04,2.18))],28)
    m.box(red,(x,79.05,128.44),(2.14,2.14,.18),.27,.063,3,front)

    # Pittogrammi fisici orientati all'operatore. Avvio, pausa, avanti, indietro.
    m.box(iron,(-6,75.59,130.23),(31.64,8.35,1.5),2.38,.67,4,front)
    for i in range(4):
        x = 4.86-i*7.24
        z = 130.23
        m.box(black,(x,76.47,z),(6.75,6.45,.84),1.41,.32,4,front)
        m.box(satin if i==1 else enamel,(x,77.12,z),(6.13,5.84,1.21),
              1.14,.47,4,front)
        if i==2:
            for s in (-1,1):
                m.box(white,(x+.71*s,77.73,z),(.68,2.95,.15),.28,.05,2,front)
        else:
            direction = 1 if i==0 else -1
            for dx in ((0,) if i==1 else (-.94,.94)):
                width = .77 if i!=1 else 1.19
                arrow = [(x+dx-width,z-1.42*direction),(x+dx-width,z+1.42*direction),
                         (x+dx+width,z)]
                if direction<0:
                    arrow = [(2*(x+dx)-u,v) for u,v in arrow]
                m.loft(white if i!=1 else black,[[(u,y,v) for u,v in arrow]
                                                 for y in (77.66,77.83)],False)
    # Connettori di segnale con ghiera esagonale, multipolare e alimentazione.
    m.box(black,(-1.4,75.52,118.88),(42.36,8.61,1.33),2.47,.47,4,front)
    for i,x in enumerate((-16.66,-8.97,.39,11.94)):
        r = 2.71 if i<2 else 3.32
        m.rod(satin,(x,76,118.88),(x,76.85,118.88),r,6)
        m.rod(iron,(x,76.7,118.88),(x,77.61,118.88),r*.82,22)
        m.rod(black,(x,77.53,118.88),(x,77.69,118.88),r*.64,22)
        if i<2:
            for j in range(3):
                a = tau*j/3+tau/4
                dx, dz = .85*cos(a),.85*sin(a)
                m.rod(brass,(x+dx,77.65,118.88+dz),(x+dx,78.19,118.88+dz),.19,8)
        else:
            m.tube(iron,[(x,y,118.88,q) for y,q in
                         ((77.3,1.94),(77.94,2.23),(79.97,2.23),(81.26,1.42))],18)
            for y in (78,78.67,79.34):
                m.rod(satin,(x,y,118.88),(x,y+.39,118.88),2.31,18)

    # Alimentatore sul dorso della colonna e guaine flessibili rientranti.
    m.box(black,(0,40.93,49.76),(35.69,58.91,9.85),4.44,1.73,4,front)
    m.box(iron,(0,46.21,49.76),(34.31,57.44,3.11),3.88,1.19,4,front)
    m.box(enamel,(0,47.79,49.76),(32.79,56.09,1.15),3.41,.44,4,front)
    for i in range(12):
        z = 29.8+i*2.35
        m.box(black,(0,48.32,z),(25.93,1.47,.58),.68,steps=2,rotation=front)
        m.box(iron,(0,48.61,z+.41),(25.36,1.26,.46),.56,.17,2,(124,0,0))
    for x in (-13,13):
        for z in (25.7,74.32):
            screw(m,(x,48.36,z),(0,1,0),.73)
    for i,x in enumerate((.39,11.94)):
        u = 8.44 if i else -7.18
        m.box(black,(u,48.56,66),(11.74,11.31,1.32),2.4,.51,3,front)
        m.rod(satin,(u,49.15,66),(u,50.15,66),4.11,18)
        m.tube(iron,[(u,y,66,r) for y,r in ((50,3.47),(51.37,3.47),(52.17,2.91),
                                              (55.66,2.91),(57.44,1.44))],18)
        for y in (52.67,53.79,54.91):
            m.rod(brass if y<53 else black,(u,y,66),(u,y+.57,66),3.01,18)
        cable(m,[(x,80.7,118.88),(x,82.34,118.41),(x,83.5,115.34),(x,83.2,106.24),
                 (u,80.1-i*3.1,81),(u,78-i*4,68),(u,72-i*4,63.63),
                 (u,63.5,65.48),(u,57,66)],1.03 if i else .81,black if i else iron)


def service(m):
    # Dispositivo di regolazione con manovella decentrata e scala incisa.
    m.box(black,(36.26,.68,133.68),(16.4,34.41,2.32),4.61,.96,4,side)
    m.box(iron,(37.51,.68,133.68),(15.32,33.36,1.55),4.38,.54,4,side)
    for z in (120.32,147.33):
        screw(m,(38.23,.68,z),(1,0,0),.78)
    y,z = .68,134.24
    m.rod(satin,(38.17,y,z),(39.25,y,z),6.36,36)
    m.rod(black,(39.17,y,z),(39.64,y,z),5.88,36)
    for j in range(32):
        a = tau*j/32
        r = 4.65 if j%4 else 4.13
        m.rod(satin,(39.67,y+r*cos(a),z+r*sin(a)),
              (39.67,y+5.54*cos(a),z+5.54*sin(a)),.103,6)
    m.rod(brass,(39.52,y,z),(40.71,y,z),3.64,28)
    m.rod(iron,(40.62,y,z),(42.42,y,z),2.88,24)
    m.box(satin,(42.94,y,z-3.36),(3.86,11.44,1.67),1.9,.61,4,side)
    screw(m,(43.73,y,z),(1,0,0),1.04,iron)
    m.tube(wood,[(x,y,z-7.11,r) for x,r in ((43.62,.92),(44.17,1.54),
            (45.15,1.39),(47.57,1.59),(48.15,1.36))],20)
    screw(m,(48.12,y,z-7.11),(1,0,0),.76,brass)
    for y,z in ((5,143),(6,137),(5,100),(5,95)):
        m.rod(iron,(30,y,z),(35.19,y,z),1.61,18)
        m.rod(satin,(35.09,y,z),(35.62,y,z),1.46,18)
    # Sulla piastrina della lampada ritorna l'onda stilizzata del microfono.
    for x,mat,w,h in ((35.16,satin,14.61,6.75),(35.62,iron,13.85,6.22)):
        m.box(mat,(x,51.25,144.1),(w,h,.88),2.03,.31,4,side)
    for j,height in enumerate((.95,2.23,3.24,1.8,3.73,2.28,1.21)):
        m.box(brass,(36.16,51.25+(j-3)*1.11,144.1),(.62,height,.31),.29,.12,3,side)


def intermittent(m):
    # Movimento intermittente a quattro cave. L'eccentrico è arretrato
    # rispetto alla ruota e il suo piolo entra nella cava inferiore.
    y,z = -15.48,138.16
    axis=(1,0,0)
    m.box(black,(36.73,y,z-1.6),(15.8,24.38,1.56),5.58,.71,5,side)
    m.box(iron,(37.51,y,z-1.6),(14.86,23.77,1.14),5.29,.47,5,side)
    for dx in (-5.58,5.58):
        for dz in (-8.06,5.21):
            screw(m,(38.04,y+dx,z+dz),axis,.63)
    m.rod(enamel,(37.99,y,z),(39.49,y,z),6.93,40)
    m.collar(black,(39.39,y,z),axis,6.54,5.8,.78,40)
    m.rod(iron,(39.34,y,z),(41.97,y,z),2.65,28)
    # La battuta curva di ciascun quadrante riceve il disco di arresto.
    # Il raccordo al fondo della cava ha il raggio del piolo più il gioco.
    def star(x,dr):
        points=[]
        for j in range(4):
            a=tau*j/4
            quadrant=[(2.94+dr,0),(3.02+dr,.36),(3.25+dr,.67),
                      (3.67,.81+dr),(6.13-dr,.81+dr),(6.41-dr,1.02+dr),
                      (6.4-dr,1.43-dr),(6.12-dr,1.71-dr),
                      (5.43-dr,1.91-dr),(4.74-dr,2.18-dr),
                      (4.11-dr,2.56-dr),(3.61-dr,3.04-dr),(3.29-dr,3.29-dr)]
            for u,v in quadrant+[(v,u) for u,v in quadrant[-2:0:-1]]:
                points.append((x,y+u*cos(a)-v*sin(a),z+u*sin(a)+v*cos(a)))
        return points
    base=len(m.vertices)
    sections=[star(x,d) for x,d in ((41.87,.14),(42.06,0),(43.32,0),(43.51,.14))]
    m.loft(satin,sections)
    # Ogni quadrante ha un punto interno che vede sia le due pareti
    # della cava sia il raccordo. Chiusura esplicita delle facce concave.
    from mathutils import Vector
    del m.faces[-2:],m.surface[-2:]
    n=len(sections[0])//4
    for end,ring in enumerate((sections[0],sections[-1])):
        x=ring[0][0]
        hub=len(m.vertices)
        m.vertices.append(Vector((x,y,z)))
        for j in range(4):
            a=(j+.5)*tau/4
            center=len(m.vertices)
            m.vertices.append(Vector((x,y+1.6*cos(a),z+1.6*sin(a))))
            chain=[hub]+[base+end*12*n+i%(4*n) for i in range(j*n,(j+1)*n+1)]
            for p,q in zip(chain,chain[1:]+chain[:1]):
                m.face((center,p,q) if end else (center,q,p),satin)
    m.rod(black,(43.48,y,z),(43.89,y,z),2.51,24)
    m.rod(brass,(43.85,y,z),(44.41,y,z),1.91,24)
    screw(m,(44.37,y,z),axis,1.08,iron)
    for j in range(4):
        a=(j+.5)*tau/4
        m.rod(iron,(43.44,y+3.45*cos(a),z+3.45*sin(a)),
              (43.62,y+3.45*cos(a),z+3.45*sin(a)),.52,12)
    z-=8.8
    m.tube(iron,[(x,y,z,r) for x,r in ((37.82,4.76),(41.28,4.76),(41.57,4.49))],36)
    m.collar(brass,(41.56,y,z),axis,4.48,3.95,.36,36)
    m.rod(satin,(41.42,y,z),(42.14,y,z),1.85,22)
    screw(m,(42.12,y,z),axis,1.21,iron)
    m.rod(brass,(41.51,y,z+4.31),(43.81,y,z+4.31),.713,20)
    m.rod(black,(43.77,y,z+4.31),(43.91,y,z+4.31),.37,10)
    # Indicatore del senso di avanzamento ricavato sulla forcella di servizio.
    for sign in (-1,1):
        m.rod(satin,(38.28,.68+1.1*sign,126.19),(38.28,.68,125.26),.146,8)


def detailing(m):
    # Arresti della slitta, ghiere di serraggio e scala del tiraggio.
    for x in (4.52,15.48):
        for d in (53.5,78.14):
            m.tube(iron,[(x,-d+v,116.8,r) for v,r in
                         ((1.85,2.31),(1.6,2.54),(-1.07,2.54),(-1.42,2.21))],22)
            m.collar(brass,(x,-d-.93,116.8),(0,1,0),2.63,2.49,.47,22)
    m.box(iron,(10,-56.59,116.82),(13.85,4.6,3.1),1.86,.79,4,front)
    m.rod(satin,(10,-56.96,116.8),(10,-80.41,116.8),1.01,18)
    # Filetto continuo sulla vite di avanzamento della slitta.
    m.tube(iron,[(10+1.016*cos(a),-58.07-.091*a,116.8+1.016*sin(a),.145)
                 for j in range(361) for a in (j*tau/10,)],6)
    m.rod(satin,(10,-83.9,119),(10,-86.91,119),2.19,24)
    m.tube(iron,[(10,-d,119,r) for d,r in
                 ((86.49,2.13),(86.91,3.41),(88.97,3.41),(89.43,2.87))],32)
    for j in range(21):
        a=j*tau/21
        x,z=10+3.41*cos(a),119+3.41*sin(a)
        m.rod(satin,(x,-87.01,z),(x,-88.96,z),.14,6)
    m.collar(brass,(10,-89.4,119),(0,1,0),2.71,2.29,.29,28)
    screw(m,(10,-89.4,119),(0,-1,0),1.18)
    # Risalto del paraluce e due riscontri incisi sul lato opposto al fuoco.
    for d,r in ((85.1,14.95),(88.46,15.21)):
        m.collar(black,(10,-d,139),(0,1,0),r+.098,r-.14,.39,64)
    for a in (0,tau/2):
        x,z=10+14.69*cos(a),139+14.69*sin(a)
        m.rod(red,(x,-65.53,z),(x,-66.83,z),.21,8)
    # Raccordi del lettore, cerniera del pressore e molla di precarico.
    m.rod(satin,(37,-23.19,134.26),(37,-23.19,143.74),1.07,18)
    for z in (134.41,142.72):
        m.rod(brass,(37,-23.19,z),(37,-23.19,z+.87),1.43,18)
        m.box(iron,(37.81,-25.1,z+.47),(5.16,1.41,2.12),.59,.41,3,side)
    m.tube(satin,[(37+1.36*cos(a),-23.19+1.36*sin(a),135.46+.63*i/10,.173)
                  for i in range(111) for a in (tau*i/10,)],7)
    for dz in (-3.35,3.35):
        m.box(iron,(48.48,-29.97,139+dz),(5.65,.53,.27),.22,.11,2,side)
    # Appoggi dei conduttori. Le fascette abbracciano entrambe le linee
    # e si avvitano sul medesimo pannello smontabile del riduttore.
    for y in (16,27.41):
        m.box(iron,(36.64,y,150.84),(2.44,7.85,1.52),.87,.42,3,side)
        screw(m,(37.37,y,148.12),(1,0,0),.57)
        screw(m,(37.37,y,153.56),(1,0,0),.57)
    for z in (123,129,135,141):
        m.rod(iron,(35.01,60,z),(35.64,60,z),1.88,6)
        m.rod(black,(37.14,60,z),(38.28,60,z),1.02,16)
    # Deflettori inclinati sul motore, dietro le razze della protezione.
    for j in range(16):
        a=tau*(j+.5)/16
        rings=[]
        for k in range(4):
            r=5.71+1.74*k
            b=a+.028*(k-1.5)
            rings.append([(x,31+r*cos(b+db),130+r*sin(b+db)) for x,db in
                          ((40.5,-.116),(40.83,-.074),(40.88,.124),(40.49,.129))])
        m.loft(black,[list(reversed(row)) for row in rings])
    for i in range(4):
        a=(i+.5)*tau/4
        screw(m,(40.93,31+11.31*cos(a),130+11.31*sin(a)),(1,0,0),.42,iron)
    # Innesti XLR con chiave di polarità e clip di rilascio. La cuffia
    # in gomma dei due cavi adiacenti è serrata da una corona esagonale.
    for x in (-16.66,-8.97):
        m.collar(satin,(x,77.69,118.88),(0,1,0),2.11,1.84,.49,24)
        m.box(iron,(x,77.83,121.06),(1.49,.93,1.26),.4,.23,3,front)
        m.box(satin,(x,78.36,121.18),(1.18,.62,.34),.26,.14,3,front)
    for x in (.39,11.94):
        m.collar(black,(x,77.44,118.88),(0,1,0),2.89,2.53,.61,20)
        m.rod(brass,(x,79.8,118.88),(x,80.26,118.88),2.46,6)
    for x in (-21.74,9.74):
        for z in (137.76,150.81):
            screw(m,(x,77.59,z),(0,1,0),.39)
    m.collar(satin,(17.12,76.21,152.3),(0,1,0),1.77,1.38,.29,26)
    # Spie a bordo del display. La zona centrale rimane libera per i dati UE.
    for j in range(18):
        x=4.88-1.27*j
        m.box(iron,(x,76.818,139.76),(1.02,.08,.54))
        if j<12:
            m.box(white,(x,76.859,139.76),(.74,.04,.32))


def locks(m):
    # Leva di arresto del fuoco sulla ghiera fissa, con vite imperdibile,
    # gola di presa e impugnatura godronata. Corpo radiale fuori asse.
    a=tau/13
    def at(r,d=66.19,t=0):
        return 10+r*cos(a)-t*sin(a),-d,139+r*sin(a)+t*cos(a)
    for x,y,r,mat,n in ((14.41,15.91,.79,brass,18),(15.83,17.41,.63,satin,16),
                         (17.31,17.96,1.52,brass,20),(17.92,20.56,1.69,iron,32),
                         (20.48,20.82,1.42,satin,24)):
        m.rod(mat,at(x),at(y),r,n)
    for j in range(18):
        t=tau*j/18
        d,u=66.19+1.68*cos(t),1.68*sin(t)
        m.rod(iron,at(18.14,d,u),at(20.31,d,u),.15,7)
    m.tube(black,[(*at(20.76),.67),(*at(20.94),.67)],6,smooth=False)
    # Scala di lettura della distanza sul paraluce. Le tacche seguono
    # la conicità del paraluce e terminano prima delle due gole.
    for i in range(-13,24):
        t=i*tau/84
        def tick(d):
            r=14.85+.074*(d-84)
            return 10+r*cos(t),-d,139+r*sin(t)
        m.rod(brass if i%6==0 else satin,tick(85.61),tick(87.98 if i%6==0 else 86.65),.115,7)
    # Squadre del pattino. Una coppia di ganasce e due registri in
    # ottone assicurano il barilotto alle guide di messa a fuoco.
    for sign in (-1,1):
        m.rod(iron,(10+sign*5,-81.9,120.9),(10+sign*9,-81.9,128.22),1.18,16)
        m.box(satin,(10+sign*8.46,-81.9,127.71),(3.41,3.8,2.1),
              1,.68,3,(0,-sign*36,0))
        m.rod(brass,(10+sign*8.46,-83.66,127.71),(10+sign*8.46,-84.43,127.71),.91,16)
        screw(m,(10+sign*8.46,-84.39,127.71),(0,-1,0),.67,iron)
    for z in (125.67,144.69):
        m.tube(brass,[(-17,-55.94,z+h,r) for h,r in
                      ((-.65,1.42),(-.39,1.72),(.39,1.72),(.65,1.42))],24)

    # Indicatore di fase e corona di protezione dei cuscinetti. Restano
    # sul lato operatore dei rulli, senza entrare nel canale del film.
    axis=(1,0,0)
    for j,(y,z,q) in enumerate(guides[1:-1],1):
        r=abs(q)-.044
        m.collar(satin,(45.79,y,z),axis,.556*r,.471*r,.18,28)
        if j in (1,6,7):
            m.collar(brass,(45.73,y,z),axis,.817*r,.741*r,.22,28)
            for k in range(6):
                a=tau*(k+.5)/6
                dy,dz=.651*r*cos(a),.651*r*sin(a)
                m.rod(black,(45.69,y+dy,z+dz),(45.87,y+dy,z+dz),.094*r,10)
        for k in range(8):
            a=tau*k/8
            dy,dz=.442*r*cos(a),.442*r*sin(a)
            m.rod(brass,(46.11,y+dy,z+dz),(46.41,y+dy,z+dz),.062*r,7)
    # Due mollette sulla chiusura del pressore, con scanalature sul
    # chiavistello e sedi ribassate ai lati della finestra luminosa.
    for d in (-1,1):
        m.box(iron,(48.92,-38.81,139+d*2.35),(3.91,.44,.28),.19,.11,2,side)
        m.rod(satin,(48.24,-30+d*2.91,135.95),(48.24,-30+d*2.91,142.05),.29,12)
        for dz in (-2.62,2.62):
            m.rod(brass,(48.24,-30+d*2.91,139+dz-.32),(48.24,-30+d*2.91,139+dz+.32),.47,14)
    for j in range(4):
        m.box(satin,(50.77,-27.98+.66*j,139),(.24,.98,.15),.103,0,2,side)

    # Anello di protezione del motore e ingrassatore del cuscinetto.
    m.collar(black,(38.02,31,130),axis,13.62,13,.63,48)
    m.collar(brass,(38.36,31,130),axis,13.52,13.18,.19,48)
    m.collar(iron,(41.04,31,130),axis,8.94,8.53,.39,48)
    m.tube(satin,[(42.16,31,130,1.59),(42.7,31,130,1.59),(42.94,31,130,1.27)],24)
    m.rod(brass,(42.89,31,130),(43.48,31,130),.93,6)
    m.rod(black,(43.39,31,130),(43.59,31,130),.58,16)
    for j in range(8):
        a=tau*j/8
        m.rod(iron,(35.01,31+14.76*cos(a),130+14.76*sin(a)),
              (36.67,31+14.76*cos(a),130+14.76*sin(a)),1.44,18)
        screw(m,(36.63,31+14.76*cos(a),130+14.76*sin(a)),axis,.83)
    for z in (123,129,135,141):
        m.tube(iron,[(x,60,z,r) for x,r in ((37.46,1.14),(38.34,1.37),(39.11,.96))],16)
        m.collar(satin,(38.31,60,z),axis,1.44,1.24,.39,18)


def fittings(m):
    # Sportelli del basamento. Le cerniere sono composte da due alette,
    # tre nocche, perno e viti. Una maniglia ribaltata copre la serratura.
    for sign in (-1,1):
        for z in (36.2,62.4):
            m.box(black,(sign*27.4,30.74,z),(7.12,11.44,2.4),1.52,.47,3,side)
            m.rod(satin,(sign*28.91,30.74,z-5.31),(sign*28.91,30.74,z+5.31),.83,16)
            for k in (-1,0,1):
                u=z+k*3.23
                m.rod(iron,(sign*28.91,30.74,u-1.42),(sign*28.91,30.74,u+1.42),1.24,18)
                m.rod(brass,(sign*28.91,30.74,u+1.39),(sign*28.91,30.74,u+1.62),1.16,18)
                y=28.64 if k==0 else 32.84
                m.box(iron,(sign*28.74,y,u),(3.36,2.84,.87),.6,.27,2,side)
                screw(m,(sign*29.12,y,u),(sign,0,0),.61)
        m.box(black,(sign*27.83,8,68.71),(19.68,6.12,1.14),2.72,.47,3,side)
        for y in (.63,15.37):
            m.rod(satin,(sign*28.26,y,68.71),(sign*30.88,y,68.71),1.9,18)
            m.rod(brass,(sign*30.31,y,68.71),(sign*31.49,y,68.71),1.72,18)
            screw(m,(sign*31.46,y,68.71),(sign,0,0),.77,iron)
        m.box(wood,(sign*30.24,8,68.71),(13.16,2.93,2.61),1.37,.96,4,side)
        m.box(iron,(sign*28.41,8,28.96),(29.36,1.19,1.54),.54,.41,3,side)

    # Telaio di ritegno del vetrino d'ispezione, con ghiera brunita
    # e quattro bulloni corti per accedere al gruppo otturatore.
    m.collar(black,(-37.48,-26,143),(1,0,0),8.83,7.53,.61,52)
    m.collar(brass,(-37.79,-26,143),(1,0,0),8.46,8.09,.21,52)
    for j in range(4):
        a=tau*(j+.5)/4
        screw(m,(-37.31,-26+9.23*cos(a),143+9.23*sin(a)),(-1,0,0),.51,iron)
    for z in (122.22,144.76):
        for dz in (0,5.75):
            m.collar(satin,(-34.69,-8.92,z+dz),(0,0,1),1.49,1.24,.43,18)

    # Due passacavi a soffietto sagomati sul tratto reale di uscita,
    # uno per la linea di controllo e uno per l'alimentazione.
    for i,x in enumerate((.39,11.94)):
        u=8.44 if i else -7.18
        path=[(u,56.72,66,1.31)]
        for j in range(6):
            y=57.56+.86*j
            z=66-.079*(y-57)
            r=1.69-.061*j
            path.extend([(u,y,z,r-.19),(u,y+.26,z-.021,r),(u,y+.55,z-.042,r)])
        path.append((u,62.81,65.53,1.18))
        m.tube(black,path,16)
        m.collar(satin,(u,57.47,66),(0,1,0),1.88,1.46,.57,20)
        for sign in (-1,1):
            for dz in (-3.81,3.81):
                screw(m,(u+sign*4.04,49.19,66+dz),(0,1,0),.56)

    # Sedi esagonali degli innesti e due molle di aggancio sui terminali.
    for x in (-16.66,-8.97,.39,11.94):
        for sign in (-1,1):
            screw(m,(x,76.16,118.88+sign*3.63),(0,1,0),.43)
    for x in (-16.66,-8.97):
        m.collar(brass,(x,77.78,118.88),(0,1,0),1.67,1.42,.27,22)


def build(name):
    m = Model()
    plinth(m)
    body(m)
    optics(m)
    ventilation(m)
    transport(m)
    film(m)
    console(m)
    service(m)
    intermittent(m)
    detailing(m)
    locks(m)
    fittings(m)
    # Ingombri solidi distinti. I dischi delle bobine restano ai rispettivi asset.
    for center, size in [
        ((0,7,6),(78,100,12)), ((0,8,48),(54,74,73)),
        ((0,6,92),(64,78,16)), ((0,8,102),(63,112,7)),
        ((-1,12,134.5),(66,125,59)), ((-36,34,134),(12,51,46)),
        ((-2,72,134),(56,12,50)), ((10,-70.8,139),(29,41.54,29)),
        ((10,-67.4,119),(17,34,9)), ((40,-19,131),(17,48,68)),
        ((31.64,2,176),(10.1,21,41)), ((31.64,-4,76),(10.1,21,41))]:
        m.collision(center,size)
    return m.finish(name,180000)


if __name__ == "__main__":
    export_static(__file__,build)
