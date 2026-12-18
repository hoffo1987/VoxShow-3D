"""Altoparlanti da studio. Profili in cm, asse acustico verso −Y."""

from math import cos, sin, tau, sqrt
from regia import STEEL, DARK, RUBBER, GOLD, TEAL, COPPER

CONE = "MI_LinoDiffusore"
WOOFER, TWEETER = 12.22, 24.75


def ring(m,slot,z,profile,sides=96):
    """Sezione chiusa del pezzo tornito. Raggio e distanza dal centro della cassa."""
    m.loft(slot,[[(r*cos(i*tau/sides),-d,z+r*sin(i*tau/sides)) for i in range(sides)]
                 for r,d in profile],closed=True)


def screw(m,x,y,z,r,back=False):
    """Boccola brunita e testa con impronta esagonale."""
    k = 1 if back else -1
    m.tube(DARK,[(x,y+k*r*d,z,r*u) for d,u in ((-.103,1.175),(.055,1.175),(.109,1.06))],20)
    m.tube(STEEL,[(x,y+k*r*d,z,r*u) for d,u in ((.046,.964),(.194,.935),(.308,.801))],20)
    m.rod(RUBBER,(x,y+.293*k*r,z),(x,y+.327*k*r,z),r*.512,6)
    m.rod(DARK,(x,y+.323*k*r,z),(x,y+.335*k*r,z),r*.392,6)


def basket(m):
    """Otto nervature con luce passante. Sul retro, centraggio, magnete e sfogo."""
    z = WOOFER
    ring(m,DARK,z,((6.82,7.24),(6.82,7.89),(6.69,8.04),(5.87,8.04),
                   (5.87,7.46),(6.12,7.24)))
    for i in range(8):
        a = i*tau/8
        rails = []
        for d,r,h,b in ((3.09,3.414,.236,.227),(3.638,3.755,.196,.134),
                        (4.38,4.234,.163,.096),(6.715,6.081,.219,.092),
                        (7.51,6.398,.227,.162)):
            rails.append([((r+u)*cos(a+t),-d,z+(r+u)*sin(a+t)) for u,t in (
                (h,-.77*b),(h,.77*b),(.52*h,b),(-h,b),(-h,-b),(.52*h,-b))])
        m.loft(DARK,rails)
    ring(m,DARK,z,((3.997,2.38),(3.997,3.31),(3.869,3.596),(3.33,3.596),
                   (3.23,3.168),(2.093,3.168),(2.093,2.38)))
    # Centraggio ondulato e avvolgimento.
    rib = [(3.46-j*.039,3.346+.103*cos(tau*j/10)) for j in range(53)]
    ring(m,COPPER,z,rib+[(r,d-.065) for r,d in reversed(rib)],64)
    ring(m,GOLD,z,((1.57,2.12),(1.57,5.93),(1.434,5.93),(1.434,2.12)),64)
    for j in range(9):
        d = 3.542+.084*j
        ring(m,COPPER,z,((1.571,d),(1.623,d+.038),(1.571,d+.081)),48)
    ring(m,STEEL,z,((3.584,2.17),(3.584,2.619),(.907,2.619),(.907,2.17)))
    ring(m,RUBBER,z,((3.886,.798),(3.956,.891),(3.956,2.089),(3.814,2.234),
                     (.812,2.234),(.812,.798)))
    ring(m,DARK,z,((3.37,.412),(3.57,.607),(3.57,.859),(.743,.859),(.743,.412)))
    ring(m,TEAL,z,((3.095,.394),(3.095,.438),(1.127,.438),(1.127,.394)))
    ring(m,GOLD,z,((1.111,.356),(1.111,.468),(.791,.468),(.791,.356)),64)
    m.rod(RUBBER,(0,-.653,z),(0,-.795,z),.807,48)
    for i in range(-4,5):
        h = sqrt(.74**2-(.148*i)**2)
        m.rod(DARK,(i*.148,-.597,z-h),(i*.148,-.597,z+h),.033,6)
    for side in (-1,1):
        m.box(DARK,(side*.91,-3.17,z-4.099),(1.34,.517,1.466),.172,.092,3)
        m.rod(GOLD,(side*.91,-2.324,z-4.4),(side*.91,-3.446,z-4.4),.334,16)
        m.rod(COPPER if side>0 else RUBBER,(side*.91,-2.31,z-4.4),
              (side*.91,-2.62,z-4.4),.359,16)
        m.tube(GOLD,[(side*(.91-.467*t),-3.41-2.502*t,
                      z-4.364+2.931*t-.695*sin(t*tau/2),.047)
                     for t in (j/18 for j in range(19))],8)


