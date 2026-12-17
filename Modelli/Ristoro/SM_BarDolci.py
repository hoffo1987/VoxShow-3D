"""Pasticceria del banco. I cartellini corrispondono alle tre colonne dei vassoi."""

from math import cos, sin, pi, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import Bar, export_static, NUT, DARK, BLACK, SILVER, GOLD, TEAL, IVORY, PAPER, GLOW
from loose import mark


# Finiture riservate agli ingredienti. I nomi degli slot sono quelli della casa.
PASTRY, CRUMB, COCOA, GANACHE = "MI_FibraSecca", "MI_Pelle", "MI_Terra", "MI_Toppa"
CREAM, ICING, JAM, CITRUS = "MI_Camoscio", "MI_Parquet", "MI_Sepalo", "MI_Costa"
BERRY, BLUE, KIWI, MINT = "MI_Labbra", "MI_Indaco", "MI_Fono", "MI_Germoglio"


def preview_materials():
    # Due nomi specifici di queste finiture non sono nella palette di comune.
    import bpy
    for name, tint in ((ICING, (.98, .93, .86)), (KIWI, (.38, .58, .044))):
        if name not in bpy.data.materials:
            mat = bpy.data.materials.new(name)
            mat.diffuse_color = (*tint, 1)
            mat.roughness = .82 if name == ICING else .32
            if bpy.app.version < (5, 0, 0):
                mat.use_nodes = True
            shader = next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
            shader.inputs['Base Color'].default_value = mat.diffuse_color
            shader.inputs['Roughness'].default_value = mat.roughness


def morsel(m, slot, x, y, z, size, angle, ratio=.47):
    """Scheggia di pasta o grano di zucchero, appena schiacciato."""
    c, s = cos(angle), sin(angle)
    corners = ((-1, -.37), (.46, -1), (1, .61), (-.44, .87))
    m.loft(slot, [[(x+size*(c*u-s*ratio*v)*scale, y+size*(s*u+c*ratio*v)*scale,
                    z+size*(h-.17*u)) for u, v in corners]
                  for scale, h in ((.93, -.34), (.75, .41))], False)


