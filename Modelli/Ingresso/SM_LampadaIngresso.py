"""084 · Inventario e totali prima della costruzione. Una voce per sessione, fotografie e
brief prima di modellare, Blender sempre tramite MCP, qualità da primo piano per ogni parte.
Unreal e partita solo alla fine del foyer su richiesta esplicita. Quote in centimetri.
"""
import sys
from math import asin, cos, hypot, pi, sin, tau
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


DARK, BRASS, TEAL, GLASS = "MI_Metallo", "MI_Ottone", "MI_Smalto", "MI_Opale"
LINEN, RUBBER = "MI_Tela", "MI_Schermo"
Z = Vector((0, 0, 1))


class Lamp:
    """Ogni volume dichiara gli innesti che devono restare a contatto anche dopo l'FBX."""
    def __init__(self):
        self.model = Model()
        self.parts = []
        self.uv = []

    def mark(self, label, supports):
        self.parts.append((label, len(self.model.vertices), supports.split()))

    def finish(self, name):
        obj = self.model.finish(name, 225000)
        uv = obj.data.uv_layers.active
        for start, n, scale, distances in self.uv:
            for j, (v, end) in enumerate(zip(distances, distances[1:])):
                for i in range(n):
                    poly = obj.data.polygons[start+j*n+i]
                    span = ((i,v), (i+1,v), (i+1,end), (i,end))
                    for corner, (k, length) in zip(poly.loop_indices, span):
                        uv.data[corner].uv = (k*scale/100, length/100)
        return obj

    def turn(self, label, seats, slot, profile, n=80, *, at=(0,0,0), axis=Z, closed=False,
             ribs=0, depth=None, bands=None):
        """Profilo (quota, raggio), eventualmente con raccordo interno e nervature integrate."""
        model = self.model
        origin = Vector(at)
        rot = Z.rotation_difference(Vector(axis))
        def point(i, j, radius, height):
            a = i*tau/n
            if depth:
                radius -= depth[j]*(1-cos(ribs*a))*.5
            return origin + rot @ Vector((-radius*sin(a), radius*cos(a), height))
        rings = [[point(i, j, r, h) for i in range(n)] for j,(h,r) in enumerate(profile)]
        first = len(model.faces)
        model.loft(slot, rings, closed=closed)
        distances = [0.]
        pairs = list(zip(profile, profile[1:] + (profile[:1] if closed else [])))
        for j, ((z,r),(h,s)) in enumerate(pairs):
            distances.append(distances[-1]+hypot(z-h,r-s))
            flat = abs(h-z)<1e-6
            band = (bands or {}).get(j,slot)
            for i in range(n):
                model.surface[first+j*n+i] = (band, not flat)
        self.uv.append((first,n,tau*max(r for z,r in profile)/n,distances))
        self.mark(label, seats)

    def knurl(self, label, seats, at, radius, height, count, rows, relief, axis=Z):
        """Losanghe scavate nello stesso cilindro con spigoli vivi e un bordo tornito."""
        m = self.model
        n = count*2
        origin = Vector(at)
        rot = Z.rotation_difference(Vector(axis))
        start = len(m.vertices)
        for j in range(2*rows+1):
            for i in range(n):
                a = i*tau/n
                r = radius if (i+j)%2 and j not in (0,2*rows) else radius-relief
                m.vertices.append(origin + rot @ Vector((-r*sin(a), r*cos(a), height*j/(2*rows))))
        m.face(range(start+n-1,start-1,-1),BRASS)
        for j in range(2*rows):
            for i in range(n):
                a = start + j*n+i
                b = start + j*n+(i+1)%n
                c,d = b+n,a+n
                if (i+j)%2:
                    m.face((a,b,d),BRASS)
                    m.face((b,c,d),BRASS)
                else:
                    m.face((a,b,c),BRASS)
                    m.face((a,c,d),BRASS)
        end = len(m.vertices)
        m.face(range(end-n,end),BRASS)
        self.mark(label,seats)

    def screw(self, label, seats, at, radius, angle, axis=Z):
        """Testa bombata con taglio scavato. Fianchi e fondo della cava condividono il bordo."""
        m = self.model
        rot = Z.rotation_difference(Vector(axis)).to_matrix() @ Matrix.Rotation(angle,3,"Z")
        def vertex(x,y,z):
            idx = len(m.vertices)
            m.vertices.append(Vector(at)+rot @ Vector((x*radius,y*radius,z*radius)))
            return idx
        def arc(sign, r, width, height):
            a = asin(width/r)
            angles = [a + (pi-2*a)*i/16 for i in range(17)]
            return [vertex(sign*r*cos(t),sign*r*sin(t),height) for t in angles]
        def bridge(left, right, smooth):
            for i in range(len(left)-1):
                m.face((left[i],left[i+1],right[i+1],right[i]),BRASS,smooth)
        base = []
        slot = []
        for s in (-1,1):
            lo = arc(s,.94,.13,-.27)
            mid = arc(s,1,.13,.06)
            tip = arc(s,.98,.13,.24)
            crown = arc(s,.88,.18,.33)
            base.extend(lo)
            slot.extend(mid)
            bridge(lo,mid,True)
            bridge(mid,tip,True)
            bridge(tip,crown,True)
            m.face((mid[-1],mid[0],tip[0],tip[-1]),DARK)
            m.face((tip[-1],tip[0],crown[0],crown[-1]),BRASS)
            m.face(crown,BRASS)
        m.face(reversed(base),BRASS)
        for i,j in ((16,17),(33,0)):
            m.face((base[i],base[j],slot[j],slot[i]),BRASS)
        m.face((slot[0],slot[16],slot[17],slot[33]),DARK)
        self.mark(label,seats)


