"""Sala ristoro. Gole in legno curvato e vele acustiche, origine sul pavimento."""

import sys
from math import cos, sin, tau, pi, hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


OAK, NUT, GOLD = "MI_Legno", "MI_Noce", "MI_Ottone"
IVORY, CLAY, INK, FELT = "MI_Avorio", "MI_Argilla", "MI_Risvolto", "MI_Tela"
DARK, GLOW, OPAL = "MI_Metallo", "MI_LED", "MI_Opale"


def mould(m, outline, profile, closed=True):
    """Il materiale di ciascun tratto comincia alla quota indicata."""
    rings = [outline(r,z) for r,z,_ in profile]
    n = len(rings[0])
    offset = len(m.faces)
    m.loft(profile[0][2],rings,closed=closed)
    for k in range(len(profile) if closed else len(profile)-1):
        _,z,slot = profile[k]
        i = offset+k*n
        m.surface[i:i+n] = [(slot,z != profile[(k+1)%len(profile)][1])]*n
    if not closed:
        # Ventagli planari anche per le curve che hanno una rientranza.
        for _ in range(2):
            m.surface.pop()
            m.faces.pop()
        first = len(m.vertices)-len(rings)*n
        for k,step in ((0,-1),(len(rings)-1,1)):
            j = len(m.vertices)
            m.vertices.append(type(m.vertices[first])(outline(0,profile[k][1])[0]))
            for i in range(n):
                m.face((j,first+k*n+i,first+k*n+(i+step)%n),profile[k][2])


def border(radius,z):
    return [(x+radius*cos(a),y+radius*sin(a),z)
            for k,(x,y) in enumerate(((310,360),(-310,360),(-310,-360),(310,-360)))
            for a in ((k+i/24)*pi*.5 for i in range(25))]


def pebble(x,y,w,h,angle,warp,n=112):
    def point(a,r):
        b = r*(1+warp*cos(3*a-.28)+.039*sin(2*a+.41))
        p,q = w*b*cos(a),h*b*sin(a)
        return x+p*cos(angle)-q*sin(angle),y+p*sin(angle)+q*cos(angle)

    def contour(r,z):
        return [(*point(i*tau/n,r),z) for i in range(n)]
    return point,contour


def ribbon(m,sampler,n,slot,radius=1.2,caps=False):
    """Profilo a larghezza e spessore variabili. Due quarti tondi sul bordo in vista."""
    sections = []
    for i in range(n+1):
        # Alle estremità un cappuccio d'ottone segue la rastrematura della doga.
        t = i/n
        if caps:
            t = t-.082*sin(tau*t)
        x,y,u,v,z,h = sampler(t)
        if caps:
            end = max(0,1-min(t,1-t)/.043)**2
            x,y,u,v = (x+(u-x)*.35*end,y+(v-y)*.35*end,
                       u-(u-x)*.35*end,v-(v-y)*.35*end)
            z += end*(h-z)*.61
        q = min(radius,(h-z)*.45,hypot(u-x,v-y)*.41)
        if q<.05:
            raise ValueError(f"Sezione nulla in {slot} al passo {i}")
        k = q/hypot(u-x,v-y)
        sections.append([(x+a*(u-x),y+a*(v-y),b) for a,b in (
            (0,h),(0,z+q),(.293*k,z+.293*q),(k,z),(1-k,z),
            (1-.293*k,z+.293*q),(1,z+q),(1,h))])
    x,y,_ = sections[0][0]
    u,v,_ = sections[0][-1]
    a,b,_ = sections[1][0]
    if (a-x)*(v-y)<(b-y)*(u-x):
        sections.reverse()
    first = len(m.faces)
    m.loft(slot,sections)
    for i in range(n):
        m.surface[first+8*i+7] = slot,False
    if caps:
        for i in (0,1,2,n-3,n-2,n-1):
            j = first+8*i
            band = DARK if i in (2,n-3) else GOLD
            m.surface[j:j+7] = [(band,True)]*7
        m.surface[-2:] = [(GOLD,False),(GOLD,False)]
    m.ribbons.append((first,n))


def rim(m):
    # Le pareti possono sormontare il bordo esterno fino a quota 297.
    m.box(INK,(0,0,318.7),(894,994,2.4))
    mould(m,border,[
        (81,309,IVORY),(87,302,IVORY),(94,299.6,IVORY),(101,299.6,IVORY),
        (104,300.6,GOLD),(104.6,301.7,DARK),(104.6,304,DARK),(110,304,GLOW),
        (112,302.7,GLOW),(120,302.7,NUT),(120,298.6,NUT),(122,297.7,NUT),
        (134,297.7,NUT),(137,300,NUT),(137,318.2,NUT),(81,318.2,IVORY)])
    mould(m,border,[(64,315.7,GLOW),(70,313.3,GLOW),(84,313.3,DARK),
                    (85,318.5,DARK),(64,318.5,DARK)])


