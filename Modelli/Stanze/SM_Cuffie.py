"""Cuffia chiusa della regia. I due gusci racchiudono trasduttori da 40 mm."""

import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model
from ascolto import BLACK, BRASS, WOOD, FELT, STEEL, CENTER
from archetto import headband
from cuscinetti import cushion

OVAL = 1.156
BARS = (.29, .63, 1.01, .54, 1.19, .74, .31)
AXIS = (1, 0, 0)


def turn(m, side, slot, profile, oval=OVAL, n=88, closed=True):
    """Profilo assiale. Invertire il giro a sinistra conserva le normali esterne."""
    rings = [[(side*x, r*cos(a), CENTER+oval*r*sin(a))
              for a in (side*tau*i/n for i in range(n))] for x, r in profile]
    m.loft(slot, rings, closed=closed)


def fastener(m, side, x, y, z, radius):
    def p(depth):
        return side*(x+depth*radius),y,z
    m.collar(FELT,p(-.005),AXIS,radius*1.14,radius*.84,.23*radius,24)
    m.tube(STEEL,[(*p(d),r*radius) for d,r in
                  ((-.18,.96),(.09,1.),(.229,.93),(.289,.79))],24)
    m.rod(FELT,p(.27),p(.292),radius*.49,6)


def body(m, side):
    # Il telaio è aperto in centro, con una battuta per il cestello dell'altoparlante.
    turn(m,side,BLACK,[(6.317,2.52),(6.356,3.04),(6.508,4.11),(6.69,4.33),
         (6.852,4.424),(7.04,4.492),(7.21,4.493),(7.255,4.465),
         (7.51,4.464),(7.574,4.481),(7.83,4.454),(7.961,4.395),
         (8.038,4.29),(8.038,4.063),(7.784,4.028),(7.523,3.911),
         (7.516,2.211),(6.59,2.211),(6.562,2.481),(6.317,2.489)])
    turn(m,side,BRASS,[(7.248,4.43),(7.274,4.508),(7.31,4.52),
                       (7.36,4.515),(7.386,4.474),(7.386,4.426)])
    turn(m,side,FELT,[(7.91,4.31),(7.966,4.39),(8.073,4.362),
                      (8.123,4.262),(8.039,4.071),(7.92,4.08)])
    # Quattro sedi interne allineate alle colonnine del guscio.
    for i in range(4):
        a = (i+.5)*pi/2
        y,z = 3.06*cos(a),CENTER+3.06*OVAL*sin(a)
        m.rod(FELT,(side*6.452,y,z),(side*7.61,y,z),.313,22)
        fastener(m,-side,-6.45,y,z,.191)
    # Gli sfiati sono disposti sulla cintura, lontani dal legno.
    for i in range(-4,5):
        a = -.5*pi+i*.069
        def at(r):
            return side*7.699,r*cos(a),CENTER+OVAL*r*sin(a)
        axis = (0,cos(a),OVAL*sin(a))
        m.collar(BRASS,at(4.481),axis,.093,.069,.036,16)
        m.rod(FELT,at(4.431),at(4.484),.071,16)
    # Scheda fissata alla parete interna. Il morsetto superiore riceve la
    # coppia di conduttori dalla forcella, quello inferiore le due lamelle.
    m.box(FELT,(side*7.619,0,CENTER+2.826),(1.92,.963,.258),.149,.056,4,(90,0,90))
    m.box(BLACK,(side*7.764,0,CENTER+2.826),(1.834,.896,.093),.119,.031,4,(90,0,90))
    m.box(FELT,(side*7.765,0,CENTER+4.372),(1.376,.538,.474),.11,.065,4,(90,0,90))
    for sign in (-1,1):
        fastener(m,side,7.818,sign*.733,CENTER+3.073,.086)
        m.box(BRASS,(side*7.827,sign*.385,CENTER+4.35),(.353,.378,.412),.075,.033,4,(90,0,90))
        m.box(FELT,(side*7.85,sign*.385,CENTER+4.33),(.232,.267,.403),.061,.026,4,(90,0,90))
        m.rod(BRASS,(side*7.803,sign*.453,CENTER+2.788),
              (side*7.862,sign*.453,CENTER+2.788),.191,24)
        m.tube(STEEL,[(side*x,sign*.453,CENTER+2.788,r) for x,r in
                      ((7.85,.137),(7.893,.134),(7.94,.104),(7.954,.077))],20)
        m.tube(BRASS,[(side*x,sign*.453,CENTER+z,.054) for x,z in
                     ((7.828,2.69),(7.828,2.457),(7.804,2.366),
                      (7.692,2.267),(7.614,2.246))],10)
        m.tube(BRASS if sign>0 else FELT,[(side*x,sign*y,CENTER+z,.056) for x,y,z in
              ((7.904,.45,2.78),(8.011,.461,2.891),(8.101,.56,3.124),
               (8.135,.621,3.404),(8.123,.632,3.666),(8.075,.59,3.869),
               (7.983,.45,4.075),(7.974,.386,4.276))],10)
    m.box(FELT,(side*7.845,0,CENTER+2.86),(.367,.426,.129),.046,.023,3,(90,0,90))
    for i in (-1,0,1):
        m.box(STEEL,(side*7.846,0,CENTER+2.86+i*.131),(.493,.064,.071),.02,.013,2,(90,0,90))