def base(lamp):
    spin = lamp.turn
    # Sottopiede in feltro, piastra di ispezione rientrante e quattro viti incassate.
    spin("felt", "", LINEN, [(0,9.52),(.028,9.61),(.09,9.64),(.32,9.64),(.38,9.56),
                             (.38,7.71),(.34,7.65),(.06,7.65),(0,7.71)],112,closed=True)
    spin("cover","",DARK,[(.17,3.98),(.17,4.05),(.17,4.18),(.17,4.20),(.17,5.30),
                           (.21,5.34),(.21,5.49),(.17,5.53),(.17,7.39),(.19,7.46),(.25,7.53),
                           (.38,7.53)],96,bands={0:BRASS,2:BRASS,5:BRASS})
    # Il segnale della targa del banco, ripreso sotto il piede senza interferire con il piano.
    for i,level in enumerate((.59,1.63,.88,2.52,3.34,1.64,4.30,2.23,1.10,1.86,.68)):
        lamp.model.box(BRASS,((i-5)*.49,0,.165),(.22,level,.04),.101,.012,steps=4)
        lamp.mark(f"meter{i}","cover")
    for i in range(4):
        a = (i+.5)*tau/4
        lamp.screw(f"bottom{i}","cover",(6.43*cos(a),6.43*sin(a),.16),.325,.45+1.6*i,-Z)
    spin("foot","felt cover",BRASS,[(.35,9.94),(.38,10.1),(.48,10.31),(.56,10.41),(.68,10.45),
                                      (.87,10.45),(.95,10.42),(1.,10.37),(1.035,10.24),
                                      (1.07,10.21),(1.105,10.27),(1.155,10.27),(1.19,10.22)],
         128,bands={8:DARK,9:DARK})
    spin("enamel","foot",TEAL,[(1.16,10.11),(1.24,10.21),(1.43,10.3),(1.59,10.32),
                             (1.78,10.31),(1.98,10.26),(2.18,10.17),(2.37,10.04),(2.46,9.91),
                             (2.59,9.69),(2.63,9.47),(2.66,9.38),(2.71,9.33),(2.82,9.28),
                             (2.94,9.19),(3.025,9.05),(3.07,8.74),(3.08,8.51),(3.08,8.35),
                             (3.08,3.98),(3.08,3.87),(3.12,3.61),(3.21,3.4)],128,
         bands={9:BRASS,10:BRASS,11:DARK,17:BRASS,19:BRASS})
    for i in range(4):
        a = (i+.5)*tau/4
        c = (6.98*cos(a),6.98*sin(a),0)
        spin(f"washer{i}","enamel",DARK,[(3.06,.435),(3.11,.45),(3.15,.42),(3.16,.37)],32,at=c)
        lamp.screw(f"top{i}",f"washer{i}",(*c[:2],3.18),.32,.16+i*.84)
    spin("socket","enamel",BRASS,[(3.18,3.18),(3.22,3.32),(3.27,3.36),(3.38,3.36),
                                 (3.44,3.31),(3.47,3.17),(3.52,3.09),(3.61,3.1),(3.67,3.14),
                                 (3.71,3.15),(3.82,3.09),(3.89,2.95),(4.06,2.55),(4.28,2.21),
                                 (4.72,1.88),(5.16,1.68),(5.43,1.64),(5.49,1.66),(5.55,1.71),
                                 (5.66,1.71),(5.75,1.67),(5.81,1.49)],96,
         bands={5:DARK,6:DARK,7:DARK,11:TEAL,12:TEAL,13:TEAL,14:TEAL,15:TEAL,16:TEAL})
    for i,z in enumerate((5.76,26.39)):
        spin(f"cuff{i}", "socket" if i==0 else "stem",BRASS,
             [(0,1.45),(.07,1.51),(.15,1.52),(.28,1.52),(.34,1.47),(.39,1.39),
              (.49,1.39),(.55,1.49),(.61,1.5),(.69,1.48),(.75,1.39)],
             at=(0,0,z),bands={5:DARK})
    spin("stem","cuff0",BRASS,[(6.46,1.32),(6.52,1.32),(6.65,1.33),(6.78,1.33),(26.11,1.33),
                                 (26.26,1.33),(26.37,1.32),(26.43,1.32)],144,
         ribs=24,depth=(0,0,.065,.09,.09,.065,0,0))