def lounge(m):
    # Il grande invaso del lampadario avvolge la zona conversazione.
    point,outline = pebble(40,-274,312,157,-.072,.048,160)
    mould(m,outline,[
        (.4,306.7,FELT),(.85,306.7,FELT),(.93,308,FELT),
        (1,313,FELT),(1,318.4,FELT)],False)
    first = len(m.faces)
    mould(m,outline,[
        (.756,303.5,DARK),(.762,301.8,GOLD),(.771,301.4,GLOW),(.784,300.6,GLOW),
        (.809,300.6,GOLD),(.816,301.2,DARK),(.82,298.2,NUT),(.824,297.35,NUT),
        (.831,297,GOLD),(.836,297,GOLD),(.842,294.5,OAK),(.852,293.66,OAK),
        (.867,293.4,OAK),(.918,293.4,OAK),(.928,293.8,NUT),(.93,294.45,GOLD),
        (.937,294.45,NUT),(.941,293.92,OAK),(.95,294.21,OAK),(.987,297.2,OAK),
        (1.012,301.2,OAK),(1.014,308,NUT),(.98,314,NUT),(.75,314,DARK)])
    m.bend = first,160,20
    # Otto settori di impiallacciatura. Una piattina copre ogni taglio di testa.
    for j in range(8):
        a = j*tau/8
        delta = 1.62/hypot(292*sin(a),143*cos(a))
        def splice(t):
            r = .847+.094*t
            return *point(a-delta,r),*point(a+delta,r),293.03,295.26
        ribbon(m,splice,4,GOLD,.38)
        for radius in (.865,.915):
            x,y = point(a,radius)
            m.tube(DARK,[(x,y,z,r) for z,r in
                         ((292.61,.39),(292.77,.68),(293.28,.68))],12)
            m.rod(GOLD,(x,y,292.49),(x,y,292.78),.34,8)

    # Le coste proseguono l'una nell'altra ma si aprono sul lato del bar.
    for i in range(7):
        def slat(t):
            a = 1.64+.196*i+(4.29-.17*i)*t
            r = .726-.044*i-.025*sin(pi*t)
            z = 302.6-i*1.16-4.9*sin(pi*t)**2
            return *point(a,r),*point(a,r+.023),z,308
        ribbon(m,slat,84,OAK if i not in (0,5) else NUT,caps=True)
    # Due gusci di cotto smaltato alle estremità del salotto.
    for sign in (-1,1):
        _,end = pebble(274*sign,-321,101,64,sign*.91,.115)
        mould(m,end,[(.29,311.2,CLAY),(.77,311.2,CLAY),(.96,312.1,CLAY),
                     (1,315,CLAY),(1,317.91,CLAY)],False)


def lens(m,x,y,w,h,angle):
    sign = 1 if x<0 else -1
    outline,_ = pebble(x,y,w,h,angle,.112*sign,92)

    def point(a,r):
        # Il vetro esce dal lato rivolto alla sala lasciando più legno verso il muro.
        p,q = outline(a,r)
        return p+sign*.19*w*(1-r),q-.127*h*(1-r)

    def shape(r,z):
        return [(*point(i*tau/92,r),z) for i in range(92)]

    # La gola separa la ghiera frontale dalla cassa in noce. La guarnizione
    # scura corre anche tra il vetro bombato e i due risvolti di ottone.
    mould(m,shape,[
        (.4,287.9,NUT),(.82,287.9,NUT),(.87,288.6,GOLD),
        (.879,288.9,DARK),(.885,289.48,DARK),(.886,290.55,GLOW),
        (.927,290.55,GLOW),(.934,289.82,NUT),(.954,289.82,NUT),
        (.984,291.31,NUT),(1,294,NUT),(1,296.56,OAK),
        (.98,297.92,OAK),(.98,309,NUT)],False)
    mould(m,shape,[
        (.55,285,DARK),(.748,285,DARK),(.765,284.3,GOLD),(.772,284.5,DARK),
        (.815,284.5,DARK),(.845,285.2,DARK),(.855,286.11,DARK),(.855,289,DARK),
        (.55,289,GOLD)])
    mould(m,shape,[
        (.12,278.84,OPAL),(.27,279.08,OPAL),(.424,279.73,OPAL),
        (.551,280.65,OPAL),(.607,281.35,OPAL),(.635,282.04,OPAL),
        (.645,283.14,DARK),(.663,283.49,GOLD),(.67,282.85,GOLD),
        (.686,282.47,GOLD),(.701,282.75,GOLD),(.708,283.84,DARK),
        (.709,285.21,DARK),(.68,287.5,DARK)],False)
    # Ponticelli del fermavetro con testa a taglio.
    for i in range(6):
        a = i*tau/6+.19
        p,q = point(a,.791)
        m.tube(GOLD,[(p,q,z,r) for z,r in
                     ((283.38,.83),(283.58,1.14),(283.93,1.24),(284.82,1.24))],14)
        m.box(DARK,(p,q,283.38),(1.36,.26,.061),rotation=(0,0,i*60+32))


