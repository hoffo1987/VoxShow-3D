"""Portone del foyer. Fianchi e sopraluce fissi, origine al centro della soglia."""

import sys
from math import cos, pi, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from SM_VoxShow import lettering


WOOD, BRASS, BRONZE = "MI_Noce", "MI_Ottone", "MI_Metallo"
GLASS, INK = "MI_Opale", "MI_Schermo"
FRONT = (90, 0, 0)


# Il centro del barilotto si trova 61 mm dietro il piano mediano.
# All'angolo retto il bordo dell'anta e il telaio non si intersecano.
HINGE = 6.10
HALF = 102.18
STATIONS = (29.,111.,193.)
LIGHT = "MI_Miele"


def reverse(m, make):
    """Ripete una modanatura sull'altra faccia, conservando il verso dei triangoli."""
    start, face = len(m.vertices), len(m.faces)
    make()
    for v in m.vertices[start:]:
        v.y *= -1
    for i in range(face,len(m.faces)):
        m.faces[i] = tuple(reversed(m.faces[i]))


def arch_points(x,low,high,width,top,bottom,inset,y):
    # La stessa curva è usata per l'alloggiamento, le guarnizioni e il profilo.
    ring = []
    for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        r = top if sz>0 else bottom
        cz = high-top if sz>0 else low+bottom
        for j in range(13):
            a = (i+j/12)*pi/2
            ring.append((x+sx*(width/2-r)+(r-inset)*cos(a), y, cz+(r-inset)*sin(a)))
    return ring


def glazing(m, x, low, high, width, top, bottom, ribs, depth, through=False):
    """Vetro cannettato continuo e fermavetro a scalini. La lastra dell'anta
    attraversa il massello e si vede dai due lati attraverso una luce passante.
    """
    def trim():
        def rim(inset, relief):
            return arch_points(x,low,high,width,top,bottom,inset,-depth-relief)
        for mat, steps in (
            (INK, ((-1.06,-.12),(-1.06,.21),(-.74,.34),(1.54,.34),(1.54,-.12))),
            (BRASS, ((-.59,.29),(-.59,1.03),(-.34,1.28),(.16,1.28),
                     (.29,1.09),(1.39,.88),(1.84,.52),(1.84,.29))),
            (BRONZE, ((1.74,.34),(1.74,.57),(2.21,.38),(2.21,-1.69 if through else .15),
                      (1.35,-1.69 if through else .15),(1.35,.34))),
        ):
            m.loft(mat,[rim(*p) for p in steps],False,closed=True)
    trim()
    if through:
        reverse(m,trim)
    # Quella sul lato fisso è una luce cieca. Ogni canna condivide i vertici
    # con la seguente e segue la sagoma anche all'attacco degli archi.
    panes = []
    half = width/2-1.16
    for i in range(8*ribs+1):
        u = half*(2*i/(8*ribs)-1)
        wave = cos(tau*i/8)
        front, back = (-1.38+.19*wave,1.38-.19*wave) if through else (-depth-.59+.185*wave,-depth+.04)

        def sag(r):
            d = max(0, abs(u)-width/2+r)
            return r-sqrt(max(0.,(r-1.16)**2-d*d))

        a,b = low+sag(bottom), high-sag(top)
        panes.append([(x+u,front,a),(x+u,back,a),(x+u,back,b),(x+u,front,b)])
    start = len(m.faces)
    m.loft(GLASS,panes,False)
    for k in range(8*ribs):
        for j in (1,3):
            m.surface[start+4*k+j] = (GLASS,True)


def screw(m,x,y,z,angle,rad=.58):
    """Testa bombata con taglio da cacciavite."""
    m.tube(BRASS,[(x,y-t*rad,z,r*rad) for t,r in
                  ((-.11,.86),(.08,1.),(.22,.91),(.32,.68))],12)
    m.box(INK,(x,y-.33*rad,z),(rad*1.14,rad*.218,.048),rotation=(90,angle,0))


def fan(m,x,z,r,depth,n,full=True):
    """Rosone a ventaglio. La corona e i raggi sono tubolari di sezione costante."""
    def arc(radius,thickness,mat):
        rings=[]
        for j in range(49):
            a=pi*j/48
            rings.append([(x+(radius+thickness*cos(t))*cos(a),-depth+thickness*sin(t),
                           z+(radius+thickness*cos(t))*sin(a)) for t in (tau*k/8 for k in range(8))])
        m.loft(mat,rings)
    arc(r,.46,BRASS)
    arc(r*.33,.62,BRASS)
    for i in range(1,n):
        a=pi*i/n
        start = .335*r
        m.rod(BRASS,(x+start*cos(a),-depth,z+start*sin(a)),
              (x+r*cos(a),-depth,z+r*sin(a)),.36 if i%2 else .5,8)
    m.rod(BRASS,(x-r-.3,-depth,z),(x+r+.3,-depth,z),.73,12)
    if full:
        m.rod(BRONZE,(x,-depth+.61,z),(x,-depth-.67,z),6.36,40)
        m.collar(BRASS,(x,-depth-.46,z),(0,1,0),6.36,5.46,.86,48)
        sparkle(m,x,z,depth+.64,3.54,4.49)