def control(lamp):
    # Fra i due filetti restano 43,7 mm di smalto piano. Si monta il gruppo
    # completo al centro della fascia con una battuta da 0,30 mm sotto il piano.
    plane = 3.08
    center_y = -(3.98+8.35)/2
    scale = .75
    first = len(lamp.model.vertices)
    uv_start = len(lamp.uv)
    center = (0,0,0)
    lamp.turn("dial","enamel",DARK,[(3.04,2.41),(3.07,2.52),(3.11,2.52),(3.21,2.47),
                                    (3.28,2.38),(3.32,2.28),(3.32,2.19),(3.32,1.63),
                                    (3.32,1.55),(3.37,1.51)],96,at=center,
              bands={2:BRASS,3:BRASS,4:BRASS,5:BRASS,7:BRASS})
    for i in range(-10,11):
        a = i*tau/28
        height = .396 if i%2==0 else .18
        r = 2.118 - height*.5
        lamp.model.box(BRASS,(r*sin(a),center[1]+r*cos(a),3.327),
                       (.092 if i%2==0 else .058,height,.034),.024,.009,
                       steps=2,rotation=(0,0,-a*360/tau))
        lamp.mark(f"tick{i}","dial")
    indicator = (0,-(1.63+2.19)/2,0)
    lamp.turn("bezel","dial",BRASS,[(3.30,.234),(3.38,.228),(3.409,.202)],32,at=indicator)
    lamp.turn("lamp","bezel",GLASS,[(3.39,.17),(3.45,.17),(3.49,.14),(3.525,.08),(3.53,.042)],
              28,at=indicator)
    lamp.turn("rotor","dial",BRASS,[(3.34,1.05),(3.42,1.2),(3.44,1.35),(3.5,1.416),
                                     (3.57,1.416),(3.63,1.35),(3.64,1.3)],at=center)
    lamp.knurl("grip","rotor",(0,center[1],3.62),1.358,.94,54,6,.067)
    lamp.turn("cap","grip",BRASS,[(4.54,1.28),(4.62,1.35),(4.7,1.35),(4.77,1.264),(4.788,1.13),
                                   (4.79,1.054),(4.84,1.04),(4.88,.96),(4.9,.86)],
              at=center,bands={4:DARK,5:TEAL,6:TEAL,7:TEAL})
    lamp.model.surface[-1] = (TEAL,False)
    a = 2*tau/28
    lamp.model.box(BRASS,(.44*sin(a),center[1]+.44*cos(a),4.906),(.133,.74,.052),
                   .054,.017,steps=3,rotation=(0,0,-a*360/tau))
    lamp.mark("marker","cap")
    offset = Vector((0,center_y,plane*(1-scale)))
    verts = lamp.model.vertices
    verts[first:] = [offset + p*scale for p in verts[first:]]
    for i in range(uv_start,len(lamp.uv)):
        start,n,step,lengths = lamp.uv[i]
        lamp.uv[i] = (start,n,step*scale,[u*scale for u in lengths])


