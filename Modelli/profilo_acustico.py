"""Doghe in noce, gola del profilo luminoso e circuito sotto la visiera."""

from math import cos, sin, tau

from cassetta_acustica import (WOOD, BRASS, INK, FELT, LIGHT, TWILL, STRETCH,
                               DARK, GOLD, RUBBER, STEEL, COPPER, fastener, plate)


def slats(m):
    # Le tre facce sono sfalsate sia in profondità sia alle estremità.
    # Il listello rastremato si chiude con una mezza circonferenza su ciascun capo.
    for sign in (-1,1):
        for i,(w,h,d) in enumerate(((3.084,81,.98),(2.776,64,1.421),(2.328,46,1.134))):
            x = sign*(24.5-i*3.86)
            z = 46.5+sign*(0,3.8,8.5)[i]
            end = h/2-w/(2*STRETCH)
            def bead(slot,steps,n=11):
                rings = []
                for y,r in steps:
                    rings.append([(x+r*cos(a),y,z+side*end+r*sin(a)/STRETCH)
                                  for side in (-1,1)
                                  for a in ((j/n+(side-1)*.5)*tau/2 for j in range(n+1))])
                m.loft(slot,rings)
            radius = w/2
            bead(TWILL,[(-2.234,radius+.193),(-2.337,radius+.321),
                        (-2.541,radius+.358),(-2.646,radius+.259)])
            bead(INK,[(-2.562,radius+.113),(-2.649,radius+.188),
                      (-2.71,radius+.113),(-2.741,radius-.167)])
            start = len(m.vertices)
            face = -2.641-d
            bead(WOOD,[(-2.626,radius-.217),(-2.733,radius-.089),
                       (-2.825,radius-.079),(-2.853,radius-.039),
                       (-2.926,radius),(face+.242,radius),
                       (face+.147,radius-.027),(face+.056,radius-.116),
                       (face+.011,radius-.219),(face,radius-.321)],15)
            m.staves.append((range(start,len(m.vertices)),x,sign*(.103+i*.149),False))
            # Un filetto scuro marca il giunto sui due fianchi.
            for side in (-1,1):
                m.rod(FELT,(x+side*(radius-.073),-2.807,z-end),
                      (x+side*(radius-.073),-2.807,z+end),.034,6)
            for side in (-1,1):
                v = z+side*(h*.5-1.771)
                fastener(m,x,face+.012,v,.686,sign*.847+side*.36+i*1.168)


def head(m):
    # La traversa chiude il profilo e resta sollevata sopra il tessuto.
    plate(m,INK,0,-.644,97.263,59.929,5.417,3.152,.643,.219,7)
    plate(m,DARK,0,-2.208,97.405,59.402,4.603,.43,.469,.155,6)
    plate(m,STEEL,0,-2.494,99.545,57.956,.281,.354,.112,.071)
    plate(m,GOLD,0,-2.969,95.325,56.487,.162,.792,.064,.035)
    plate(m,RUBBER,0,-2.489,97.481,58.74,3.896,.289,.471,.106,6)
    first = len(m.vertices)
    plate(m,WOOD,0,-2.966,97.504,58.555,3.623,1.028,.667,.244,7)
    m.staves.append((range(first,len(m.vertices)),0,.834,True))
    # Marchio a intarsio in ottone al centro della traversa.
    for i,level in enumerate((.375,.725,1.217,.599,1.414,.842,.381)):
        plate(m,BRASS,(i-3)*.466,-3.491,97.526,.226,level,.056,.104,.021)
    for sign in (-1,1):
        fastener(m,27.431*sign,-3.474,97.5,.638,sign*1.483)
        plate(m,INK,29.023*sign,-.889,94.284,1.592,2.693,3.329,.431,.156,5)
        plate(m,STEEL,28.983*sign,-2.382,94.337,1.397,1.589,.473,.284,.133,5)
        fastener(m,28.982*sign,-2.618,94.204,.378,.538*sign,-1,INK)
        # Battuta dei terminali.
        m.box(DARK,(sign*29.84,-.424,97.389),(.218,2.6,3.692),.101,.073,4)
        for k in range(2):
            z = 96.274+k*2.186
            m.rod(STEEL,(sign*29.898,-.461,z),(sign*29.984,-.461,z),.329,16)
            m.rod(INK,(sign*29.963,-.461,z),(sign*29.998,-.461,z),.172,6)
    # Griglia d'aerazione sul coperchio superiore.
    for sign in (-1,1):
        for k in range(16):
            m.box(DARK,(sign*(3.894+k*1.434),-.588,99.963),(.531,1.958,.06),.233,.023,4)


