"""Interfaccia di ascolto, collegamenti posteriori e coppia di matite da copione."""

from math import cos, sin, tau

from banco_regia import CONTROL, HIDE, lead
from regia import (AMBER, BLUE, CORD_BLACK, CORD_TEAL, DARK, FRONT, GAUGE, GOLD, PAPER,
                   RUBBER, STEEL, TEAL, WOOD)


def screw(m,x,y,z,r,d):
    m.tube(GOLD,[(x,y+d*b*r,z,r*a) for b,a in
                 ((-.22,.942),(.181,1.),(.303,.903),(.369,.744))],18)
    m.rod(DARK,(x,y+.312*r*d,z),(x,y+.389*r*d,z),r*.433,6)


def plate(m,slot,x,y,z,w,h,depth,r,roll=.03):
    m.box(slot,(x,y,z),(w,h,depth),r,roll,6,FRONT)


def dial(m,x,angle):
    z=80.9
    for slot,y,w,h,d,r in ((GOLD,-21.248,6.455,4.583,.209,.701),
                           (DARK,-21.354,6.293,4.429,.228,.611),
                           (GAUGE,-21.462,5.973,4.12,.071,.491)):
        plate(m,slot,x,y,z,w,h,d,r)
    base=z-2.36*.72
    m.tube(DARK,[(x+l*sin(angle),-21.547,base+l*cos(angle),r)
                 for l,r in ((-.187,.068),(1.316,.034),(2.845,.021),(3.349,.014))],10)
    m.rod(DARK,(x,-21.48,base),(x,-21.583,base),.296,32)
    m.rod(GOLD,(x,-21.571,base),(x,-21.604,base),.151,24)
    plate(m,AMBER,x,-21.52,z+2.012,4.963,.046,.069,.021,.014)


def controls(m):
    # La corona fresata ruota con l'indice, la scala è serigrafata sul pannello fisso.
    x,z=54.74,80.25
    m.collar(DARK,(x,-21.293,z),(0,1,0),2.394,1.995,.314,72)
    m.collar(GOLD,(x,-21.476,z),(0,1,0),2.266,2.127,.137,72)
    m.tube(GOLD,[(x,y,z,r) for y,r in ((-21.203,1.844),(-21.589,2.013),(-21.723,2.109),
                (-23.107,2.109),(-23.216,2.063),(-23.288,1.991),(-23.292,1.906))],80)
    for i in range(84):
        a=tau*i/84
        u,w=x+2.103*cos(a),z+2.103*sin(a)
        m.rod(GOLD,(u,-21.769,w),(u,-23.091,w),.05,7)
    m.tube(DARK,[(x,y,z,r) for y,r in
           ((-23.279,1.865),(-23.346,1.844),(-23.393,1.787),(-23.41,1.693))],72)
    for k in (1.576,1.628,1.701):
        m.collar(TEAL,(x,-23.41,z),(0,1,0),k,k-.017,.018,72)
    a=-.894
    m.rod(PAPER,(x+1.231*sin(a),-23.421,z+1.231*cos(a)),
                (x+1.817*sin(a),-23.421,z+1.817*cos(a)),.044,10)
    m.rod(AMBER,(x+1.94*sin(a),-23.263,z+1.94*cos(a)),
                (x+1.94*sin(a),-23.327,z+1.94*cos(a)),.081,18)
    for j,x in enumerate((40,43.54,46.96)):
        z=77.695
        m.rod(STEEL,(x,-21.18,z),(x,-21.47,z),.502,6)
        m.collar(GOLD,(x,-21.491,z),(0,1,0),.389,.217,.138,28)
        m.rod(RUBBER,(x,-21.458,z),(x,-21.57,z),.234,20)
        d=.361 if j==1 else -.361
        m.tube(STEEL,[(x+t*d,-21.486-t,z,r) for t,r in
               ((0,.12),(.42,.099),(.799,.161),(.951,.162),(1.019,.107))],18)
    x=59.833
    m.rod(DARK,(x,-21.202,82.04),(x,-21.431,82.04),.847,6)
    m.collar(GOLD,(x,-21.435,82.04),(0,1,0),.675,.388,.318,40)
    m.collar(STEEL,(x,-21.591,82.04),(0,1,0),.54,.339,.123,36)
    m.rod(RUBBER,(x,-21.412,82.04),(x,-21.469,82.04),.405,36)
    for x,z,r in ((59.833,78.549,.933),(50.017,77.756,.329)):
        m.collar(GOLD,(x,-21.282,z),(0,1,0),r,r*.789,.213,36)
        m.rod(DARK,(x,-21.192,z),(x,-21.519,z),r*.792,36)
        m.rod(BLUE,(x,-21.507,z),(x,-21.541,z),r*.487,32)