def shade(lamp):
    spin = lamp.turn
    spin("neck","cuff1",BRASS,[(27.09,1.37),(27.17,1.53),(27.36,1.58),(27.68,1.71),
                                 (28.05,1.96),(28.42,2.38),(28.75,2.99),(29.03,3.54),
                                 (29.13,3.79),(29.21,3.9),(29.32,3.92),(29.39,3.86),
                                 (29.42,3.76),(29.49,3.74),(29.57,3.89),(29.68,3.98),
                                 (30.16,3.98),(30.29,4.14),(30.38,4.52),(30.4,4.9)],96,
         bands={2:TEAL,3:TEAL,4:TEAL,5:TEAL,6:TEAL,7:TEAL,12:DARK,13:DARK,15:TEAL})
    for i in range(3):
        a = i*tau/3 + .32
        d = Vector((sin(a),-cos(a),0))
        lamp.screw(f"stud{i}","neck",d*4.012+Z*29.92,.20,.44+i,d)
    # La fascia centrale riprende la scala del variatore. Il vetro entra nella battuta superiore.
    spin("cup","neck",BRASS,[(30.35,4.78),(30.46,5.6),(30.49,5.61),(30.55,5.68),
                               (30.6,6.14),(30.62,6.41),(30.61,7.67),(30.57,7.88),
                               (30.5,8.06),(30.5,8.25),(30.66,10.06),(30.93,11.76),
                               (31.22,13.07),(31.32,13.26),(31.4,13.33),(31.46,13.39),
                               (31.46,13.5),(31.51,13.58),(31.77,13.58),(31.84,13.53),
                               (31.91,13.4),(31.91,13.16),(31.87,13.06),(31.82,12.86),
                               (31.59,11.87),(31.38,10.27),(31.2,8.21),(31.2,5.98)],
         160,bands={2:DARK,5:TEAL,6:TEAL,10:TEAL,11:TEAL,12:TEAL,17:DARK,21:DARK,22:DARK})
    for i in range(32):
        a = tau*i/32
        lamp.model.box(BRASS,(6.98*sin(a),6.98*cos(a),30.6),(.137,.56 if i%4 else .946,.079),
                       .065,.026,rotation=(0,0,-a*360/tau))
        lamp.mark(f"line{i}","cup")
    # Calotta e orlo continuo, formati nello stesso spessore di opalina.
    # Il lato interno resta liscio e il bordo si allarga per sostenersi sulla coppa.
    outer = [(31.84,13.21,0),(31.92,13.85,0),(31.99,15.78,0),(32.14,17.09,.02),
             (32.37,18.05,.05),(32.62,18.55,.088),(32.9,18.92,.124),(33.19,19.21,.17),
             (33.51,19.4,.205),(33.77,19.482,.218),(34,19.5,.225)]
    for j in range(1,33):
        a = j*1.50/32
        outer.append((34+12.68*sin(a),19.5*cos(a),.228*cos(a)**1.39))
    inside = [(34+12.28*sin(j*1.50/32),18.98*cos(j*1.50/32)) for j in range(32,-1,-1)]
    profile = [(h,r) for h,r,d in outer]+inside+[(33.64,18.86),(33.2,18.54),(32.82,18.03),
                                          (32.57,17.21),(32.4,15.74),(32.34,13.49),(32.24,13.04),
                                          (32.02,12.98),(31.9,13.04)]
    depth = [d for h,r,d in outer]+[0]*(len(profile)-len(outer))
    spin("opal","cup",GLASS,profile,360,ribs=36,depth=depth,closed=True)
    spin("crown","opal",DARK,[(46.27,1.39),(46.48,1.58),(46.567,2.69),
                                 (46.65,2.68),(46.711,2.34),(46.74,2.06),(46.777,1.69)],
         80,bands={2:BRASS,3:BRASS,4:BRASS})
    spin("finial","crown",BRASS,[(46.74,1.55),(46.79,1.69),(46.885,1.69),(46.93,1.62),
                                  (46.96,1.47),(47.,1.43),(47.08,1.48),(47.14,1.41)],88,
         bands={4:DARK})
    spin("jade","finial",TEAL,[(47.09,1.26),(47.23,1.26),(47.42,1.22),(47.61,1.1),(47.77,.91),
                                 (47.884,.68),(47.96,.421),(47.99,.23),(48,.105)])


