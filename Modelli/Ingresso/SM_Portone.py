"""096 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Portone fisso del foyer. Quote in centimetri, D = -Y verso la sala.
"""
import sys
from math import cos, pi, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from SM_VoxShow import lettering, xy
from SM_Accordo import Relief, turn, sector, screw as slot_head
from rilievi_setto import surface

# I metodi per l'anta mobile restano quelli del battente esistente.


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


# Il dorso poggia sulla spalla. Luce grezza 208 x 222, finita 204,92 x 221,6.
WALL = 4.55
CLEAR = 102.46


def slab(a, key, slot, x, z, back, front, w, h, radius, roll, *parents):
    a.block(slot,x,z,back,front,w,h,radius,roll,4)
    return a.mark(key,*parents)


def plate(a, key, slot, x, z, profile, parent, hole=False, n=64):
    a.lathe(slot,x,z,profile,n,hole)
    return a.mark(key,parent)


def flutes(a, key, support, x, low, high, width, top, bottom, count, d, transom=False):
    """Le tre battute sono concentriche. La lastra ha il retro piano."""
    def shape(t,b):
        return arch_points(x,low,high,width,top,bottom,b,-d-t)
    a.m.loft(INK,[shape(t,b) for t,b in ((0,-.7),(.07,-.82),(.18,-.82),(.24,-.68))])
    bed=a.mark(key+'.seal',support)
    # La battuta piana dell'ottone sostiene anche la griglia sopra le coste.
    for slot,edge,profile in (
        (BRONZE,'edge',[(.24,-.5),(.32,-.61),(.51,-.61),(.62,-.52),(.62,2.1),(.24,2.1)]),
        (BRASS,'brass',[(.62,-.37),(.73,-.49),(1.85,-.49),(1.99,-.42),
                        (2.04,-.29),(2.04,1.22),(1.95,1.35),(1.64,1.64),(.62,1.64)]),
        (BRONZE,'bead',[(.62,1.74),(1.58,1.74),(1.68,1.89),(1.27,2.1),(.62,2.1)])):
        ring=[shape(t,b) for t,b in profile]
        start=len(a.m.faces)
        a.m.loft(slot,ring,closed=True)
        for k,((t,_),(u,_)) in enumerate(zip(profile,profile[1:]+profile[:1])):
            if t==u:
                n=len(ring[0])
                a.m.surface[start+k*n:start+(k+1)*n]=[(slot,False)]*n
        token=a.mark(key+'.'+edge,bed if edge=='edge' else base)
        if edge=='edge':
            base=token
        elif edge=='brass':
            rim=token
    # Seguire i raccordi con campioni più fitti in prossimità delle tangenti.
    inset=2.27
    half=width/2-inset
    panes=[]
    knots=set(half*(2*i/(12*count)-1) for i in range(12*count+1))
    for radius in (top,bottom):
        for j in range(1,17):
            dx=half-(radius-inset)*(1-cos(j*pi/32))
            if min(abs(dx-q) for q in knots)>.05:
                knots.update((-dx,dx))
    for u in sorted(knots):
        def sag(r):
            dx=max(0,abs(u)-width/2+r)
            return r-sqrt(max(0,(r-inset)**2-dx**2))
        front=d+min(1.42,1.29-.286*cos(pi*count*(u/half+1)))
        if transom:
            k=max(0,min(1,(abs(u)-48)/12))
            front=d+1.42+(front-d-1.42)*k*k*(3-2*k)
        b,c=low+sag(bottom),high-sag(top)
        panes.append([(x+u,-front,b),(x+u,-d-.24,b),(x+u,-d-.24,c),(x+u,-front,c)])
    start=len(a.m.faces)
    slot='MI_Smalto' if transom else GLASS
    a.m.loft(slot,panes,False)
    for k in range(len(panes)-1):
        a.m.surface[start+4*k+3]=(slot,True)
    return rim,a.mark(key+'.pane',bed)


def burst(a, key, x, z, d, w, h, parent):
    # La cuspide non rientra mai in se stessa alle estremità.
    ring=[(w*cos(t)**3,h*sin(t)**3) for t in (tau*i/40 for i in range(40))]
    a.m.loft(BRASS,[[(x+u*s,-d-j,z+v*s) for u,v in ring]
                    for s,j in ((.965,0),(1,.075),(.93,.18),(.66,.32),(.43,.39))])
    return a.mark(key,parent)