def woofer(m):
    z = WOOFER
    # Guarnizione, cestello a vista e tornitura sul bordo.
    ring(m,RUBBER,z,((7.519,7.638),(7.519,7.954),(7.464,8.012),(6.543,8.012),(6.543,7.638)))
    ring(m,DARK,z,((7.406,7.797),(7.436,8.194),(7.387,8.309),(7.28,8.39),
                   (7.064,8.424),(7.036,8.36),(6.994,8.36),(6.933,8.424),
                   (6.421,8.424),(6.269,8.533),(6.214,8.565),(6.112,8.5),(6.112,7.797)))
    ring(m,GOLD,z,((7.254,8.38),(7.226,8.425),(7.143,8.438),(7.108,8.39)))
    ring(m,TEAL,z,((6.388,8.379),(6.38,8.497),(6.311,8.54),(6.269,8.484),(6.296,8.373)))
    for i in range(8):
        a = (i+.5)*tau/8
        screw(m,6.689*cos(a),-8.422,z+6.689*sin(a),.234)
    # Sospensione a semitoro, doppio labbro e filo di adesivo.
    roll = [(5.596+.644*cos(i*tau/48),8.167+.793*sin(i*tau/48)) for i in range(25)]
    ring(m,RUBBER,z,roll+[(r,d-.102) for r,d in reversed(roll)],112)
    ring(m,DARK,z,((5.106,8.084),(5.053,8.315),(4.97,8.323),(4.833,8.163),(4.866,8.007)))
    # Membrana in lino. La generatrice curva dal bordo fino alla bobina.
    cone = [(4.957-3.447*t,8.174-1.812*t-.493*t*t) for t in (i/20 for i in range(21))]
    ring(m,CONE,z,cone+[(r,d-.093) for r,d in reversed(cone)],112)
    ring(m,DARK,z,((2.226,6.323),(2.181,6.419),(2.08,6.441),(1.959,6.257),(2.059,6.106)))
    cap = [(2.14*cos(t),6.282+1.384*sin(t)) for t in (j*tau/72 for j in range(18))]
    m.tube(DARK,[(0,-d,z,r) for r,d in cap],96)
    ring(m,TEAL,z,((2.153,6.379),(2.153,6.539),(2.091,6.619),(2.041,6.542),(2.041,6.379)))


def oval(m,slot,profile,n=96):
    """Guida con apertura orizzontale, raccordata alla gola circolare."""
    rings = []
    for rx,rz,d,p in profile:
        ring_pts = []
        for j in range(n):
            x,z = cos(tau*j/n),sin(tau*j/n)
            k = (abs(x)**p+abs(z)**p)**(-1/p)
            ring_pts.append((rx*k*x,-d,TWEETER+rz*k*z))
        rings.append(ring_pts)
    m.loft(slot,rings,closed=True)


def tweeter(m):
    z = TWEETER
    oval(m,TEAL,((7.511,4.191,7.657,2.73),(7.511,4.191,8.052,2.73),
                 (7.387,4.109,8.181,2.73),(7.204,3.987,8.204,2.73),
                 (6.639,3.611,8.01,2.73),(6.639,3.611,7.657,2.73)))
    oval(m,GOLD,((7.326,4.077,8.126,2.73),(7.306,4.056,8.208,2.73),
                 (7.241,3.998,8.214,2.73),(7.218,3.972,8.112,2.73)))
    oval(m,DARK,((7.194,3.977,7.43,2.73),(7.194,3.977,8.166,2.73),
                 (7.051,3.885,8.283,2.73),(6.729,3.684,8.284,2.73),
                 (6.246,3.405,8.193,2.71),(5.552,3.162,8.117,2.51),
                 (4.639,2.958,8.023,2.46),(3.773,2.692,7.881,2.33),
                 (2.788,2.348,7.636,2.14),(2.302,2.126,7.365,2.05),
                 (1.977,1.973,7.058,2.),(1.822,1.822,6.873,2.),
                 (1.766,1.766,6.708,2.),(1.711,1.711,6.493,2.),
                 (1.711,1.711,5.717,2.),(6.642,3.583,5.717,2.73)))
    for side in (-1,1):
        for v in (-1,1):
            screw(m,side*5.966,-8.245,z+v*1.768,.212)
    ring(m,RUBBER,z,((1.836,6.116),(1.835,6.924),(1.594,6.924),(1.55,6.162)),64)
    ring(m,STEEL,z,((1.881,6.912),(1.843,7.063),(1.703,7.093),(1.622,6.99),(1.621,6.884)))
    # Membrana a profilo invertito. Il centro resta dietro il bordo.
    m.loft(GOLD,[[(r*cos(j*tau/72),-d,z+r*sin(j*tau/72)) for j in range(72)] for d,r in ((6.137,1.679),(6.781,1.608),(6.934,1.427),
        (6.941,1.362),(6.843,1.23),(6.756,1.122),(6.652,.957),(6.546,.742),
        (6.452,.533),(6.396,.264),(6.383,.111))])
    # Due famiglie di fili, con alternanza sopra e sotto ad ogni incrocio.
    pitch = .108
    for i in range(-15,16):
        p = i*pitch
        half = sqrt(1.784**2-p*p)
        steps = max(20,round(half*6/pitch))
        for cross in (False,True):
            wire = []
            for j in range(steps+1):
                t = (2*j/steps-1)*half
                x,h = (p,t) if cross else (t,p)
                depth = 7.732-.227*(x*x+h*h)+(.0213 if cross else -.0213)*cos(.5*tau*(t/pitch+i))
                wire.append((x,-depth,z+h,.0157))
            m.tube(DARK,wire,6)
