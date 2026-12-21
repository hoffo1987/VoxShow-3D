"""Comandi del banco, ottica degli strumenti e sviluppo delle superfici. Quote in cm."""

from math import cos, degrees, radians, sin, tau

from regia import (
    AMBER, BLUE, COPPER, DARK, FINISHES, GAUGE, GOLD, PAPER, RED, RUBBER,
    STEEL, TEAL, WOOD, Rack
)

PANEL, REAR, PAD = "MI_Canali", "MI_Ingressi", "MI_PelleBanco"
COATS = {
    **FINISHES,
    PANEL: ((1.,1.,1.),.387,.21),
    REAR: ((1.,1.,1.),.44,.34),
    PAD: ((.36,.431,.55),.55,0.)
}
C,S = cos(radians(10)),sin(radians(10))


class Console(Rack):
    def complete(self,name,limit):
        obj = self.coat(name,COATS,limit)
        data = obj.data
        uv = data.uv_layers.active.data
        wood,front,back,dial,leather = [data.materials.find(t) for t in (WOOD,PANEL,REAR,GAUGE,PAD)]
        for face in data.polygons:
            slot = face.material_index
            if slot not in (wood,front,back,dial):
                for i in face.loop_indices:
                    uv[i].uv *= 6 if slot==leather else 4.65
                continue
            cx,cy,cz = face.center
            for i in face.loop_indices:
                x,y,z = data.vertices[data.loops[i].vertex_index].co
                # Il disegno nasce sul piano libero prima dell'inclinazione.
                local = y*C+(z-.8316)*S
                if slot==front:
                    u,v = .5+x/1.1,.5+local/.64
                elif slot==back:
                    u,v = .5-x/1.1,(z-.70)/.16
                elif slot==dial:
                    ox = .377 if cx<.4268 else .4766
                    u,v = .5+(x-ox)/.085,1-(333-(local-.2657)*12000)/1024
                elif abs(cx)<.43:
                    u,v = .5+x/1.06,.5+(z-.54+.76*(y-.19))/.53
                elif cz<.63:
                    u,v = z/.723,.5+(y-.05+.76*(abs(x)-.48))/.57
                else:
                    u,v = .5+local/.81,.5+(z-.76+.76*(abs(x)-.56))/.475
                if slot==wood and cx<-.43:
                    u,v = 1-u,1-v
                uv[i].uv = (u,v)
        self.map_looms(data,uv)
        return obj


def screw(m,x,y,z=.205,r=.235):
    m.tube(STEEL, [(x,y,h+z,r*k) for h,k in ((-.02,1),(.046,1),(.088,.77))], 12)
    m.rod(DARK,(x,y,z+.08),(x,y,z+.097),r*.48,6)


def fader_cap(m,x,y,cap):
    """Stessa scarpetta per i sedici fader fissi e i due cursori interattivi."""
    m.box(STEEL,(x,y,.408),(.25,1.3,.46),.08)
    m.box(RUBBER,(x,y,.691),(2.28,3.15,.5),.227,.113,3)
    # Sezioni nella direzione dello scorrimento. Il bordo sale alle due
    # estremità e si ripiega sotto la presa. L'incavo è continuo in mezzeria.
    rings = []
    for k in range(-10,11):
        t = k/10
        w = 1.103-.118*t**14
        h = 1.456+.504*t*t-.157*t**16
        b = .811+.092*t**16
        rings.append([(x+a,y+1.566*t,z) for a,z in (
            (-w+.09,b),(-w,b+.105),(-w,h-.113),(-w+.033,h-.038),(-w+.11,h),
            (w-.11,h),(w-.033,h-.038),(w,h-.113),(w,b+.105),(w-.09,b))])
    m.loft(cap,rings)
    m.box(RUBBER,(x,y,1.459),(2.06,.202,.036),.05)
    for sign in (-1,1):
        m.loft(RUBBER,[[(x+sign*u,y+sign*.17,1.45),(x+sign*u,y-sign*.17,1.45),
                        (x+sign*u,y,1.015)] for u in (.982,1.115)],False)
        for k in range(4):
            u = .484+.242*k
            m.box(RUBBER if cap==GOLD and k==2 else cap,
                  (x,y+sign*u,1.461+.205*u*u),(1.85,.115,.071),.048,.025,2,
                  (sign*degrees(.386*u),0,0))


def track(m,x):
    m.box(RUBBER,(x,-18.3,.234),(.606,21.3,.109),.281,.042,4)
    m.box(DARK,(x,-18.3,.278),(.239,20.86,.046),.11)
    for sign in (-1,1):
        m.box(DARK,(x+sign*.351,-18.3,.253),(.097,21.49,.136),.047,.031)
        screw(m,x,-18.3+sign*11.16,r=.136)


