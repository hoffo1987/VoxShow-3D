"""Basamento e piastra oscillante della sedia di regia. Tutte le quote sono in cm."""

from math import cos, radians, sin, tau

from regia import DARK, GOLD, PAPER, RUBBER, STEEL, TEAL


def bolt(m, center, axis, radius):
    """Sede brunita, rondella metallica e impronta esagonale della vite."""
    def at(depth):
        return tuple(v+radius*depth*d for v,d in zip(center,axis))
    m.tube(RUBBER,[(*at(h),r*radius) for h,r in ((-.061,1.27),(.066,1.27),(.093,1.18))],20)
    m.tube(STEEL,[(*at(h),r*radius) for h,r in ((.046,.991),(.299,.977),(.393,.842))],20)
    m.rod(DARK,at(.375),at(.407),radius*.547,6)
    m.rod(RUBBER,at(.4),at(.411),radius*.382,6)


def axial(m, slot, x, y, profile, n=48):
    m.tube(slot,[(x,y,z,r) for z,r in profile],n)


def tread(m, side):
    """Battistrada a doppia mescola e mozzo incassato. Asse locale Y."""
    def wheel(slot, profile, n=64):
        rings = []
        for d,r in profile:
            rings.append([(side*r*sin(a),side*d,3.35+r*cos(a))
                          for a in (tau*i/n for i in range(n))])
        m.loft(slot,rings,closed=True)
    # La generatrice ha due brevi zone piane a terra, su entrambi i lati
    # della gola di mezzeria. Un campione del profilo cade esattamente a Z zero.
    wheel(RUBBER,((.556,3.034),(.603,3.155),(.711,3.274),(.856,3.332),
                  (1.091,3.35),(1.593,3.35),(1.683,3.34),(1.716,3.311),
                  (1.777,3.311),(1.818,3.34),(1.896,3.35),(2.391,3.35),
                  (2.545,3.331),(2.697,3.268),(2.825,3.16),(2.877,3.043),
                  (2.881,2.824),(2.812,2.744),(.62,2.744),(.556,2.816)))
    wheel(DARK,((.519,2.677),(.609,2.824),(2.763,2.824),(2.934,2.792),
                (3.034,2.68),(3.076,2.572),(3.079,2.317),(3.028,2.264),
                (2.914,2.216),(2.823,2.055),(2.818,.623),(.547,.623)))
    # Filetto nella gola del cerchione e coprimozzo smaltato.
    wheel(GOLD,((3.018,2.541),(3.091,2.533),(3.106,2.493),
                (3.106,2.414),(3.081,2.376),(3.024,2.376)))
    wheel(TEAL,((2.786,2.072),(2.859,2.077),(2.916,1.999),(3.025,1.654),
                (3.082,1.345),(3.101,.929),(3.044,.813),(2.796,.813)),40)
    wheel(DARK,((3.011,.979),(3.112,.955),(3.161,.887),(3.165,.502),
                (3.012,.502)),32)
    # La battuta interna del coprimozzo trattiene la rondella dell'asse.
    wheel(STEEL,((3.109,.828),(3.174,.817),(3.19,.783),(3.19,.733),(3.16,.692),
                 (3.109,.692)),32)
    y = side
    m.rod(STEEL,(0,y*2.965,3.35),(0,y*3.193,3.35),.677,24)
    m.rod(DARK,(0,y*3.181,3.35),(0,y*3.215,3.35),.314,6)
    m.rod(RUBBER,(0,y*3.21,3.35),(0,y*3.224,3.35),.174,6)


def caster(m, angle, swivel):
    """Supporto disassato. I cinque perni restano sul diametro di 60 cm."""
    start = len(m.vertices)
    trail = 1.376
    for side in (-1,1):
        tread(m,side)
    m.rod(STEEL,(0,-.897,3.35),(0,.897,3.35),.644,24)
    # Forcella fra le gomme. Gli spallamenti della sede del perno restano
    # più in alto del battistrada.
    outline = [(-1.743,3.344),(-1.601,4.173),(-1.201,5.651),(-.923,6.392),
               (-.547,6.961),(.132,7.233),(2.384,7.233),(2.642,6.764),
               (2.582,5.894),(1.356,2.838),(1.019,2.307),(.395,1.884),
               (-.191,1.799),(-.973,2.048),(-1.514,2.608)]
    m.loft(DARK,[[(x*k,y,4.5+(z-4.5)*k) for x,z in outline]
                 for y,k in ((-.481,.956),(-.409,1),(.409,1),(.481,.956))])
    axial(m,DARK,trail,0,((6.839,1.11),(6.962,1.453),(7.103,1.525),
                          (7.336,1.525),(7.403,1.431)),32)
    axial(m,STEEL,trail,0,((7.371,1.062),(7.718,1.062),(7.737,.981)),32)
    a = angle+radians(swivel)
    dx,dy = 30*cos(angle)-trail*cos(a),30*sin(angle)-trail*sin(a)
    for v in m.vertices[start:]:
        v.x,v.y = dx+cos(a)*v.x-sin(a)*v.y,dy+sin(a)*v.x+cos(a)*v.y