def housing(m, side):
    # Un taglio continuo di noce, bombato e scavato all'interno. La spalla
    # rientra sotto la guarnizione. Il foro centrale riceve la borchia smaltata.
    turn(m,side,WOOD,[(7.938,4.045),(8.016,4.227),(8.104,4.299),
         (8.203,4.332),(8.34,4.325),(8.608,4.297),(8.806,4.247),
         (9.014,4.181),(9.198,4.092),(9.415,3.956),(9.617,3.79),
         (9.804,3.586),(9.98,3.351),(10.136,3.081),(10.243,2.798),
         (10.35,2.452),(10.429,2.094),(10.48,1.79),(10.528,1.523),
         (10.534,1.457),(10.508,1.412),(10.397,1.363),(10.39,1.137),
         (10.308,1.112),(10.118,1.112),(10.065,1.176),(10.021,1.691),
         (9.902,2.224),(9.71,2.779),(9.467,3.156),(9.142,3.472),
         (8.798,3.723),(8.461,3.87),(7.938,3.895)],n=120)
    turn(m,side,BRASS,[(8.124,4.286),(8.145,4.322),(8.182,4.336),
                       (8.223,4.345),(8.249,4.326),(8.25,4.29)],n=112)
    for i in range(4):
        a = (i+.5)*pi/2
        y,z = 3.06*cos(a),CENTER+3.06*OVAL*sin(a)
        m.collar(WOOD,(side*8.637,y,z),AXIS,.41,.13,2.123,24)
        m.collar(BRASS,(side*7.62,y,z),AXIS,.199,.113,.149,20)
    # Fondello incassato. Un filetto sottile incornicia le sette barre dello studio.
    turn(m,side,FELT,[(10.195,1.061),(10.396,1.128),(10.401,1.342),
                      (10.537,1.408),(10.568,1.372),(10.585,1.283),(10.566,.8)],
         closed=False)
    turn(m,side,BRASS,[(10.473,1.321),(10.535,1.374),(10.592,1.362),
                       (10.637,1.314),(10.654,1.264),(10.645,1.197),
                       (10.598,1.145),(10.536,1.134)])
    turn(m,side,BLACK,[(10.424,.92),(10.567,1.176),(10.627,1.184),
                       (10.672,1.12),(10.693,1.005),(10.708,.518)],closed=False)
    turn(m,side,BRASS,[(10.663,1.078),(10.685,1.098),(10.695,1.086),
                       (10.698,1.062),(10.683,1.048),(10.658,1.05)])
    for i,height in enumerate(BARS):
        y = (i-3)*.233
        m.box(BRASS,(side*(10.717-.018*y*y),y,CENTER),(.14,height*1.117,.076),
              .065,.028,5,(90,0,90*side))


