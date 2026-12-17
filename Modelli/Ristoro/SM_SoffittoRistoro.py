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


def ribbon(m,sampler,n,slot,radius=1.2):
    """Profilo a larghezza e spessore variabili. Due quarti tondi sul bordo in vista."""
    sections = []
    for i in range(n+1):
        x,y,u,v,z,h = sampler(i/n)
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
    mould(m,outline,[
        (.756,302.4,GLOW),(.779,301,GLOW),(.815,301,GOLD),(.82,300.1,GOLD),
        (.82,297.5,OAK),(.846,294,OAK),(.94,294,OAK),(.987,297.2,OAK),
        (1.012,301.2,OAK),(1.014,308,NUT),(.98,314,NUT),(.75,314,DARK)])
    # Le coste proseguono l'una nell'altra ma si aprono sul lato del bar.
    for i in range(7):
        def slat(t):
            a = 1.64+.196*i+(4.29-.17*i)*t
            r = .726-.044*i-.025*sin(pi*t)
            z = 302.6-i*1.16-4.9*sin(pi*t)**2
            return *point(a,r),*point(a,r+.023),z,308
        ribbon(m,slat,84,OAK if i not in (0,5) else NUT)
    # Due gusci di cotto smaltato alle estremità del salotto.
    for sign in (-1,1):
        _,end = pebble(274*sign,-321,101,64,sign*.91,.115)
        mould(m,end,[(.29,311.2,CLAY),(.77,311.2,CLAY),(.96,312.1,CLAY),
                     (1,315,CLAY),(1,317.91,CLAY)],False)


def lens(m,x,y,w,h,angle):
    _,shape = pebble(x,y,w,h,angle,.115,92)
    mould(m,shape,[
        (.18,287.9,NUT),(.83,287.9,NUT),(.94,289.3,NUT),
        (.987,291.8,NUT),(1,295,NUT),(.98,309,NUT)],False)
    mould(m,shape,[
        (.55,285,DARK),(.76,285,DARK),(.82,285.9,DARK),(.844,288.6,DARK),
        (.55,289,GOLD)])
    mould(m,shape,[
        (.09,280.8,OPAL),(.35,281,OPAL),(.57,281.86,OPAL),(.628,282.7,OPAL),
        (.66,284.3,GOLD),(.699,284.3,GOLD),(.718,285.3,DARK),(.68,287.5,DARK)],False)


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
            y += 37+11*i-9*sin(pi*t)
            return x,y,x,y+7,301-11.31*sin(pi*t)*sin(pi*i/8),308.1
        ribbon(m,rib,65,OAK if i%4 else NUT)
    for width,z,slot,start,end,back in (
        (55,294.5,OAK,.011,.996,318.1),(43,288.4,NUT,.026,.979,297),
        (33,286,DARK,.043,.958,290),(27,284,GOLD,.053,.946,287),
        (24,278.1,OPAL,.057,.942,285)):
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
    obj = m.finish(name,70000)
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
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