def ornament(a, key, x, z, d, bars):
    ring=plate(a,key+'.disc',BRASS,x,z,[(d,9.78),(d+.06,10.05),(d+.2,10.14),
        (d+.59,10.14),(d+.72,10.03),(d+.81,9.76)],bars[0],False,96)
    a.spans[-1]=(ring,len(a.m.vertices),tuple(bars))
    glass=plate(a,key+'.enamel',INK,x,z,[(d+.81,9.53),(d+.93,9.46),(d+1,9.3)],ring)
    for i,r in enumerate((6.72,8.88)):
        plate(a,f'{key}.bezel.{i}',BRASS,x,z,
              [(d+1,r+.14),(d+1.13,r+.14),(d+1.19,r),(d+1.13,r-.14),(d+1,r-.14)],glass,True)
    for i in range(8):
        t=tau*(i+.5)/8
        slot_head(a,f'{key}.screw.{i}',x+7.82*cos(t),z+7.82*sin(t),d+1,t,glass,r=.49)
    for j in range(24):
        t=tau*(j+.5)/24
        dx=x+5.68*cos(t)
        dz=z+5.68*sin(t)
        a.m.box(BRASS,(dx,-d-1.07,dz),(.88 if j%3==1 else .49,.16,.14),.071,.041,3,(90,-t*180/pi,0))
        a.mark(f'{key}.tick.{j}',glass)
    burst(a,key+'.star',x,z,d+1,4.52,6.03,glass)


def grille(a, key, x, rim):
    # Appoggi di testa sulle fasce piane del fermavetro.
    bars=[]
    for j,(z,h) in enumerate(((108,.59),(111,1.79),(114,.59))):
        bars.append(slab(a,f'{key}.rail.{j}',BRASS,x,z,4.84,5.28,48.36,h,.263,.102,rim))
    for s in (-1,1):
        post=slab(a,f'{key}.post.{s}',BRASS,x+17*s,122,5.28,5.86,
                  .93,136,.429,.2,*bars)
        for j,z in enumerate((56.5,186.5)):
            shoe=slab(a,f'{key}.shoe.{s}.{j}',BRONZE,x+17*s,z,5.86,6.11,1.49,4.75,.693,.08,post)
            slot_head(a,f'{key}.stud.{s}.{j}',x+17*s,z,6.11,z,shoe,r=.49)
    ornament(a,key+'.locket',x,111,5.28,bars)
    # Sole semicircolare in ottone su fondo brunito.
    king=slab(a,key+'.spring',BRASS,x,189.7,5.86,6.34,36.57,1.4,.616,.18,
              key+'.post.-1',key+'.post.1')
    shape=[(x+18.28*cos(i*pi/96),189.7+18.28*sin(i*pi/96)) for i in range(97)]
    contour=surface(shape)
    a.pierced(BRONZE,[(d,contour(b)) for d,b in ((6.34,.08),(6.45,0),(6.59,.07))])
    sun=a.mark(key+'.fan',king)
    for j in range(11):
        u=pi*(j+.5)/11
        a.pierced(BRASS,[(d,[turn(sector(5.97,17.41,.108,u,.34,b),x,189.7,0)])
                          for d,b in ((6.59,0),(6.72,.041),(6.81,-.036),(6.84,-.16))])
        a.mark(f'{key}.ray.{j}',sun)
    cap=[(x+5.51*cos(i*pi/48),190+5.51*sin(i*pi/48)) for i in range(49)]
    a.m.loft('MI_Ocra',[[(x+(u-x)*s,-d,190+(v-190)*s+.45*(1-s))
                          for u,v in cap] for d,s in ((6.59,.97),(6.71,1),(6.89,.93),(6.97,.81))])
    a.mark(key+'.dawn',sun)


