"""Alzata del tavolo di montaggio. X e Z sul fronte, profondità verso −Y."""
import sys
from pathlib import Path
from math import cos, sin, tau, pi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

oak, walnut, brass = "MI_Legno", "MI_Noce", "MI_Ottone"
iron, black, steel = "MI_Metallo", "MI_Tela", "MI_Alluminio"
teal, felt, ivory = "MI_Petrolio", "MI_Parete", "MI_Avorio"
opal, red, blue = "MI_Opale", "MI_InOnda", "MI_Smalto"
out = (0,-1,0)


def build(name):
    m = Model()

    def panel(mat,x,z,y,w,h,t,r=.8,b=.15):
        m.box(mat,(x,y,z),(w,h,t),r,b,3,(90,0,0))

    def pin(mat,x,z,y,r,t,n=16):
        m.rod(mat,(x,y,z),(x,y-t,z),r,n)

    def screw(x,z,y):
        pin(steel,x,z,y,.69,.32)
        pin(iron,x,z,y-.28,.32,.11,6)

    # Traversi solidali al telaio e appoggi disaccoppiati.
    panel(iron,0,187,36,344,154,6,5,.9)
    panel(walnut,0,187,32.6,340,150,3.8,4,.72)
    for x,w in ((-113,102),(0,119),(113,102)):
        panel(black,x,185,30.1,w,112,3.3,2.4,.51)
        panel(felt,x,185,28.5,w-2.6,109.4,1.88,2.2,.72)
        for dx in (-1,1):
            for dz in (-1,1):
                screw(x+dx*(w*.5-3.1),185+dz*51.84,27.7)
    for x in (-167,-60.72,60.72,167):
        panel(steel,x,186,27.6,1.38,112,1.33,.54,.31)
    for j in range(34):
        x=-161.7+9.8*j
        panel(oak if j%4 else walnut,x,252,29,7.99,18.79,4.7,.74,.33)
    for z in (136,214.65):
        panel(iron,0,z,26.8,329,5.32,2.11,1.24,.51)
        for d in (-1,1):
            panel(steel,0,z+2*d,25.38,327,.76,1.48,.29,.12)
        for k in range(-23,24):
            panel(black,k*6.79,z,25.69,4.32,1.12,.31,.52,.094)
    # Carter piegato con barra luminosa schermata.
    m.box(walnut,(0,19,239.82),(348,35,7.36),4.8,1.2,5)
    m.box(iron,(0,16,236.27),(343,30,3.47),3.7,.84,4)
    for x in (-114,0,114):
        m.box(steel,(x,8,234.71),(109,10,2.4),2.81,.61)
        m.box(opal,(x,8,233.72),(106,7.17,2.53),2.1,.72)
        for i in range(-6,7):
            m.box(iron,(x+i*7.63,8,233.7),(.43,8.35,3.18),.18,.08)
    panel(teal,0,225.18,26.3,324,13.3,4,2.74,.94)
    panel(iron,0,225.18,24,321,11.38,1.26,1.7,.41)
    for s in (-1,1):
        for x in (51,150):
            screw(s*x,225,23.41)
        panel(brass,s*57,225,23.24,.86,8.77,.57,.31,.14)
    # Supporti a forcella, anime forate e galletti con rondella elastica.
    # Il nastro esce tangente alla spira, si incurva e si torce lungo la
    # caduta. Ogni estremità è trattenuta dalla propria memoria di avvolgimento.
    for j,(x,r,mat) in enumerate(((-140,14.4,ivory),(-102,15.2,teal),(-73,8.6,walnut))):
        z=192+(0,-1.7,3.8)[j]
        center=14.85
        w=(5.4,4.1,3.65)[j]
        h=4.8 if j<2 else 3.15
        panel(iron,x,204,24.21,6.12,26,4.72,1.43,.68)
        panel(steel,x,212,21.43,7.53,7.21,2.13,1.61,.64)
        panel(iron,x,212,20.33,6.69,6.44,1.1,1.42,.38)
        screw(x,212,19.83)
        pin(iron,x,z,26.8,5.51,5.6,32)
        pin(steel,x,z,21.4,4.22,2.24,32)
        pin(steel,x,z,19.36,1.32,11.38,24)
        m.collar(black,(x,center,z),out,h+.54,h-.26,w+.47,56)
        m.collar(steel,(x,center,z),out,h-.21,h-.65,w+.57,56)
        m.collar(iron,(x,center,z),out,2.09,1.3,w+.66,32)
        for k in range(5):
            a=k*tau/5+.34*j
            p,q=1.69,h-.32
            m.rod(iron,(x+p*sin(a),center,z+p*cos(a)),
                  (x+q*sin(a),center,z+q*cos(a)),.52,10)
        m.collar(mat,(x,center,z),out,r,h+.45,w,80)
        # Traccia dei vari strati di avvolgimento, con bordi sfalsati.
        for k in range(6):
            rr=r-(.17,.54,1.17,1.59,2.52,3.88)[k]
            m.collar((oak,black,iron)[j],(x,center-w*.5,z),out,rr,rr-(.084 if k!=1 else .131),.08,56)
        pin(black,x,z,12.79,2.42,1.52,32)
        pin(steel,x,z,11.39,2.24,1.06,32)
        pin(brass,x,z,10.43,1.86,1.59,28)
        pin(iron,x,z,8.96,1.13,.91,18)
        pin(steel,x,z,8.28,.94,.66,6)
        screw(x,z,7.67)
        for k in range(16):
            a=k*tau/16
            pin(brass,x+1.83*cos(a),z+1.83*sin(a),10.18,.144,1.19,7)
        for s in (-1,1):
            m.tube(iron,[(x+1.1*s,9.33,z,.57),(x+2.86*s,9.07,z+.61*s,.63),
                         (x+3.46*s,8.79,z+.75*s,.87),(x+3.91*s,8.7,z+.77*s,.63)],12)
        length=(23.8,19.61,18.3)[j]
        side=-1 if j!=1 else 1
        def strip(t,u,v):
            angle=side*(.95+.13*j)*sin(2.14*t)
            along=side*(r-.06+1.1*t*t-4.19*t*t*t)
            return (x+along+u*sin(angle)+v*cos(angle),
                    center-3.82*t*t+u*cos(angle)-v*sin(angle),
                    z-length*t+1.19*t**5*u/w)
        m.loft(mat,[[strip(i/24,u*w,v) for u,v in
                     ((-.5,-.076),(.5,-.076),(.5,.076),(-.5,.076))] for i in range(25)])
        for k in range(2 if j==2 else 4):
            t=.23+k*.193
            for s in (-1,1):
                m.loft(iron,[[strip(t+dt,u*w,v) for u,v in
                            ((.378*s-.046,-.093),(.378*s+.046,-.093),
                             (.378*s+.046,.093),(.378*s-.046,.093))] for dt in (0,.032)],False)
    # Visore a parete. Scala dei grigi e tre tacche di registro sul vetro
    # diffusore, sotto la barra dei nastri. Il carter è fissato al pannello.
    for mat,w,h,y,d in ((walnut,89,20,25.89,4.6),(iron,87.9,18.86,23.54,2.4),
                         (steel,85,16.58,22.37,1.51),(black,84.2,15.87,21.59,1.4),
                         (ivory,78.44,12.58,20.86,1.1)):
        panel(mat,-113,155.5,y,w,h,d,2.1,.42)
    for i,mat in enumerate((black,iron,felt,steel,ivory,opal,brass,teal,blue)):
        x=-145+i*8
        panel(mat,x,155.5,20.22,7.91,8.48,.57,.17,.082)
        if i in (0,4,8):
            mark=black if i==4 else ivory
            m.collar(mark,(x,19.92,155.5),out,2.83,2.69,.2,32)
            for w,h in ((.17,6.99),(6.99,.17)):
                panel(mark,x,155.5,19.84,w,h,.14,.065,.037)
        for j in range(4):
            for s in (-1,1):
                panel(iron,x+(j-1.5)*2,155.5+5*s,20.24,.98,.69,.34,.19,.09)
    for x in (-153.33,-72.67):
        for z in (150.3,160.7):
            screw(x,z,20.93)
    # Ganci per gli attrezzi. Due staffe a ponte impegnano le asole del
    # traverso superiore. Ogni piolo entra nel suo occhiello fino alla battuta.
    def bracket(x, mounts):
        panel(iron,x,213.72,24.38,15.46,4.87,3.54,.92,.44)
        panel(steel,x,213.72,22.56,14.18,3.19,.89,.73,.31)
        for side in (-1,1):
            screw(x+side*5.58,213.72,22.18)
        for u,h in mounts:
            panel(iron,u,(h+213.52)/2,21.09,2.46,215.16-h,2.14,.91,.37)
            pin(steel,u,h,22.22,1.46,2.98,18)
            pin(iron,u,h,19.65,.81,8.48)
            pin(black,u,h,18.42,.97,6.51)
            m.tube(brass,[(u,d,h,r) for d,r in
                          ((11.76,1.15),(11.43,1.49),(10.75,1.49),(10.46,1.13))],20)
            pin(iron,u,h,10.48,.46,.17,6)

    def eye(slot,x,y,z,rx,rz,r,depth,shear=0):
        # Acciaio forgiato con profilo arrotondato e invito per le dita.
        profile=[(.82,.67),(.99,.31),(.99,-.34),(.76,-.83),
                 (.27,-1),(-.42,-.97),(-.88,-.68),(-1,-.28),
                 (-1,.32),(-.76,.81),(-.26,1),(.41,.94)]
        rings=[]
        for w,d in profile:
            ring=[]
            for j in range(40):
                a=tau*j/40
                v=(rz+r*w)*sin(a)
                ring.append((x+(rx+r*w)*cos(a)+shear*v,y+d*depth,z+v))
            rings.append(ring)
        m.loft(slot,rings,closed=True)

    def forging(slot,sections,smooth=True):
        # Sezioni dal basso verso l'alto, con facce piane e coste raccordate.
        rings=[]
        for x,y,z,w,d in sections:
            rings.append([(x+w*u,y+d*v,z) for u,v in
                         ((1,.54),(.87,.86),(.63,1),(-.63,1),(-.87,.86),(-1,.54),
                          (-1,-.54),(-.87,-.86),(-.63,-1),(.63,-1),(.87,-.86),(1,-.54))])
        m.loft(slot,rings,smooth)

    # Forbici da negativo. Due codoli sfalsati si incrociano sotto la vite.
    # Anulare e medio impegnano l'asola lunga, il pollice l'occhio tondo.
    x=-43.7
    bracket(x,[(x-4.77,208.45),(x+4.71,208.22)])
    for s in (-1,1):
        cx=x+4.61*s
        y=15.12+s*.46
        z,w,h,k=(204.75,3.41,5.86,-.052) if s<0 else (206.11,3.54,4.27,.063)
        eye(teal,cx,y,z,w,h,.99,1.08,k)
        eye(black,cx,y,z,w-.78,h-.78,.44,1.16,k)
        eye(brass,cx,y-1.01,z,w+.14,h+.14,.147,.13,k)
        base=z-h+.18
        forging(steel,[(x+s*u,y,t,a,d) for u,t,a,d in
                ((0,191.05,1.39,.38),(.26,192.54,1.66,.44),
                 (1.33,194.64,1.23,.46),(2.63,196.17,.92,.55),
                 (3.97,base-1.01,.98,.69),(4.36,base,1.21,.71))])
        forging(teal,[(x+s*u,y,t,a,d) for u,t,a,d in
                ((3.62,base-1.57,.96,.65),(4.16,base-.95,1.18,.85),
                 (4.38,base-.13,1.36,.91))])
        # Le lame hanno una faccia di contatto, un dorso e un ampio
        # bisello rettificato. Il filo converge gradualmente fino alla punta.
        rings=[]
        for t,offset,width,k in ((174.4,1.49,.14,.29),(175.02,1.55,.29,.45),
                                  (178.17,1.48,.65,.65),(184,1.21,.99,.84),
                                  (188.69,.75,1.28,1),(190.86,.22,1.52,1),
                                  (192.39,.01,1.59,1),(193.19,.04,1.34,.94)):
            rings.append([(x+s*(u*width-offset),y+s*v*k,t) for u,v in
                          ((1,-.37),(.98,-.21),(.37,.39),(.19,.42),
                           (-.83,.42),(-1,.16),(-1,-.21),(-.81,-.38))])
        start=len(m.faces)
        m.loft(steel,rings,False)
        for row in range(len(rings)-1):
            m.surface[start+row*8+5]=iron,False
    pin(iron,x,192.21,16.56,2.14,2.86,28)
    pin(brass,x,192.21,13.83,1.74,.61,28)
    pin(steel,x,192.21,13.29,1.08,.46,24)
    panel(black,x,192.21,12.79,1.41,.29,.17,.13,.06)
    pin(iron,x-2.46,196.52,15.06,.53,.98)
    m.rod(black,(x-1.93,14.67,196.52),(x-.76,14.67,196.52),.47,12)

    # Pinza per le tacche di sincronismo. Due impugnature a forcella,
    # ganasce corte, matrice inferiore e punzone riportato di acciaio.
    x=43.44
    bracket(x,[(x-5.73,208.31),(x+5.73,208.31)])
    for s in (-1,1):
        y=15.29+s*.79
        eye(iron,x+5.73*s,y,207.46,2.49,2.64,.85,1.13)
        forging(iron,[(x+s*u,y,z,w,h) for u,z,w,h in
                 ((0,186.31,1.66,.68),(.3,188.78,1.92,.74),
                  (2.43,191.84,1.49,.75),(4.31,196.48,1.14,.76),
                  (5.71,201.1,1.32,.82),(5.73,205.47,1.48,.95))])
        forging(teal if s>0 else black,[(x+s*u,y,z,w,h) for u,z,w,h in
                 ((3.61,194.11,1.42,.82),(3.86,194.84,1.78,1.18),
                  (4.52,196.34,2.06,1.28),(5.48,200.16,1.96,1.35),
                  (5.94,203.11,1.79,1.26),(5.8,204.71,1.48,1.14),
                  (5.73,205.07,1.19,1.04))])
        for j in range(4):
            t=197.19+1.32*j
            cx=x+s*(4.81+.28*j)
            m.rod(iron,(cx-1.23,y-1.27,t-.18*s),(cx+1.23,y-1.27,t+.18*s),.16,8)
    # Molla di richiamo su due perni fra i manici.
    for s in (-1,1):
        pin(brass,x+4.83*s,197.67,16.14,.68,3.75)
    m.tube(steel,[(x-4.84+9.68*t,13.16+.63*sin(a),197.67+.63*cos(a),.156)
                  for i in range(97) for a,t in [(i*tau/8,i/96)]],7)
    forging(steel,[(x+dx,15.94,h,w,d) for dx,h,w,d in
                  ((-2.77,175.23,1.53,1.21),(-3.31,176.33,1.44,1.24),
                   (-3.82,180.35,1.33,1.16),(-3.28,183.17,1.61,1.14),
                   (-1.71,185.87,2.11,.79),(0,188.64,2.13,.77))],False)
    forging(steel,[(x+dx,14.43,h,w,d) for dx,h,w,d in
                  ((1.41,181.16,1.43,1.17),(1.98,182.61,1.61,1.1),
                   (1.68,184.41,1.65,.94),(0,187.33,2.37,.78),
                   (0,189.04,1.83,.72))],False)
    panel(iron,x-.12,175.81,15.23,8.05,2.28,3.82,.81,.39)
    m.box(brass,(x+1.3,15.11,177.08),(4.92,3.23,.93),.67,.28,3)
    m.collar(black,(x+1.3,15.11,177.56),(0,0,1),1.31,.86,.27,20)
    m.rod(steel,(x+1.3,15.11,178.32),(x+1.3,15.11,182.04),.77,20)
    m.rod(iron,(x+1.3,15.11,180.26),(x+1.3,15.11,181.74),1.19,8)
    pin(iron,x,188.18,16.96,2.84,3.82,32)
    pin(brass,x,188.18,13.21,2.29,.81,28)
    pin(steel,x,188.18,12.49,1.53,.61,6)
    pin(iron,x,188.18,11.98,.72,.26,6)
    screw(x-2.87,175.83,13.39)
    # Rastrelliera dei punzoni. La spina di noce è avvitata al feltro.
    # Fra le due traverse le sedi sono aperte per tutta la loro altezza.
    panel(walnut,0,180.14,25.39,56.84,12.41,4.87,2.34,.74)
    panel(iron,0,180.12,23.18,54.86,8.94,1.81,1.26,.61)
    panel(oak,0,180.12,14.61,56.47,9.43,3.54,1.87,.74)
    panel(iron,0,180.12,12.92,53.42,6.11,1.14,1.52,.41)
    for j in range(8):
        x=(j-3.5)*7.57
        panel(walnut,x,180.16,19.37,2.47,8.11,6.89,.83,.43)
        screw(x,180.18,12.39)
    for x in (-26.84,26.84):
        for z in (175.42,184.87):
            screw(x,z,23.04)
    for j in range(7):
        x=(j-3)*7.57
        y=19.3
        # Boccola munita di battuta. Il collarino di ciascun manico
        # scarica il peso sul bordo superiore, non sulla punta di lavoro.
        m.collar(iron,(x,y,180.21),(0,0,1),3.12,1.42,7.37,20)
        m.collar(brass,(x,y,184.33),(0,0,1),2.71,1.41,1.27,20)
        m.collar(steel,(x,y,176.27),(0,0,1),2.48,1.51,.97,20)
        # La fascia centrale porta il fermo elastico delle sedi.
        panel(brass,x,180.12,12.24,4.87,4.31,.76,1.62,.31)
        panel(walnut,x,180.12,11.86,4.12,3.61,.71,1.41,.26)
        pin(steel,x,180.12,11.59,.77,.34,12)
        pin(iron,x,180.12,11.28,.34,.12,6)

        # Manici in faggio, bachelite e acciaio. Ciascun profilo ha una
        # diversa impugnatura e una sua ghiera di serraggio sul codolo.
        length=(14.82,11.09,16.91,13.43,11.86,15.46,12.77)[j]
        end=186.27+length
        grip=(oak,black,teal,walnut,steel,oak,teal)[j]
        pin_radius=(.84,.77,.94,1.21,.69,.97,.88)[j]
        tip=(171.76,171.81,172.64,173.92,170.64,172.42,171.44)[j]
        m.rod(steel,(x,y,tip),(x,y,186.94),pin_radius,16)
        m.tube(brass,[(x,y,h,r) for h,r in
                      ((184.76,1.24),(184.94,1.89),(185.76,1.93),(186.24,1.64),(186.86,1.63))],18)
        if j in (0,5):
            path=[(0,1.64),(.08,1.98),(.23,1.73),(.32,1.61),(.71,2.56),
                  (.86,2.61),(.94,2.38),(1,1.56)]
        elif j in (2,6):
            path=[(0,1.75),(.05,2.63),(.12,2.61),(.21,1.97),(.53,2.06),
                  (.76,2.54),(.92,2.48),(1,1.68)]
        elif j==4:
            path=[(0,1.48),(.13,1.48),(.18,1.91),(.79,1.91),(.84,1.46),
                  (.91,1.46),(.94,2.25),(1,2.25)]
        else:
            path=[(0,1.63),(.16,2.06),(.33,2.42),(.76,2.56),(.88,2.27),
                  (.96,1.76),(1,.81)]
        m.tube(grip,[(x,y,186.15+t*length,r) for t,r in path],22)
        if j in (2,6):
            for i in range(10):
                a=tau*i/10
                m.tube(black,[(x+r*cos(a),y+r*sin(a),186.15+t*length,.16)
                              for t,r in ((.27,1.97),(.53,2.06),(.76,2.54),(.86,2.49))],6)
        if j in (0,5):
            for dz in (2.49,3.24):
                m.collar(walnut,(x,y,186.15+dz),(0,0,1),1.96,1.64,.31,18)
        if j in (1,4):
            for k in range(4):
                z=188.56+k*1.67
                r=2.57 if j==1 else 1.99
                m.collar(iron,(x,y,z),(0,0,1),r,r-.48,.47,18)
        if j in (2,4,6):
            m.rod(iron,(x,y,end-.39),(x,y,end+.31),1.71 if j!=4 else 2.26,20)
            m.rod(steel,(x,y,end+.19),(x,y,end+.58),1.28 if j!=4 else 2.04,18)

        if j==0:
            # Lisciatoio di giunta con rotella folle tra le due spalle.
            for s in (-1,1):
                m.rod(iron,(x,y,tip+.63),(x+s*1.32,y,tip-1.68),.58,12)
                m.rod(steel,(x+s*1.32,y,tip-1.68),(x+s*1.32,y,tip-3.21),.55,12)
            m.rod(brass,(x-2.11,y,tip-3.21),(x+2.11,y,tip-3.21),.57,12)
            m.rod(black,(x-.96,y,tip-3.21),(x+.96,y,tip-3.21),1.61,20)
        elif j==3:
            # Pennello morbido, con ghiera ovale e ciuffi svasati.
            m.tube(brass,[(x,y,h,r) for h,r in
                   ((tip-1.28,2.29),(tip-.46,2.32),(tip+.31,1.61),(tip+.96,1.44))],20)
            m.tube(walnut,[(x,y,tip-1.05,1.79),(x,y,tip-5.73,2.01)],20)
            for i in range(16):
                a=tau*i/16
                m.tube(oak if i%3 else walnut,
                       [(x+r*cos(a),y+r*sin(a),h,w) for r,h,w in
                        ((1.79,tip-1.02,.37),(1.99,tip-3.61,.47),
                         (2.27,tip-6.89+.44*cos(3*a),.46))],7)
        elif j in (1,5):
            # Spatola per l'emulsione e raschietto a bisello largo.
            half=1.36 if j==1 else 2.19
            forging(steel,[(x,y,tip-4.61,half,.14),(x,y,tip-4.07,half,.36),
                           (x,y,tip-1.46,half*.89,.41),
                           (x,y,tip+.43,pin_radius,.61)],False)
        else:
            # Due punzoni cilindrici e un tracciatore a punta fine.
            width=(.19 if j==4 else .48 if j==6 else .64)
            m.tube(iron,[(x,y,tip+d,r) for d,r in
                  ((-3.75,width),(-2.31,width),(-.39,pin_radius),(1.1,pin_radius+.15))],14)
            if j!=4:
                m.collar(steel,(x,y,tip-3.41),(0,0,1),width+.13,width-.12,.92,14)
    # Schede di lavorazione infilate sotto due clip a molla, con battute
    # per il metraggio e linguette colorate per riconoscere le copie.
    for j,x in enumerate((89,134)):
        panel(oak,x,186,25,40.5,53.7,2.6,2.43,.57)
        for i in range(3):
            panel(ivory,x+.4*i,185+.42*i,23.34-.28*i,36,46,.31,.48,.073)
        panel(blue if j else teal,x+.8,204.4,22.57,34.21,6.7,.24,.52,.081)
        for i in range(7):
            z=199-i*4.77
            panel(iron,x+.8,z,22.56,32,.16,.17,.05,.028)
            if i<6:
                panel(teal if i!=2 else walnut,x-14,z-2.11,22.52,1.34,1.24,.19,.16,.047)
                # La descrizione e la sigla di ciascuna riga sono testo in gioco.
                panel(iron,x+13.8,z-2.37,22.53,1.93,1.91,.25,.28,.078)
                panel(ivory,x+13.8,z-2.37,22.41,1.48,1.51,.19,.26,.074)
                if i<5-j:
                    m.rod(teal,(x+13.14,22.31,z-2.35),(x+13.64,22.31,z-2.99),.15,8)
                    m.rod(teal,(x+13.64,22.31,z-2.99),(x+14.76,22.31,z-1.44),.15,8)
        for dx in (4,11):
            panel(iron,x+dx,184.69,22.55,.14,28.5,.18,.052,.03)
        # La luce dell'occhiello passa intorno al perno della guida.
        pin(iron,x,214.65,26,1.17,2.52,24)
        m.collar(steel,(x,23.04,214.65),out,2.03,1.29,1.01,32)
        pin(brass,x,214.65,23.5,.85,1.46,24)
        screw(x,214.65,22.07)
        panel(steel,x,211.86,23.17,16.9,2.81,1.12,.7,.21)
        panel(iron,x,209.82,22.11,15.72,1.22,1.35,.49,.21)
        panel(steel,x,209.13,22.02,16.04,.61,1.52,.25,.1)
        m.rod(iron,(x-8.5,20.23,211.48),(x+8.5,20.23,211.48),.43,16)
        # Le due molle sono avvolte in senso opposto e spingono la ganascia.
        for s in (-1,1):
            cx=x+s*7.68
            panel(steel,cx,211.53,21.54,1.05,2.24,2.95,.49,.17)
            m.rod(brass,(cx+s*.44,20.23,211.48),(cx+s*1.04,20.23,211.48),.68,16)
            start=x+s*3.71
            coil=[(start,22.83,212.19,.18)]
            for k in range(64):
                a=k*tau/14
                coil.append((start+s*.41*k/14,20.23-.73*sin(a),211.48+.73*cos(a),.18))
            coil.extend([(x+s*5.81,21.18,210.61,.18),(x+s*6.41,21.93,209.96,.18)])
            m.tube(steel,coil,8)
            m.tube(iron,[(x+2.56*s,y,z,.41) for y,z in
                         ((21.58,209.71),(20.13,210.77),(19.69,211.55),(18.53,213.05))],10)
            # Rivetti sulla piastra. Un indice in tela avvolge il bordo dei fogli.
            screw(x+s*6.44,212.28,22.65)
        panel(steel,x,213.28,18.48,7.44,1.96,1.49,.73,.32)
        for z in (212.91,213.47):
            panel(iron,x,z,17.74,5.75,.22,.21,.093,.05)
        for k in range(3):
            z=195.21-8.65*k-3.18*j
            panel((teal,walnut,blue)[(k+j)%3],x+18.74,z,22.61,3.54,4.87,.42,.49,.15)
            for l in range(k+1):
                panel(ivory,x+19.36,z+.77*(l-.5*k),22.39,1.18,.31,.16,.12,.065)
    m.collision((0,35,188),(339,3,146))
    return m.finish(name,150000)


if __name__ == "__main__":
    export_static(__file__,build)