def lead(lamp):
    spin = lamp.turn
    y_axis = (0,1,0)
    origin = (0,0,1.58)
    spin("exit","enamel foot",RUBBER,[(9.93,.74),(10.42,.74),(10.5,.71),(10.54,.63)],
         48,at=origin,axis=y_axis)
    spin("socket_out","exit",BRASS,[(10.51,.59),(10.57,.66),(10.64,.681),(11.25,.68),
                                    (11.32,.633),(11.39,.6)],48,at=origin,axis=y_axis)
    spin("seal","socket_out",RUBBER,[(11.35,.588),(11.53,.588)],40,at=origin,axis=y_axis)
    lamp.knurl("nut","seal",(0,11.49,1.58),.68,.78,30,5,.057,y_axis)
    spin("tip","nut",BRASS,[(12.24,.592),(12.3,.635),(12.39,.611),(12.47,.542),
                            (12.52,.46),(12.58,.432),(12.81,.393),(12.84,.36)],
         48,at=origin,axis=y_axis,bands={4:RUBBER,5:RUBBER,6:RUBBER})

    # Curve cubiche a tangente continua, distese in tre tratti. Quello centrale
    # ha l'asse a 3,30 mm e conserva una vera impronta anche dopo la triangolazione.
    paths = [
        ((0,12.79,1.58),(0,15.58,1.58),(.77,17.02,.33),(2.93,18.16,.33)),
        ((2.93,18.16,.33),(4.01,18.73,.33),(4.91,19.01,.33),(5.82,19.65,.33)),
        ((5.82,19.65,.33),(7.64,20.93,.33),(9,23.21,1.83),(9,24.78,1.83)),
        ((9,24.78,1.83),(9,25.79,1.83),(9,26.25,1.28),(9,26.25,.51))]
    rings, lengths = [], []
    n = 48
    for part, control in enumerate(paths):
        a,b,c,d = map(Vector,control)
        steps = (145,67,133,57)[part]
        for j in range(0 if not part else 1,steps+1):
            t = j/steps
            s = 1-t
            p = a*s**3+b*(3*s*s*t)+c*(3*s*t*t)+d*t**3
            tangent = ((b-a)*(s*s)+(c-b)*(2*s*t)+(d-c)*(t*t)).normalized()
            u = tangent.cross(Z).normalized() if t<1 or part<3 else Vector((1,0,0))
            v = tangent.cross(u)
            length = lengths[-1]+(p-previous).length if lengths else 0
            previous = p
            lengths.append(length)
            ring = []
            for k in range(n):
                theta = tau*(k/n+length/4.62)
                relief = abs(sin(6*theta+length*19))*abs(sin(6*theta-length*19))
                r = .308+.022*relief
                point = p + (u*cos(theta)+v*sin(theta))*r
                if p.z<.355 and point.z<.035:
                    point.z = max(0.,point.z-.019)
                ring.append(point)
            rings.append(ring)
    m = lamp.model
    start = len(m.faces)
    m.loft(LINEN,rings)
    for j in range(len(rings)-1):
        m.surface[start+j*n] = (BRASS,True)
    lamp.uv.append((start,n,tau*.33/n,lengths))
    lamp.mark("wire","tip")
    at = (9,26.25,0)
    spin("grommet","",BRASS,[(0,1.774),(.024,1.824),(.071,1.85),(.144,1.835),(.198,1.788),
                              (.234,1.681),(.248,1.56),(.249,1.44),(.214,1.411),(.175,1.402),
                              (.166,1.345),(.18,1.303),(.191,.925),(.185,.823),(.137,.765),
                              (.032,.765),(0,.797)],80,at=at,closed=True,bands={8:DARK,9:DARK})
    spin("liner","grommet",RUBBER,[(0,.82),(.069,.837),(.165,.789),(.206,.739),(.225,.624),
                                 (.212,.551),(.181,.498)],64,at=at)
    spin("rubber","liner wire",RUBBER,[(.152,.49),(.221,.523),(.316,.516),(.521,.439),
                                      (.59,.387),(.608,.367),(.608,.34),(.57,.302),
                                      (.334,.302),(.25,.312),(.155,.338)],48,at=at,closed=True)
    for i in range(12):
        a = tau*i/12
        m.box(RUBBER,(9+.579*cos(a),26.25+.579*sin(a),.224),(.175,.072,.054),
              .029,.013,rotation=(0,0,a*360/tau))
        lamp.mark(f"tab{i}","liner rubber")


def build(name, parts=None):
    lamp = Lamp()
    base(lamp)
    control(lamp)
    shade(lamp)
    lead(lamp)
    if parts is not None:
        parts.extend(lamp.parts)
    return lamp.finish(name)


if __name__ == "__main__":
    export_static(__file__,build)