def side_panel(a, s):
    x=s*137.73
    key=f'jamb.{s}'
    board=slab(a,key,WOOD,x,110.8,-WALL,2.8,70.54,221.6,0,0)
    for k,u in enumerate((107.46,168)):
        pillar=key+'.'+str(k)
        post=slab(a,pillar,WOOD,s*u,117.8,2.8,6.53,10,207.6,.89,.28,board)
        shoe=slab(a,pillar+'.shoe',BRASS,s*u,7,2.8,6.76,10,14,.64,.19,board,post)
        for z in (2,12):
            slot_head(a,f'{pillar}.foot.{z}',s*u,z,6.76,u+z,shoe,r=.534)
        for z in (15.66,218.61):
            band=slab(a,f'{pillar}.band.{z}',BRASS,s*u,z,6.53,7.27,
                      9.18,1.58,.44,.144,post)
            slab(a,band+'.line',BRONZE,s*u,z,7.27,7.34,8.35,.265,.12,.021,band)
        for dx in (-2.62,2.62):
            rail=slab(a,f'{pillar}.groove.{dx}',BRONZE,s*u+dx,116.8,6.53,6.82,
                      .74,197.44,.34,.12,post)
            slab(a,rail+'.inlay',BRASS,s*u+dx,116.8,6.82,6.93,.208,193.5,.098,.045,rail)
        spine=slab(a,pillar+'.spine',BRASS,s*u,116.92,6.53,6.89,1.83,198.8,.87,.16,post)
        for z in (19,89,145,214):
            slot_head(a,f'{pillar}.stud.{z}',s*u,z,6.89,u+z,spine,r=.567)
    rim,_=flutes(a,key+'.light',board,x,50,211.5,48,21,7,14,2.8)
    grille(a,key+'.screen',x,rim)
    # Canne di noce con dorso piano sulla lastra brunita.
    bed=slab(a,key+'.plinth',BRONZE,x,32.25,2.8,3.22,48,27.5,.73,.11,board)
    for i in range(12):
        cx=x+(i-5.5)*3.95
        profile=[(cx+1.86*cos(t),-3.22+1.15*sin(t))
                 for t in (pi+j*pi/16 for j in range(17))]
        a.m.loft(WOOD,[[(u,v,z) for u,v in profile] for z in (19.8,44.7)])
        a.mark(f'{bed}.reed.{i}',bed)
    for z in (19.16,45.34):
        slab(a,f'{bed}.sill.{z}',BRASS,x,z,3.22,4.59,47.8,1.26,.327,.121,bed)
    shoe=slab(a,key+'.kick',BRASS,x,7,2.8,3.64,50.2,14,.88,.18,board)
    for dx in (-22.44,0,22.44):
        for z in (1.87,12.13):
            slot_head(a,f'{shoe}.screw.{dx}.{z}',x+dx,z,3.64,x+dx-z,shoe,r=.495)
    slab(a,key+'.base',BRONZE,x,15.46,2.8,3.19,50.31,.91,.35,.08,board)
    return board


def brand(a, pane):
    # Le stesse curve vettoriali del marchio sul setto. La spia di lacca
    # ha una ghiera distinta e i quattro riferimenti del mirino.
    def place(p):
        return ((p[0]+.4025)*.505,260.5+p[1]*.505)
    parts=iter(('V','X','REC','S','H','O','W'))
    def sign(points,slot,holes):
        key=next(parts)
        shape=surface(list(map(place,points)),[list(map(place,h)) for h in holes])
        small=slot=='MI_Ocra'
        d=7.49 if small else 7.72
        a.pierced(BRASS,[(t,shape(r)) for t,r in
                         ((6.92,.109),(7.02,0),(d-.14,0),(d,.056))])
        edge=a.mark('logo.'+key,pane)
        a.pierced(slot,[(d,shape(.122)),(d+.09,shape(.134)),(d+.12,shape(.182))])
        a.mark(edge+'.face',edge)
    lettering(a.m,False,relief=sign)
    x,z=place(xy((501,300)))
    ring=plate(a,'logo.bezel',BRASS,x,z,[(6.92,3.5),(7.11,3.63),(7.84,3.63),(7.97,3.42)],pane)
    plate(a,'logo.jewel','MI_InOnda',x,z,[(7.97,3.23),(8.11,3.24),(8.36,2.87),
          (8.55,2.36),(8.67,1.71),(8.73,.8),(8.74,.26)],ring)
    for j in range(4):
        w,h=(1.87,.55) if j%2==0 else (.55,1.87)
        slab(a,f'logo.tick.{j}','MI_InOnda',x+14.54*cos(j*pi/2),z+14.54*sin(j*pi/2),
             6.92,7.62,w,h,.249,.087,pane)


