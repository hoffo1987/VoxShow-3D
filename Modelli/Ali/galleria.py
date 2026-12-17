"""Falegnameria delle due ali. Origine sul pavimento in asse alla porta, cm."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


OAK, WOOD, GOLD, BRONZE = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, TEAL, PAPER, GLOW = "MI_Schermo", "MI_Petrolio", "MI_Avorio", "MI_Opale"
LIGHT, RED, BLUE, YELLOW = "MI_LED", "MI_Argilla", "MI_Smalto", "MI_Ocra"
FELT, FABRIC, RUG = "MI_Parete", "MI_Tela", "MI_Tela"


def panel(m, mat, x, y, z, width, height, depth, radius=0, roll=0, steps=3):
    m.box(mat, (x, y, z), (width, height, depth), radius, roll, steps, (90, 0, 0))


def lamp(m, x, side, height, tall):
    # Lanterna flautata, due ghiere tornite con fissaggi arretrati.
    y = side*171
    h = 25 if tall else 19
    panel(m, OAK, x, side*176.1, height, 23, 2*h+25, 4, 10, .45, 6)
    panel(m, GOLD, x, side*173.7, height, 20, 2*h+21, 1, 9.5, .21, 6)
    panel(m, BRONZE, x, side*173, height, 18.1, 2*h+19, .9, 8.9, .18, 6)
    y -= side*7.2
    m.rod(GLOW, (x,y,height-h), (x,y,height+h), 6.3, 32)
    for i in range(-4, 5):
        a = i*math.pi/8
        px, py = x+6.46*math.sin(a), y-side*6.46*math.cos(a)
        mat = GOLD if not i%2 else LIGHT
        m.rod(mat,(px,py,height-h),(px,py,height+h),.31 if i%2 else .41,8)
    for s in (-1, 1):
        m.rod(BRONZE, (x,side*174,height+s*(h+2)), (x,y,height+s*(h+2)), 2.45)
        for t, r, d, mat in ((0,7.1,1.35,GOLD),(2.1,7.35,3.2,BRONZE),
                             (3.9,7.6,.8,GOLD),(5.4,5.1,2.4,OAK),(6.9,2.9,1,GOLD)):
            z = height+s*(h+t)
            m.rod(mat,(x,y,z-d/2),(x,y,z+d/2),r,24)


def mouldings(m, side, spans, fluted):
    # Profili continui eccetto il vano. Ombra fra i listelli, gola per la luce.
    for a,b in spans:
        x = (a+b)/2
        w = b-a
        for mat, z, h, d in ((BLACK,41,82,2.5),(OAK,6,11.3,5.3),(GOLD,12,1.1,5.5),
                              (OAK,79,6,5.8),(GOLD,82.4,1.25,6.1),(WOOD,84.6,3.3,7.3),
                              (BRONZE,87,1.6,4.7)):
            m.box(mat,(x,side*(180-d/2),z),(w-.15,d,h))
        n = round(w/(5.8 if fluted else 29))
        for i in range(n):
            px = a+w*(i+.5)/n
            m.box(WOOD if (i%6==1 or not fluted) else OAK,
                  (px,side*176.95,44.2),(w/n-(.68 if fluted else .4),2.33,63.9),.77,0,2)
            if not fluted:
                panel(m, OAK, px,side*175.74,44.2,w/n-4.1,58,.93,1.65)
    for mat, z, h, d in ((GOLD,276.6,1.2,4.4),(WOOD,279,3.7,5.6),(OAK,285,8.5,6.2),
                         (GOLD,289.5,.9,6.7),(BLACK,303,26.8,4.9),(LIGHT,293.4,3.7,5.4),
                         (WOOD,297.6,4.6,8.2),(OAK,305.6,11.6,11.6),
                         (GOLD,312,1.2,12.1),(BRONZE,316.1,7,14.4)):
        m.box(mat,(0,side*(180-d/2),z),(899.9,d,h))


def wall(m, night):
    mouldings(m,-1,[(-450,-58),(58,450)],not night)
    def upholster(x1,x2,z1,z2,n,mat=FELT):
        dx = (x2-x1)/n
        for i in range(n):
            panel(m,mat,x1+(i+.5)*dx,-179,(z1+z2)/2,dx-.71,z2-z1,2.4,1.3,.52)
    upholster(-450,-176,87.6,277,4)
    upholster(-176,-62,87.6,277,1,FABRIC)
    upholster(355,450,87.6,277,2)
    upholster(72,355,246,277,3)
    upholster(72,355,87.6,109,3)
    upholster(-65,72,225,277,1)
    # Pilastre di noce sullo stipite, battuta libera per anta e maniglia.
    for s in (-1,1):
        for x,d,w,mat in ((61,4.6,9.5,OAK),(58,5.45,2,GOLD),(64,6,3.5,WOOD),
                          (68,5.5,3.9,OAK),(70,5.9,.95,GOLD)):
            m.box(mat,(s*x,-180+d/2,112.5),(w,d,224.9),min(.45,w*.35))
        panel(m,BRONZE,s*63.9,-176,10,15.4,19.5,7.8,1.6,.25)
        panel(m,GOLD,s*63.9,-175.74,20.1,15.8,1.27,8.2,.5)
    for mat,z,w,h,d in ((OAK,227,144,10,6),(GOLD,223,142,1.5,6.8),
                         (WOOD,231.7,150,3.6,8),(GOLD,234,147,1.1,7.4)):
        panel(m,mat,0,-180+d/2,z,w,h,d,.5)
    # Vetro preesistente 262 x 122. La cornice nuova avvolge il fermavetro.
    for s in (-1,1):
        for dx,d,mat,w in ((137,4.3,OAK,6.8),(139.5,5,GOLD,1.66),(141,4.5,WOOD,1.18)):
            m.box(mat,(213+s*dx,-180+d/2,178),(w,d,136.5),min(.4,w/3))
        for dz,d,mat,h in ((65,4.2,OAK,5.2),(67,5.3,GOLD,1.6),(68.7,4.5,WOOD,2)):
            m.box(mat,(213,-180+d/2,178+s*dz),(284,d,h))
    m.box(WOOD,(213,-174.45,108),(288,11.3,3.2),1.3,.7)
    panel(m,BRONZE,213,-175.99,98.2,237,13,4.2,5,.51)
    for j in range(38):
        panel(m,GOLD if j in (0,37) else BLACK,213+(j-18.5)*6,-173.71,98.2,2.6,9,.59,1.1)
    # Placca smaltata e borchie. La spia funzionale resta indipendente.
    for mat,y,w,h,t,r in ((OAK,-176,72,91,4,11),(GOLD,-173.58,68,87,1.31,9.4),
                          (BLACK,-172.65,64.9,84.1,.94,8),(TEAL,-172.08,61.9,81.1,.49,7)):
        panel(m,mat,-115,y,158.5,w,h,t,r,min(.24,t*.38),6)
    for s in (-1,1):
        for z in (123.5,193.5):
            x=-115+s*25.8
            m.rod(GOLD,(x,-172,z),(x,-171.3,z),1.1)
            panel(m,BRONZE,x,-171.26,z,1.47,.24,.14)
        panel(m,GOLD,-115+s*13,-171.74,143,18,.74,.36,.25)
    m.rod(GOLD,(-115,-172,143),(-115,-171.4,143),1.81,4)
    for x in (-398,-177,358):
        panel(m,OAK,x,-177,182,6.9,188,4.35,1,.25)
        panel(m,GOLD,x,-174.64,182,.82,187,.68,.23)
    lamp(m,399,-1,181,night)
    # Tessitura verticale progressiva fra l'applique e la targa.
    for i in range(17):
        x=-369+i*10.4
        h=44+90*(.5+.5*math.sin(.53*i+(1.84 if night else 0)))
        panel(m,WOOD if i%4 else GOLD,x,-176.21,183,3.9 if i%4 else 1.86,h,3.7,.89,.34)
    lamp(m,-287,-1,181,not night)


def gallery(m):
    # Un fondale sottile dietro gli arredi, boiserie sotto il polittico.
    mouldings(m,1,[(-450,-334),(-36,450)],True)
    panel(m,TEAL,-185,179.1,137,298,274,2.2,3)
    for x,w,n in ((-392,116,2),(207,486,6)):
        for j in range(n):
            panel(m,FELT,x+w*((j+.5)/n-.5),178.84,181.6,w/n-.79,189.5,2.72,1.38,.49)
    for x in (-337,-33):
        panel(m,OAK,x,176.63,138,9.1,275,6.94,1.4,.48)
        panel(m,GOLD,x,172.88,138,2.34,274,.85,.82)
    panel(m,OAK,-185,175,261,301,17,10.2,2.2,.71)
    panel(m,GOLD,-185,169.6,261,290,1.35,.96,.53)
    m.box(LIGHT,(-185,172,252.1),(272,4.3,1.24),.4)
    for x in (-395,1,385):
        lamp(m,x,1,174,x!=1)


def arch(m, night):
    # Le sezioni seguono le due tangenti dell'arco a manico di paniere.
    radius = 72 if night else 53
    crown = 293 if night else 288
    a = 169-radius
    spring = crown-radius

    def ribbon(mat,x,width,offset,depth):
        path = [(-169,0,0)]
        for i in range(19):
            t = math.pi*i/36
            path.append((-a-radius*math.cos(t),spring+radius*math.sin(t),t))
        for i in range(19):
            t = math.pi*(18+i)/36
            path.append((a-radius*math.cos(t),spring+radius*math.sin(t),t))
        path.append((169,0,math.pi))
        m.loft(mat,[[(x+dx*width/2, y+(offset+dy*depth/2)*math.cos(t),
                      z-(offset+dy*depth/2)*math.sin(t))
                     for dx,dy in ((1,1),(-1,1),(-1,-1),(1,-1))]
                    for y,z,t in path],False)
    ribbon(OAK,0,16.3,-1,14.4)
    ribbon(BRONZE,0,14.3,6.65,1.45)
    ribbon(LIGHT,0,2.4,7.63,.69)
    for s in (-1,1):
        ribbon(WOOD,8.48*s,1.02,-.6,13)
        ribbon(GOLD,8.96*s,.53,4.24,2.37)
        ribbon(GOLD,6*s,1.42,7.37,1.03)
        ribbon(GOLD,9*s,.49,-5.51,1.34)
        for z,h,w,d,mat in ((7,13.4,24,20,BRONZE),(14.6,2,24.5,20.5,GOLD),
                            (22,13,22,18.3,WOOD),(29.2,1.3,22.3,19,GOLD),
                            (spring-10,15,20,18,OAK),(spring-18,1.4,21,19,GOLD),
                            (spring-2,2,21.5,20,GOLD)):
            m.box(mat,(0,168.83*s,z),(w,d,h),1.2,.3)
        for j in range(3):
            y=(169+(j-1)*3.58)*s
            for sign in (-1,1):
                m.rod(GOLD if j==1 else WOOD,(9*sign,y,29),(9*sign,y,spring-18),1.24,10)
    # Traverso d'attacco al soffitto.
    m.box(BRONZE,(0,0,(crown+320)/2+3.03),(13,329,(320-crown)-6.5))
    for sign in (-1,1):
        m.box(GOLD,(sign*6.66,0,crown+10),(1,320,1.3))


def blade(m, long):
    def plate(mat,x,w,h,t,r):
        m.box(mat,(x,0,0),(w,h,t),r,min(.38,t*.28),6,(90,0,90))
    width,h,r = (196,65,21) if long else (72,51,13)
    plate(OAK,0,width,h,8.9,r)
    for s in (-1,1):
        plate(GOLD,s*4.68,width-2,h-2,1.5,r-.8)
        plate(BRONZE,s*5.45,width-5.3,h-5.3,1,r-2)
        plate(LIGHT,s*6,width-8,h-8,.61,r-3)
        plate(TEAL,s*6.45,width-9.85,h-9.85,.85,r-4)
        if long:
            y=s*64
            m.rod(GOLD,(0,y,31),(0,y,50.4),1.56,20)
            for z in (34,48):
                m.rod(BRONZE,(0,y,z-2),(0,y,z+2),3.69,20)
            for z in (-19,19):
                m.box(GOLD,(s*7,0,z),(.68,114,1.15))
        else:
            for z in (-14,14):
                m.rod(GOLD,(s*7,s*24,z),(s*7.3,s*24,z),1,12)
            m.rod(GOLD,(0,34,s*14),(0,48,s*14),2.42,16)
    if not long:
        m.box(OAK,(0,45,0),(16,57,4),5,.8,4,(90,0,0))
        m.box(GOLD,(0,42.7,0),(12,52,1.32),4,.42,4,(90,0,0))


def floor(m):
    # Lati a spina ungherese. Le teste vengono tagliate sul limite della campata.
    m.box(RUG,(0,0,.358),(900,192,.684))
    for s in (-1,1):
        for y,w,mat,h in ((95.78,.41,YELLOW,.74),(96.8,1.6,BRONZE,.55),
                          (98.84,2.46,GOLD,.54),(103.1,5.9,OAK,.515),
                          (106.6,.89,GOLD,.51),(169,3.8,OAK,.515),(174.52,6.9,WOOD,.49)):
            m.box(mat,(0,y*s,h/2),(899.98,w,h))
        for i in range(-1,30):
            # La diagonale di 30 cm coincide con il passo. Nessuna punta residua.
            lo = -450+i*30
            points = [(max(-450,lo+.14),107.15),(min(450,lo+29.86),107.15),
                      (min(450,lo+59.86),167),(max(-450,lo+30.14),167)]
            if i==-1:
                points = [(-450,107.43),(-420.14,167),(-450,167)]
            if i==29:
                points = [(420.14,107.15),(450,107.15),(450,166.72)]
            if s<0:
                points.reverse()
            mat = [WOOD,WOOD,OAK,"MI_Miele",WOOD,OAK,WOOD][(i*5+s)%7]
            m.loft(mat,[[(x,y*s,z) for x,y in points] for z in (.016,.5)],False)


def floor_uv(obj):
    uv = obj.data.uv_layers.active
    for p in obj.data.polygons:
        if abs(p.normal.z)<.99:
            continue
        slot = obj.data.materials[p.material_index].name
        for i in p.loop_indices:
            x,y,_ = obj.data.vertices[obj.data.loops[i].vertex_index].co
            if slot==RUG:
                uv.data[i].uv = (x/9+.5, y/1.92+.5)
            elif 1.07<abs(y)<1.675:
                # Chiusura della venatura sulla singola tavola, senza continuità fra doghe.
                board = round((p.center.x-.5*abs(p.center.y))/.3)
                uv.data[i].uv = (.448*x+.894*abs(y)+.763*board,.894*x-.448*abs(y)+.357*board)


def frieze(m, night):
    """Quattro vedute per lato. Intarsi su piani diversi, senza immagini sovrapposte."""
    for j in range(4):
        offset = 188+900*j
        idx = j+4*night
        sign = (-1)**idx
        def strip(mat, layer, x, z, w, h):
            panel(m, mat, offset+x,174-layer*.21,z+166,w,h,.28)
        def cut(mat, layer, points):
            # Il fronte del rilievo guarda verso -Y.
            pts = [(offset+x,166+z) for x,z in points]
            if sum(x*z2-x2*z for (x,z),(x2,z2) in zip(pts,pts[1:]+pts[:1]))<0:
                pts.reverse()
            m.loft(mat,[[(x,174-layer*.21+d,z) for x,z in pts] for d in (.14,-.14)],False)

        sky = (YELLOW,"MI_Ceramica","MI_Miele",RED,BLUE,TEAL,BLACK,TEAL)[idx]
        for mat,y,w,h,t,r in ((OAK,175.89,306,145,3.8,5.6),(GOLD,173.92,299,139,.95,3),
                              (BRONZE,173.4,296,136,.63,2)):
            panel(m,mat,offset,y,166,w,h,t,r,.19)
        strip(sky,5,0,0,290,130)
        x = (-76,53,-29,84,-58,17,-90,66)[idx]
        z = (17,31,27,6,9,24,39,35)[idx]
        r = (36,23,32,39,34,25,17,21)[idx]
        for layer,mat,rad in ((6,GOLD,r+1.55),(7,sky,r+.72),(8,PAPER if night or j!=1 else RED,r)):
            y = 174-layer*.21
            m.rod(mat,(offset+x,y+.14,166+z),(offset+x,y-.14,166+z),rad,56)
        if night:
            for i in range(21):
                u,v = (73*i+28*j)%274-137,(27*i+j*14)%49+10
                if math.hypot(u-x,v-z)>r+6:
                    h = 2 if i%4 else 4
                    cut(PAPER,8,[(u-h*.38,v),(u,v+h),(u+h*.38,v),(u,v-h)])
        else:
            for i in range(5):
                strip(PAPER,9,((j+2)*51+i*61)%225-112,54-(i*11+j*16)%42,12+6*i,1.35)
        for k,mat in enumerate((BLUE if not night else FABRIC,TEAL if not night else BLACK)):
            ridge = [(-145,-27)]
            for p in range(11):
                u = -145+p*29
                v = -6+14*math.cos(1.2*p+j+k)+9*math.sin(1.7*p+idx)+17*abs(u)/145-13*k
                ridge.append((u,max(-23,v)))
            cut(mat,10+k,ridge+[(145,-27)])
        strip(BLUE if j%2 else TEAL,12,0,-43,290,44)
        strip(GOLD,13,0,-21,290,1.1)
        for i in range(10):
            strip(PAPER if i%2 else YELLOW,14,x+4*math.cos(i*2),-25-i*4,50-4.5*i,1.55)
        for i in range(21):
            strip(BLACK if night else "MI_Ceramica",13,(i*57+idx*31)%257-127,
                  -27-(i*17)%36,8+(i*3)%17,.86)
        if j in (0,3):
            # La lanterna del molo e i tetti del porto.
            base = -87 if j==3 else 82
            for i in range(6):
                u = base+sign*(i-2.5)*16
                v = -8+(i*13+idx*6)%15
                strip((RED,OAK,YELLOW)[i%3],15,u,(v-24)/2,15.9,v+24)
                cut(BLACK,16,[(u-8,v),(u,v+8),(u+8,v)])
                for dx in (-4,3):
                    strip(PAPER,16,u+dx,v-6,3,6)
            a = base+sign*7
            cut(PAPER,17,[(a-12,-26),(a-5,28),(a+5,28),(a+12,-26)])
            strip(RED,18,a,15,12,9)
            strip(BLACK,18,a,27,21,4)
            strip(YELLOW,18,a,34,12,10)
            cut(BLACK,19,[(a-11,39),(a,49),(a+11,39)])
            strip(BLACK,19,a,-16,5,16)
        elif j==1:
            for a,h in ((-72,59),(-24,37),(106,24)):
                cut(RED,15,[(a-19,-29),(a+20,-29),(a+12,-36),(a-14,-36)])
                cut(PAPER,15,[(a-2,-25),(a-2,h-27),(a-h*.47,-25)])
                cut(YELLOW,15,[(a+2,-25),(a+2,h-20),(a+h*.28,-25)])
        else:
            # Ponti del traghetto e fumaiolo.
            a=29 if night else 61
            cut(BLACK,15,[(a-72,-18),(a+72,-18),(a+57,-36),(a-63,-36)])
            strip(RED,16,a-2,-30,123,3)
            for k in range(3):
                strip(PAPER,15,a,12*k-12,112-24*k,11.9)
                for q in range(9-2*k):
                    strip(TEAL,16,a+12*(q-4+k),12*k-12,8,7)
            strip(BLACK,16,a+13,26,15,17)
            strip(RED,17,a+13,30,15,5)
            strip(BLACK,16,a-23,27,1.8,19)
            cut(RED,17,[(a-23,30),(a-23,36),(a-40,33)])
        for s in (-1,1):
            m.box(GOLD,(offset,171.6,166+s*65.6),(292,3.8,1.86))
            m.box(GOLD,(offset+s*145.7,171.6,166),(1.72,3.8,131))
        for i in range(3):
            u,v = (42-18*i if x<0 else -92+18*i),41-7*(i%2)
            for s in (-1,1):
                cut(BLACK if not night else GOLD,20,[(u,v),(u+s*9,v+5),(u,v-3)])


def build(name):
    m = Model()
    part = name.removeprefix("SM_")
    night = part.endswith("Cabina")
    if part.startswith("Parete"):
        wall(m, night)
    elif part.startswith("Arco"):
        arch(m, night)
    elif part=="QuintaMostre":
        gallery(m)
    elif part=="DogaCorsia":
        floor(m)
    elif part.startswith("Fregio"):
        frieze(m, part.endswith("Notte"))
    elif part in {"Segnastudio","TestataAli"}:
        blade(m, part=="TestataAli")
    else:
        raise ValueError(name)
    obj = m.finish(name, 50000)
    if part=="DogaCorsia" and hasattr(obj, "data"):
        floor_uv(obj)
    return obj