def roller(m):
    # Tre cerniere con due boccole fisse e un perno continuo.
    for s in (-1,1):
        x=s*HALF
        for z in STATIONS:
            m.rod(BRONZE,(x,HINGE,z-8.75),(x,HINGE,z+8.75),.59,16)
            for k in (-1,1):
                m.rod(BRASS,(x,HINGE,z+4.38*k),(x,HINGE,z+8.23*k),1.32,24)
                m.rod(BRONZE,(x,HINGE,z+7.13*k),(x,HINGE,z+7.49*k),1.335,24)
                m.rod(BRASS,(x,HINGE,z+8.24*k),(x,HINGE,z+8.77*k),.98,20)
                m.box(BRONZE,(x+s*1.28,HINGE+.37,z+k*6.28),(2.79,1.12,3.47),.26,steps=2)
            # L'ala fissa entra nel risvolto della spalla in muratura.
            m.box(BRONZE,(x+s*1.91,HINGE+5.23,z),(.58,11.44,15.75),.19,steps=2)


def tambour(m, x, low, high, width, count, depth):
    """Canne in noce, fresate su un unico pannello con fughe scure."""
    pitch = width/count
    m.box(INK, (x, -depth, (low+high)/2), (width, .5, high-low))
    for k in range(count):
        cx = x+(k-(count-1)*.5)*pitch
        section = [(cx+.46*pitch*cos(a), -depth-.15+.94*sin(a))
                   for a in (pi+i*pi/6 for i in range(7))]
        m.loft(WOOD, [[(u, v, z) for u, v in section] for z in (low, high)])
    for z in (low, high):
        m.box(BRASS, (x, -depth-.61, z), (width+.24, 1.31, .84), .11, steps=1)


def sparkle(m, x, z, depth, width, height):
    """Bagliore a quattro punte in ottone stampato a rilievo."""
    shape = [(width*cos(t)**3, height*sin(t)**3) for t in (tau*i/20 for i in range(20))]
    m.loft(BRASS, [[(x+u*s, -depth-d, z+v*s) for u, v in shape]
                   for d, s in ((0, 1), (.48, .82))], False)


def transom(m):
    """Vetro unico, lettere intarsiate e due serie di filetti raccordati ai montanti."""
    # Il fermavetro prosegue sopra entrambe le ante. Il canneté resta sul
    # fondo e la faccia centrale si spiana sotto la foglia di ottone.
    face = len(m.faces)
    glazing(m, 0, 228., 292., 325., 17., 17., 74, 5.5)
    glass_vertices = set()
    for i in range(face,len(m.faces)):
        if m.surface[i][0] == GLASS:
            m.surface[i] = ("MI_Smalto", m.surface[i][1])
            glass_vertices.update(m.faces[i])
    for index in glass_vertices:
        v = m.vertices[index]
        if abs(v.x)<57. and v.y < -5.85:
            t = max(0.,min(1.,(abs(v.x)-44.)/13.))
            v.y = -6.09+(v.y+6.09)*t*t*(3.-2.*t)

    # Il frontale diventa la sede del marchio. Gli inserti affondano nella
    # lastra di 0,6 mm. Agli estremi lo spessore visibile è inferiore a 7 mm.
    start, face = len(m.vertices), len(m.faces)
    lettering(m,corners=False)
    for v in m.vertices[start:]:
        v.x = (v.x+.4025)*.505
        v.y = -5.85+v.y*.24
        v.z = 260.5+v.z*.505
    for i in range(face,len(m.faces)):
        slot, smooth = m.surface[i]
        if slot == "MI_Metallo":
            m.surface[i] = (BRONZE,smooth)
    # Le tre righe riprendono i traversi delle ante. Gli occhielli sono
    # centrati sullo stesso asse dei due medaglioni fissi.
    for s in (-1,1):
        x = s*137.73
        for k in (-1,0,1):
            z = 260.+k*4.1
            start = 46.5+abs(k)*11.
            stop = 128.65+abs(k)*.98
            for a,b in ((start,stop),(275.46-stop,159.97)):
                w = .92 if k==0 else .52
                m.box(BRASS,(s*(a+b)/2,-6.41,z),(b-a,.94,w),.31,.10,3)
        m.collar(BRASS,(x,-6.5,260.),(0,1,0),9.38,8.48,1.22,48)
        sparkle(m,x,260.,5.87,5.08,7.36)