def room(m):
    # Diaframma tra zona conversazione e bancone, due corpi luce fuori asse.
    _,canopy = pebble(-9,13,345,121,.071,.047,152)
    mould(m,canopy,[
        (.31,300.8,IVORY),(.76,300.8,IVORY),(.916,301.4,IVORY),(.97,304,IVORY),
        (.993,307.2,GOLD),(1,309,NUT),(1,315,NUT),(.956,317.94,NUT)],False)
    for k in range(12):
        def fan(t):
            x = -267+541*t
            bow = sin(pi*t)
            y = -6+34*t-23*sin(tau*t)+(k-5.5)*(5.7+6.6*bow)
            z = 296.5-5.3*bow*(.52+.48*cos(.44*k))
            return x,y,x,y+3.8+3.46*bow,z,305.8
        ribbon(m,fan,55,GOLD if k==1 else OAK if k!=10 else NUT)
    lens(m,-255,0,95,54,.43)
    lens(m,273,28,69,101,-.48)


def counter(m):
    # Due labbri curvi sfalsati e una lama continua di opale.
    _,wing = pebble(-12,260,370,155,-.078,.063,140)
    mould(m,wing,[
        (.3,305.8,FELT),(.89,305.8,FELT),(.967,306.8,FELT),
        (.994,309,GLOW),(1,311.78,GLOW),(1,315,NUT),(.96,318.6,NUT)],False)

    def curve(t):
        return -336+677*t,238-24*t+33*sin(tau*t-pi*.5)+9*sin(t*pi)
    for i in range(8):
        def rib(t):
            a = .043+.041*i+t*(.846-.048*i)
            x,y = curve(a)
            y += 60+9.22*i-4*cos(tau*t)
            return x,y,x,y+5.88,300-10.3*sin(pi*t)*sin(pi*i/8),307.9
        ribbon(m,rib,68,OAK if i%4 else NUT,caps=True)
    for width,z,slot,start,end,back in (
        (55,294.5,OAK,.011,.996,318.1),(46,292.72,GOLD,.022,.986,297),
        (43,288.4,NUT,.026,.979,295),(33,286,DARK,.043,.958,291),
        (27,284,GOLD,.053,.946,288.1),(24,278.1,OPAL,.057,.942,286.2)):
        def strip(t):
            x,y = curve(start+(end-start)*t)
            v = (width-2)*sin(pi*t)**.58+2
            return x,y-v,x,y+v,z+1.6*cos(2*pi*t),back
        ribbon(m,strip,96,slot,2.6)


def build(name):
    m = Model()
    m.ribbons = []
    rim(m)
    lounge(m)
    room(m)
    counter(m)
    obj = m.finish(name,78000)
    # Venatura sulle lamelle secondo lo sviluppo e non sulla corda della curva.
    uv = obj.data.uv_layers.active
    for first,n in m.ribbons:
        u = 0
        for i in range(n):
            start = first+8*i
            a,b,c,d = [m.vertices[k] for k in obj.data.polygons[start+3].vertices]
            end = u+((d-a).length+(c-b).length)/200
            if i==0:
                seed = (a[0]*.37+a[1]*.19)/100
            v = w = seed
            for face in obj.data.polygons[start:start+7]:
                a,b,c,d = [m.vertices[k] for k in face.vertices]
                v1,w1 = v+(b-a).length/100,w+(c-d).length/100
                for loop,co in zip(face.loop_indices,((u,v),(u,v1),(end,w1),(end,w))):
                    uv.data[loop].uv = co
                v,w = v1,w1
            u = end
    # La fibra del cornicione segue lo sviluppo dell'ovale. La vena cambia
    # sulla giunzione coperta dalla piattina. Le distanze sono in metri.
    first,n,rows = m.bend
    lengths = [0.]
    for i in range(n):
        a,b,_,_ = [m.vertices[k] for k in obj.data.polygons[first+13*n+i].vertices]
        lengths.append(lengths[-1]+(b-a).length)
    for i in range(n):
        seam = i-i%(n//8)
        u,w = ((t-lengths[seam])/100 for t in lengths[i:i+2])
        v = q = seam*.017
        for j in range(rows):
            face = obj.data.polygons[first+i+n*j]
            a,b,c,d = [m.vertices[k] for k in face.vertices]
            v1,q1 = v+(d-a).length/100,q+(c-b).length/100
            for loop,co in zip(face.loop_indices,((u,v),(w,q),(w,q1),(u,v1))):
                uv.data[loop].uv = co
            v,q = v1,q1
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