def driver(m, side):
    # Sospensione anulare e cupola verso l'orecchio, motore e morsettiera
    # verso il magnete. Il guscio e la tela si possono separare in Blender.
    def ring(slot, profile, n=64, closed=True):
        turn(m,side,slot,profile,1.,n,closed)
    ring(FELT,[(6.404,1.983),(6.425,2.285),(6.572,2.351),(7.473,2.34),
               (7.566,2.253),(7.566,2.01),(7.514,1.949),(6.422,1.949)])
    ring(STEEL,[(6.338,.23),(6.354,.481),(6.416,.781),(6.521,1.031),
                (6.622,1.246),(6.59,1.541),(6.522,1.732),(6.595,1.845),
                (6.812,1.966),(6.911,1.198)],80,False)
    ring(FELT,[(6.512,1.72),(6.399,1.805),(6.37,1.9),(6.38,1.98),
               (6.421,2.056),(6.511,2.102),(6.588,1.959)])
    ring(BRASS,[(6.591,1.201),(6.614,1.253),(6.892,1.258),(6.913,1.137),(6.658,1.166)])
    for i in range(32):
        a = tau*i/32
        m.tube(STEEL,[(side*x,r*cos(a+t),CENTER+r*sin(a+t),.019) for x,r,t in
                     ((6.614,1.27,0),(6.595,1.47,.05),(6.518,1.71,.155))],5)
    ring(BLACK,[(6.916,1.91),(7.071,2.006),(7.516,2.025),
                (7.699,1.977),(7.721,1.784),(7.381,1.337),(7.161,1.123)],64,False)
    ring(STEEL,[(7.243,1.364),(7.663,1.551),(7.798,1.539),(7.844,1.49),
                (7.883,1.373),(7.89,1.105),(7.92,1.049),(7.92,.235),(7.389,.235)])
    ring(FELT,[(7.589,.189),(7.878,.24)],24,False)
    for i in range(8):
        a = i*tau/8
        m.rod(FELT,(side*7.79,1.266*cos(a),CENTER+1.266*sin(a)),
              (side*7.9,1.266*cos(a),CENTER+1.266*sin(a)),.093,12)
    # I due contatti del cestello si innestano sulle lamelle della morsettiera.
    for sign in (-1,1):
        m.box(BRASS,(side*7.571,sign*.453,CENTER+2.123),(.131,.26,.282),.048,.021,3)


def grille(m, side):
    # Griglia di protezione a raggi e tulle acustico teso sul perimetro.
    turn(m,side,FELT,[(6.126,2.513),(6.151,2.571),(6.207,2.59),(6.222,2.5)],
         n=72,closed=False)
    turn(m,side,BLACK,[(6.11,2.542),(6.138,2.609),(6.26,2.674),(6.445,2.654),
                       (6.454,2.433),(6.305,2.442),(6.241,2.536)])
    for r in (.429,.956,1.477,2.012,2.381):
        turn(m,side,BLACK,[(6.232,r-.044),(6.244,r+.048),(6.311,r+.048),
                           (6.324,r-.044)],1.,60)
    for i in range(12):
        a = i*pi/6
        m.tube(BLACK,[(side*6.276,r*cos(a+t),CENTER+r*sin(a+t),.046)
                      for r,t in ((.443,.0),(1.436,.116),(2.014,.196),(2.466,.235))],6)
    # Indicazione del canale, impressa sotto il risvolto.
    strokes = ((2, 2), (-2, 2), (-2, 0), (2, 0), (2, -2), (-2, -2)) if side < 0 else (
        (-2, -2), (-2, 2), (0, 2), (2, 1), (2, -1), (0, -2), (-2, -2))
    m.tube(STEEL,[(side*6.119,-side*i*.246,CENTER+j*.328,.038) for i,j in strokes],8)

