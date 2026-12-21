"""Banco d'accoglienza 083. Quote locali in cm, pubblico verso -Y.

Inventario numerato e totali prima di tutto. Un modello alla volta, foto reali e brief
prima della costruzione, sempre Blender MCP e cura da primo piano per ogni parte.
Unreal e partita solo a foyer finito, su richiesta esplicita.
"""
import sys
from functools import lru_cache
from math import acos, atan2, cos, sin, tau, pi, radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Modelli"))
from comune import Model, export_static

WOOD, DARK, BRASS = "MI_Noce", "MI_Metallo", "MI_Ottone"
STONE, PAPER, TEAL, RED = "MI_Ceramica", "MI_Avorio", "MI_Smalto", "MI_Argilla"
INK, EDGE, GOLD = "MI_Schermo", "MI_Tela", "MI_Ocra"
TOP = 104.
CORNERS = ((74, 13.5), (-74, 13.5), (-74, -13.5), (74, -13.5))


def rim(z, radius, steps=24):
    return [(x+radius*cos(a), y+radius*sin(a), z)
            for i, (x, y) in enumerate(CORNERS)
            for a in ((i+j/steps)*pi/2 for j in range(steps+1))]


def place(m, start, center, tilt=0, yaw=0):
    rotation = Euler((radians(tilt), 0, radians(yaw))).to_matrix()
    m.vertices[start:] = [Vector(center) + rotation @ p for p in m.vertices[start:]]


def circle(x, y, r, n=40):
    return [(x+r*cos(tau*i/n), y+r*sin(tau*i/n)) for i in range(n)]


def rounded(w, h, r, n=5):
    return [(sx*(w/2-r)+r*cos(a), sy*(h/2-r)+r*sin(a))
            for i, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in ((i+j/n)*pi/2 for j in range(n+1))]


def cutout(m, slot, outline, holes, low, high):
    # Le due facce condividono il contorno con la parete del taglio.
    loops = [[Vector(p) for p in outline]] + [[Vector(p) for p in reversed(h)] for h in holes]
    start = len(m.vertices)
    points = [p for ring in loops for p in ring]
    n = len(points)
    for z in (low, high):
        m.vertices.extend(Vector((*p, z)) for p in points)
    pos = start
    for ring in loops:
        for i in range(len(ring)):
            a, b = pos+i, pos+(i+1) % len(ring)
            m.face((a, b, b+n, a+n), slot)
        pos += len(ring)
    for i, j, k in tessellate_polygon(loops):
        if (points[j]-points[i]).cross(points[k]-points[i]) < 0:
            j, k = k, j
        m.face((start+k, start+j, start+i), slot)
        m.face((start+n+i, start+n+j, start+n+k), slot)


@lru_cache(None)
def glyph(char, mono):
    # La stampa ha un bordo anche nell'FBX. Il carattere del registro è quello del gioco.
    data = bpy.data.curves.new("Carattere 083", "FONT")
    data.body = char
    if mono:
        font = ROOT/"Content/VoxShow/Interfaccia/Fonts/CourierPrime-Bold.ttf"
        data.font = bpy.data.fonts.load(str(font), check_existing=True)
    data.resolution_u = 3
    data.extrude = .04
    obj = bpy.data.objects.new("Matrice 083", data)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    try:
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        bm.from_mesh(evaluated.to_mesh())
        evaluated.to_mesh_clear()
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.00008)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.0001)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.verts.index_update()
        return [v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]
    finally:
        bm.free()
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.curves.remove(data)


def print_line(m, slot, text, x, y, z, width, mono=True, relief=.018):
    shapes, advance = [], 0
    for c in text:
        if c == " ":
            advance += .56
            continue
        vs, fs = glyph(c, mono)
        left = min(v.x for v in vs)
        span = max(v.x for v in vs)-left
        step = .61 if mono else span+.12
        shapes.append((vs, fs, advance+(step-span)/2-left))
        advance += step
    scale = width/advance
    for vs, fs, shift in shapes:
        i = len(m.vertices)
        m.vertices.extend(Vector((x+scale*(v.x+shift-advance/2), y+scale*(v.y-.3),
                                  z+relief*(v.z/.08+.38))) for v in vs)
        for f in fs:
            m.face([i+j for j in f], slot)


def screw(m, x, y, z, r=.31, angle=0, metal=BRASS):
    m.tube(metal, [(x,y,z+q*r,t*r) for q,t in ((-.09,1),(.14,1),(.29,.83),(.34,.62))], 18)
    m.box(INK, (x,y,z+.335*r), (1.42*r,.2*r,.075*r), .07*r, rotation=(0,0,angle))