def rail(m):
    # Sezione del dissipatore in alluminio. La prima gola accoglie il
    # circuito, la seconda trattiene le alette dello schermo in opalina.
    def extrude(slot,profile,width=56.524):
        m.loft(slot,[[(x,y,z) for y,z in profile] for x in (-width/2,width/2)],False)
    extrude(INK,[(-2.774,93.908),(-2.569,93.908),(-2.569,94.619),
                 (.491,94.619),(.491,93.876),(.712,93.876),
                 (.712,94.813),(-2.774,94.813)])
    for y in (-2.529,.443):
        plate(m,STEEL,0,y,93.979,56.773,.164,.243,.071,.044)
        plate(m,RUBBER,0,y,94.306,56.534,.184,.128,.077,.046)
    plate(m,INK,0,-2.654,94.562,56.619,.659,.562,.212,.118,5)
    plate(m,BRASS,0,-2.92,94.385,56.253,.138,.101,.063,.043)
    m.box(DARK,(0,-1.038,94.589),(55.843,1.098,.159),.091,.057)
    m.box(COPPER,(0,-1.031,94.482),(55.116,.943,.086),.079,.024)
    # Le piste sottili attraversano i gruppi da tre oltre i terminali.
    for sign in (-1,1):
        m.box(GOLD,(0,-1.031+.389*sign,94.434),(54.835,.046,.026))
    for j in range(42):
        x = (j-20.5)*1.291
        m.box(STEEL,(x,-1.035,94.412),(.581,.551,.097),.073,.026,1)
        m.box(BRASS,(x,-1.035,94.349),(.467,.373,.063),.056,.022,1)
        m.box(STEEL,(x,-1.035,94.315),(.351,.289,.033))
        if j==41:
            continue
        if j%3==2:
            # Piazzole saldabili e interruzione per il taglio del nastro.
            for sign in (-1,1):
                m.box(GOLD,(x+.641,-1.031+.229*sign,94.421),(.406,.224,.056))
            m.box(DARK,(x+.641,-1.031,94.379),(.027,.91,.029))
        elif j%3==0:
            m.box(STEEL,(x+.641,-1.031,94.406),(.205,.534,.094))
            m.box(DARK,(x+.641,-1.031,94.344),(.209,.334,.067))
        else:
            for sign in (-1,1):
                m.box(GOLD,(x+.641,-1.031+.232*sign,94.41),(.161,.197,.068))
                m.rod(STEEL,(x+.641,-1.031+.232*sign,94.396),
                      (x+.641,-1.031+.232*sign,94.334),.067,7)


def lens(m):
    # Il nastro opalino si incastra sotto la gola. La visiera nasconde
    # le singole sorgenti anche guardando il pannello dal piano di lettura.
    plate(m,LIGHT,0,-1.063,94.074,56.676,.328,2.883,.143,.082,5)
    plate(m,LIGHT,0,-2.669,94.037,55.943,.267,.418,.124,.086,6)


def wiring(m):
    # Connettore e cavetto di servizio sotto la piastra superiore.
    plate(m,INK,0,2.62,96.463,56.44,5.31,.619,.437,.116,5)
    plate(m,DARK,0,2.964,96.485,55.981,4.697,.147,.359,.059)
    for sign in (-1,1):
        fastener(m,sign*26.489,3.031,96.47,.559,.747*sign,1,STEEL)
    for k in range(17):
        plate(m,INK,-21.481+k*1.117,3.057,96.483,.431,2.822,.095,.191,.041)
    plate(m,INK,18.376,3.151,96.283,10.474,3.044,.528,.337,.119,5)
    plate(m,TWILL,18.001,3.514,96.225,6.239,2.397,.297,.242,.077)
    for k in range(3):
        m.rod(DARK,(17+k*1.369,3.593,96.15),(17+k*1.369,3.823,96.15),.425,16)
        m.rod(BRASS,(17+k*1.369,3.812,96.15),(17+k*1.369,3.86,96.15),.286,12)
        plate(m,INK,17+k*1.369,3.889,96.15,.384,.08,.063,.032,.019,1)
    for x,z,d in ((1.252,97.017,1),(13.291,95.656,-1)):
        m.tube(DARK,[(x+v*d,3.47,z,r) for v,r in
                     ((-.116,.487),(.173,.491),(.358,.374),(.974,.303))],16)
        for k in range(3):
            u = x+d*(.416+k*.211)
            m.rod(RUBBER,(u,3.47,z),(u+.088*d,3.47,z),.384-.024*k,12)
    plate(m,INK,-.179,3.316,96.826,3.317,2.704,.64,.317,.113,4)
    for z in (96.173,97.437):
        fastener(m,-.577,3.605,z,.351,z,1,GOLD)
    m.tube(RUBBER,[(2.114+10.294*t,3.469+.175*sin(tau*t),
                    97.017-1.361*t*t*(3-2*t)+.371*sin(tau*t)**3,.213)
                   for t in (j/29 for j in range(30))],12)