def transom(a, jambs):
    board=slab(a,'head',WOOD,0,259.8,-WALL,5.5,346,76.4,.95,.155,*jambs,*(f'{j}.{i}' for j in jambs for i in (0,1)))
    rim,pane=flutes(a,'smoke',board,0,228,292,325,17,17,74,5.5,True)
    brand(a,pane)
    for s in (-1,1):
        key=f'head.{s}'
        x=s*137.73
        # Piedini sul culmine della costa.
        crests=[(325/2-2.27)*((2*k+1)/74-1) for k in range(74)]
        supports=[]
        for j in (-1,0,1):
            z=260+j*4.1
            start=46.5+abs(j)*11
            end=159.91
            pins=[]
            for n,u in enumerate((start+2,112,155)):
                pos=min(crests,key=lambda h:abs(h-s*u))
                pin=plate(a,f'{key}.pin.{j}.{n}',BRONZE,pos,z,
                          [(6.92,.925),(7.13,.91),(7.36,.74)],pane,False,24)
                pins.append(pin)
            supports.append(slab(a,f'{key}.rail.{j}',BRASS,s*(start+end)/2,z,7.36,
                                 7.86,end-start,1.04 if j==0 else .58,.25,.097,*pins))
        a.lathe(BRASS,x,260,[(7.86,9.23),(8.07,9.39),(8.42,9.39),
                (8.51,9.24),(8.51,8.51),(8.42,8.37),(7.86,8.37)],72,True)
        a.mark(key+'.eye',*supports)
        burst(a,key+'.star',x,260,7.86,4.73,7.18,supports[1])
        a.spans[-1]=(key+'.star',len(a.m.vertices),tuple(supports))
    slab(a,'head.sill',BRASS,0,221.96,5.5,7.36,344,.67,.23,.077,board)
    for z in (224.12,295.56):
        line=slab(a,f'head.line.{z}',BRONZE,0,z,5.5,7.24,344,2.04,.61,.22,board)
        slab(a,line+'.bead',BRASS,0,z,7.24,7.99,342.5,1.16,.52,.217,line)
    crown=slab(a,'head.cornice',WOOD,0,299.58,-2,11,351.6,3.16,1.3,.47,board)
    slab(a,'head.cornice.cap',BRASS,0,301.76,-1.27,11.44,350,1.2,.53,.209,crown)
    slab(a,'head.lamp',LIGHT,0,297.66,7.21,9.64,337,.68,.283,.11,crown)