def knob(m,x,y,r,angle,cap):
    """Bague, jupe crantée, corps cannelé et disque rapporté avec index."""
    large = r>2
    n = 32 if large else 15
    h = 1.45 if large else 1.
    def lathe(slot,profile):
        m.tube(slot,[(x,y,.2+z*h,r*d) for z,d in profile],n*2)
    lathe(RUBBER,((-.035,1.146),(.078,1.146),(.127,1.067)))
    lathe(STEEL,((.121,1.043),(.181,1.043),(.251,.972)))
    lathe(DARK,((.204,1.016),(.396,1.016),(.487,.865)))
    sections = []
    for z,b,t in ((.394,.853,0),(.544,.926,1),(1.448,.831,1),(1.597,.782,0)):
        sections.append([(x+r*(b-t*(.064 if i%3==0 else 0))*cos(a),
                          y+r*(b-t*(.064 if i%3==0 else 0))*sin(a),.2+z*h)
                         for i in range(3*n) for a in [angle+tau*i/(3*n)]])
    m.loft(COPPER if r>2.5 else DARK,sections,False)
    lathe(cap,((1.546,.773),(1.659,.775),(1.742,.688),(1.761,.587)))
    if large:
        m.collar(GOLD if cap==COPPER else STEEL,(x,y,.2+1.744*h),(0,0,1),
                 .679*r,.642*r,.031,n*2)
        m.rod(cap,(x,y,.2+1.752*h),(x,y,.2+1.783*h),.541*r,48)
    dx,dy = sin(angle),cos(angle)
    rot = (0,0,-degrees(angle))
    m.box(PAPER if cap in (TEAL,COPPER) else RUBBER,
          (x+.41*r*dx,y+.41*r*dy,.2+1.775*h),(.112*r,.586*r,.071*h),.044,.022,2,rot)
    m.box(PAPER,(x+.925*r*dx,y+.925*r*dy,.2+.408*h),(.125*r,.201*r,.064*h),.031,rotation=rot)


def toggle(m,x,y,tint):
    m.box(RUBBER,(x,y,.324),(1.888,2.01,.316),.227,.08,2)
    m.box(DARK,(x,y,.433),(1.696,1.83,.194),.184,.054,2)
    m.box(tint,(x,y,.713),(1.478,1.615,.57),.158,.085,2)


def keys(m,x,i):
    mute = i in (0,9)
    toggle(m,x-1.08,-4.81,RED if mute else DARK)
    toggle(m,x+1.08,-4.81,AMBER if i in (1,2,6) else STEEL)
    for sign in (-1,1):
        m.box(DARK if mute else PAPER,(x-1.08,-4.81,1.001),(.145,1.11,.041),
              rotation=(0,0,sign*45))
        m.box(RUBBER,(x+1.08+sign*.38,-5.,1.001),(.235,.46,.046),.071,steps=1)
    m.tube(RUBBER,[(x+1.08+.43*cos(j*tau/16),-4.78+.45*sin(j*tau/16),1.008,.065)
                   for j in range(9)],6)


def strip(m,i):
    x = -50.2+i*5.25
    m.box(PANEL,(x,0,.05),(5.12,63.1,.31),.36,.089,3)
    for side in (-1,1):
        for y in (16.46,-6.68):
            screw(m,x+side*2.,y)
    # La targhetta è in rilievo rispetto al pannello, come il nastro da mixer.
    m.box(PANEL,(x,-30.3,.226),(4.62,1.494,.069),.087,.025,2,
          (0,0,(.72,-.34,.4,-.54)[i%4]))
    track(m,x)
    fraction = (.7,.52,.78,.41,.5,.64,.62,.59,.43,.38,.56,.34,.59,.73,.15,.12)[i]
    fader_cap(m,x,-27.725+fraction*18.85,(PAPER,STEEL,PAPER,GOLD)[i//4])
    keys(m,x,i)
    for k,tint in enumerate((TEAL,STEEL,GOLD,COPPER)):
        knob(m,x,-.72+k*4.96,1.15,sin(1.69*i+.86*k)*1.48,tint)
    m.box(STEEL,(x,24.14,.245),(2.856,13.43,.197),.375,.071,3)
    m.box(RUBBER,(x,24.14,.32),(2.647,13.276,.213),.333,.071,3)
    level = (11,6,8,10,4,7,8,9,4,8,5,6,8,9,2,1)[i]
    for j in range(12):
        tint = DARK if j>=level else BLUE if j<8 else AMBER if j<10 else RED
        m.box(tint,(x,18.61+j*1.01,.443),(1.96,.625,.119),.095,.043,2)


def needle(m,x,angle):
    y = 26.57
    # La scala a doppia lettura, incluso lo zero rosso, è quella del rack.
    for slot,w,h,z,thick,r in (
        (RUBBER,9.24,6.51,.492,.685,.61),(DARK,9.13,6.32,.81,.641,.53),
        (GOLD,8.64,5.84,1.085,.208,.42),(RUBBER,8.343,5.587,1.162,.166,.346),
        (GAUGE,8.182,5.394,1.232,.101,.268)):
        m.box(slot,(x,y,z),(w,h,thick),r,thick*.314,5)
    y0 = y-2.36/1.2
    m.rod(DARK,(x,y0,1.28),(x+4.365*sin(angle)/1.2,y0+4.365*cos(angle)/1.2,1.352),.047,8)
    m.rod(COPPER,(x+3.625*sin(angle)/1.2,y0+3.625*cos(angle)/1.2,1.34),
          (x+4.59*sin(angle)/1.2,y0+4.59*cos(angle)/1.2,1.354),.059,8)
    m.tube(DARK,[(x,y0,z,r) for z,r in ((1.24,.598),(1.39,.598),(1.45,.503))],24)
    m.rod(GOLD,(x,y0,1.42),(x,y0,1.51),.326,24)
    screw(m,x,y0,1.51,.19)


def rear_labels(m):
    # Da dietro, i numeri crescono verso sinistra. Il passo è quello degli XLR.
    def band(x,z,w,h=.67):
        m.box(REAR,(x,36.16,z),(w,h,.036),.062,steps=2,rotation=(90,0,0))
    for k in range(4):
        x = -50.2+5.25*(k*4+1.5)
        for z in (80.35,77.24,74.09,70.94):
            band(x,z,20.173)
        band(x,85.22,20.173,1.16)
    for x in (35,40.2):
        band(x,85.22,4.27,1.16)
    for x in (36.8,46.8):
        band(x,74.09,6,.75)