def stamp(m, x, y, z, r, ink, base):
    m.rod(ink, (x,y,z-.002), (x,y,z+.014), r, 48)
    for i in range(5):
        a = tau*i/5+.34
        u, v = x+r*.6*cos(a), y+r*.6*sin(a)
        m.rod(base,(u,v,z+.011),(u,v,z+.024),r*.245,20)
    m.rod(base,(x,y,z+.011),(x,y,z+.024),r*.14,16)


def flutes(m, grain):
    # Profilo raccordato in pianta. Ogni doga segue il raggio effettivo.
    def slat(point, seed):
        # Contorno antiorario visto dall’alto, dorso prima della faccia.
        section = [(.969,17.4),(.031,17.4),(.031,17.86),(.047,18.05),(.083,18.24)]
        section += [(.5-.417*cos(a),18.24+.61*sin(a)) for a in (pi*i/12 for i in range(1,13))]
        section.extend([(.953,18.05),(.969,17.86)])
        start = len(m.faces)
        rings = []
        for z, inset in ((13.73,.11),(13.82,.028),(13.97,0),(93.43,0),(93.58,.028),(93.67,.11)):
            rings.append([(*point(t+(0.5-t)*inset/3.5, d-inset),z) for t,d in section])
        m.loft(WOOD,rings)
        grain.append((start,len(m.faces),seed,True))
    seed = 0
    for i, (x,y) in enumerate(CORNERS):
        for j in range(7):
            def arc(t, d):
                a = (i+(j+t)/7)*pi/2
                return x+d*cos(a), y+d*sin(a)
            slat(arc,seed)
            seed += 1
        if not i:
            continue
        ex, ey = CORNERS[(i+1)%4]
        a = (i+1)*pi/2
        n = 36 if y == ey else 6
        for j in range(n):
            def straight(t,d):
                return x+(ex-x)*(j+t)/n+d*cos(a), y+(ey-y)*(j+t)/n+d*sin(a)
            slat(straight,seed)
            seed += 1


def cabinet(m, grain):
    def band(slot,*profile):
        m.loft(slot,[rim(z,r) for z,r in profile])

    # Battuta sotto lo zoccolo. Il fondo si appoggia su sei pattini con piastra.
    for x in (-68,0,68):
        for y in (-20,20):
            m.rod(INK,(x,y,0),(x,y,.42),3.12,32)
            m.tube(BRASS,[(x,y,z,r) for z,r in ((.42,3.2),(.55,3.54),(.87,3.54))],32)
    # Sul fondo, botola di servizio con piastra identificativa e viti accessibili.
    j = len(m.vertices)
    m.box(WOOD,(0,0,.119),(148,28,.238),3.7,.063,8)
    m.box(DARK,(0,0,.278),(28,11,.08),1.38,.025,6)
    print_line(m,PAPER,"VOXSHOW",0,1.52,.318,16,False,.025)
    print_line(m,BRASS,"INGRESSO   01",0,-2.52,.318,18,True,.022)
    for x in (-12.21,12.21):
        for y in (-3.81,3.81):
            screw(m,x,y,.318,.43,x+y)
    for x in (-70,-35,0,35,70):
        for y in (-10.5,10.5):
            screw(m,x,y,.238,.65,x*4+y)
    place(m,j,(0,0,.87),180)
    band(DARK,(.87,13.7),(1.2,14.1),(2.3,14.1))
    band(BRASS,(2.3,14.1),(2.42,14.37),(2.74,14.37),(2.79,14.26),
         (2.92,14.26),(3,14.37),(7.81,14.37),(7.9,14.26),(8.05,14.26),(8.13,14.37),(8.8,14.37))
    band(WOOD,(8.8,14.37),(9.42,17.97),(9.98,18.78),(10.7,19.08),(12.52,19.08),(12.78,18.87))
    band(BRASS,(12.78,18.87),(12.94,19.14),(13.47,19.14),(13.73,18.91))
    # Anima portante continua con rientranza dietro i frontali.
    def core(z):
        loop = rim(z,17.54,28)
        return loop[:29]+[(74,28.5,z),(-74,28.5,z)]+loop[29:]
    m.loft(DARK,[core(13.73),core(93.67)],False)
    flutes(m,grain)
    band(BRASS,(93.67,18.92),(93.9,19.14),(94.62,19.14),(94.85,18.92))
    band(WOOD,(94.85,18.92),(95.11,19.13),(96.37,19.13),(97.05,18.82),(97.44,17.83),(97.72,17.83))
    band(BRASS,(97.72,17.83),(97.78,18.05),(98.12,18.05),(98.2,17.81))
    band(DARK,(98.2,17.81),(98.42,17.81))
    band(BRASS,(98.42,17.81),(98.68,20.83),(99.25,21),(99.53,20.84))
    band(STONE,(99.53,20.84),(99.61,21.64),(99.86,22.35),(100.32,22.79),
         (100.98,23),(103.39,23),(103.66,22.94),(103.87,22.75),(TOP,22.39))