def sockets(m):
    # La battuta frontale rimane esattamente sul punto di FVoxHeadphoneCable.
    axis = (0, -.6, -.8)
    def p(depth):
        return 7.36, -2.62-.6*depth, 10.36-.8*depth

    m.tube(BLACK,[(*p(t),r) for t,r in
           ((-.864,.559),(-.579,.611),(-.411,.648),(-.297,.641),(-.231,.585))],40)
    m.collar(STEEL,p(-.218),axis,.574,.229,.157,6)
    m.collar(FELT,p(-.105),axis,.452,.22,.141,40)
    m.collar(BRASS,p(-.052),axis,.379,.184,.104,40)
    m.collar(STEEL,p(-.012),axis,.239,.186,.021,36)
    m.rod(FELT,p(-.27),p(-.182),.219,28)
    # Porta USB-C. Il bordo è cavo, con la linguetta arretrata e dodici
    # piazzole per faccia. La guarnizione sagomata appoggia sulla cintura.
    def lip(y, r):
        return [(-7.1+r*cos(a), y, CENTER-r*sin(a)-end*.279)
                for end, offset in ((1,0),(-1,pi))
                for a in (offset+pi*i/18 for i in range(19))]

    m.loft(FELT,[lip(y,r) for y,r in ((4.296,.36),(4.433,.378),(4.56,.374),
           (4.608,.36),(4.639,.315),(4.637,.249),(4.543,.2),(4.296,.2))],closed=True)
    m.loft(STEEL,[lip(y,r) for y,r in ((4.521,.254),(4.635,.277),(4.656,.268),
           (4.668,.242),(4.668,.184),(4.662,.166),(4.639,.157),(4.518,.157))],closed=True)
    m.loft(FELT,[lip(y,r) for y,r in ((4.48,.187),(4.546,.171),(4.539,.15))])
    m.box(BLACK,(-7.1,4.569,CENTER),(.077,.686,.108),.033,.014,5,(90,0,0))
    for sign in (-1,1):
        for i in range(12):
            m.box(BRASS,(-7.1+sign*.039,4.571,CENTER+(i-5.5)*.05),
                  (.086,.023,.009),.009,.003,2,(90,0,90))


def controls(m):
    # I pulsanti seguono il fianco della calotta. Il tasto centrale ha
    # un incavo che lo distingue al tatto dai due tasti del volume.
    for i in range(-1,2):
        rot = (90-14*i,0,0)
        a = radians(14*i)
        def p(d,x=0,z=0):
            return -7.218+x,-4.41+.113*i*i-d*cos(a)+z*sin(a),CENTER+1.328*i+d*sin(a)+z*cos(a)
        for slot,d,w,h,b,r in ((FELT,.024,.919,1.224,.422,.286),
                               (BRASS,.169,.806,1.102,.213,.231),
                               (BLACK,.269,.736,.992,.197,.191)):
            m.box(slot,p(d),(w,h,b),r,.068,4,rot)
        if i:
            m.box(STEEL,p(.373),(.39,.066,.037),.031,.01,3,rot)
            if i>0:
                m.box(STEEL,p(.374),(.066,.39,.042),.031,.014,3,rot)
        else:
            m.collar(BRASS,p(.369),(0,-1,0),.168,.113,.034,20)
            m.rod(FELT,p(.353),p(.381),.106,20)
    # Interruttore zigrinato, guida, led e simbolo di accensione.
    for slot,y,width,h,d,r in ((FELT,-4.378,.923,2.52,.451,.342),
                               (BRASS,-4.548,.818,2.373,.236,.361),
                               (BLACK,-4.631,.741,2.274,.135,.303),
                               (FELT,-4.687,.564,1.464,.093,.265)):
        m.box(slot,(7.227,y,CENTER), (width,h,d), r,.033,6,(90,0,0))
    m.box(BRASS,(7.227,-4.758,CENTER+.361),(.547,.765,.237),.159,.062,5,(90,0,0))
    for j in range(4):
        z = CENTER+.18+j*.124
        m.rod(BLACK,(7.066,-4.877,z),(7.388,-4.877,z),.026,8)
    m.collar(STEEL,(7.227,-4.702,CENTER-.923),(0,1,0),.162,.109,.098,24)
    m.rod("MI_Opale",(7.227,-4.632,CENTER-.923),(7.227,-4.756,CENTER-.923),.109,24)
    m.tube(STEEL,[(7.227+.121*sin(a),-4.698,CENTER+.912+.121*cos(a),.018)
                  for a in (.61+j*(tau-1.22)/18 for j in range(19))],6)
    m.rod(STEEL,(7.227,-4.703,CENTER+.926),(7.227,-4.703,CENTER+1.062),.019,7)
    sockets(m)