def patch(m):
    # Due ingressi cablati e due uscite XLR a tre poli.
    for i,x in enumerate((41,45,50,54)):
        h=80.314
        plate(m,DARK,x,-2.066,h,3.126,3.591,.284,.436)
        m.collar(STEEL,(x,-1.882,h),(0,1,0),1.334,1.137,.422,44)
        m.rod(RUBBER,(x,-1.926,h),(x,-1.793,h),1.151,40)
        for d in (-1,1):
            screw(m,x+d*1.169,-1.914,h+d*1.316,.196,1)
        if i>=2:
            for a,b in ((-.508,.209),(.508,.209),(0,-.483)):
                m.tube(GOLD,[(x+a,y,h+b,r) for y,r in
                       ((-1.812,.141),(-1.532,.142),(-1.434,.084))],14)
            plate(m,STEEL,x,-1.776,h+1.292,.758,.392,.34,.087)
            continue
        cable=CORD_TEAL if i==0 else CORD_BLACK
        r=(.313,.277)[i]
        m.tube(DARK,[(x,y,h,w) for y,w in ((-1.877,.872),(-1.291,.932),
                (-.109,.899),(.017,.755),(.449,.714),(1.508,.389))],32)
        for y,w in ((-1.387,.944),(-.556,.967),(-.363,.948),(.195,.784),(.535,.724)):
            m.collar(STEEL if y<-.48 else GOLD,(x,y,h),(0,1,0),w,w-.186,.128,32)
        for j in range(4):
            m.collar(RUBBER,(x,.78+j*.189,h),(0,1,0),.693-j*.069,.304,.121,20)
        points=[(x,1.473,h),(x-.467,2.431,h-.173),(x-2.359,3.344,h-.789),
                (35.629+i*1.622,5.214+i*1.556,77.289),(34.127+i*1.526,8.941,75.587),
                (34.818+i*1.654,15.284,75+r),(36.104+i*1.541,23.115-i*1.48,75+r),
                (38.634+i*.634,27.707-i*1.635,75.597),(41.536,28.83-i*1.65,76.036),
                (43.117,28.83-i*1.65,75.963),(43.52,28.83-i*1.65,75.126)]
        lead(m,cable,points,r,True)
    m.rod(DARK,(59,-2.192,80.29),(59,-1.86,80.29),.825,6)
    m.collar(STEEL,(59,-1.849,80.29),(0,1,0),.639,.427,.207,32)
    # Spina di alimentazione a squadra. Il cordone passa sotto i due segnali.
    m.rod(GOLD,(59,-1.88,80.29),(59,-1.384,80.29),.357,20)
    m.box(DARK,(59,-.674,80.29),(1.149,1.811,1.162),.523,.196,6)
    m.tube(DARK,[(x,-.334,80.29,r) for x,r in
           ((58.954,.528),(58.28,.473),(58.131,.401),(57.309,.323))],24)
    for x in (57.467,57.697,57.928):
        m.collar(RUBBER,(x,-.334,80.29),(1,0,0),.439,.296,.138,20)
    lead(m,CORD_BLACK,[(57.351,-.334,80.29),(55.535,-.334,80.13),
         (50.293,.155,78.878),(44.747,.874,77.259),(40.365,1.35,76.143),
         (37.891,4.116,75.392),(36.931,9.096,75.245),(37.615,15.052,75.245),
         (38.657,20.218,75.246),(40.443,24.113,75.572),(42.369,26.293,76.484),
         (43.552,27.28,76.811),(44.107,27.91,76.21),(44.137,28,75.126)],.241,True)


def amplifier(m):
    for x in (39.87,60.13):
        for y in (-18.19,-5.086):
            for slot,z,d,r in ((RUBBER,75,.311,1.2),(GOLD,75.298,.327,1.213),(DARK,75.603,.428,1.129)):
                m.rod(slot,(x,y,z),(x,y,z+d),r,32)
    plate(m,DARK,50,-11.519,80.15,26.67,8.524,18.424,.965,.192)
    for x in (36.67,63.33):
        m.box(WOOD,(x,-11.5,80.15),(1.63,19.5,8.886),.681,.387,7)
        for y in (-18.119,-4.88):
            m.rod(GOLD,(x,y,84.553),(x,y,84.633),.302,24)
            m.rod(DARK,(x,y,84.619),(x,y,84.652),.148,6)
    plate(m,GOLD,50,-20.909,80.15,25.489,8.356,.497,.676,.119)
    plate(m,CONTROL,50,-21.137,80.15,25.276,8.12,.202,.581,.067)
    plate(m,CONTROL,50,-2.273,80.15,25.206,7.248,.272,.571,.091)
    for x in (37.997,62.003):
        for z in (76.883,83.418):
            screw(m,x,-21.22,z,.235,-1)
    for x,a in ((41.68,-.435),(48.38,.236)):
        dial(m,x,a)
    controls(m)
    patch(m)
    # Dissipatore estruso. Le due griglie lasciano visibile il fondo verniciato.
    for x in (44.624,55.376):
        m.box(RUBBER,(x,-9.6,84.397),(9.774,9.563,.225),.672,.092,6)
        for j in range(-9,10):
            m.box(DARK,(x+j*.481,-9.6,84.589),(.214,9.264,.31),.103,.061,4)
        for y in (-15.593,-16.295,-16.997,-17.699):
            m.box(RUBBER,(x,y,84.414),(9.077,.357,.066),.166,steps=6)
    for j,k in enumerate((.638,1.188,.745,1.604,.984,.714,.458)):
        m.box(GOLD,(50+(j-3)*.417,-18.956,84.427),(.199,k,.076),.091,.028,5)