def emblem(m):
    # Smalto petrolio e sette barre come quelle degli strumenti della sala.
    start = len(m.vertices)
    for x in (-26.72,26.72):
        m.rod(DARK,(x,0,-.52),(x,0,0),1.26,20)
    m.box(BRASS,(0,0,.37),(65,16,.74),7.8,.22,14)
    m.box(TEAL,(0,0,.825),(64,15,.19),7.3,.062,14)
    m.box(BRASS,(0,0,.94),(62.9,13.9,.065),6.8,.019,14)
    m.box(TEAL,(0,0,.997),(62.5,13.5,.06),6.6,.02,14)
    print_line(m, PAPER, "ACCOGLIENZA", 4.65,0,1.026,35.6,False,.215)
    for i,h in enumerate((2.3,4.2,6.6,9,5.2,7,3.1)):
        m.box(BRASS,(-23+1.31*i,0,1.134),(.8,h,.23),.38,.074,5)
    for x in (-27,27):
        screw(m,x,0,1.027,.47,x)
    place(m,start,(0,-32.72,57),90)

def cupboards(m, grain):
    # Piano di lavoro XY sul lato di servizio. Z misura la sporgenza dalla cassa.
    start = len(m.vertices)

    def panel(x,y,w,h,z,d,r=.39,vertical=False):
        a = len(m.faces)
        m.box(WOOD,(x,y,z+d/2),(w,h,d),r,min(.13,r*.42,d*.35),4)
        if vertical:
            grain.append((a,len(m.faces),x,False))

    def pull(x,y):
        for s in (-1,1):
            u = x+7.5*s
            m.tube(BRASS, [(u,y,z,r) for z,r in
                   ((3.48,1.51),(3.61,1.54),(3.78,1.44),(3.91,.91),(4.1,.69),(5.14,.65))],32)
            m.collar(INK,(u,y,4.35),(0,0,1),.69,.61,.16,24)
            # Unisce le due estremità in ottone al fusto di legno per battuta.
            m.tube(BRASS,[(u,y,5.08,.65),(u,y,5.33,.65)] +
                   [(x+s*(6.15+1.35*cos(a)),y,5.33+1.35*sin(a),.65)
                    for a in [pi*i/16 for i in range(1,9)]] + [(x+s*5.4,y,6.68,.65)],20)
            m.rod(BRASS,(x+s*5.4,y,6.68),(x+s*4.86,y,6.68),.841,24)
        m.tube(WOOD,[(x+dx,y,6.68,r) for dx,r in
               ((-4.86,.75),(-4.71,.86),(-4.37,.87),(-4.09,.79),(4.09,.79),
                (4.37,.87),(4.71,.86),(4.86,.75))],28)

    for s in (-1,1):
        x = 49*s
        # Frontale a telaio con venatura distinta su ogni pezzo.
        panel(x,53.7,47.4,79.18,0,2.1,vertical=True)
        for k in (-1,1):
            panel(x+k*20.96,53.7,5.16,78.92,2.1,1.39,.24,True)
            panel(x,53.7+k*35.91,36.76,7.1,2.1,1.39,.24)
            m.box(BRASS,(x+k*17.98,53.7,2.26),(.33,64.12,.34),.11,.05)
            m.box(BRASS,(x,53.7+k*31.89,2.26),(35.64,.34,.34),.11,.05)
        # Specchio a gola e bocchetta di ottone.
        a = len(m.faces)
        m.loft(WOOD,[[(x+u,53.7+v,z) for u,v in rounded(w,h,.6)]
                     for z,w,h in ((2.1,35.04,62.94),(2.32,34.4,62.3),(2.42,33.1,61),
                                   (2.72,32.36,60.26),(2.78,31.8,59.7))])
        grain.append((a,len(m.faces),x+1,False))
        pull(x,89.3)
        m.tube(BRASS,[(x,75,z,r) for z,r in ((2.78,1.56),(3.01,1.56),(3.12,1.43))],32)
        m.rod(INK,(x,75.2,3.11),(x,75.2,3.16),.39,20)
        m.box(INK,(x,74.62,3.14),(.36,.86,.06),.12)
        for y in (22.5,84.9):
            u = s*73.26
            m.box(BRASS,(s*72.11,y,3.554),(1.72,6.36,.15),.19,.045)
            for k in (-1,1):
                screw(m,s*71.94,y+k*2.35,3.63,.24,23*k)
            m.rod(DARK,(u,y-3.54,3.42),(u,y+3.54,3.42),.34,16)
            for j in range(-2,3):
                m.rod(BRASS,(u,y+j*1.35-.64,3.42),(u,y+j*1.35+.64,3.42),.53,20)
            m.box(BRASS,(s*73.63,y,1.64),(.55,5.86,3.28),.18,.08)
    for x in (-24.96,24.96):
        panel(x,53.7,.56,79.84,0,2.98,.16,True)
    for i, label in enumerate(("NASTRI","COPIONI","BIGLIETTI")):
        y = 27.18+i*26.52
        panel(0,y,48.48,25.86,0,3.49,.64)
        pull(0,y+4.71)
        j = len(m.vertices)
        m.box(PAPER,(0,0,3.582),(13.51,3.73,.19),.17,.03)
        cutout(m,BRASS,rounded(16.42,4.78,.57),[rounded(12.6,3.22,.19)],3.49,3.82)
        print_line(m,INK,label,0,0,3.677,len(label)*1.31)
        for x in (-7.27,7.27):
            screw(m,x,0,3.82,.32,17*i+x*3)
        place(m,j,(0,y-4.4,0))
    place(m,start,(0,28.5,0),90,180)