def lay_flat(m):
    # Tre punti di contatto, ai due perni e sull'archetto. Il pivot è sul
    # piano d'appoggio e tiene conto dell'ingombro dei comandi wireless.
    angle = radians(11.707)
    c, s = cos(angle), sin(angle)
    for v in m.vertices:
        v.y, v.z = c*v.z-s*v.y, -c*v.y-s*v.z
    # Riferimento fisso del 014. I ritocchi alla pelle non spostano il jack
    # rispetto ai punti di presa e alle collisioni del corpo in Unreal.
    center, floor = 20.96977786, min(v.z for v in m.vertices)
    if abs(floor+8.40035276) > .003:
        raise ValueError("Il perno delle cuffie non poggia sul rack")
    for v in m.vertices:
        v.y -= center
        v.z -= floor
    # Il centro rimane vuoto anche per le collisioni semplici di Unreal.
    for side in (-1, 1):
        m.collision((side*7.45, -5.82, 5.32), (6.64, 10.77, 10.64))
    m.collision((0, 8.82, 2.19), (14.2, 5.41, 4.38))


def build(name, sections=None, upright=False):
    m = Model()
    covers = []

    def add(part, *args):
        start = len(m.vertices)
        uv = part(m,*args)
        if uv:
            covers.extend(uv)
        if sections is not None:
            suffix = ("_D" if args[0]>0 else "_S") if args else ""
            sections[part.__name__+suffix] = range(start,len(m.vertices))

    for side in (-1,1):
        for part in (body,housing,driver,grille):
            add(part,side)
    add(controls)
    for side in (-1,1):
        add(cushion,side)
    add(headband)
    # Per le calotte si misura la venatura prima della rotazione d'appoggio.
    # Proiezione sulla sezione inclinata con un piccolo sviluppo lungo il bordo.
    wood_uv = {}
    for i,v in enumerate(m.vertices):
        d = abs(v.x)-8.08
        y,z = v.y,v.z-CENTER
        if abs(v.x)>7.8:
            drift = .17 if v.x<0 else -.19
            wood_uv[i] = (.51+(y*.932+z*.224+d*.39)/13.4,
                          .50+(z*.935-y*.224+d*.44+drift)/13.4)
    if not upright:
        lay_flat(m)
    model = m.finish(name, 440000)
    data = model.data
    uv = data.uv_layers[0].data
    wood = data.materials.find(WOOD)
    fabric = data.materials.find(FELT)
    for face in data.polygons:
        if face.material_index == wood:
            for loop in face.loop_indices:
                idx = data.loops[loop].vertex_index
                uv[loop].uv = wood_uv[idx] if idx in wood_uv else uv[loop].uv*3.
        else:
            scale = 17. if face.material_index==fabric else 6.
            for loop in face.loop_indices:
                uv[loop].uv *= scale
    for index, u, v in covers:
        for a, b in zip(v, v[1:]):
            for left, right in zip(u, u[1:]):
                face = model.data.polygons[index]
                for loop, point in zip(face.loop_indices, ((left, a), (right, a), (right, b), (left, b))):
                    uv[loop].uv = point
                index += 1
    return model


def assemble(name, fabric_folder):
    from finiture_cuffie import generate
    generate(fabric_folder)
    return build(name)


if __name__ == "__main__":
    export_model(__file__,assemble,with_textures=True)