def pastry_arc(m, x, y, z, flavor, *, width=1., detail=False):
    """Cornetto. Un foglio di spessore variabile gira intorno alla mezzaluna.

    Le pieghe sul dorso si aprono verso le punte. Il bordo più sottile di
    ciascuna piega è una coppia di facce chiare, ricavata nella stessa pelle.
    """
    sides = 26 if detail else 16
    phase = flavor*1.93
    cuts = [-1, -.89, -.746, -.556, -.297, -.097, .174, .392, .591, .783, .927, 1]

    def point(t, a, scale):
        # La stessa coordinata obliqua governa le pieghe e la loro guarnizione.
        t += (1-t*t)*(.062*sin(a+t*3.23+phase)+.021*cos(2*a+t*3.91))
        h = 1-abs(t)**1.39
        f = t*(1.39+.083*cos(phase))+.077*t**3
        r = (h*(3.46+.16*sin(phase))+.26)*scale
        r *= 1+.034*cos(5*a+2*t)+.028*sin(3*a+phase+t*4)+.04*sin(6*t+phase)
        side = r*cos(a)
        u = 7.61*sin(f)+side*sin(f)
        v = (7.81+side)*cos(f)-3.4+.31*sin(t*4+phase)
        height = (.27+2.72*h)+r*.874*sin(a)
        # Leggero schiacciamento sulla carta. Le punte sono rialzate e arricciate.
        return x+width*u, y+v, z+max(0., height)+.61*t**6

    rows, colors = [], []
    for k, (p, q) in enumerate(zip(cuts, cuts[1:])):
        for j, (f, r) in enumerate(((0, .836), (.081, .966), (.181, 1.028),
                                     (.46, 1.087), (.811, 1.06), (.951, 1.02))):
            a = p+(q-p)*f
            rows.append([point(a, tau*i/sides, r) for i in range(sides)])
            colors.append(CRUMB if j in (0, 5) or k in (0, 10) else PASTRY)
    rows.append([point(1, tau*i/sides, .84) for i in range(sides)])
    first = len(m.faces)
    m.loft(PASTRY, rows)
    for k, color in enumerate(colors):
        for i in range(sides):
            if i>=sides//2 and k%6==0:
                color = PASTRY
            m.surface[first+k*sides+i] = (color, True)
    # I sottili risvolti seguono la pelle sui due lati della spira.
    for k in range(2, 10):
        edge = rows[k*6-1][:sides//2+1]
        m.tube(PASTRY, [(*p, .073 if detail else .091) for p in edge], 5)
    if flavor in (1, 4):
        # Colata discontinua sul dorso per il cornetto al cioccolato.
        for k in (3, 4, 5, 6, 7):
            line = []
            for j in range(2, sides//2+2):
                u, v, w = rows[k*6+2][j]
                line.append((u, v, w+.05, .13+.021*cos(j+phase)))
            m.tube(GANACHE, line, 7)
    for i in range(39 if detail else 21):
        k = 2+(i*3+i//3)%7
        j = round((.25+.133*sin(i*1.78))*sides)
        u, v, h = rows[6*k+1+i%4][j]
        topping = (ICING, GANACHE, CRUMB, JAM, PASTRY)[flavor]
        size = (.081+.136*(.51+.48*sin(i*2.39))) if flavor else .19+.139*cos(i)**2
        morsel(m, topping, u, v, h+.022, size, phase+.91*i, .53)


def bun(m, x, y, z, index):
    # Taglio longitudinale a V. Le due croste arrivano alla base e la
    # panna levigata con la spatola fuoriesce di poco dalle estremità.
    start = len(m.vertices)
    phase = index*2.91
    width = .91+.044*sin(phase)
    length = 6.61+.29*cos(phase)
    steps = 26 if index < 3 else 20
    profile = ((-.023, .16), (.014, 1.81), (.36, 3.14), (1.31, 5.29), (1.79, 6.86),
               (2.16, 7.21), (2.76, 7.09), (3.74, 6.66), (4.66, 5.68),
               (5.17, 4.31), (5.11, 3.03), (4.57, 1.63), (3.61, .57),
               (2.81, .11), (1.83, 0), (.19, 0))

    def point(axial, u, h):
        angle = (axial-.5)*pi*.94
        f = cos(angle)
        d = f**.83
        a = width*u*d*(1+.029*cos(angle*7+phase)+.016*sin(u*3+phase))
        return x+a+.17*sin(angle*2+phase), y+length*sin(angle), z+3.46*(1-f)+h*d

    for side in (-1, 1):
        first = len(m.faces)
        rings = [[point(i/steps, side*u, h) for u, h in profile[::side]]
                 for i in range(steps+1)]
        m.loft(PASTRY, rings)
        for k in range(steps):
            for j in range(len(profile)):
                q = j if side>0 else (len(profile)-2-j)%len(profile)
                slot = PASTRY
                if q<4 or q>=12:
                    slot = CRUMB
                if q in (5, 6) and 2<k<steps-3 and index%3 != 1:
                    slot = ICING
                m.surface[first+k*len(profile)+j] = (slot, True)
        for i in range(22):
            j = (6, 7, 8, 7)[i%4]
            u, v, w = rings[2+(i*5)%(steps-4)][j if side>0 else -1-j]
            morsel(m, ICING, u, v, w, .127+.069*sin(i+phase), .86*i)

    fill = ((-1.11, 3.54), (-2.23, 6.61), (-2.14, 7.16), (-1.71, 7.53),
            (-.81, 7.7), (.04, 7.79), (.91, 7.74), (1.81, 7.48),
            (2.16, 7.13), (2.36, 6.61), (1.07, 3.51), (.14, 1.53))
    rows = []
    for i in range(steps+1):
        row = []
        for u, h in fill:
            a = i/steps
            dx, dy, dz = point(a, u, h+.146*cos(1.71*i+u+phase))
            row.append((dx, dy+.48*sin((a-.5)*pi), dz))
        rows.append(row)
    m.loft(CREAM, rows)
    for i in range(9):
        u, v, h = rows[steps//2-4+i][4+i%3]
        morsel(m, (ICING, GANACHE, CITRUS)[index%3], u, v, h+.046,
               .23+.077*sin(phase+i), i*2.36, .71)
    if index in (1, 5):
        for i in (-4, -1, 2, 5):
            m.pipe(GANACHE, .091, rows[steps//2+i][1:10], 5)
    m.yaw(start, x, y, (-12, 9, 14, -4, 12, 5)[index])


def leaf(m, x, y, z, angle, scale=1):
    """Menta lievemente ritorta, nervatura centrale in rilievo."""
    c, s = cos(angle), sin(angle)
    rows = []
    for i, (w, h) in enumerate(((.13, 0), (.67, .39), (.86, .68), (.71, .97),
                                  (.52, 1.09), (.081, 1.34))):
        line = []
        for v, f in ((-1, 0), (0, -.26), (1, .06), (.57, .086), (0, -.041), (-.61, .061)):
            u, a = i*.53, v*w
            line.append((x+scale*(u*c-a*s), y+scale*(u*s+a*c),
                         z+scale*(h+f*w+.171*a*cos(i*.68))))
        rows.append(line)
    m.loft(MINT, rows)
    m.tube(MINT, [(*row[4], scale*(.086-i*.012)) for i, row in enumerate(rows)], 5)


def blueberry(m, x, y, z, r=1):
    # Il calice depresso termina in cinque punte. Il gambo è stato staccato.
    rows = []
    for h, f in ((-.09, .43), (.26, .86), (.81, 1), (1.33, .91),
                 (1.61, .67), (1.71, .39), (1.57, .19)):
        row = []
        for i in range(10):
            a = tau*i/10+.11*x
            q = f if h!=1.71 or i%2 else .25
            dh = .17 if h==1.71 and i%2 else 0
            row.append((x+r*q*cos(a), y+r*q*sin(a), z+r*(h+dh)))
        rows.append(row)
    m.loft(BLUE, rows)
    m.rod(GANACHE, (x, y, z+1.51*r), (x, y, z+1.61*r), r*.21, 7)


def strawberry(m, x, y, z, size, phase, cut=False):
    """Fragola intera o metà col cuore chiaro. La punta si inclina verso il bordo."""
    c, s = cos(phase), sin(phase)
    def point(u, v, h):
        a = u+.096*h
        b = v+.16*h
        return x+size*(a*c-b*s), y+size*(a*s+b*c), z+size*h

    profile = ((-.16, .86), (.21, 1.33), (.77, 1.47), (1.39, 1.34),
               (2.03, 1.07), (2.66, .64), (3.08, .31), (3.17, .14))
    rings = []
    n = 11 if cut else 14
    for i, (h, r) in enumerate(profile):
        row = []
        for j in range(n):
            t = pi*j/(n-1) if cut else tau*j/n
            f = r*(1+.051*cos(3*t+h)+.033*sin(t*5-i*1.11))
            row.append(point(f*cos(t), f*sin(t), h))
        rings.append(row)
    m.loft(BERRY, rings)
    if cut:
        # Anello di polpa più chiara intorno al cuore della fetta.
        for mat, w, front in ((CITRUS, .79, .08), (BERRY, .71, .14), (CREAM, .26, .19)):
            rows = []
            for h, r in profile[1:-1]:
                rows.append([point(u*r*w, -front+v*.083, .31+.76*h)
                             for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))])
            m.loft(mat, rows)
    for i in (1, 2, 3, 4, 5):
        h, r = profile[i]
        for j in range(i%2, n, 3):
            u, v, w = rings[i][j]
            t = phase+(pi*j/(n-1) if cut else tau*j/n)
            m.rod(CRUMB, (u, v, w-.046*size),
                  (u+.024*size*cos(t), v+.024*size*sin(t), w+.126*size),
                  .067*size, 5)


def slice_fruit(m, x, y, z, yaw, kiwi, radius=2.57, tilt=1.11):
    # Fetta di agrume o kiwi. L'asse della buccia è inclinato verso
    # l'osservatore, così i semi e gli spicchi restano leggibili di fronte.
    c, s = cos(yaw), sin(yaw)
    def point(u, v, h):
        d = v*cos(tilt)-h*sin(tilt)
        return x+u*c-d*s, y+u*s+d*c, z+v*sin(tilt)+h*cos(tilt)

    def sector(mat, start, end, outer, inner, h1, h2, count):
        arc = [(outer*cos(start+(end-start)*i/count), outer*sin(start+(end-start)*i/count))
               for i in range(count+1)]
        if inner:
            arc.extend(((inner*cos(end), inner*sin(end)), (inner*cos(start), inner*sin(start))))
        m.loft(mat, [[point(u, v, h) for u, v in arc] for h in (h1, h2)])

    sector(KIWI if kiwi else JAM, 0, pi, radius, 0, -.32, .051, 21)
    if kiwi:
        sector(CREAM, 0, pi, radius*.32, 0, .04, .091, 13)
        for i in range(10):
            a = pi*(i+.44)/10
            f = radius*(.48+.034*cos(i*3))
            start = point(f*cos(a), f*sin(a), .087)
            end = point((f+.19)*cos(a), (f+.19)*sin(a), .097)
            m.rod(COCOA, start, end, .074, 5)
    else:
        sector(CREAM, 0, pi, radius*.916, 0, .011, .122, 18)
        for i in range(5):
            a = pi*i/5
            sector(CITRUS, a+.024, a+pi/5-.024, radius*.844, .27, .113, .211, 4)


def rosette(m, x, y, z, s=1, slot=CREAM):
    """Bocchetta stellata, torsione progressiva e punta che si ripiega."""
    rows = []
    for h, r, phi in ((-.14, .94, 0), (.31, 1.26, .174), (.76, 1.19, .49),
                      (1.11, 1.01, .81), (1.44, .77, 1.06), (1.87, .44, 1.47),
                      (2.17, .11, 1.86)):
        row = []
        for i in range(14):
            a = phi+i*tau/14
            f = s*r*(1.12 if i%2 else .76)
            row.append((x+f*cos(a)+s*.121*h*h, y+f*sin(a), z+h*s))
        rows.append(row)
    m.loft(slot, rows)


def tart(m, x, y, z, index):
    # Pirottini plissettati e stampo da frolla smerlato, su raggi distinti.
    def shell(slot, profile, n, flute, closed=False):
        rows = []
        for r, h in profile:
            line = []
            for j in range(n):
                t = tau*j/n+.081*index
                f = r+flute*(j%2)
                line.append((x+f*cos(t), y+f*sin(t), z+h+.046*h*sin(5*t+index)))
            rows.append(line)
        m.loft(slot, rows, closed=closed)

    shell(PAPER if index%2 else GOLD,
          ((3.99, .14), (5.16, 2.27), (5.07, 2.31), (3.87, .16)), 36, .34, True)
    shell(PASTRY, ((3.81, 0), (4.11, .26), (4.99, 2.13), (5.21, 2.71),
                   (5.04, 2.99), (4.46, 3.09), (4.17, 2.84), (3.89, 1.51)), 36, .245)
    m.post(GANACHE if index in (2, 4) else CREAM, x, y,
           [(z+1.39, 3.84), (z+2.71, 4.41), (z+3.01, 4.36), (z+3.34, 3.49)], 24)
    if index in (0, 3, 5):
        m.post(JAM, x, y, [(z+3.11, 4.09), (z+3.41, 3.54)], 20)
    h = z+3.34
    if index == 0:
        strawberry(m, x-1.11, y-1.77, h, 1.18, -.41, True)
        strawberry(m, x-1.87, y+.81, h, .87, .49)
        rosette(m, x+1.34, y+1.51, h)
        for u, v in ((1.24, -2.13), (2.67, -.71), (1.14, -.39)):
            blueberry(m, x+u, y+v, h, .91)
        leaf(m, x-1.63, y+.97, h+1.64, 2.33)
    elif index == 1:
        slice_fruit(m, x+.66, y+.96, h, -.24, False, 2.81, 1.16)
        slice_fruit(m, x-.96, y-1.11, h, .39, True, 2.76, .86)
        strawberry(m, x+2.19, y-1.24, h, .91, -.39)
        blueberry(m, x-.66, y-2.37, h, .86)
        blueberry(m, x-2.51, y+.66, h, .91)
        leaf(m, x+.81, y+.84, h+1.11, 1.81)
    elif index == 2:
        for i in range(5):
            t = tau*i/5+.34
            rosette(m, x+2.68*cos(t), y+2.68*sin(t), h-.06, .94,
                    COCOA if i%2==0 else CREAM)
        strawberry(m, x-.17, y-.21, h+.16, 1.13, .31)
        leaf(m, x-.91, y+.19, h+1.93, 2.91, .86)
        for i in range(6):
            morsel(m, GANACHE, x+1.47*sin(i), y+1.53*cos(i), h+.13, .44, i+.1)
    elif index == 3:
        for i in range(3):
            slice_fruit(m, x+.47*(i-1), y-2.19+1.67*i, h, -.34+.33*i,
                        False, 2.44+.29*cos(i), .68+.31*i)
        blueberry(m, x-2.57, y-.31, h, 1.04)
        leaf(m, x+2.13, y+.34, h+.61, .91)
        leaf(m, x+2.13, y+.34, h+.61, .1, .69)
    elif index == 4:
        rosette(m, x, y, h, 1.31)
        for j in range(9):
            a = j*tau/9
            blueberry(m, x+2.87*cos(a), y+2.87*sin(a), h-.17, .91+.071*sin(14*a))
        strawberry(m, x-.16, y-.81, h+1.71, .87, -.08, True)
    else:
        slice_fruit(m, x+.91, y+.71, h, -.29, True, 2.71)
        slice_fruit(m, x+1.11, y-.94, h, .03, True, 2.61, .61)
        strawberry(m, x-1.83, y-.91, h, .99, -.46)
        rosette(m, x-2.16, y+1.34, h, .84)
        blueberry(m, x+.13, y-2.71, h, .93)


def display(m):
    # Alzata passante, aperta sul lato del servizio e davanti ai clienti.
    # La luce è schermata per non abbagliare chi entra.
    m.box(NUT,(258,275,109),(125,57,6),4.61,.91,4)
    m.box(TEAL,(258,275,112.51),(123,55,2.14),3.81,.61)
    m.box(DARK,(258,288,119),(117,25,11),1.71,.32)
    for x in (200,316):
        for y in (254,296):
            m.post(DARK,x,y,[(112,2.71),(115,2.71),(116,1.74)],16)
            m.rod(SILVER,(x,y,115),(x,y,151),1.14,16)
            for z in (118,146):
                m.wrap(GOLD,x,y,z,1.51,.99,1.,14)
    m.box(TEAL,(258,275,151.5),(126,55,5),4.11,1.41,4)
    m.box(IVORY,(258,275,154.41),(124,53,1.64),3.41,.63,4)
    m.box(GLOW,(258,254,148.48),(110,5.51,1.61),1.91,.54)
    for col in range(3):
        x=222+36*col
        for row in (0,1):
            y=264+24*row
            # Il fondo metallico sporge di 0,04 cm sotto z. Il vassoio si
            # sfila in piano prima di ruotare per evitare la plafoniera.
            z=(113.65,124.57)[row]
            pull = (0, 35+24*row, 2+2*row)
            tray = len(m.vertices)
            m.box(SILVER,(x,y,z+.51),(35.41,21,1.1),2.11,.34)
            m.box(PAPER,(x,y,z+1.16),(34.67,20.44,.24),1.34)
            h=z+1.28
            # Pieghe dei fogli di carta e frammenti di pasta sul fondo.
            for j in range(22):
                t = 1.94*j+3.45*col+row
                u = x+15.99*cos(t)
                v = y+(7.47+1.66*sin(t*2.7))*(-1 if j%3 else 1)
                r = .146+.083*cos(j*2.34)
                morsel(m, (CRUMB, PASTRY, ICING)[j%3], u, v, h+.21*r, r, t)
            for s in (-1, 1):
                m.rod(SILVER, (x+s*17.24, y-8.51, h-.06),
                      (x+s*17.24, y+8.51, h-.06), .26, 10)
            m.box(SILVER, (x, y+10.27, h-.11), (33.4, .44, .54), .21, .11)
            m.box(GOLD,(x,y-10.24,z+.86),(34.71,.61,.8),.28,.14)
            if not row:
                for s in (-1, 1):
                    t = x+16.27*s
                    m.front(GOLD, t, 253.54, z+.90, 1.76, 1.78, .97, .46, .18)
                    m.pin(t, 253.06, z+.90, .51)
            mark(m, tray, "il vassoio", "Metal", .28, "tray", surface=h, pull=pull)
            # Le briciole viaggiano con la carta. Pirottini, panna e
            # decorazioni di frutta seguono invece il singolo dolce.
            if col == 0:
                for i, side in enumerate((-1, 1)):
                    u = x+side*8.46
                    v = y-.29+.51*sin(i+row*4)
                    begin = len(m.vertices)
                    pastry_arc(m, u, v, h, row*2+i, width=.956, detail=row==0)
                    m.yaw(begin, u, v, (9, -6, -7, 8)[2*row+i])
                    mark(m, begin, "il cornetto", "Food", .075, "hull", pull=pull)
            elif col == 1:
                for j in range(3):
                    begin = len(m.vertices)
                    bun(m, x+(j-1)*11.3, y+.64*cos(7*j+4*row), h, 3*row+j)
                    mark(m, begin, "il maritozzo", "Food", .118, "hull", pull=pull)
            else:
                for j in range(3):
                    begin = len(m.vertices)
                    tart(m, x+(j-1)*11.5, y-.81*cos(3*j+5*row), h, 3*row+j)
                    mark(m, begin, "la crostatina", "Food", .094, "hull", pull=pull)
    # Zoccolo rivestito, portalampada e fiancate con fermi cromati.
    m.box(GOLD,(258,275,151.7),(126.41,55.44,.89),4.11,.31,4)
    m.box(GOLD,(258,275,111.97),(125.41,57.44,.64),4.64,.21,4)
    m.box(TEAL,(258,288,118.66),(117.41,25.41,9.33),1.81,.61)
    for x in (200,316):
        for z in (118,146):
            m.rod(GOLD,(x,254,z),(x,296,z),.71)
        for y in (254,296):
            m.post(TEAL,x,y,[(143,1.51),(146,1.87),(148,2.77),(149.61,2.77)],16)
            m.rim(GOLD,x,y,144,1.71,.31,16)
    for x in (222,258,294):
        m.front(GOLD,x,247.31,110,29,5.51,1.47,.84,.21)
    # Due lampade incassate e la feritoia di smaltimento sul retro.
    for x in (222,294):
        m.post(DARK,x,276,[(147.51,6.41),(149.44,6.41)],20)
        m.rim(GOLD,x,276,147.81,6.21,.41,20)
        m.post(GLOW,x,276,[(147.31,5.51),(147.91,5.51)],20)
    m.front(DARK,258,302.01,151.27,88.61,3.54,1.43,.74,.34)
    for k in range(13):
        m.front(TEAL,222+k*6,302.71,151.27,1.31,3.61,.71,.41,.13,31)
    # Reggivassoio con ganasce di fermo e tiranti della plafoniera.
    for x in (203.2, 312.8):
        for y in (254, 276, 296):
            m.front(SILVER, x, y, 147.63, 1.53, 2.98, 3.11, .57, .41)
        m.box(DARK, (x, 275, 148.74), (2.31, 47.51, 2.01), .81, .47)
    for x in (222, 258, 294):
        m.front(DARK, x, 275.14, 119.4, 31.7, 3.62, .83, 1.19, .23)
        for k in range(3):
            m.front(SILVER, x, 274.63, 118.4+k*.94, 30.72, .29, .41, .12)
    for x in (223,258,293):
        m.front(DARK,x,246.26,109,26,4.61,.74,.66)
        m.front(PAPER,x,245.71,109,25.3,3.97,.47,.29)
        for s in (-1,1):
            m.pin(x+s*13.53,246.57,109.83,.47)


def cherry(m, x, y, z, angle):
    # La ciliegia rientra sotto il picciolo e presenta due guance disuguali.
    rows = []
    for r, h in ((.51, -.51), (1.14, -.11), (1.47, .61), (1.42, 1.29),
                 (1.09, 1.83), (.66, 2.01), (.39, 1.91), (.15, 1.66)):
        line = []
        for j in range(16):
            a = tau*j/16
            d = r*(1+.08*cos(2*a-angle)+.036*sin(a+angle))
            line.append((x+d*cos(a), y+d*sin(a), z+h-.101*d*sin(a*2)))
        rows.append(line)
    m.loft(BERRY, rows)
    m.tube(MINT, [(x+r*cos(a+angle), y+r*sin(a+angle), z+h, width) for a, r, h, width in (
        (0, 0, 1.61, .127), (.071, .24, 2.74, .096), (.214, .77, 3.96, .093),
        (.213, 1.53, 5.19, .11), (.19, 1.68, 5.34, .137))], 7)


def chocolate(m, x, y, z, phase):
    # Ricciolo ottenuto raschiando una lastra di fondente. Sezione piatta
    # a spessore costante e larghezza rastremata alla punta esterna.
    c, s = cos(phase), sin(phase)
    line = []
    for i in range(23):
        a = i*.324-.67
        r = 2.03-1.44*i/22
        row = []
        for d, w in ((-.111, -1), (.111, -1), (.111, 1), (-.111, 1)):
            u = (r+d)*cos(a)+.11*i
            v = w*(1.16-i*.027)+.26*sin(a)
            row.append((x+c*u-s*v, y+s*u+c*v, z+1+(r+d)*sin(a)+.041*i))
        line.append(row)
    m.loft(GANACHE, line)


def layers(m, x, y, z, start, end, n):
    # Un solo solido per l'intera torta. Le guarnizioni cambiano materiale
    # fra due anelli successivi senza facce interne coplanari fra gli strati.
    profile = ((0, 15.47, COCOA), (.16, 15.71, COCOA), (2.31, 15.84, COCOA),
               (2.43, 15.73, GANACHE), (2.71, 15.69, CREAM), (2.91, 15.81, CREAM),
               (4.11, 15.77, CREAM), (4.31, 15.61, CRUMB), (4.47, 15.83, CRUMB),
               (6.13, 15.81, CRUMB), (6.24, 15.64, BERRY), (6.44, 15.71, CREAM),
               (6.61, 15.83, CREAM), (7.94, 15.77, CREAM), (8.07, 15.6, COCOA),
               (8.24, 15.83, COCOA), (10.13, 15.76, COCOA), (10.26, 15.59, GANACHE),
               (10.78, 16, GANACHE), (10.99, 15.81, GANACHE), (11.06, 15.46, GANACHE))
    angles = [start+(end-start)*k/n for k in range(n+1)]
    rows = []
    for h, r, mat in profile:
        line = [(x, y, z+h)]
        for a in angles:
            f = .0 if h in (0, 11.06) else 1.
            radius = r+f*.08*sin(a*19+.14*h)
            surface = h+f*(.081*cos(11*a+.57*h)+.047*cos(a*7))
            line.append((x+radius*cos(a), y+radius*sin(a), z+surface))
        rows.append(line)
    first, root = len(m.faces), len(m.vertices)
    m.loft(COCOA, rows)
    for k, (_, _, mat) in enumerate(profile[:-1]):
        for i in range(n+2):
            m.surface[first+k*(n+2)+i] = (mat, i not in (0, n+1))
    # I due tagli, anche sulla fetta servita, hanno la stessa origine.
    del m.faces[-2:]
    del m.surface[-2:]
    for k, slot in ((0, COCOA), (len(profile)-1, GANACHE)):
        center = root+k*(n+2)
        for i in range(1, n+1):
            face = (center, center+i, center+i+1)
            m.face(face if k else face[::-1], slot)

    # La glassa si addensa in gocce di lunghezza e frequenza variabili.
    border = []
    for angle in angles:
        a = min(end-.006, max(start+.006, angle))
        drip = .56+1.93*(.5+.5*cos(a*17+.69*sin(7*a)))**5+.62*(.5+.5*sin(a*11))**4
        profile = ((15.46, .43), (15.83, .67), (16.14, .53), (16.23, .29),
                   (16.16, -drip), (16.06, -drip-.19), (15.83, -drip-.16),
                   (15.51, -drip+.14))
        border.append([(x+r*cos(a), y+r*sin(a), z+10.18+h) for r, h in profile])
    m.loft(GANACHE, border)

    # Sezioni di amarena con cuore più chiaro. La parte piatta giace nella
    # panna, uno spicchio rosso e irregolare resta visibile sul taglio.
    for side, a in ((-1, start), (1, end)):
        for layer, h in enumerate((3.47, 7.24)):
            for i in range(4):
                t = 2.23+3.74*i+.59*cos(i*8+layer*2.7+a)
                mat = BERRY if (i+side+layer)%3 else GANACHE
                for d, f, slot in ((0, 1, mat), (.094, .39, JAM if mat==BERRY else COCOA)):
                    rows = []
                    for offset, r in ((-.076, .77), (.044, 1), (.11, .96)):
                        row = []
                        for j in range(10):
                            th = tau*j/10
                            q = t+1.03*r*f*cos(th)+.17*r*f*sin(th)
                            k = side*(d+offset)
                            row.append((x+q*cos(a)-k*sin(a), y+q*sin(a)+k*cos(a),
                                        z+h+.61*r*f*sin(th)))
                        rows.append(row[::-side])
                    m.loft(slot, rows)
    return z+11.06


def served(m):
    # Piatto e forchettina di dessert, con la faccia tagliata verso il banco.
    u, v = 135, 283
    plate = len(m.vertices)
    m.post(IVORY, u, v, [(106, 6.31), (106.41, 7.41), (108, 12.41),
                         (108.46, 12.57), (108.61, 12.31), (106.81, 10.01)], 40)
    m.rim(GOLD, u, v, 108.47, 12.47, .19)
    for j in range(14):
        a = tau*j/14
        r = 8.67+.44*cos(j*2.14)
        morsel(m, COCOA if j%3 else CRUMB, u+r*cos(a), v+r*sin(a),
               106.91, .21+.12*cos(j*3), 1.67*j)
    m.post(BERRY, u+1.31, v-5.31, [(106.81, 1.61), (106.91, 1.39)], 16)
    for j in range(3):
        m.post(BERRY, u+3.71+j*1.41, v-5.04+.37*j, [(106.81, .61-.13*j),
                                                       (106.94, .46-.13*j)], 12)
    mark(m, plate, "il piatto da dessert", "Ceramic", .41, "plate", surface=106.81)
    start = len(m.vertices)
    z = layers(m, u+8, v+.97, 106.81, 2.95, 3.57, 19)
    rosette(m, u-4.81, v-.47, z, 1.51)
    cherry(m, u-4.81, v-.47, z+2.17, 1.13)
    leaf(m, u-4.81, v-.47, z+1.11, .39)
    mark(m, start, "la fetta di torta", "Food", .184, "hull")
    start = len(m.vertices)
    m.tube(TEAL, [(118, y, z, r) for y, z, r in (
        (269, 106.73, .36), (269.43, 106.81, .74), (271.76, 106.86, .86),
        (277.31, 106.83, .66), (278, 106.63, .51))], 14)
    m.rod(GOLD, (118, 277.66, 106.71), (118, 278.36, 106.63), .61, 14)
    m.tube(SILVER, [(118, y, z, r) for y, z, r in (
        (278, 106.61, .41), (284, 106.44, .36), (286.94, 106.31, .29),
        (287.41, 106.23, .21))], 10)
    m.box(SILVER, (118, 287.91, 106.19), (2.93, 1.41, .38), .46, .17)
    for j in range(4):
        x = 116.81+j*.79
        m.tube(SILVER, [(x, 288.37, 106.23, .21), (x, 289.61, 106.31, .21),
                        (x, 290.81, 106.61, .17), (x, 292.91, 107.71, .06)], 8)
    m.yaw(start, 118, 282, -9)
    mark(m, start, "la forchettina", "Metal", .039, "hull")


def cake(m, x, y):
    stand = len(m.vertices)
    m.post(IVORY, x, y, [(106, 9.41), (107.61, 9.71), (109, 7.41), (111, 3.9),
                         (117, 3.11), (119, 8.74), (121, 17.41), (122.54, 18.42),
                         (123.41, 18.41), (123.51, 17.71), (122.43, 16.58)], 48)
    m.rim(GOLD, x, y, 122.91, 18.41, .27, 48)
    m.rim(TEAL, x, y, 109.7, 6.17, .41)
    # Pizzo di carta ricavato da un disco, senza quadratini accavallati.
    m.loft(PAPER, [[(x+(16.54+.61*(j%2))*cos(tau*j/96),
                     y+(16.54+.61*(j%2))*sin(tau*j/96), h) for j in range(96)]
                   for h in (122.43, 122.63)], False)
    # Le briciole visibili nel vano della fetta mancante restano sul pizzo.
    start, end = -.351*pi, 1.275*pi
    for i in range(17):
        t = end+.03+.31*(1+sin(i*1.61))
        r = 6.41+6.04*sin(i*.78)
        morsel(m, COCOA if i%2 else CRUMB, x+r*cos(t), y+r*sin(t),
               122.72, .24+.14*cos(i), i*.71)
    mark(m, stand, "l'alzata", "Ceramic", 1.14, "plate", surface=122.63)
    whole = len(m.vertices)
    h = layers(m, x, y, 122.63, start, end, 136)
    for i in range(11):
        t = start+(end-start)*(i+.5)/11
        u, v = x+12.77*cos(t), y+12.77*sin(t)
        rosette(m, u, v, h, 1.56)
        cherry(m, u, v, h+2.27, t+.66*sin(i))
        if i%3==0:
            leaf(m, u, v, h+1.34, t-.93)
    for i in range(5):
        a = start+.61+i*.96
        chocolate(m, x+4.41*cos(a), y+4.41*sin(a), h, a+.19)
    for i in range(68):
        t = start+.17+(i*2.39)%(end-start-.34)
        r = 2.17+(i*1.77)%8.34
        morsel(m, ICING if i%7==0 else COCOA, x+r*cos(t), y+r*sin(t),
               h+.09, .43+.17*cos(i), .39*i)
    for i in range(42):
        t = start+(end-start)*(i+.5)/42
        r = 15.71
        morsel(m, CRUMB if i%4==0 else GANACHE, x+r*cos(t), y+r*sin(t),
               123.11+.17*cos(i), .54+.14*sin(i*.91), t+1.61, .86)
    mark(m, whole, "la torta", "Food", 1.43, "hull")


def utensils(m):
    # Paletta per la torta, lucidatura convessa sul manico e due rivetti.
    x, y = 159, 245.41
    first = len(m.vertices)
    section = []
    for u, w, h in ((-12, .17, .24), (-11.51, .87, .21), (-5, 2.44, .19),
                    (2, 3.61, .14), (3.77, 3.51, .139), (4.11, 3.01, .16),
                    (5.01, 1.37, .49), (6.14, .91, 1.14), (7.21, .86, 1.44)):
        section.append([(x+u, y+w*t, 106+h+k)
                        for t,k in ((-.97,-.11),(.97,-.11),(1,0),(.93,.1),
                                    (.37,.14),(-.37,.14),(-.93,.11),(-1,0))])
    m.loft(SILVER, section)
    m.tube(TEAL, [(x+u, y, 106+h, r) for u, h, r in (
        (6.67, 1.31, .76), (8.14, 1.41, 1.11), (13.19, 1.36, 1.21),
        (16.71, 1.29, 1.29), (18.16, 1.21, 1.17), (18.61, 1.16, .86))], 18)
    m.rod(GOLD, (x+7.61, y, 107.42), (x+8.29, y, 107.42), 1.14, 16)
    for u in (11, 16):
        m.rod(SILVER, (x+u, y, 108.31), (x+u, y, 108.62), .39, 12)
    m.yaw(first, x, y, 7)
    mark(m, first, "la paletta da torta", "Metal", .119, "hull")

    # Pinza a molla sulla destra. Ganasce smerlate piegate su tre nervature.
    x, y = 330, 278
    first = len(m.vertices)
    m.box(PAPER, (x, y, 106.39), (12.74, 31.44, .78), .91, .21)
    for side in (-1, 1):
        m.box(TEAL, (x+side*5.31, y, 106.79), (.27, 30.91, .12), .11)
    mark(m, first, "il tovagliolo", "Fabric", .019, "tray", surface=106.78)
    first = len(m.vertices)
    for side in (-1, 1):
        rows = []
        for u, dy, w, h in ((.27, 12, 1.04, 1.8), (1.21, 11.71, 1.06, 1.89),
                             (1.83, 9.84, 1.14, 1.91), (1.97, 6, 1.27, 1.83),
                             (2.46, -3.1, 1.11, 1.2), (3.13, -6.31, 1.46, 1.21),
                             (3.5, -8, 1.71, 1.74), (3.4, -11.71, 1.67, 1.68),
                             (2.91, -13.49, 1.41, 1.51)):
            rows.append([(x+side*u+d, y+dy, 106.78+h+w*t)
                         for d, t in ((-.16,-.87),(-.11,-1),(.11,-1),(.16,-.87),
                                      (.16,.87),(.11,1),(-.11,1),(-.16,.87))])
        m.loft(SILVER, rows)
        for k in range(4):
            h = 107.44+.56*k
            m.rod(SILVER, (x+side*2.91, y-13.31, h),
                  (x+side*2.41, y-14.11, h), .21, 8)
        m.box(TEAL, (x+side*2.18, y+2.06, 108.47), (1.14, 8.44, 2.3),
              .54, .31, rotation=(4, 0, 3*side))
    m.wrap(GOLD, x, y+11.41, 108.54, 1.54, .94, 2.71, 18)
    # La piega più bassa della ganascia appoggia sulla stoffa.
    for vertex in m.vertices[first:]:
        vertex.z += .25
    mark(m, first, "la pinza", "Metal", .144, "hull")


def bell(m):
    # Una piccola campana da banco meccanica, con battente e base tornita.
    x,y=121,257
    start = len(m.vertices)
    m.post(NUT,x,y,[(106,7.61),(107.21,7.61),(108.21,6.91)])
    m.post(GOLD,x,y,[(108,5.11),(109.21,6.31),(110.8,6.26),(112.7,5.53),
                    (114.12,3.64),(114.76,1.74)],28)
    m.rim(GOLD,x,y,107.71,7.37,.21)
    m.rim(DARK,x,y,109.19,6.11,.24)
    m.post(BLACK,x,y,[(114.6,.81),(116.4,.81),(116.87,1.66),(117.41,1.57)])
    mark(m, start, "il campanello", "Metal", .35, "hull")


def build(name):
    preview_materials()
    m = Bar()
    display(m)
    cake(m, 167, 272)
    served(m)
    utensils(m)
    bell(m)
    return m.finish(name, 120000)


if __name__ == "__main__":
    export_static(__file__, build)