def register_book(m):
    first = len(m.vertices)
    m.box(TEAL,(0,0,.255),(47,32,.51),.83,.17,6)
    for side in (-1,1):
        for end in (-1,1):
            x,y = 23.02*side,15.48*end
            m.box(BRASS,(x,y,.558),(.89,.99,.12),.33,.04,4)
            m.box(BRASS,(x,13.83*end,.55),(.78,2.52,.092),.14,.03,3)
            m.box(BRASS,(21.37*side,y,.55),(2.52,.65,.092),.14,.03,3)
            screw(m,x,y,.61,.17,25*side, DARK)
    # I fascicoli si uniscono nell’incavo. La carta resta piana sotto la stampa
    # e si incurva nei primi quattro centimetri sul dorso.
    m.rod(TEAL,(0,-15.58,.99),(0,15.58,.99),.57,32)
    for s in (-1,1):
        for i in range(18):
            def ring(u, arch):
                x = s*(u if u<20 else u+.046*sin(i*1.71)+.011*i)
                h = .51+i*.087
                b = 15.18+.037*cos(i*2.11)+.004*i
                return [(x,d*b,h+z*.087+arch*(i+z)/18)
                        for d,z in ((-1,0),(1,0),(1,1),(-1,1))]
            sections = [(.09,-.48),(.27,-.23),(.57,.037),(1.04,.24),(1.61,.326),
                        (2.11,.311),(2.71,.218),(3.27,.094),(3.94,.014),(4.3,0),(22.25,0)]
            m.loft(PAPER,[ring(*p) for p in sections[::s]],False)
        z = .51+18*.087
        x = s*13.05
        print_line(m,TEAL,"VOXSHOW" if s<0 else "SALA DI DOPPIAGGIO",x,13.44,z,8 if s<0 else 13.72)
        print_line(m, RED, "REGISTRO  /  INGRESSI" if s<0 else "REGISTRO  /  TURNI",x,11.86,z,10.8)
        print_line(m, INK, "0"+str(5+s),x,-13.75,z,1.18)
        for u,w in ((-8.42,.041),(-5.43,.038),(4.4,.034),(8.42,.041)):
            m.box(RED,(x+u,-.64,z+.004),(w,22.94,.012))
        for k in range(11):
            v = 10.83-k*2.292
            m.box(TEAL,(x,v,z+.006),(16.88,.059 if k<2 else .033,.015))
        for u,cap in ((-6.92,"ORA"),(-.32,"FIRMA"),(6.38,"SALA")):
            print_line(m,RED,cap,x+u,9.71,z,len(cap)*.59)
        for i in range(7 if s<0 else 4):
            j = i+(7 if s>0 else 0)
            y = 7.47-i*2.292
            print_line(m,INK,f"{18+j//6}.{(j%6)*10:02d}",x-6.9,y,z,2.32)
            print_line(m,TEAL,f"0{(j*5)%8+1}",x+6.46,y,z,1.32)
            # Un tratto di pennino a larghezza variabile, ripiegato sulle iniziali.
            length = 5.72+1.56*sin(8.76*j)
            stroke = []
            for n in range(83):
                t = n/82
                a = tau*t*(6+j%5)+.78*sin(t*16+j)+j
                v = (.5+.5*sin(a))**1.85
                amp = .46+.26*sin(2.62*t*tau+j)+.71*max(0,1-4*t)
                v = amp*v-.22+.23*t+.096*cos(4.5*t+j)+.061*sin(23*t+j)
                u = x-.62+(t-.5)*length+.55*v
                stroke.append((u,y+v,z+.009,.035+.013*sin(a)))
            # Tratto d’inchiostro a sezione verticale.
            m.loft(TEAL,[[(u+.55*d*r,v+d*r,h+q) for d,q in ((-1,-.011),(1,-.011),(1,.008),(-1,.008))]
                          for u,v,h,r in stroke],False)
            if j%3:
                a = len(m.vertices)
                m.box(TEAL,(0,0,0),(length,.056,.018))
                place(m,a,(x-.51,y-.5,z+.007),yaw=2.1)
    for i,slot in enumerate((RED,TEAL,GOLD)):
        m.box(slot,(22.89,9-4.2*i,1.47-.23*i),(2.23,3.1,.09),.31,.026)
        print_line(m,PAPER,str(i+1),23.17,9-4.2*i,1.515-.23*i,.74)
    # Nastro di gros-grain con due cimose. Il bordo libero si distende sulla pietra.
    path = [(-15.06,1.24),(-15.37,1.24),(-15.66,1.11),(-15.94,.75),(-16.12,.51),
            (-16.33,.22),(-16.55,.062),(-16.85,0),(-19.87,0)]
    for slot,x,w in ((RED,-5.22,1.47),(GOLD,-4.58,.079),(GOLD,-5.86,.079)):
        lift = .062 if slot == GOLD else 0
        m.loft(slot,[[(x+d*w/2,y,h+lift+q) for d,q in ((-1,0),(1,0),(1,.074-lift/2),(-1,.074-lift/2))]
                     for y,h in path])
    place(m,first,(0,-6,TOP),yaw=-8)