def spoke(m, angle):
    """Razza in fusione con fianchi rastremati e bordo tornito."""
    start = len(m.vertices)
    # Sezioni dal mozzo alla sede del perno. L'ala si assottiglia e si
    # richiude con una piccola rastrematura sotto la calotta di estremità.
    rail = ((3.881,12.113,3.107,3.068),(5.09,12.124,3.068,2.928),
            (6.572,12.118,2.821,2.761),(8.793,12.101,2.496,2.517),
            (12.74,11.86,2.23,2.273),(17.847,11.27,2.006,2.039),
            (22.854,10.36,1.91,1.784),(26.648,9.599,1.935,1.593),
            (28.471,9.271,2.033,1.496),(29.915,9.177,2.052,1.464),
            (30.632,9.152,1.951,1.415),(31.222,9.116,1.632,1.351),
            (31.639,9.09,1.167,1.214),(31.907,9.052,.654,1.003),
            (31.988,9.035,.199,.837))
    section = ((-.731,-1),(.731,-1),(.822,-.97),(.889,-.85),(.913,-.629),
               (.916,-.441),(.936,-.382),(.982,-.354),(.986,-.271),
               (.945,-.24),(.943,-.217),(.998,-.163),(1,.341),
               (.964,.573),(.886,.74),(.715,.844),(.443,.95),(0,1))
    outline = list(section)+[(-x,y) for x,y in reversed(section[2:-1])]
    index = len(m.faces)
    m.loft(DARK,[[(x,w*u,z+h*v) for u,v in outline] for x,z,w,h in rail])
    for j in range(len(rail)-1):
        for i in range(len(outline)):
            k = min(i,len(outline)-i)
            if k in (3,4,7):
                m.surface[index+j*len(outline)+i] = (GOLD if k==7 else TEAL,True)
    # Sede della ruota, labbro antisporco e anello di arresto.
    axial(m,DARK,30,0,((7.513,1.42),(7.627,1.71),(7.913,1.855),(8.958,1.873)),32)
    m.collar(GOLD,(30,0,7.601),(0,0,1),1.645,1.351,.145,32)
    for v in m.vertices[start:]:
        v.x,v.y = v.x*cos(angle)-v.y*sin(angle),v.x*sin(angle)+v.y*cos(angle)


def base(m):
    """Cinque ruote doppie, stella in fusione, colonna e stelo cromato."""
    # Compensare la scia della forcella in modo che le ruote esterne
    # raggiungano i limiti della vecchia base, X 33,35 e Y −32,52 cm.
    for i,swivel in enumerate((93.7,-42,17,-22,86.7)):
        angle = tau*i/5
        caster(m,angle,swivel)
        spoke(m,angle)
    # Mozzo della stella. La rosetta con il fermo inferiore è accessibile da sotto.
    axial(m,DARK,0,0,((7.28,4.356),(7.41,4.677),(7.84,4.943),(8.812,5.221),
                      (12.24,5.658),(14.311,5.588),(15.11,5.294),
                      (15.452,4.972),(15.572,4.73)),64)
    axial(m,RUBBER,0,0,((6.941,3.183),(7.031,3.723),(7.394,3.869)))
    m.collar(STEEL,(0,0,6.939),(0,0,1),2.762,1.14,.161,40)
    bolt(m,(0,0,6.939),(0,0,-1),1.203)
    m.collar(GOLD,(0,0,7.667),(0,0,1),4.936,4.661,.193,56)
    # La coppa, i manicotti telescopici e la guarnizione dello stelo
    # hanno profili distinti, compreso il sottile labbro di tenuta.
    axial(m,TEAL,0,0,((15.271,4.899),(15.506,4.884),(15.835,4.645),
                      (16.182,4.264),(16.252,4.041)),64)
    axial(m,DARK,0,0,((16.087,3.908),(16.522,3.98),(20.8,3.861),
                      (21.05,3.79),(21.198,3.629)))
    for z,r in ((16.379,4.057),(20.693,3.901)):
        m.collar(GOLD,(0,0,z),(0,0,1),r,r-.238,.158,48)
    axial(m,RUBBER,0,0,((21.141,3.441),(21.439,3.441),(21.543,3.334)))
    axial(m,DARK,0,0,((21.422,3.176),(24.976,3.076),(25.289,2.914),
                      (25.464,2.636)))
    m.collar(GOLD,(0,0,25.126),(0,0,1),3.051,2.834,.153,48)
    axial(m,RUBBER,0,0,((25.391,2.593),(25.634,2.519),(25.749,2.284),
                        (25.781,2.087),(25.827,1.919),(25.94,1.834)))
    axial(m,STEEL,0,0,((25.763,1.711),(33.98,1.711),(34.86,1.67)),64)
    axial(m,DARK,0,0,((33.968,2.42),(34.152,2.787),(34.518,2.941),
                      (35.29,3.124),(35.74,3.452),(36.056,3.693)))
    m.collar(GOLD,(0,0,34.354),(0,0,1),2.982,2.701,.213,48)

