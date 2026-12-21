"""101 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Pietre, nastri di lana e giunti del foyer. Coordinate nel piano, in cm.
"""
import sys
from math import cos, hypot, pi, sin, tau
from pathlib import Path

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


GREEN, RUST, OCHRE, CREAM, BRASS = "MI_Petrolio", "MI_Argilla", "MI_Ocra", "MI_Avorio", "MI_Ottone"
STONE, METAL = .09, .114


def pairs(loop):
    return zip(loop, loop[1:]+loop[:1])


class Mosaic:
    """I bordi fra i getti hanno gli stessi indici. Le UV sono indipendenti per faccia."""
    def __init__(self, factory):
        self.body=factory()
        self.vertices=self.body.vertices
        self.faces=self.body.faces
        self.face=self.body.face
        self.coordinates = {}

    def point(self, x, y, z=STONE):
        self.vertices.append(Vector((x, y, z)))
        return len(self.vertices)-1

    def patch(self, slot, ids, uv=None, shift=(0, 0)):
        if uv is None:
            uv = [self.vertices[i].xy for i in ids]
        # Scrivere esplicitamente le due facce anche sulle piccole spalle.
        # La stessa diagonale resta nell'FBX.
        uv = [(u*.01+shift[0], v*.01+shift[1]) for u, v in uv]
        for j in range(1,len(ids)-1):
            self.coordinates[len(self.faces)] = [uv[k] for k in (0,j,j+1)]
            self.face((ids[0],ids[j],ids[j+1]),slot)

    def finish_floor(self, name):
        obj = self.body.finish(name, 148000)
        data = obj.data
        uv = data.uv_layers.active
        for index, coords in self.coordinates.items():
            for i, pair in zip(data.polygons[index].loop_indices, coords):
                uv.data[i].uv = pair
        # FBX normalizza -0.0, rendere deterministico anche il sorgente.
        for loop in uv.data:
            u,v=loop.uv
            if not u or not v:
                loop.uv=(u or 0.,v or 0.)
        return obj


def field(m, outline, cutouts):
    """Triangola solo la graniglia esterna al nastro e ai dischi."""
    # Il contorno e le sedi sono antiorari. I vincoli conservano anche i punti
    # intermedi collineari dove più getti finiscono sulla stessa testata.
    rings = [outline] + cutouts
    indices = [i for ring in rings for i in ring]
    local = {v: i for i, v in enumerate(indices)}
    edges = [(local[a], local[b]) for ring in rings for a, b in pairs(ring)]
    points = [m.vertices[i].xy for i in indices]
    _, _, triangles, sources, _, _ = delaunay_2d_cdt(points, edges, [], 0, .00015)
    if len(sources) != len(indices) or any(len(s) != 1 for s in sources):
        raise ValueError("Il disegno del seminato ha incroci o vertici coincidenti")
    lookup = [indices[s[0]] for s in sources]
    neighbors = {}
    for tri in triangles:
        a, b, c = (lookup[i] for i in tri)
        u, v = m.vertices[b]-m.vertices[a], m.vertices[c]-m.vertices[a]
        face = (a, b, c) if u.cross(v).z > 0 else (a, c, b)
        for edge in pairs(face):
            neighbors[edge] = face
    # A partire dall'interno del bordo raggiungiamo la prima sede in ogni
    # direzione. Non servono test di inclusione su punti quasi tangenti.
    barriers = {edge for ring in rings for edge in pairs(ring)}
    barriers |= {(b, a) for a, b in barriers}
    stack = [neighbors[outline[0], outline[1]]]
    done = set()
    while stack:
        face = stack.pop()
        if face in done:
            continue
        done.add(face)
        m.patch(GREEN, face)
        stack.extend(neighbors[b, a] for a, b in pairs(face) if (a, b) not in barriers)
    if len(done) != len(indices)+2*len(cutouts)-2:
        raise ValueError("Una delle sedi nel campo verde non è chiusa")


def profile(bands):
    # Le lame hanno una spalla da 0,6 mm, alla stessa quota della pietra.
    # Il colmo piano emerge di appena 0,24 mm. Nessuna faccia sotto i giunti.
    result = [(bands[0][0], STONE, None)]
    for low, high, slot in bands:
        if slot == BRASS:
            result.extend(((low+.06, METAL, slot), (high-.06, METAL, slot)))
        result.append((high, STONE, slot))
    return result



