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
    baffles=[]

    def bounds(vertices):
        return tuple((min(axis),max(axis)) for axis in zip(*vertices))

    def check_gap(label,start):
        # Distanza conservativa in cm fra i volumi delle singole doghe e
        # ogni faccia della posa, comprese curve, ghiere e staffe.
        gap=float("inf")
        for face in m.faces[start:]:
            (x0,x1),(y0,y1),(z0,z1)=bounds(m.vertices[i] for i in face)
            for (a,b),(c,d),(e,f) in baffles:
                if b+gap<x0 or x1+gap<a:
                    continue
                gap=min(gap,max(a-x1,x0-b,c-y1,y0-d,e-z1,z0-f,0))
        if gap<1.3:
            raise ValueError(f"{label} troppo vicino alle doghe ({gap:.3f} cm)")
        print(f"{label} | gioco minimo garantito rispetto alle doghe {gap:.3f} cm")

    # Foratura in due zone delimitate dai binari neri di servizio.
    for i in range(5):
        x=-240+120*i
        for j in range(6):
            y=(j-2.5)*116
            # Coprifilo e materassino fonoassorbente, montati in una sede
            # arretrata sui bordi. Quattro piastrine ruotano per lo sgancio.
            m.box(iron,(x,y,315.44),(119.42,115.39,6.62),1.3,.55)
            m.box(black,(x,y,312.38),(114.86,110.85,1.11),3.12,.34,3)
            m.box(grey if (i+j)%3 else teal,(x,y,311.85),(112.67,108.66,1.23),2.83,.56,4)
            for dx in (-1,1):
                for dy in (-1,1):
                    u,v=x+dx*51,y+dy*50
                    m.box(iron,(u,v,311.18),(6.81,2.51,.64),1.18,0,2,(0,0,dx*dy*45))
                    m.rod(silver,(u,v,311.01),(u,v,310.58),.68,8)
                    m.rod(black,(u,v,310.63),(u,v,310.49),.34,6)
            # Giunti in ombra e profilo a T sotto il pannello.
            m.box(black,(x,y-57.41,311.02),(119.42,2.09,1.31),.46)
            m.box(iron,(x,y-57.42,310.25),(118.97,.91,.62),.33)
            if i in (1,3) and j not in (1,4):
                # Setti a intradosso variabile. Il bordo del frassino visibile
                # di taglio segue il profilo e si arresta nei due pettini.
                # Due campi più corti lasciano una fuga continua intorno
                # al collettore, anche sul lato nascosto dal suo carter.
                near_hood=i==1 and j in (2,3)
                mid=y*1.31 if near_hood else y
                half=32.72 if near_hood else 50.7
                for d in (2.7-half,half-2.7):
                    first=len(m.vertices)
                    m.box(iron,(x,mid+d,309.2),(105,5.12,4.7),1.71,.78,3)
                    baffles.append(bounds(m.vertices[first:]))
                for k in range(-5,6):
                    cx=x+k*9.41
                    drop=5.32+3.71*cos(k*.68+j*.37)
                    first=len(m.vertices)
                    for mat,s in ((walnut if k%2 else oak,0),(iron,1)):
                        rings=[]
                        for p in range(-5,6):
                            z=304.4-drop*cos(p*pi/10)**2
                            upper,lower=(310,z) if not s else (z+.37,z-.64)
                            w=1.42 if not s else 1.53
                            rings.append([(cx+d,mid+half*p/5,h) for d,h in
                                          ((-w,upper),(w,upper),(w,lower),(-w,lower))])
                        m.loft(mat,rings,False)
                    baffles.append(bounds(m.vertices[first:]))
            if i in (0,4) and j in (1,4):
                m.box(iron,(x,y,310.5),(82,75,3.8),4,1.35)
                m.box(silver,(x,y,308.7),(80,73,1.21),3.45,.42)
                m.box(black,(x,y,308.38),(74,66,2.1),2,.5)
                for k in range(-9,10):
                    m.box(silver,(x,y+k*3.24,307.03),(69,2.52,1),.47,.24,2,(28,0,0))
                for side in (-1,1):
                    m.box(iron,(x+side*13.4,y,306.2),(1.6,64.7,1.45),.59,.23,2)
                    for dy in (-30,0,30):
                        u,v=x+side*38.38,y+dy
                        m.rod(iron,(u,v,308.3),(u,v,307.79),1.06,12)
                        m.rod(silver,(u,v,307.88),(u,v,307.56),.62,6)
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
    # Sospensioni parallele. I due rettangoli di luce di VoxBooth sono
    # a otto centimetri dall'asse del corpo, appena sotto alle lamelle.
    def hanger(x,y,h):
        # La fune entra in un bloccacavo con bussola di regolazione e
        # mezzodado esagonale. Il serraggio avviene sulla slitta dell'estruso.
        def turn(slot,z,path,n=20):
            m.tube(slot,[(x,y,z+d,r) for d,r in path],n)
        turn(iron,308,[(-5.41,1.14),(-5.12,1.66),(-4.75,1.83),
                       (-2.21,1.83),(-1.83,2.77),(-1.37,3.38),(.42,3.38)],24)
        turn(silver,308,[(-6.43,.63),(-6.02,1.29),(-5.06,1.29)],16)
        m.collar(black,(x,y,304.49),(0,0,1),2.02,1.72,1.34,20)
        m.collar(brass,(x,y,305.24),(0,0,1),2.08,1.78,.29,20)
        for side in (-1,1):
            u=x+side*2.65
            m.rod(silver,(u,y,306.44),(u,y,305.94),.47,12)
            m.rod(black,(u,y,306.03),(u,y,305.85),.23,6)
        m.rod(silver,(x,y,301.73),(x,y,h+10.3),.273,10)
        m.box(black,(x,y,h+4.62),(13.23,8.24,1.01),.91,.37)
        m.box(teal,(x,y,h+5.23),(12.48,7.77,1.64),1.25,.43,3)
        for side in (-1,1):
            u=x+side*4.4
            m.rod(silver,(u,y,h+5.88),(u,y,h+6.46),.84,12)
            m.rod(black,(u,y,h+6.39),(u,y,h+6.56),.43,6)
        turn(iron,h,[(5.92,2.85),(6.25,2.85),(6.6,2.53),(6.85,1.78),
                     (8.82,1.78),(9.05,1.54)])
        m.tube(brass,[(x,y,h+dz,r) for dz,r in ((6.72,2.01),(6.97,2.21),
                                                (7.94,2.21),(8.11,1.89))],6,smooth=False)
        turn(silver,h,[(8.94,1.36),(9.59,1.36),(9.82,1.15),
                       (9.94,.83),(10.75,.83),(11.04,.54)],16)
        m.collar(black,(x,y,h+10.18),(0,0,1),.98,.74,.36,16)

    def power(y,h):
        start=len(m.faces)
        # Passacavi in gomma a entrambe le estremità. I tratti verticali
        # del cavo sono tangenti ai raccordi anche sulla sospensione corta.
        for x,z,d in ((-140,308,-1),(-124,h+4.36,1)):
            def gland(slot,path):
                m.tube(slot,[(x,y,z+d*t,r) for t,r in path],16)
            gland(iron,[(-.43,2.93),(.8,2.93),(1.32,2.36),(1.46,2.03)])
            m.tube(silver,[(x,y,z+d*t,2.1) for t in (1.34,2.61)],6,smooth=False)
            gland(black,[(2.42,1.79),(3.1,1.74),(3.64,1.34),(5.27,.91),(5.88,.84)])
            for j in range(3):
                m.collar(iron,(x,y,z+d*(3.46+.61*j)),(0,0,1),
                         1.53-.15*j,1.14-.14*j,.22,14)
        def cable(t):
            t2 = t*t*(3-2*t)
            bow = 16*t*t*(1-t)*(1-t)
            return (-140+16*t2, y+5.68*bow, 303+(h+9.32-303)*t,.69)
        m.tube(black,[cable(i/22) for i in range(23)],12)
        check_gap("Alimentazione sospensione",start)

    def worklight(y,h):
        center = -62
        # Due guide distinte. La slitta a soffitto si arresta prima del
        # binario dei faretti. I pendini si possono spostare nel canale.
        m.box(iron,(center,y,310),(214.25,8.35,4.2),2.91,.91,4)
        m.box(black,(center,y,308.12),(210.3,4.93,1.09),1.12,.47,3)
        for side in (-1,1):
            m.box(silver,(center,y+side*2.31,307.79),(207.3,.67,1.16),.31,.17)
            hanger(center+side*102,y,h)
        power(y,h)

        def extrude(section,half=143.28,reverse=False):
            # Sezione nel piano YZ, positiva vista da +X. I tratti piani
            # dell'estruso restano indipendenti dai raccordi lucidati.
            start = len(m.faces)
            sign = -1 if reverse else 1
            m.loft(iron,[[(center+dx*sign,y+u*sign,h+z) for u,z,_ in section]
                         for dx in (-half,half)])
            for i,(u,z,mat) in enumerate(section):
                v,w,_ = section[(i+1)%len(section)]
                m.surface[start+i] = mat,abs(v-u)<2.7 and abs(w-z)<2.7

        # Scocca con il fondo del canale elettrico, due sottosquadri
        # orizzontali e incastri laterali per i riflettori ad ala.
        half = [(0,-3.91,iron),(6.58,-3.91,iron),(7.63,-3.57,teal),
                (8.54,-2.61,teal),(9.14,-1.23,teal),(9.22,-.92,teal),
                (9.11,-.72,black),(8.57,-.66,black),(8.41,-.43,black),
                (8.41,1.43,black),(8.57,1.62,black),(9.04,1.69,teal),
                (9.18,1.87,teal),(9.13,2.41,teal),(8.73,3.29,teal),
                (7.97,3.87,teal),(6.66,4.19,teal),(4.78,4.26,teal),
                (4.39,4.54,iron),(3.85,4.54,iron),(3.55,4.31,iron)]
        shell = half+[(-u,z,half[j-1][2]) for j,(u,z,_) in
                      reversed(list(enumerate(half))) if j]
        extrude(shell[1:])
        for side in (-1,1):
            # Le ali hanno una faccia concava satinata sopra il frangiluce
            # e un risvolto arrotondato che protegge il bordo del diffusore.
            extrude([(5.71,-4.78,silver),(6.12,-5.58,silver),(6.68,-6.27,silver),
                     (7.38,-6.83,silver),(8.29,-7.26,iron),(8.84,-7.28,iron),
                     (9.11,-7.11,iron),(9.23,-6.7,teal),(9.09,-5.97,teal),
                     (8.56,-4.37,teal),(8.34,-3.49,black),(8.26,-2.81,black),
                     (7.46,-2.84,iron),(5.71,-3.59,silver)],reverse=side<0)
            # Piastrine di raffreddamento fra i due labbri della scocca.
            for j in range(-9,10):
                u = center+j*14.89
                m.box(grey,(u,y+side*8.46,h+.51),(13.47,.38,1.54),.18,0,1)
                for k in (-1,1):
                    m.box(iron,(u,y+side*8.79,h+.51+.39*k),(12.76,.66,.42),.19,.11,1)
            # Le due metà dell'opale si chiudono contro la costola centrale.
            # Il punto più basso del vetro è a h-6.365 come sull'apparecchio
            # originario. Il fondo incassato resta a h-3.635.
            extrude([(.38,-5.11,light),(.57,-5.68,light),(1.04,-6.05,light),
                     (2.13,-6.29,light),(3.22,-6.365,light),(4.45,-6.27,light),
                     (5.27,-5.99,light),(5.68,-5.53,light),(5.84,-4.82,light),
                     (5.84,-3.635,light),(.38,-3.635,light)],143.09,side<0)
        extrude([(-.42,-3.71,black),(-.42,-6.35,iron),(-.29,-7.19,iron),
                 (-.14,-7.42,silver),(.14,-7.42,iron),(.29,-7.19,iron),
                 (.42,-6.35,black),(.42,-3.71,black)])

        # Griglia alveolare. Le lamelle hanno due facce inclinate e la
        # punta ripiegata. Una linguetta per lato entra nel profilo argentato.
        blade = [(-.76,.02),(.76,.02),(.57,-.23),(.33,-.57),(.21,-1.04),
                 (.13,-1.15),(-.13,-1.15),(-.21,-1.04),(-.33,-.57),(-.57,-.23)]
        for j in range(-15,16):
            u = center+j*9.24
            for side in (-1,1):
                rings = []
                for v,z in ((.33,-5.46),(1.16,-5.99),(2.96,-6.25),
                            (4.97,-6.18),(5.98,-5.88),(7.04,-6.21),(8.47,-6.29)):
                    rings.append([(u+side*dx,y+side*v,h+z+dz) for dx,dz in blade])
                start = len(m.faces)
                m.loft(iron,rings)
                for i in range(len(rings)-1):
                    for k in (1,2,3,7,8,9):
                        m.surface[start+i*len(blade)+k] = silver,True


        # La testata si sfila verso l'esterno. La guarnizione separa la
        # pressofusione dal corpo estruso. Quattro brugole stringono il
        # coperchio, il fissaggio inferiore blocca il telaio della griglia.
        flank = [(6.92,-7.27),(8.05,-7.23),(8.79,-6.91),(9.28,-6.19),
                 (9.4,-5.22),(9.4,1.64),(9.11,2.77),(8.39,3.69),
                 (7.51,4.21),(6.32,4.53)]
        for side in (-1,1):
            def cap(path,profile,slot):
                section = path+[(-v,z) for v,z in reversed(path)]
                rings = []
                for dx,sy,sz in profile:
                    rings.append([(center+dx*side,y+side*v*sy,h-1+(z+1)*sz)
                                  for v,z in section])
                m.loft(slot,rings)
            cap(flank,[(142.91,.956,.925),(143.21,1,1),(143.79,1,1)],black)
            cap(flank,[(143.57,.987,.984),(143.94,1.02,1.03),(146.78,1.02,1.03),
                       (147.42,.992,.995),(148.19,.92,.914),(148.58,.81,.76)],teal)
            cover = [(5.66,-5.34),(6.56,-4.95),(7.02,-4.05),(7.02,1.58),
                     (6.56,2.43),(5.66,2.84)]
            cap(cover,[(148.39,1.02,1.02),(148.71,1,1)],black)
            cap(cover,[(148.61,.94,.89),(148.89,.94,.89),(149,.89,.82)],iron)
            for s in (-1,1):
                for dh in (-3.46,1.09):
                    v = y+4.68*s
                    def bolt(d):
                        return center+d*side,v,h+dh
                    m.rod(silver,bolt(148.91),bolt(149.28),.69,12)
                    m.rod(black,bolt(149.18),bolt(149.36),.33,6)
            # Ferramenta visibile dal banco, con rondella prigioniera.
            u = center+145.35*side
            m.collar(black,(u,y,h-7.4),(0,0,1),1.31,.84,.34,20)
            m.tube(silver,[(u,y,h+z,r) for z,r in
                           ((-7.71,.78),(-7.59,1.02),(-7.27,1.02))],16)
            m.rod(iron,(u,y,h-7.65),(u,y,h-7.78),.41,6)

    for y,h in ((-161,279),(211,261)):
        worklight(y,h)
    # Plenum sopra la lanterna. Cassone comune con doppia piega sul bordo,
    # giunto in ombra e pannello di fondo arretrato rispetto agli imbocchi.
    def casing(w,d,r,z):
        points=[]
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(13):
                a=(i+j/12)*tau/4
                points.append((-60+sx*(w/2-r)+r*cos(a),sy*(d/2-r)+r*sin(a),z))
        return points

    sections=[(201,67,30,298.8,iron),(202.8,68.8,30.9,297.98,iron),
              (205,71,32,297.98,iron),(206.4,72.4,32.7,298.29,iron),
              (207.8,73.8,33.4,299.08,iron),(208,74,33.5,300.28,brass),
              (208,74,33.5,300.86,brass),(207.3,73.3,33.15,301.21,black),
              (206,72,32.5,301.21,black),(206,72,32.5,302.01,walnut),
              (210.2,76.2,34.6,302.52,walnut),(211,77,35,303.12,walnut),
              (211,77,35,306.04,walnut),(210,76,34.5,306.7,black),
              (209,75,34,306.87,black),(209,75,34,308.26,black),
              (213,77,35,308.26,black),(214,78,35.5,308.96,black),
              (214,78,35.5,311,black)]
    start=len(m.faces)
    m.loft(black,[casing(w,d,r,z) for w,d,r,z,_ in sections])
    check_gap("Collettore",start)
    for i,(*_,z,slot) in enumerate(sections[:-1]):
        for j in range(52):
            m.surface[start+i*52+j]=slot,z!=sections[i+1][3]

    # Flangia smontabile e cassa dell'ogiva. La normale si interrompe
    # sulle spalle piane e rimane continua sulle curve del labbro.
    def turned(x,y,profile,n=72,hollow=True):
        base=len(m.faces)
        m.loft(black,[[(x+r*cos(j*tau/n),y+r*sin(j*tau/n),z) for j in range(n)]
                      for r,z,_ in profile],closed=hollow)
        for i,(_,z,mat) in enumerate(profile if hollow else profile[:-1]):
            for j in range(n):
                m.surface[base+i*n+j]=mat,z!=profile[(i+1)%len(profile)][1]
        if not hollow:
            m.surface[-2]=profile[0][2],False

    def fastener(x,y,z):
        # Vite imperdibile, rondella isolante, testa smussata e cava esagonale.
        m.rod(black,(x,y,z+.17),(x,y,z-.18),1.02,16)
        from mathutils import Vector
        rings=[]
        for i,(r,h) in enumerate(((.79,.13),(.79,.36),(.64,.57),(.39,.57),
                                   (.32,.48),(.32,.33))):
            points=[(x+r*cos(a),y+r*sin(a),z-h) for a in (-j*tau/12 for j in range(12))]
            if i>=3:
                for j in range(1,12,2):
                    points[j]=tuple((a+b)*.5 for a,b in zip(points[j-1],points[(j+1)%12]))
            rings.append(points)
        base=len(m.faces)
        m.loft(silver,rings)
        for i in range(24,60):
            m.surface[base+i]=silver if i<36 else iron,False
        cap=m.faces.pop()
        m.surface.pop()
        c=len(m.vertices)
        m.vertices.append(Vector((x,y,z-.33)))
        for p,q in zip(cap,cap[1:]+cap[:1]):
            m.face((c,p,q),black)

    for x in (-125,-60,5):
        # Il risvolto della lamiera rientra nella gola cilindrica. Il profilo
        # rientrante all'esterno lascia in ombra la guarnizione del collettore.
        turned(x,0,[(30.98,295.46,iron),(31.38,295.72,iron),(31.53,296.18,iron),
                    (31.53,297.09,iron),(31.26,297.47,iron),(30.86,297.63,black),
                    (30.63,297.63,black),(30.63,299.02,black),(24.36,299.02,black),
                    (24.36,295.43,black),(24.53,293.02,iron),(24.82,291.23,iron),
                    (25.35,289.83,brass),(26.01,288.81,silver),(26.68,288.27,silver),
                    (27.27,288.08,silver),(27.81,288.13,silver),(28.18,288.38,silver),
                    (28.29,288.72,iron),(28.16,289.13,iron),(27.47,289.97,iron),
                    (27.01,291.04,iron),(26.93,292.14,brass),(26.93,292.83,iron),
                    (27.07,293.83,iron),(27.57,294.86,iron),(28.23,295.27,iron),
                    (28.81,295.46,silver)],96)
        for k in range(6):
            a=(k+.5)*tau/6
            fastener(x+29.91*cos(a),29.91*sin(a),295.46)

        # Palette a sezione alare. La corda cambia con il passo locale,
        # lo svergolamento porta il bordo d'uscita verso la camera di ripresa.
        # Lungo la linea media la freccia cresce fino alla gola dell'imbocco.
        airfoil=((-1,0),(-.94,-.52),(-.78,-.84),(-.47,-1),(-.06,-.95),
                 (.41,-.68),(.84,-.36),(1,.05),(.84,.34),(.41,.69),
                 (-.06,.92),(-.47,.96),(-.78,.76),(-.94,.39))
        for k in range(18):
            blade=[]
            for j in range(12):
                t=j/11
                radius=9.16+15.93*t
                axis=k*tau/18+.095*t+.445*t*t
                ring=[]
                for u,v in airfoil:
                    a=axis+u*(.138-.033*t)
                    z=291.98+.91*t+u*(2.08-.72*t)+(.62+.37*t)*(u*u-.5)
                    z+=v*(.34+.12*t)
                    ring.append((x+radius*cos(a),radius*sin(a),z))
                blade.append(ring)
            start=len(m.faces)
            m.loft(grey,blade)
            # Le testate seguono il cilindro. Si chiude ogni striscia di
            # spessore esplicitamente per evitare poligoni concavi fuori piano.
            root,tip=m.faces[-2:]
            del m.faces[-2:],m.surface[-2:]
            strips=[(0,1,13)]+[(i,i+1,13-i,14-i) for i in range(1,6)]+[(6,7,8)]
            for strip in strips:
                m.face([root[13-i] for i in reversed(strip)],grey)
                m.face([tip[i] for i in strip],grey)
            # Costa di attacco in alluminio ripiegato.
            for j in range(len(blade)-1):
                for i in (0,1,13):
                    m.surface[start+j*len(airfoil)+i]=silver,True

        # Naso raccordato e bussola d'ispezione in asse. La radice delle
        # pale si innesta nel tratto cilindrico dietro la battuta satinata.
        turned(x,0,[(1.48,284.66,iron),(1.48,284.24,iron),(1.74,284.03,brass),
                    (2.12,284.03,brass),(2.43,284.22,teal),(3.86,284.52,teal),
                    (5.37,285.03,teal),(6.63,285.74,teal),(7.67,286.59,teal),
                    (8.18,287.29,teal),(8.44,287.94,iron),(8.42,288.28,iron),
                    (8.76,288.28,silver),(9.08,288.41,silver),(9.37,288.75,silver),
                    (9.51,289.22,iron),(9.51,295.74,iron),(9.14,296.33,iron),
                    (7.53,296.53,black),(7.53,299.14,black)],64,False)
        fastener(x,0,284.66)
        # Traversi portanti del mozzo arretrati nel cassone.
        for k in range(3):
            a=k*tau/3+pi/6
            m.box(iron,(x+15.77*cos(a),15.77*sin(a),297.14),
                  (18.71,2.13,1.9),.91,.54,3,(0,0,k*120+30))

    # Quattro chiusure a ginocchiera piegano attorno al bordo del telaio.
    # Il perno passante trattiene la leva a filo fra le due orecchie.
    for x in (-92.5,-27.5):
        for sign in (-1,1):
            m.box(black,(x,sign*26.89,298.39),(12.48,12.41,1.33),2.42,.51,3)
            m.box(iron,(x,sign*26.89,297.78),(11.72,11.67,1.09),2.13,.37,3)
            for s in (-1,1):
                fastener(x+3.89*s,sign*24.16,297.28)
                m.box(iron,(x+3.84*s,sign*30.02,296.79),(1.72,4.14,2.77),.74,.44,2)
            m.rod(silver,(x-5.01,sign*30.28,296.41),(x+5.01,sign*30.28,296.41),.53,12)
            m.box(iron,(x,sign*26.91,296.32),(5.76,9.71,1.4),1.02,.52,3)
            m.box(brass,(x,sign*23.63,295.69),(4.95,1.19,.73),.52,.24,3)
            # Collare in acciaio piegato sul risvolto della cassa.
            for s in (-1,1):
                u=x+2.18*s
                m.tube(silver,[(u,sign*y,z,.36) for y,z in
                               ((30.26,296.49),(35.83,296.49),(37.01,296.81),
                                (37.75,297.61),(38.16,298.81),(38.16,303.41))],10)
            m.rod(iron,(x-3.17,sign*38.26,303.34),(x+3.17,sign*38.26,303.34),.68,16)
    # Passaggio in vista sotto i setti. Il fascio è più basso delle doghe
    # e finisce in una cassetta ispezionabile su due staffe a ponte.
    level=289.2
    for s in (-1,1):
        cy=69.6*s
        start=len(m.faces)
        for k,mat in enumerate((iron,silver,black,iron)):
            y=cy+(k-1.5)*3.47
            route=((-299,302),(-255,302),(-242,302),(-236,301.73),(-230,300.54),
                   (-209,level+2.17),(-202,level+.26),(-196,level),(128,level))
            m.tube(mat,[(x,y,z,1.37) for x,z in route],12)
            for x,z in ((-290,302),(-166,level),(-54,level),(59,level),(122,level)):
                m.rod(silver if k!=1 else iron,(x-2.27,y,z),(x+2.27,y,z),1.57,12)
                for side in (-1,1):
                    m.rod(iron,(x+side*1.41,y,z),(x+side*1.91,y,z),1.69,12)
            m.rod(brass if k==1 else iron,(123.48,y,level),(127.42,y,level),1.72,8)
        check_gap("Guaine e giunti",start)
        start=len(m.faces)
        # Gli attacchi passano nelle fughe delle doghe. Le quattro guaine
        # entrano nella stessa scatola e un cavo flessibile risale al binario.
        for x,z in ((-268,302),(-192,level),(-96.475,level),(-8,level),(96.475,level)):
            m.box(iron,(x,cy,z-1.96),(4.32,21.5,1.69),.76,.31)
            m.box(silver,(x,cy,z-2.84),(3.68,21.09,.61),.65,.18)
            for side in (-1,1):
                y=cy+side*8.92
                m.rod(iron,(x,y,311.85),(x,y,z-3.54),.93,10)
                m.rod(silver,(x,y,z+1.18),(x,y,z-1.72),1.25,10)
                m.rod(brass,(x,y,z-3.07),(x,y,z-3.97),1.2,6)
                m.rod(iron,(x,y,z-3.9),(x,y,z-4.1),.64,8)
        for dx in (-4.705,4.705):
            m.rod(iron,(138.82+dx,cy,311.85),(138.82+dx,cy,290),1.61,12)
        check_gap("Staffe e tiranti",start)
        start=len(m.faces)
        for mat,w,d,h,z,r in ((black,26,34,5.72,289.12,3.54),(teal,26.8,34.8,3.74,287.21,3.8),
                               (silver,25.7,33.7,.86,285.28,3.45),(iron,25.24,33.24,1.38,284.38,3.4),
                               (teal,21.72,29.72,.71,283.81,2.67)):
            m.box(mat,(138,cy,z),(w,d,h),r,min(.61,h*.32),4)
        for dx in (-9,9):
            for dy in (-13,13):
                m.rod(silver,(138+dx,cy+dy,283.78),(138+dx,cy+dy,283),.81,12)
                m.rod(iron,(138+dx,cy+dy,283.06),(138+dx,cy+dy,282.91),.38,6)
        for i in range(-4,5):
            m.box(black,(138,cy+i*2.39,283.4),(12.71,1.17,.43),.52)
            m.box(iron,(138,cy+i*2.39+.38,283.22),(12.66,.47,.34),.16)
        m.tube(black,[(x,cy,z,1.34) for x,z in
                     ((150,level),(155,level),(167,level+.17),(173,level+1.23),
                      (177.83,293.37),(180.45,297.35),(181,302.06))],12)
        m.rod(silver,(150,cy,level),(154,cy,level),2.06,8)
        m.rod(iron,(181,cy,305),(181,cy,300.38),2.33,16)
        check_gap("Scatole e raccordi al binario",start)
    m.collision((0,0,313),(595,689,6))
    return m.finish(name, 265000)

if __name__ == "__main__":
    export_static(__file__,build)