def hinge(a,s,z,lining):
    key=f'{lining}.hinge.{z}'
    x=s*HALF
    y=HINGE
    def lathe(name,slot,profile,*parents,closed=False):
        rings=[]
        for h,r in profile:
            ring=[]
            for j in range(32):
                u=x+r*cos(j*tau/32)
                # Collo con spianatura di appoggio sulla piastra fissa.
                ring.append((s*min(s*u,103.40),y+r*sin(j*tau/32),z+h))
            rings.append(ring)
        a.m.loft(slot,rings,closed=closed)
        return a.mark(key+'.'+name,*parents)
    # Il perno si ferma prima dei cappellotti. Il foro centrale del battente
    # ha raggio 6,42 mm. Le due boccole fisse iniziano a 1,3 mm da quella mobile.
    pin=lathe('spindle',BRONZE,[(-8.27,.59),(8.27,.59)])
    # Un'unica ala con due linguette ricavate dalla piastra. Fra le linguette
    # rimane libero l'intero inviluppo della boccola solidale al battente.
    path=[(7.94,-8.51),(8.14,-8.71),(17.56,-8.71),(17.76,-8.51),
          (17.76,8.51),(17.56,8.71),(8.14,8.71),(7.94,8.51),
          (7.94,7.66),(7.74,7.46),(5.09,7.46),(4.94,7.31),
          (4.94,4.66),(5.09,4.51),(7.74,4.51),(7.94,4.31),
          (7.94,-4.31),(7.74,-4.51),(5.09,-4.51),(4.94,-4.66),
          (4.94,-7.31),(5.09,-7.46),(7.74,-7.46),(7.94,-7.66)]
    section=surface([(-s*u,z+v) for u,v in path])
    start=len(a.m.vertices)
    a.pierced(BRONZE,[(d,section(q)) for d,q in
              ((0,.034),(.042,0),(.206,0),(.244,.019),(.26,.061))])
    for v in a.m.vertices[start:]:
        v.x,v.y=s*(103.66+v.y),-s*v.x
    wing=a.mark(key+'.wing',lining)
    for k in (-1,1):
        collar=[(4.38,1.19),(4.5,1.32),(7.13,1.32),(7.13,.618),(4.38,.618)]
        def mirror(steps):
            return [(k*h,r) for h,r in steps[::k]]
        # Due appoggi per cerniera. L'anello mobile di raggio 13,7 mm
        # gira nello spazio libero fra le due battute.
        barrel=lathe(f'outer.{k}',BRASS,mirror(collar),wing,closed=True)
        band=lathe(f'band.{k}',BRONZE,mirror([(7.13,1.29),(7.33,1.29),
                 (7.51,1.21),(7.51,.618),(7.13,.618)]),wing,barrel,closed=True)
        rim=lathe(f'lip.{k}',BRASS,mirror([(7.51,1.21),(7.71,1.21),(8.04,1.13),
                  (8.22,1.05),(8.27,.971),(8.27,.618),(7.51,.618)]),band,closed=True)
        lathe(f'cap.{k}',BRONZE,mirror([(8.27,.963),(8.36,.98),(8.59,.98),
              (8.78,.86),(8.91,.54),(8.94,.26)]),pin,rim)
    # Viti dell'ala fissa.
    for t in (-1,1):
        for j in (-1,1):
            start=len(a.m.vertices)
            slot_head(a,f'{wing}.bolt.{t}.{j}',0,z+5.73*t,0,z+j*t,wing,r=.65)
            for v in a.m.vertices[start:]:
                v.x,v.y=s*(103.40+v.y),12.85+2.86*j-s*v.x


def jamb_return(a, s, board):
    key=f'return.{s}'
    a.m.box(WOOD,(s*103.83,14.55,110.8),(.34,20,221.6))
    lining=a.mark(key,board)
    for z in STATIONS:
        hinge(a,s,z,lining)
    a.m.box(BRASS,(s*103.45,23.18,110.8),(.42,2.52,221.6),.175,.07,3)
    stile=a.mark(key+'.stop',lining)
    slab(a,key+'.edge',BRONZE,s*103.47,110.8,-25.15,-24.55,
         1.05,221.6,.274,.087,lining)
    for z in (14,66,156,208):
        slot_head(a,key+'.fastener.'+str(z),s*103.47,z,-25.15,z,key+'.edge',-1,r=.374)


def threshold(a):
    # Piano raccordato con due rampe. Il fondo piano arriva a Z zero.
    profile=[(-9,0),(23,0),(23,.07),(22.88,.12),(21.89,.243),
             (21.72,.26),(-7.72,.26),(-7.89,.243),(-8.88,.12),(-9,.07)]
    a.m.loft(BRONZE,[[(x,y,z) for y,z in profile] for x in (-102.45,102.45)],False)
    seat=a.mark('threshold')
    for j in range(-4,5):
        a.m.box(BRASS,(0,7+j*3.45,.31125),(204.63,1.59,.1025),.72,.04,5)
        rail=a.mark('threshold.bar.'+str(j),seat)
        for k in (-1,1):
            a.m.box(BRONZE,(0,7+j*3.45+k*.368,.374),(202.24,.104,.023),.049,.009,3)
            a.mark(f'{rail}.line.{k}',rail)
    for j in (-3,-1,1,3):
        for i in (-1,1):
            start=len(a.m.vertices)
            slot_head(a,f'threshold.stud.{i}.{j}',j*32.5,0,0,i+j,seat,r=.51)
            for p in a.m.vertices[start:]:
                p.y,p.z=7+i*12.06+p.z,.26-p.y*.36