def pen(m):
    start = len(m.vertices)
    def turn(slot,profile):
        m.tube(slot,[(0,t,.685,r) for t,r in profile],36)
    turn(TEAL,[(-7.12,.49),(-6.9,.54),(-5.32,.596),(1.13,.614),(1.23,.59)])
    turn(BRASS,[(-7.54,.22),(-7.48,.34),(-7.19,.49),(-7.12,.49)])
    turn(INK,[(1.23,.59),(1.33,.66),(6.74,.66),(7.13,.612),(7.41,.462)])
    for y in (-5.76,1.68):
        turn(BRASS,[(y-.22,.575),(y-.19,.663),(y-.14,.685),(y+.14,.685),(y+.19,.663),(y+.22,.575)])
    for y in (-6.14,2.09,2.27,6.86):
        turn(BRASS,[(y-.044,.655 if y>0 else .59),(y+.044,.674 if y>0 else .61)])
    turn(TEAL,[(7.41,.462),(7.47,.352),(7.495,.16)])
    m.tube(BRASS,[(0,y,h,r) for y,h,r in ((6.86,1.28,.13),(6.85,1.44,.146),(6.71,1.535,.125),
             (6.48,1.571,.099),(3.31,1.5,.085),(2.94,1.46,.125),(2.87,1.41,.136))],16)
    place(m,start,(29,-11.2,TOP),yaw=-26)