FELT, WOOL = 'MI_Tela','MI_InOnda'


def tile(m,outer,material,core,shape,lift=False):
    """Tessera ritagliata all'interno di una faccia. Tutte le fughe sono condivise."""
    a,b,c,d=[m.vertices[i] for i in outer]
    def create(u,v):
        p=a.lerp(b,u).lerp(d.lerp(c,u),v)
        return m.point(p.x,p.y,METAL if lift else p.z)
    inner=[create(*uv) for uv in shape]
    # Sulle losanghe il vertice interno cade a metà del lato esterno.
    # Cambiare diagonale in tutti i settori per mantenere la proiezione positiva.
    for (a,b),(d,c) in zip(pairs(outer),pairs(inner)):
        if shape[0][0]==.5:
            m.patch(material,(a,b,d))
            m.patch(material,(b,c,d))
        else:
            m.patch(material,(a,b,c,d))
    m.patch(core,inner)


def band(m,lines,section,loop,pattern,offset=0):
    """Un anello o un nastro. Le vene degli inserti seguono la lunghezza in metri."""
    for k in range(1,len(section)):
        r0,r1=section[k-1][0],section[k][0]
        slot=section[k][2]
        u=0.
        shift=(.323*k+offset,.816*k)
        for i,(l,r) in enumerate(pairs(lines) if loop else zip(lines,lines[1:])):
            a,d=l[k-1:k+1]
            b,c=r[k-1:k+1]
            step=((m.vertices[b]-m.vertices[a]).length+(m.vertices[c]-m.vertices[d]).length)*.5
            ids=(a,b,c,d)
            if loop:
                ids=(a,d,c,b)
            if not pattern(i,k,ids,slot,r0):
                coords=[(u,r0),(u+step,r0),(u+step,r1),(u,r1)]
                if loop:
                    coords=[coords[j] for j in (0,3,2,1)]
                if slot==GREEN:
                    m.patch(slot,ids)
                else:
                    m.patch(slot,ids,coords,shift)
            elif step<.4:
                shift=(shift[0]+.43,shift[1]+.37)
            u+=step


def border(m):
    # Il raggio è quello del grezzo originale, compresi i 24 intervalli per quadrante.
    path=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(24):
            t=(i+j/24)*pi/2
            path.append((277*sx,95*sy,cos(t),sin(t),True))
        dx,dy=((0,1),(-1,0),(0,-1),(1,0))[i]
        n=100 if dy else 36
        for j in range(n):
            x=277*sx*(1-2*j/n if dy else 1)
            y=95*sy*(1-2*j/n if dx else 1)
            path.append((x,y,dx,dy,False))
    sec=profile([(37,37.58,BRASS),(37.58,42.59,GREEN),(42.59,43.04,BRASS),
                 (43.04,43.85,CREAM),(43.85,44.88,BRASS),(44.88,51.57,RUST),
                 (51.57,51.92,BRASS),(51.92,53.12,GREEN),(53.12,54.08,BRASS)])
    rows=[[m.point(x+dx*r,y+dy*r,z) for r,z,_ in sec] for x,y,dx,dy,_ in path]
    def decorate(i,k,ids,slot,r0):
        curved=path[i][-1]
        if slot==RUST:
            if i%4==0:
                tile(m,ids,RUST,CREAM,[(.5,.086),(.927,.5),(.5,.914),(.073,.5)])
            elif i%2==0:
                tile(m,ids,RUST,OCHRE,[(.5,.163),(.81,.5),(.5,.837),(.19,.5)])
            else:
                tile(m,ids,RUST,BRASS,[(.21,.447),(.79,.447),(.79,.553),(.21,.553)])
            return True
        if slot==GREEN and r0==37.58 and (curved or i%4==0):
            tile(m,ids,GREEN,OCHRE,[(.23,.33),(.77,.15),(.77,.67),(.23,.85)])
            return True
        return False
    band(m,rows,sec,True,decorate)
    ring=[r[-1] for r in rows]
    lower=[m.point(*m.vertices[i].xy,0) for i in ring]
    # Ventaglio sul dorso. Un unico piano di contatto, senza n-gon collineari.
    hub=m.point(0,0,0)
    for (a,b),(d,c) in zip(pairs(lower),pairs(ring)):
        m.patch(BRASS,(a,b,c,d),[(0,0),((m.vertices[a]-m.vertices[b]).length,0),
                ((m.vertices[a]-m.vertices[b]).length,STONE),(0,STONE)])
        m.patch(GREEN,(hub,b,a))
    return [r[0] for r in rows]