def crown(a):
    """Trave continua sul fronte. Il vetro e la gola tornano sulle pareti
    con la stessa sezione delle cornici longitudinali di VoxFoyer.
    """
    def plank(name,mat,x0,x1,z0,z1,d0,d1,*parents):
        a.m.box(mat,((x0+x1)/2,-(d0+d1)/2,(z0+z1)/2),(x1-x0,d1-d0,z1-z0))
        return a.mark('crown.'+name,*parents)
    bed=plank('beam',WOOD,-310,310,302.36,316.1,-WALL,11.35,'head.cornice.cap')
    plank('opal',LIGHT,-294,294,303.32,304.68,11.35,12.45,bed)
    for i,z in enumerate((305.64,314.93)):
        slab(a,f'crown.bead.{i}',BRASS,0,z,11.35,11.92,584,.58,.273,.117,bed)
    # L'inserto conserva un raggio continuo fino alle estremità.
    a.block(BRASS,0,310.25,11.35,11.79,578,7.92,3.8,.164,20)
    surround=a.mark('crown.rim',bed)
    a.block('MI_Petrolio',0,310.25,11.79,12.13,576.92,6.84,3.26,.129,20)
    field=a.mark('crown.field',surround)
    for x in (-281,0,281):
        tag=f'crown.stud.{x}'
        tray=plate(a,tag,BRASS,x,310.25,[(12.13,2.61),(12.24,2.65),(12.41,2.53)],field)
        dark=plate(a,tag+'.inset',BRONZE,x,310.25,[(12.41,2.17),(12.58,2.09)],tray)
        burst(a,tag+'.star',x,310.25,12.58,1.79,1.87,dark)
    for s in (-1,1):
        key='crown.'+str(s)
        # Due spessori diversi sopra il rivestimento e nella nicchia d'angolo.
        lo,hi=sorted((s*176.4,s*310))
        edge=plank('seat.'+str(s),WOOD,lo,hi,296.08,302.36,-WALL,1.45,bed)
        lo,hi=sorted((s*176.4,s*302.9))
        wing=plank('step.'+str(s),WOOD,lo,hi,296.08,302.36,1.45,11.35,bed,edge)
        lo,hi=sorted((s*177,s*295.8))
        plank('lip.'+str(s),INK,lo,hi,297,299,11.35,12.45,wing)
        # Arresto 6 mm prima del supporto longitudinale a X 294.
        slab(a,key+'.sill',BRASS,s*235.2,300.55,11.35,12.22,116.4,.94,.46,.196,wing)
        for i in (-1,0,1):
            start=5.1+abs(i)*12.6
            end=276.33-abs(i)*11.3
            slab(a,key+f'.line.{i}',BRASS,s*(start+end)/2,310.25+1.39*i,
                 12.13,12.46,end-start,.62 if not i else .392,.18,.092,field)
        for j in range(5):
            u=s*(180.66+3.2*j)
            plate(a,key+f'.pearl.{j}',BRASS,u,298,
                  [(12.45,.481),(12.53,.506),(12.68,.46),(12.77,.27)],'crown.lip.'+str(s),n=28)