def bell(m):
    first = len(m.vertices)

    def turn(slot,*profile,n=64):
        m.tube(slot,[(0,0,z,r) for z,r in profile],n)

    turn(INK,(0,5.61),(.17,5.61),(.21,5.87),(.28,6.12),(.42,6.17),
         (.69,6.13),(.83,5.94),(1.01,5.62),(1.24,5.16),(1.29,4.76),(1.38,4.05))
    turn(BRASS,(.42,6.15),(.47,6.19),(.59,6.19),(.63,6.13))
    turn(BRASS,(1.38,4.05),(1.44,3.98),(1.52,3.6),(1.57,1.67))
    turn(INK,(1.57,1.6),(1.68,1.48),(1.92,1.24),(2.12,1.22),(2.32,.81))
    # Battente articolato sul fulcro con testa nell'aria sotto il labbro.
    # Il pulsante entra nel tubo di guida. La molla appoggia sulle due rondelle.
    m.collar(BRASS,(0,0,2.526),(0,0,1),.807,.423,.412,48)
    m.collar(DARK,(0,0,4.228),(0,0,1),.56,.419,2.992,48)
    m.collar(BRASS,(0,0,5.827),(0,0,1),1.12,.419,.206,48)
    spring = [(0.737*cos(t),0.737*sin(t),2.788+2.882*i/224,.064)
              for i in range(225) for t in (tau*7*i/224,)]
    m.tube(BRASS,spring,9)
    m.rod(DARK,(0,-.96,2.52),(0,.96,2.52),.245,24)
    m.tube(DARK,[(0,0,2.52,.144),(1.26,0,2.18,.124),(2.71,0,2.24,.115),(3.96,0,2.77,.124)],20)
    m.tube(BRASS,[(3.84,0,z,r) for z,r in ((2.42,.24),(2.51,.419),(2.93,.44),(3.09,.28))],24)
    shell = [(2.1,5.11),(2.09,5.29),(2.15,5.38),(2.27,5.4),(2.33,5.35),
             (2.37,5.23),(2.54,5.13),(2.68,5.11),(2.76,5.16),(2.84,5.14)]
    shell += [(2.84+3.46*sin(a),5.14*cos(a)) for a in (1.39*i/24 for i in range(1,25))]
    shell += [(6.27,.63),(5.93,.63),(5.93,1.15)]
    shell += [(2.84+3.23*sin(a),4.91*cos(a)) for a in (1.29*i/24 for i in range(24,-1,-1))]
    shell += [(2.47,4.94),(2.19,5.03)]
    m.loft(BRASS,[[(r*cos(a),r*sin(a),z) for a in (i*tau/96 for i in range(96))]
                  for z,r in shell],closed=True)
    m.collar(INK,(0,0,6.25),(0,0,1),.719,.417,.29,48)
    m.collar(BRASS,(0,0,6.54),(0,0,1),.91,.427,.32,64)
    m.collar(DARK,(0,0,6.74),(0,0,1),.64,.407,.115,48)
    turn(BRASS,(2.74,.38),(7.36,.41),(7.54,.56),(7.66,.84),(7.76,1.19),
         (7.89,1.29),(8.11,1.29),(8.2,1.14),(8.25,.95))
    turn(TEAL,(8.25,.95),(8.31,.86),(8.36,.63),(8.38,.22))
    for i in range(48):
        a = i*tau/48
        u,v = 1.28*cos(a),1.28*sin(a)
        m.rod(BRASS,(u,v,7.88),(u,v,8.13),.055,8)
    for i in range(6):
        a = i*tau/6+.19
        screw(m,4.78*cos(a),4.78*sin(a),1.29,.194,i*27,BRASS)
    place(m,first,(54,-15,TOP),yaw=-57)