def ribbon(m):
    sec=profile([(-32,-31.49,BRASS),(-31.49,-29.65,CREAM),(-29.65,-25,GREEN),
                 (-25,-24,BRASS),(-24,-20.3,GREEN),(-20.3,-19.95,BRASS),
                 (-19.95,-11,OCHRE),(-11,-9.6,BRASS),(-9.6,13,RUST),(13,14.4,BRASS),
                 (14.4,19,GREEN),(19,22,CREAM),(22,22.43,BRASS),(22.43,27,GREEN),(27,28,BRASS)])
    rows=[]
    joints={40:OCHRE,80:RUST,120:OCHRE}
    cuts={}
    keys=[]
    for i in range(161):
        if i in joints:
            cuts[len(rows)]=joints[i]
        for offset in ((-.1,.1) if i in joints else (0,)):
            x=(i/160-.5)*474+offset
            y=63*sin(x*pi/237)
            dy=63*pi*cos(x*pi/237)/237
            norm=hypot(1,dy)
            rows.append([m.point(x-dy*r/norm,y+r/norm,STONE if i in (0,160) else z) for r,z,_ in sec])
            keys.append(i)
    def score(i,k,ids,slot,r0):
        if i in cuts:
            if cuts[i]==slot:
                m.patch(BRASS,ids)
                return True
            return False
        j=keys[i]
        if slot==RUST:
            # Accenti del segnale audio nel cuore della pietra.
            t=(j+.5)/160
            env=(.5+.5*cos(tau*4*t))**1.8
            amp=.036+(.085+.299*env)*(.69+.31*sin(j*2.6))
            if j%2==0:
                amp*=.72
            base=.49+.038*cos(j*.094)
            w=.156 if j%5 else .228
            tile(m,ids,RUST,CREAM if j%5==0 else OCHRE,
                 [(.5-w,base-amp),(.5+w,base-amp),(.5+w,base+amp),(.5-w,base+amp)])
            return True
        if slot==GREEN and r0==14.4 and j%4==0:
            tile(m,ids,GREEN,BRASS,[(.5,.21),(.844,.5),(.5,.79),(.156,.5)])
            return True
        return False
    band(m,rows,sec,False,score)
    # Testate a ventaglio. Gli estremi del diametro coincidono con tutti
    # i vertici della prima e dell'ultima sezione del nastro.
    def end(row,sign):
        base=(237*sign,0)
        dy=-63*pi/237
        norm=hypot(1,dy)
        def point(r,t,z):
            u,v=sign*r*cos(t),-2+sign*r*sin(t)
            return m.point(base[0]+(u-dy*v)/norm,(dy*u+v)/norm,z)
        n=48
        edge=[row[0 if sign==1 else -1]]+[point(30,(i/n-.5)*pi,STONE)
                                            for i in range(1,n)]+[row[-1 if sign==1 else 0]]
        # Punto di fuga arretrato per lasciare una testata piena alla curva.
        hub=point(3,0,STONE)
        last=edge
        for radius,depth,z,slot in ((29.62,.12,METAL,BRASS),(28.78,.26,METAL,BRASS),
               (28.51,.42,STONE,BRASS),(26.53,1.1,STONE,CREAM),(24.65,2.1,STONE,GREEN),
               (23.93,2.39,STONE,BRASS),(23.16,2.62,STONE,GREEN),
               (9.13,2.90,STONE,OCHRE),(8.44,2.95,STONE,BRASS),(7.13,3,STONE,RUST)):
            arc=[]
            for j in range(n+1):
                t=(j/n-.5)*pi
                x,y=sign*(depth+radius*cos(t)),-2+sign*radius*sin(t)
                arc.append(m.point(base[0]+(x-dy*y)/norm,(dy*x+y)/norm,z))
            for j in range(n):
                mat=slot if slot!=OCHRE else (OCHRE,CREAM,GREEN,GREEN)[j%4]
                m.patch(mat,(last[j],last[j+1],arc[j+1],arc[j]))
            # Due brevi fianchi del settore, tutti al di fuori della sezione.
            flank=BRASS if slot==BRASS else RUST
            m.patch(flank,(last[0],arc[0],hub))
            m.patch(flank,(last[-1],hub,arc[-1]))
            last=arc
        for a,b in zip(last,last[1:]):
            m.patch(CREAM,(hub,a,b))
        line=row if sign>0 else row[::-1]
        for a,b in zip(line,line[1:]):
            m.patch(RUST,(hub,b,a))
        return edge
    right=end(rows[-1],1)
    left=end(rows[0],-1)
    return [r[0] for r in rows]+right[1:]+[r[-1] for r in reversed(rows[:-1])]+left[1:-1]