def finish(m, name):
    # Venatura del noce lungo i montanti e il canneté.
    obj = m.finish(name, 45000)
    data = obj.data
    uv = data.uv_layers.active
    for p in data.polygons:
        material = data.materials[p.material_index].name
        if material in (GLASS, "MI_Smalto"):
            for i in p.loop_indices:
                pos = data.vertices[data.loops[i].vertex_index].co
                low, span = (2.28,.64) if pos.z>2.22 else (.50,1.615)
                uv.data[i].uv = (pos.x*1.72,(pos.z-low)/span)
        if material in (WOOD,BRASS,BRONZE) and abs(p.normal.z) < .7:
            for i in p.loop_indices:
                u, v = uv.data[i].uv
                uv.data[i].uv = (v, -u)
    return obj


def build(name):
    m = Model()
    # Vano da 204,92 × 221,6. La schiena dei montanti poggia a Y +4,5.
    m.box(WOOD, (0, -.5, 259.8), (346, 10, 76.4), .92, steps=2)
    for s in (-1, 1):
        x = s*137.73
        m.box(WOOD, (x, .85, 110.8), (70.54, 7.3, 221.6))
        for u in (107.46, 168.):
            m.box(WOOD, (s*u, -3.55, 110.8), (10, 6, 221.6), 1.29, steps=3)
            m.box(BRASS, (s*u, -6.58, 110.8), (1.49, .43, 221.6), .19, steps=1)
            for dx in (-2.47, 2.47):
                m.box(BRONZE, (s*u+dx, -6.54, 110.8), (.52, .23, 221.6))
            m.box(BRASS, (s*u, -3.68, 7.), (10, 6.62, 14), .48, steps=2)
            for z in (18.,86.,145.,214.):
                screw(m,s*u,-6.79,z,z*2+s*43,.59)
            for z in (15.3,217.):
                m.box(BRASS,(s*u,-6.72,z),(9.82,1.94,1.38),.44,steps=2)
        glazing(m, x, 50, 211.5, 48, 21, 7, 14, 2.8)
        fan(m,x,189,19.5,4.07,6,False)
        for k in (-1,1):
            m.rod(BRASS,(x+k*17.,-3.98,53.),(x+k*17.,-3.98,188.9),.43,10)
            m.rod(BRASS,(x+k*17.,-4.01,53.35),(x+k*17.,-4.01,57.),1.1,14)
        tambour(m, x, 18.5, 46, 48, 12, 2.8)
        m.box(BRASS, (x, -3.15, 7), (50.54, 1.04, 14))
        m.box(BRONZE, (x, -3.36, 15.12), (50.54, .42, 1.02))
        # Il medaglione sembra sospeso sul vetro. I tre traversini
        # proseguono sull'anta all'altezza della presa.
        for z, h in ((108., .63), (111., 1.75), (114., .63)):
            m.box(BRASS, (x, -4.46, z), (48, .72, h))
        m.rod(BRASS, (x, -4.4, 111), (x, -5.69, 111), 10.36, 36)
        m.rod(INK, (x, -5.67, 111), (x, -5.81, 111), 9.26, 36)
        sparkle(m, x, 111, 5.79, 6.24, 8.86)
        m.collar(BRASS,(x,-5.85,111),(0,1,0),8.83,8.35,.27,48)
        for i in range(8):
            a = tau*(i+.5)/8
            screw(m,x+7.28*cos(a),-5.8,111+7.28*sin(a),45*i,.47)

    transom(m)
    m.box(BRASS, (0, -5.93, 221.8), (345.4, 3.62, .4), .18, steps=1)
    # Cornice in noce, con luce indiretta dietro il bordo di ottone.
    for z in (223.35,296.5):
        m.box(BRASS,(0,-7.71,z),(343.4,1.06,1.07),.36,steps=2)
    m.box(WOOD,(0,-4.54,299.6),(351.6,13.,3.2),1.2,.39,4)
    m.box(BRASS,(0,-6.4,301.76),(350,10.3,1.18),.5,.19,4)
    m.box(LIGHT,(0,-8.4,298.15),(338,2.7,.67),.39,.12,3)
    # Listelli antiscivolo a filo del varco da 204,92 cm.
    m.box(BRONZE,(0,7,.13),(204.9,32,.26),1.35,.08,4)
    for i in range(-4,5):
        m.box(BRASS,(0,7+3.45*i,.307),(204.8,1.59,.111),.74,.043,3)
    # Fodere a risvolto, boccole e perni solidali alla soglia.
    for s in (-1,1):
        m.box(WOOD,(s*103.69,17.4,110.8),(.58,17.1,221.6),.22,steps=2)
        m.box(BRASS,(s*102.65,24.21,110.8),(.42,2.2,221.6),.18,steps=2)
    roller(m)
    return finish(m, name)


if __name__ == "__main__":
    export_static(__file__, build)