def vestibule_crown(a):
    """Faccia interna dal piano finito del muro fino al cielo del vestibolo.
    Coordinate prima della riflessione. La fascia poggia anche sul rivestimento
    delle spalle e si raccorda al bordo superiore dell'imbotte.
    """
    # La battuta entra fra i due fermagli e prolunga l'intradosso di 25 mm.
    a.m.box(WOOD,(0,-25.8,221.8),(205.6,2.5,.4))
    bridge=a.mark('inside.return','lintel')
    a.m.box(WOOD,(0,-25.8,266),(422,2.5,88))
    bed=a.mark('inside.board',bridge)
    for j,(z,h,slot) in enumerate(((226,2.4,BRASS),(233,1.3,LIGHT),
                                 (302.76,1.3,LIGHT),(306.22,1.16,BRASS))):
        slab(a,'inside.rail.'+str(j),slot,0,z,27.05,28.25,419.6,h,.57,.236,bed)
    a.block(BRASS,0,268,27.05,27.72,405.8,59.72,12.85,.29,22)
    rim=a.mark('inside.rim',bed)
    a.block('MI_Petrolio',0,268,27.72,28.18,403.47,57.39,11.68,.207,22)
    field=a.mark('inside.panel',rim)
    # Le stecche del ventaglio riprendono quelle delle ante sotto il sopraluce.
    z0=249.62
    for i in range(21):
        theta=pi*(i+1)/22
        polygon=[(r*cos(theta+q),z0+r*sin(theta+q)) for r,q in
                 ((10.6,-.032),(40.65,-.048),(40.65,.048),(10.6,.032))]
        shape=surface(polygon)
        a.pierced(BRASS,[(d,shape(u)) for d,u in ((28.18,.08),(28.42,0),(28.73,.145))])
        a.mark(f'inside.ray.{i}',field)
    parent=field
    for i,(r,start,end,slot) in enumerate(((9.2,28.18,28.67,BRASS),(7.81,28.67,29.03,WOOD))):
        profile=surface([(r*cos(j*pi/64),z0+i*.28+r*sin(j*pi/64)) for j in range(65)])
        a.pierced(slot,[(d,profile(w)) for d,w in ((start,.085),((start+end)/2,0),(end,.157))])
        parent=a.mark(f'inside.disc.{i}',parent)
    slab(a,'inside.horizon',BRASS,0,247.21,28.18,28.83,134,1.34,.66,.23,field)
    for s in (-1,1):
        key='inside.'+str(s)
        for j in (-1,0,1):
            x0=48+abs(j)*11.3
            x1=158-abs(j)*11.3
            slab(a,key+f'.line.{j}',BRASS,s*(x0+x1)/2,268+j*4.43,
                 28.18,28.71,x1-x0,1.21 if not j else .81,.39,.163,field)
        x=s*179
        tray=plate(a,key+'.rim',BRASS,x,268,[(28.18,11.81),(28.45,11.96),(28.57,11.77)],field,n=88)
        dark=plate(a,key+'.inset',BRONZE,x,268,[(28.57,10.48),(28.79,10.31)],tray,n=88)
        burst(a,key+'.star',x,268,28.79,7.12,8.48,dark)
        for j in (-1,1):
            slot_head(a,key+f'.pin.{j}',x,268+9.34*j,28.79,s*.42+j*.66,dark,r=.469)


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    jambs=[side_panel(a,s) for s in (-1,1)]
    transom(a,jambs)
    for s,board in zip((-1,1),jambs):
        jamb_return(a,s,board)
    a.m.box(WOOD,(0,14.55,221.8),(208,20,.4))
    a.mark('lintel','head','return.-1','return.1',*jambs,'return.-1.stop','return.1.stop')
    threshold(a)
    crown(a)
    reverse(a.m,lambda:vestibule_crown(a))
    obj=a.m.finish(name,210000)
    data=obj.data
    uv=data.uv_layers.active.data
    tags=[]
    for key,n,_ in a.spans:
        tags.extend([key]*(n-len(tags)))
    # Fibra longitudinale con una traslazione diversa per ogni canna.
    for p in data.polygons:
        key=tags[p.vertices[0]]
        mat=a.m.surface[p.index][0]
        if mat==WOOD and key.startswith(('jamb.','return.')) and abs(p.normal.z)<.7:
            shift=.193*int(key.split('.')[-1]) if '.reed.' in key else 0
            for i in p.loop_indices:
                u,v=uv[i].uv
                uv[i].uv=(v+shift,-u)
        elif mat in (GLASS,'MI_Smalto'):
            low,h=(2.28,.64) if mat=='MI_Smalto' else (.50,1.615)
            for i in p.loop_indices:
                pos=data.vertices[data.loops[i].vertex_index].co
                uv[i].uv=(pos.x*1.72,(pos.z-low)/h)
    # L'FBX memorizza lo zero senza segno anche sulle facce specchiate.
    for loop in uv:
        u,v=loop.uv
        if not u or not v:
            loop.uv=(u or 0.,v or 0.)
    return obj


if __name__=="__main__":
    export_static(__file__,build)