def roundel(m,x,y,r,large):
    # La stella si chiude con il medesimo numero di spigoli di ogni corona.
    n=160 if large else 48
    def ring(scale,z=STONE,star=False):
        result=[]
        for i in range(n):
            t=tau*i/n
            ratio=(abs(cos(t))**.81+abs(sin(t))**.81)**(-2.51) if star else 1.
            result.append(m.point(x+r*scale*ratio*cos(t),y+r*scale*ratio*sin(t),z))
        return result
    def annulus(a,b,slot):
        for j,((v,w),(p,q)) in enumerate(zip(pairs(a),pairs(b))):
            mat=slot(j) if callable(slot) else slot
            m.patch(mat,(v,p,q,w))
    if large:
        row=ring(.56,star=True)
        hub=m.point(x,y)
        for j,(a,b) in enumerate(pairs(row)):
            m.patch(CREAM if (j//20)%2 else OCHRE,(hub,a,b))
        for scale,z,star,mat in (
              (.585,METAL,True,BRASS),(.622,METAL,True,BRASS),(.641,STONE,True,BRASS),
              (.67,STONE,False,GREEN),(.696,STONE,False,BRASS),(.733,STONE,False,RUST),
              (.844,STONE,False,lambda i: CREAM if i%20 in (0,19) else OCHRE if i%5==0 else GREEN),
              (.859,STONE,False,BRASS),(.914,STONE,False,OCHRE),(.942,STONE,False,GREEN),
              (.958,METAL,False,BRASS),(.986,METAL,False,BRASS),(1,STONE,False,BRASS)):
            outer=ring(scale,z,star)
            annulus(row,outer,mat)
            row=outer
    else:
        row=ring(.64)
        hub=m.point(x,y)
        for a,b in pairs(row):
            m.patch(CREAM,(hub,a,b))
        for scale,mat in ((.706,BRASS),(.826,OCHRE),(.911,GREEN),(1,BRASS)):
            outer=ring(scale)
            annulus(row,outer,mat)
            row=outer
    return row


def rosettes(m):
    for sign in (-1,1):
        yield roundel(m,235*sign,72*sign,18.6,True)
        for i,r in enumerate((9.2,5.1,3.2,1.82),1):
            yield roundel(m,sign*(215-8*i),sign*(63+15*i),r,False)


def path(m,sign):
    # Le fasce di feltro, lana e ottone condividono la stessa sezione.
    # Il pelo sale al centro e si arresta sulle spalle degli inserti.
    half=[(0,.15,None),(3.97,.15,WOOL),(4.33,.137,WOOL),(4.5,.107,WOOL),
          (4.72,.124,FELT),(6.16,.124,FELT),(6.32,.161,BRASS),(6.56,.161,BRASS),
          (6.72,.124,BRASS),(8.36,.124,FELT),(8.54,.18,BRASS),(9.42,.18,BRASS),
          (9.6,.105,BRASS),(10.38,.105,FELT),(10.48,.126,WOOL),(10.77,.126,WOOL),
          (10.91,.094,WOOL),(11,.049,FELT)]
    section=[(-half[i][0],half[i][1],None if i==len(half)-1 else half[i+1][2])
             for i in range(len(half)-1,0,-1)]+[(0,.15,WOOL)]+half[1:]
    rows=[]
    count=192
    for i in range(count+1):
        t=i/count
        x=368+349*t
        y=sign*(132+305*t*t*(3-2*t))
        dy=sign*305*6*t*(1-t)/349
        norm=hypot(1,dy)
        rows.append([m.point(x-dy*r/norm,y+r/norm,z) for r,z,_ in section])
    def weave(i,k,ids,slot,r0):
        if r0 in (-8.36,6.72):
            # Cucitura a spina, senza sovrapporre un secondo pieno alla lana.
            slope=sign*(1 if r0>0 else -1)
            tile(m,ids,FELT,WOOL,[(.21,.2),(.41,.2),(.78,.8),(.58,.8)] if slope>0 else
                 [(.59,.2),(.79,.2),(.42,.8),(.22,.8)])
            return True
        return False
    band(m,rows,section,False,weave)
    # Sul terminale le righe girano attorno allo stesso punto di fuga.
    mid=len(half)-1
    pivot=rows[-1][mid]
    arc=None
    for k,(r,z,slot) in enumerate(half[1:],1):
        line=[rows[-1][mid-k]]
        for j in range(1,64):
            t=(j/64-.5)*pi
            line.append(m.point(717+r*cos(t),sign*437+r*sin(t),z))
        line.append(rows[-1][mid+k])
        for j,(a,b) in enumerate(zip(line,line[1:])):
            if not arc:
                m.patch(slot,(pivot,a,b))
            else:
                m.patch(slot,(arc[j],a,b,arc[j+1]))
        arc=line
    # Spessore e dorso con la stessa curva del bordo a vista. Il fianco
    # di partenza coincide con la faccia verticale della soglia a 368 cm.
    outline=[r[0] for r in rows]+arc[1:]+[r[-1] for r in reversed(rows[:-1])]+rows[0][-2:0:-1]
    sole=[m.point(*m.vertices[i].xy,0) for i in outline]
    for (a,b),(d,c) in zip(pairs(sole),pairs(outline)):
        u=(m.vertices[b]-m.vertices[a]).length
        m.patch(FELT,(a,b,c,d),[(0,0),(u,0),(u,m.vertices[c].z),(0,m.vertices[d].z)])
    # Fondo non convesso, vincoli anche sui punti collineari della battuta.
    count=len(sole)
    points=[m.vertices[i].xy for i in sole]
    edges=[(i,(i+1)%count) for i in range(count)]
    _,_,tris,source,_,_=delaunay_2d_cdt(points,edges,[list(range(count))],1,.00012)
    assert len(tris)==count-2 and len(source)==count
    for tri in tris:
        a,b,c=[sole[source[i][0]] for i in tri]
        m.patch(FELT,(c,b,a))


def marker(m,x,y,r):
    n=64
    axis=m.point(x,y,.129)
    back=m.point(x,y,0)
    previous=None
    for scale,z,slot in ((.34,.129,BRASS),(.42,.148,BRASS),(.52,.148,BRASS),(.57,.118,BRASS),
                         (.74,.118,WOOL),(.82,.171,BRASS),(.946,.171,BRASS),(1,.085,BRASS),(1,0,BRASS)):
        row=[m.point(x+r*scale*cos(tau*i/n),y+r*scale*sin(tau*i/n),z) for i in range(n)]
        for i,(a,b) in enumerate(pairs(row)):
            if previous is None:
                m.patch(slot,(axis,a,b))
            else:
                m.patch(slot,(previous[i],a,b,previous[(i+1)%n]),
                        [(i,0),(i,1),(i+1,1),(i+1,0)] if z==0 else None)
        previous=row
    for a,b in pairs(previous):
        m.patch(BRASS,(back,b,a))


def build(name,record=None):
    m=Mosaic(Model)
    def mark(key):
        if record is not None:
            record.append((key,len(m.vertices),[]))
    contour=border(m)
    field(m,contour,[ribbon(m),*rosettes(m)])
    mark('stone')
    for s in (-1,1):
        path(m,s)
        mark(f'path.{s}')
        for i,r in enumerate((5.5,3.8,2.1)):
            marker(m,735+i*13,437*s,r)
            mark(f'marker.{s}.{i}')
    return m.finish_floor(name)


if __name__=="__main__":
    export_static(__file__,build)