def cassette(m):
    start = len(m.vertices)
    # Due semigusci. Finestra nel coperchio, sedi dei mozzi passanti nel fondo.
    holes = [circle(x,0,.746) for x in (-2.125,2.125)]
    guides = [circle(x,-2.62,r,24) for x,r in ((-2.85,.237),(-1.61,.176),(1.61,.176),(2.85,.237))]
    cutout(m,INK,rounded(10.03,6.35,.32),holes+guides,0,.115)
    cutout(m,DARK,rounded(10.03,6.35,.32),[rounded(6.43,1.84,.89,12)]+guides,1.07,1.225)
    for x in (-4.884,4.884):
        m.box(INK,(x,0,.5925),(.25,5.88,.955),.084,.034)
    m.box(INK,(0,3.02,.5925),(9.66,.3,.955),.083,.032)
    # Le spalle laterali lasciano ingresso al nastro anche dietro ai fori.
    for x in (-4.671,4.671):
        m.box(INK,(x,-2.709,.5925),(.192,.89,.955),.081,.036)
    for x in (-3.44,-.965,.965,3.44):
        for z in (.2365,.9485):
            m.box(INK,(x,-2.709,z),(.277,.89,.243),.113,.036)
        m.box(INK,(x,-3.024,.59),(.277,.24,.63),.096,.036)
    for x in (-4.54,4.54):
        for y in (-2.71,2.71):
            screw(m,x,y,1.225,.197,32*x-29*y,BRASS)
    screw(m,0,-2.57,1.225,.179,-15,BRASS)
    for x,r in ((-2.125,1.938),(2.125,1.16)):
        # Rasamento in acetale fra fondo e mozzo, battuta da 0,305 mm.
        m.collar(INK,(x,0,.13025),(0,0,1),.828,.749,.0305,64)
        m.collar(EDGE,(x,0,.552),(0,0,1),r,.819,.72,80)
        m.collar(PAPER,(x,0,.635),(0,0,1),.832,.563,.979,64)
        m.collar(INK,(x,0,1.129),(0,0,1),.787,.737,.017,64)
        for k in range(6):
            a = tau*k/6+x
            m.box(PAPER,(x+.51*cos(a),.51*sin(a),.651),(.194,.178,.898),.046,.031,
                  rotation=(0,0,a*360/tau))
        for i in range(1,5):
            q = .819+(r-.819)*i/5
            m.collar(INK,(x,0,.914),(0,0,1),q,q-.018,.015,56)
        s = 1 if x>0 else -1
        m.rod(PAPER,(s*4.06,-2.28,.115),(s*4.06,-2.28,1.07),.46,32)
    # Tangenti esterne fra le matasse di diametro diverso e i rullini.
    # Il bordo interno del nastro incontra il feltrino in mezzeria.
    def wrap(side,r):
        angle = atan2(-2.28,1.935)+acos((r-.46)/(2.28**2+1.935**2)**.5)
        rows = [(2.125,0,r,angle)] + [(4.06,-2.28,.46,angle-(angle+pi/2)*k/24) for k in range(25)]
        return [[(side*(x+(radius+d)*cos(a)),y+(radius+d)*sin(a),z) for d,z in
                 ((-.004,.37),(.028,.37),(.028,.752),(-.004,.752))] for x,y,radius,a in rows]
    m.loft(EDGE,(wrap(-1,1.938)+wrap(1,1.16)[::-1])[::-1],False)
    m.box(BRASS,(0,-2.34,.561),(2.27,.105,.48))
    m.box(EDGE,(0,-2.563,.561),(.86,.358,.47),.057,.032)
    # Etichetta a due inchiostri e scala sulla finestra.
    cutout(m,PAPER,[(x,y+.42) for x,y in rounded(8.54,4.57,.29)],
           [rounded(6.76,2.18,1.024,14)],1.225,1.267)
    m.box(RED,(0,1.93,1.274),(8.51,1.09,.023),.068)
    print_line(m,PAPER,"A   /   PROVA VOCE",-.79,1.958,1.2855,5.69,True,.012)
    print_line(m,PAPER,"60",3.42,1.94,1.2855,1.04,False,.012)
    print_line(m,TEAL,"VOXSHOW    STEREO",0,-1.47,1.267,5.33,True,.014)
    for x in (-3.81,3.81):
        for i in range(8):
            m.box(TEAL,(x,-.831+i*.24,1.271),(.54,.117,.013))
    # Trattini del supporto graduato fra le bobine.
    m.box(TEAL,(0,.57,1.064),(2.07,.75,.139),.056,.025)
    for i in range(-4,5):
        h = .46 if i%2==0 else .26
        m.box(PAPER,(i*.207,.78-h/2,1.141),(.044,h,.018))
    for s in (-1,1):
        for i in range(13):
            m.box(INK,(s*4.59,-1.66+.23*i,1.241),(.35,.061,.043),.02,.012)
    place(m,start,(-35,-12,TOP),yaw=14)