def handwheel(m):
    """Registro della molla con presa lobata e legenda leggibile dal basso."""
    y = -10.51
    axial(m,STEEL,0,y,((32.72,1.43),(35.04,1.43),(35.68,1.781)))
    for i in range(6):
        m.collar(DARK,(0,y,33.164+i*.183),(0,0,1),1.498,1.368,.116,40)
    axial(m,DARK,0,y,((34.232,2.053),(34.553,2.324),(35.366,2.542),(35.744,2.682)))
    m.collar(GOLD,(0,y,34.424),(0,0,1),2.286,2.006,.189,48)
    # Il palmo si appoggia sulle creste lisce delle dodici prese.
    sections = []
    for z,r,k in ((30.66,3.376,0),(30.78,3.783,.052),(30.99,4.114,.144),
                  (31.193,4.242,.209),(32.523,4.242,.209),
                  (32.837,4.083,.16),(32.996,3.821,.07),(33.045,3.422,0)):
        sections.append([((r+k*cos(12*t))*cos(t),y+(r+k*cos(12*t))*sin(t),z)
                         for t in (tau*i/120 for i in range(120))])
    m.loft(RUBBER,sections)
    for i in range(12):
        t = i*tau/12
        for da in (-.032,0,.032):
            u,v = 4.411*cos(t+da),4.411*sin(t+da)
            axial(m,DARK,u,y+v,((31.216,.061),(31.286,.1),(32.48,.1),(32.543,.061)),8)
    axial(m,TEAL,0,y,((30.516,3.114),(30.559,3.274),(30.733,3.332)))
    m.collar(GOLD,(0,y,30.544),(0,0,1),3.17,3.063,.092,56)
    bolt(m,(0,y,30.514),(0,0,-1),.756)
    for side in (-1,1):
        m.box(PAPER,(side*2.114,y+.61,30.514),(1.142,.136,.045),.062)
        if side>0:
            m.box(PAPER,(side*2.114,y+.61,30.507),(.137,1.142,.045),.062)
        for t in range(5):
            a = side*(.164*t+.091)
            b = .163 if t%2 else .351
            m.rod(PAPER,(2.033*sin(a),y+2.033*cos(a),30.51),
                  ((2.033+b)*sin(a),y+(2.033+b)*cos(a),30.51),.054,6)
    m.tube(PAPER,[(2.13*sin(t),y-2.13*cos(t),30.506,.071)
                  for t in (i*.071 for i in range(-15,16))],8)
    for u,v in ((1.137,-1.133),(1.924,-1.726)):
        m.rod(PAPER,(1.857,y-1.026,30.505),(u,y+v,30.505),.072,8)


