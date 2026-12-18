"""Fascicoli A4 del leggio. Coordinate in centimetri rispetto alla cerniera del piano."""

from math import cos, exp, radians, sin, sqrt

from leggio import board_part, local


PAPER = "MI_CartaLeggio"
LEATHER = "MI_PelleLeggio"
BLUE = "MI_SmaltoPetrolio"
RED = "MI_LaccaRame"


def _bend(side, u, v):
    """Il centro rimane piano. Il lembo vicino al lettore si avvolge su un cilindro obliquo."""
    outer = 10.5-side*u
    bottom = v+18.05
    top = 11.65-v
    flank = max(0, 1-(10.5-abs(u))/1.5)**2
    toe = max(0, 1-bottom/2.95)**2
    head = max(0, 1-top/2.6)**2
    # Il segno lasciato dal pollice, l'ondulazione libera e la pressione della pinza.
    h = .033*flank*(.41+sin(.91*v+side)+.38*cos(.42*v))
    h += toe*(.075+.041*sin(.73*u)+.033*cos(.41*u+side))
    h += head*(.054+.037*sin(1.09*u))*min(1.,max(0.,(abs(u)-2.4)/2))
    h += .134*head**2*max(0,1-(21-outer)/4.3)**2
    h -= .026*toe*exp(-((outer-5.8)/.74)**2)
    # Le due orecchie sono diverse. La lunghezza dell'arco si conserva anche in punta.
    nx,ny = (.629,.777) if side>0 else (.772,.636)
    curvature = .355 if side>0 else .282
    distance = max(0., (2.43 if side>0 else 1.91)-nx*outer-ny*bottom)
    angle = distance*curvature
    retreat = distance-sin(angle)/curvature
    return u-side*nx*retreat,v+ny*retreat,h+(1-cos(angle))/curvature


def _sheet(m, side, xs, ys, z, thickness, *, printed=True, moving=False, offset=(0,0,0)):
    # Una sola pelle chiusa, con normali separate sul taglio e nessun ventaglio di triangoli.
    dx,dy,angle = offset
    c,s = cos(radians(angle)),side*sin(radians(angle))
    slot = ("MI_CopioneSx" if side<0 else "MI_CopioneDx") if printed else PAPER
    rings = []
    for v in ys:
        row = []
        for u in xs:
            # Lieve usura degli spigoli, senza modificare il formato o il centro della pagina.
            r = .083
            a = max(0., (abs(u)-10.5+r)/r)
            b = max(0., (abs(v+3.2)-14.85+r)/r)
            x = u-r*a*(1-sqrt(1-b*b*.5))*(1 if u>0 else -1)
            y = v-r*b*(1-sqrt(1-a*a*.5))*(1 if v>0 else -1)
            if moving:
                x,y,lift = _bend(side,x,y)
            else:
                edge = max(0.,abs(x)-9.5)**2+max(0.,abs(y+3.2)-13.85)**2
                lift = -.002*edge*(1+sin(.9*x+.63*y+z*131))
            row.append((side*(11+dx)+x*c-(y+3.2)*s,dy-3.2+x*s+(y+3.2)*c,z+lift))
        rings.append([local(*p) for p in row]+[local(x,y,h-thickness) for x,y,h in reversed(row)])
    first = len(m.faces)
    n = len(xs)
    m.loft(PAPER,rings)
    for i in range(len(ys)-1):
        start = first+2*i*n
        m.surface[start:start+n-1] = [(slot,True)]*(n-1)
        for k in (n-1,2*n-1):
            m.surface[start+k] = (PAPER,False)
    for i in range(len(m.faces)-2,len(m.faces)):
        cap = m.faces[i]
        m.faces[i] = cap[0],cap[1],cap[-2],cap[-1]
        for j in range(1,n-1):
            m.face((cap[j],cap[j+1],cap[-2-j],cap[-1-j]),PAPER)


def top_sheet(m, side):
    xs = (0.,1.4,2.4,3.8,5.1,6.1,6.7,7.15,7.6,8.05,8.5,8.95,9.37,9.75,10.05,10.3,10.42,10.46,10.5)
    ys = (-18.05,-18.01,-17.97,-17.85,-17.59,-17.31,-17.05,-16.75,-16.44,-16.1,
          -15.75,-15.39,-15.02,-14.5,-13.,-11.,-9.,-7.,-5.,-3.,-1.,1.,3.,5.,7.,8.5,
          9.1,9.58,10.,10.48,10.84,11.2,11.47,11.57,11.61,11.65)
    _sheet(m,side,sorted(set(xs+tuple(-x for x in xs))),ys,5.63,.036,moving=True)


def reserves(m):
    """Cartellina, separatori sporgenti e cinque fogli di cui si vede il taglio."""
    box = board_part(m)
    xs = (-10.5,-10.42,-9.6,-7.2,-4.,0.,4.,7.2,9.6,10.42,10.5)
    ys = (-18.05,-17.97,-17.,-13.,-8.,-3.2,2.,7.,10.6,11.57,11.65)
    for side in (-1,1):
        x = side*11
        box(LEATHER,x,-2.945,5.416,(21.86,30.47,.038),.32,.012)
        # Le linguette di cartoncino spuntano fuori dal pacco, lontane da battuta e segnariga.
        tabs = ((1.85,BLUE),(-11.92,RED)) if side<0 else ((7.43,RED),(1.72,BLUE),(-8.27,LEATHER))
        for i,(y,color) in enumerate(tabs):
            box(color,side*22.08,y,5.452+.017*i,(1.64,3.62,.023),.295,.009)
        # Le copie non sono perfettamente a registro. La battuta inferiore le trattiene tutte.
        for i,offset in enumerate(((.059,.208,-.21),(-.116,.061,.32),
                                   (.095,.074,-.16),(-.045,-.042,.24))):
            _sheet(m,side,xs,ys,5.455+i*.02,.015,printed=False,offset=offset)
        _sheet(m,side,xs,ys,5.54,.018)