def tickets(m):
    start = len(m.vertices)
    m.box(WOOD,(0,0,.92),(41.8,14.4,1.84),1.22,.31,6)
    m.box(BRASS,(0,0,.91),(41.86,14.46,.16),1.23,.043,6)
    # Origine dell’espositore. Il taglio inferiore tocca la mensola,
    # l’ultimo foglio si appoggia allo schienale inclinato.
    angle = 72
    sn, cs = sin(radians(angle)),cos(radians(angle))
    thick = .048
    for i,slot in enumerate((TEAL,RED,TEAL)):
        x = (i-1)*13.17
        count = (17,14,19)[i]
        j = len(m.vertices)
        m.box(WOOD,(0,5.38,-.625),(11.95,10.76,1.25),.61,.14,6)
        for k in (-1,1):
            a = len(m.vertices)
            screw(m,4.65*k,0,0,.242,k*34)
            place(m,a,(0,9.37,-1.25),180)
        for n in range(count):
            z = n*thick
            # Prolunga il bordo fino alla mensola compensando lo spessore.
            low = -z*cs/sn
            h = 14.19+.078*sin(n*1.67+i*.93)
            w = 5.57+.041*cos(n*2.186)
            outline = [(-w+.18,low),(w-.18,low),(w,low+.18)]
            outline += [(w-.367*sin(a),3.12-.367*cos(a)) for a in [pi*t/10 for t in range(11)]]
            outline += [(w,h-.17),(w-.17,h),(-w+.17,h),(-w,h-.17)]
            outline += [(-w+.367*sin(a),3.12+.367*cos(a)) for a in [pi*t/10 for t in range(11)]]
            outline += [(-w,low+.18)]
            if n==count-1:
                cuts = [[(u+v*.753,g+3.12+.00059*v*v) for u,g in rounded(.42,.075,.035,2)] for v in range(-6,7)]
                cutout(m,PAPER,outline,cuts,z,z+thick)
            else:
                m.loft(PAPER,[[(u,v,b) for u,v in outline] for b in (z,z+thick)],False)
        z = count*thick
        # Contrasto all'interno delle punzonature e bordo di strappo.
        for v in range(-6,7):
            m.box(EDGE,(v*.753,3.12+.00059*v*v,z-thick+.004),(.41,.071,.011),.028)
        m.box(slot,(0,12.41,z+.007),(10.67,2.61,.019),.13)
        print_line(m,PAPER,"VOXSHOW",0,12.46,z+.0165,7.17,False,.024)
        print_line(m,INK,("MATTINA","POMERIGGIO","SERA")[i],0,10.21,z,(6.14,8.48,3.81)[i],True)
        stamp(m,0,7.43,z,1.792,slot,PAPER)
        for k in (-1,1):
            for d in range(3):
                m.box(slot,(k*(3.52+.19*d),7.43+(d-1)*.41,z+.007),(2.18-.38*d,.108,.018))
            m.box(slot,(k*5.21,7.26,z+.007),(.074,7.23,.018))
        print_line(m,INK,"POSTO UNICO",0,4.63,z,7.02)
        print_line(m,slot,"N. 0"+str(2384+137*i),0,1.84,z,7.43)
        m.box(slot,(0,.57,z+.007),(9.96,.29,.018))
        # Due archetti ripiegati fra mensola e schienale.
        for s in (-1,1):
            t = z+.188
            m.tube(BRASS,[(s*u,v,w,.184) for u,v,w in
                ((4.44,-t*cs/sn-.07,t),(4.44,2.34,t),(4.5,2.56,t),
                 (4.72,2.66,t),(5.82,2.66,t),(6.03,2.66,t-.072),
                 (6.12,2.66,t-.28),(6.12,2.66,-.49),(6.06,2.66,-.64),(5.84,2.66,-.72))],16)
        place(m,j,(x,-1.62,1.84),tilt=angle)
    place(m,start,(49.1,14.89,TOP),yaw=4)


def build(name):
    m = Model()
    grain, groups = [], {}
    for key, fn in (("mobile", lambda m: cabinet(m,grain)), ("targa",emblem),
                    ("retro",lambda m: cupboards(m,grain)),("registro",register_book),
                    ("penna",pen),("campanello",bell),("cassetta",cassette),("biglietti",tickets)):
        a = len(m.vertices)
        fn(m)
        groups[key] = (a,len(m.vertices))
    obj = m.finish(name, 340000)
    uv = obj.data.uv_layers.active
    for a,b,seed,curved in grain:
        first = obj.data.polygons[a].vertices
        tangent = (m.vertices[first[0]]-m.vertices[first[1]]).normalized()
        for p in obj.data.polygons[a:b]:
            if abs(p.normal.z)>.94:
                continue
            for k in p.loop_indices:
                x,y,z = m.vertices[obj.data.loops[k].vertex_index]
                transverse = x*tangent.x+y*tangent.y if curved else x
                uv.data[k].uv = (z*.01+.245*sin(seed*76.32), transverse*.01+.348*cos(seed*8.01))
    # Proiezione cilindrica sul bronzo della campana, senza cambio di asse in curva.
    a,b = groups["campanello"]
    for p in obj.data.polygons:
        if not a <= p.vertices[0] < b:
            continue
        if abs(p.normal.z)>.999:
            continue
        u0 = None
        for k in p.loop_indices:
            x,y,z = m.vertices[obj.data.loops[k].vertex_index]
            u = atan2(y+15,x-54)/tau
            if u0 is None:
                u0 = u
            uv.data[k].uv = ((u+round(u0-u))*.32,(z-104)*.033)
    # I gruppi di controllo preservano la gerarchia e il numero di mesh.
    for key,(a,b) in groups.items():
        obj.vertex_groups.new(name=key).add(list(range(a,b)),1.,'REPLACE')
    for index, profile in enumerate((((0,14),(10,19),(98.8,19)), ((98.8,22.8),(TOP,22.8)))):
        hull = Model()
        hull.loft(WOOD,[rim(z,r,5) for z,r in profile])
        hull.finish(f"UCX_{name}_{index:02}",160).data.materials.clear()
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