def pencil(m,y,tip,coat,eraser):
    z=75.721
    cedar='MI_Cedro'
    r=.427
    # Fusto esagonale con faccia superiore piana, punta tagliata a festoni.
    def ring(x,w,scallop=0):
        points=[]
        for i in range(6):
            a,b=i*tau/6,(i+1)*tau/6
            for j in range(5):
                t=j/5
                points.append((x+scallop*sin(t*tau/2),y+w*((1-t)*cos(a)+t*cos(b)),
                               z+w*((1-t)*sin(a)+t*sin(b))))
        return points
    def circle(x,w):
        return [(x,y+w*cos(a),z+w*sin(a)) for a in (i*tau/30 for i in range(30))]
    start=tip+2.031
    m.loft(coat,[ring(start,r,-.223),ring(start+.148,r),ring(28.913,r)],False)
    m.loft(cedar,[circle(tip+.545,.117),circle(tip+1.193,.247),ring(start+.023,r-.002,-.223)])
    m.tube('MI_Grafite',[(tip+d,y,z,w) for d,w in
           ((0,.019),(.086,.045),(.471,.114),(.588,.117))],18)
    m.box(CONTROL,(21.42,y,z+.371),(7.329,.376,.008),.047,steps=4)
    m.tube(GOLD,[(x,y,z,w) for x,w in
           ((28.811,.432),(28.867,.451),(29.504,.451),(29.652,.418),(30.218,.418))],32)
    for x in (28.921,29.073,29.231,29.489):
        m.collar(GOLD,(x,y,z),(1,0,0),.472,.424,.063,28)
    for i in range(12):
        a=tau*i/12
        m.rod(DARK,(29.304,y+.45*cos(a),z+.45*sin(a)),(29.415,y+.45*cos(a),z+.45*sin(a)),.021,6)
    for d in (-1,1):
        m.box(GOLD,(30.064,y+.347*d,z),(.988,.176,.748),.083,.049,4)
        m.box(DARK,(30.239,y+.392*d,z),(.259,.108,.521),.049,.016,3)
    m.box(eraser,(30.688,y,z),(1.051,.674,.688),.109,.091,6)


def pencils(m):
    from Stanze.SM_Computer import seam
    m.box(RUBBER,(21,-29.3,75.099),(22.54,4.608,.198),1.419,.077,8)
    m.box(GOLD,(21,-29.3,75.198),(22.481,4.561,.084),1.381,.031,8)
    m.box(HIDE,(21,-29.3,75.276),(22.446,4.531,.162),1.392,.071,8)
    seam(m,21,-29.3,21.742,3.876,1.067,lambda u,v:75.35,.025)
    for y,tip,coat,eraser in ((-30.18,10.937,'MI_Cedro',RUBBER),(-28.42,12.514,TEAL,PAPER)):
        pencil(m,y,tip,coat,eraser)
        for x in (16.338,26.641):
            # Striscia di cuoio con due bordi ripiegati e rivetti di arresto.
            def strap(slot,w,h):
                path=[(-.65,-.403),(-.643,.004)]
                path.extend([(-.643*cos(a),.516*sin(a)+.004) for a in (tau*i/32 for i in range(1,17))])
                path.append((.65,-.403))
                rings=[]
                for u,v in path:
                    rings.append([(x+a,y+u*(1+d),75.721+v*(1+d)) for a,d in
                                 ((-w,-h),(w,-h),(w,h),(-w,h))])
                m.loft(slot,rings[::-1],False)
            strap(HIDE,.644,.124)
            for u in (-.522,.522):
                m.tube(GOLD,[(x+u,y+.722*cos(a),75.725+.583*sin(a),.023)
                             for a in (i*tau/36 for i in range(19))],7)
            for v in (-.88,.88):
                m.rod(GOLD,(x,y+v,75.327),(x,y+v,75.389),.102,18)