def paddle(m):
    """Paletta del comando a gas. La guaina segue la curva della leva."""
    center = (24.5,-7)
    m.tube(STEEL,[(12.739,-4.125,36.911,.647),(16.76,-4.125,36.911,.647),
                  (18.391,-4.141,36.741,.647),(19.737,-4.266,36.36,.647),
                  (21.511,-4.635,35.446,.647),(22.694,-4.793,34.917,.647),
                  (23.871,-4.864,34.665,.647),(24.5,-4.864,34.653,.647)],24)
    m.collar(DARK,(14.832,-4.125,36.911),(1,0,0),1.34,.619,3.28,24)
    for i in range(4):
        m.collar(RUBBER,(16.543+i*.295,-4.125,36.911-.014*i*i),(1,0,-.013*i),
                 1.174-i*.078,.619,.208,24)
    m.collar(GOLD,(17.711,-4.136,36.809),(1,0,-.133),.932,.619,.143,32)
    m.box(DARK,(*center,34.298),(3.54,8.086,1.866),1.611,.634,8)
    m.box(TEAL,(*center,34.232),(3.562,8.103,.332),1.621,.111,8)
    m.box(RUBBER,(*center,35.191),(2.13,6.544,.175),1.053,.076,8)
    # Doppia freccia smaltata e coste antiscivolo dalla parte del dito.
    m.rod(PAPER,(24.5,-8.96,35.285),(24.5,-5.04,35.285),.082,8)
    for sign in (-1,1):
        for side in (-1,1):
            m.rod(PAPER,(24.5,-7+sign*1.96,35.285),
                  (24.5+side*.64,-7+sign*1.229,35.285),.082,8)
    for i in range(-5,6):
        w = 1.119-.317*(abs(i)/5)**4
        m.rod(TEAL,(24.5-w,-7+i*.561,33.397),(24.5+w,-7+i*.561,33.397),.087,8)


def mechanism(m):
    """Contropiastra, cerniera di basculamento, registro e comando di altezza."""
    # Il lamierino superiore va a battuta sul fondo del sedile (Z 39,3).
    m.box(RUBBER,(0,2,39.349),(38.99,37.938,.662),7.719,.237,8)
    m.box(DARK,(0,2,38.601),(38.786,37.867,1.367),7.676,.348,8)
    m.box(TEAL,(0,2,38.424),(38.817,37.89,.216),7.68,.083,8)
    m.box(DARK,(0,2,37.581),(32.534,34.261,1.869),6.172,.768,6)
    # Nervature tra i supporti dello schienale, dei braccioli e la piastra.
    for sign in (-1,1):
        x = sign*15.016
        m.box(DARK,(x,3.92,37.892),(6.859,11.724,1.979),1.083,.617,5)
        for y in (.072,7.877):
            bolt(m,(sign*17.081,y,36.976),(0,0,-1),.617)
        m.box(DARK,(sign*5.639,15.865,37.839),(6.19,9.813,2.061),1.229,.656,5)
        for h in (13.266,18.471):
            bolt(m,(sign*7.079,h,36.817),(0,0,-1),.593)
        for y in (-10.562,13.674):
            m.box(DARK,(sign*12.486,y,36.872),(4.593,6.138,1.348),1.824,.447,5)
            m.box(RUBBER,(sign*12.486,y,36.227),(2.442,4.763,.165),1.172,.069,5)
            bolt(m,(sign*12.486,y+.374,36.144),(0,0,-1),.823)
    m.box(DARK,(0,1.166,36.381),(24.177,28.573,3.354),4.262,.874,6)
    m.box(RUBBER,(0,1.166,35.501),(24.008,28.552,.246),4.248,.092,6)
    m.box(DARK,(0,-.817,34.834),(16.793,20.968,.873),2.776,.331,6)
    # Assale trasversale. Le piastrine esterne trattengono i due perni.
    m.rod(STEEL,(-13.47,6.201,35.182),(13.47,6.201,35.182),1.426,32)
    for side in (-1,1):
        x = 10.589*side
        m.collar(DARK,(x,6.201,35.182),(1,0,0),2.156,1.262,5.32,32)
        m.collar(TEAL,(side*13.162,6.201,35.182),(1,0,0),2.081,1.39,.527,32)
        m.collar(GOLD,(side*13.454,6.201,35.182),(1,0,0),1.761,1.229,.181,32)
        bolt(m,(side*13.453,6.201,35.182),(side,0,0),1.04)
        for y in (-6.133,6.633):
            bolt(m,(side*6.620,y,34.424),(0,0,-1),.471)
        for i in range(5):
            m.box(RUBBER,(side*10.218,-5.943+1.677*i,34.713),(1.559,.633,.128),
                  .301,.045,4)
        # Nervature sul coperchio inferiore e battute presso le cerniere.
        m.box(DARK,(side*5.128,-.387,34.404),(.452,12.715,.414),.22,.093,4)
        m.box(DARK,(side*5.529,9.93,34.386),(2.27,8.26,1.192),.837,.308,4)
        bolt(m,(side*5.529,12.528,33.797),(0,0,-1),.576)
    handwheel(m)
    paddle(m)
