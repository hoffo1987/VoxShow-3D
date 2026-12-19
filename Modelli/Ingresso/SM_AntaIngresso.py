"""097 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Battente sinistro. Centimetri, D = -Y verso la sala. Origine a piombo del cardine.
"""
import runpy
import sys
from math import cos, sin, sqrt, pi, tau
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent))
from comune import Model, export_static
from SM_Accordo import Relief, rounded, turn, sector, screw
from rilievi_setto import surface

# I moduli già caricati in una sessione interattiva possono precedere il telaio 096.
FRAME=runpy.run_path(str(HERE/'SM_Portone.py'))
WOOD,BRASS,BRONZE,GLASS,INK=(FRAME[k] for k in ('WOOD','BRASS','BRONZE','GLASS','INK'))
slab,reverse,HINGE,STATIONS=(FRAME[k] for k in ('slab','reverse','HINGE','STATIONS'))


def arch(q,d):
    return FRAME['arch_points'](46,50,211.5,73,33,7,q,-d)


def frame(a):
    outline=turn(rounded(102,220.5,.51,6),51,110.9,0)
    cross=surface(outline,[[(x,z) for x,y,z in arch(0,0)]])
    a.pierced(WOOD,[(d,cross(q)) for d,q in ((-2.8,.19),(-2.75,.084),(-2.65,.011),
             (-2.58,0),(2.58,0),(2.65,.011),(2.75,.084),(2.8,.19))])
    # Scarpa di battuta rifilata sul raggio di rotazione alla partenza.
    for v in a.m.vertices:
        if v.x>101.5:
            v.x-=max(0.,((HINGE-v.y)**2-12.)/202.)
    a.mark('walnut')
    a.m.collision((50.815,-HINGE,110.9),(101.63,5.6,220.5))


def pane(a):
    """Una lastra fra due guarnizioni. Ogni costa ha un piccolo piano di presa."""
    half=36.08
    knots=set(half*(2*i/368-1) for i in range(369))
    for radius in (33,7):
        for i in range(1,21):
            x=half-(radius-.42)*(1-cos(i*pi/40))
            if min(abs(x-t) for t in knots)>.021:
                knots.update((-x,x))
    rings=[]
    for u in sorted(knots):
        def sag(r):
            h=max(0,abs(u)-36.5+r)
            return r-sqrt(max(0,(r-.42)**2-h*h))
        d=min(2.8,2.664+.291*cos(23*pi*(1+u/half)))
        b,t=50+sag(7),211.5-sag(33)
        rings.append([(46+u,y,z) for y,z in ((-d,b),(d,b),(d,t),(-d,t))])
    start=len(a.m.faces)
    a.m.loft(GLASS,rings,False)
    for i in range(len(rings)-1):
        for j in (1,3):
            a.m.surface[start+4*i+j]=(GLASS,True)
    a.mark('opal')


def bead(a,key):
    anchor=None
    for name,slot,profile in (
        ('seal',INK,[(2.8,-1.18),(2.87,-1.26),(3.04,-1.26),(3.13,-1.16),
                     (3.13,2.15),(3.06,2.24),(2.8,2.24)]),
        ('rim',BRASS,[(3.13,-.97),(3.24,-1.04),(3.65,-1.04),(3.77,-.94),
                      (3.81,-.84),(3.81,.94),(3.72,1.12),(3.22,1.49),(3.13,1.49)]),
        ('bead',BRONZE,[(3.13,1.58),(3.52,1.58),(3.57,1.66),(3.57,1.82),
                        (3.34,2.06),(3.13,2.06)])):
        first=len(a.m.faces)
        rings=[arch(t,d) for d,t in profile]
        a.m.loft(slot,rings,closed=True)
        n=len(rings[0])
        for i,((d,_),(e,_)) in enumerate(zip(profile,profile[1:]+profile[:1])):
            if d==e:
                a.m.surface[first+i*n:first+(i+1)*n]=[(slot,False)]*n
        token=a.mark(key+'.'+name,*([anchor] if anchor else ['walnut','opal']))
        if name=='seal':
            anchor=token
    return key+'.rim'


def fan(a,key,posts):
    """Lesene e traforo sono su piani diversi. Si vede l'opale fra le stecche."""
    base=slab(a,key+'.rail',BRASS,46,177.8,4.87,5.38,61.17,1.94,.76,.19,*posts)
    slab(a,key+'.line',BRONZE,46,177.44,5.38,5.49,59.42,.39,.148,.046,base)
    shape=[(46+30.12*cos(i*pi/96),177.87+30.12*sin(i*pi/96)) for i in range(97)]
    cuts=[turn(sector(8.27,28.76,.099,(i+.5)*pi/13,.515,0),46,177.87,0) for i in range(13)]
    contour=surface(shape,cuts)
    a.pierced(BRASS,[(d,contour(q)) for d,q in ((5.38,.074),(5.46,0),(5.63,0),(5.727,.083))])
    rays=a.mark(key+'.sun',base)
    for i in range(13):
        t=(i+.5)*pi/13
        x,z=46+29.43*cos(t),177.87+29.43*sin(t)
        a.lathe(BRONZE,x,z,[(5.727,.309),(5.809,.325),(5.87,.269),(5.91,.132)],20)
        a.mark(f'{key}.rivet.{i}',rays)
    for i,(slot,d,w,h) in enumerate(((BRONZE,5.727,7.67,.27),(BRASS,5.997,6.93,.48))):
        rings=[[(46+w*s*cos(j*pi/64),-d-u*h,178.32+i*.39+w*s*sin(j*pi/64))
                 for j in range(65)] for u,s in ((0,.983),(.32,1),(.72,.955),(1,.877))]
        a.m.loft(slot,rings)
        rays=a.mark(f'{key}.dawn.{i}',rays)


def grille(a,key,rim):
    bars=[]
    for j,(z,h) in enumerate(((108,.59),(111,1.79),(114,.59))):
        bars.append(slab(a,f'{key}.rail.{j}',BRASS,46,z,3.81,4.31,73.85,h,.25,.116,rim))
    posts=[]
    for side in (-1,1):
        for i,(dx,top) in enumerate(((29.6,178.65),(26.3,154.6))):
            x=46+dx*side
            low=49.78
            tag=f'{key}.post.{side}.{i}'
            toe=slab(a,tag+'.toe',BRONZE,x,50.09,3.81,4.31,1.58,1.34,.379,.087,rim)
            post=slab(a,tag,BRASS,x,(low+top)*.5,4.31,4.87,
                      .925,top-low,.413,.18,toe,*bars)
            if not i:
                posts.append(post)
            for k,z in enumerate([low+2]+([top-2] if i else [])):
                cap=slab(a,f'{tag}.cap.{k}',BRONZE,x,z,4.87,5.09,1.53,4,.65,.085,post)
                screw(a,cap+'.stud',x,z,5.09,x+z,cap,r=.51)
    fan(a,key+'.fan',posts)
    FRAME['ornament'](a,key+'.locket',46,111,4.31,bars)


def skirt(a,key):
    bed=slab(a,key+'.plinth',BRONZE,53,32.25,2.8,3.22,89.9,27.5,.46,.089,'walnut')
    for i in range(23):
        x=53+(i-11)*3.88
        rings=[]
        for z,r in ((19.86,.94),(19.98,1),(44.52,1),(44.64,.94)):
            rings.append([(x+r*1.83*cos(t),-3.22+r*1.16*sin(t),z)
                          for t in (pi+j*pi/20 for j in range(21))])
        a.m.loft(WOOD,rings)
        a.mark(f'{bed}.reed.{i}',bed)
    for z in (19.16,45.34):
        slab(a,f'{bed}.sill.{z}',BRASS,53,z,3.22,4.59,89.48,1.26,.327,.121,bed)
    shoe=slab(a,key+'.kick',BRASS,51,7.78,2.8,3.48,99,12.79,1.16,.206,'walnut')
    for x in (4.,28.,51.,74.,98.):
        for z in (3.41,12.13):
            screw(a,f'{shoe}.screw.{x}.{z}',x,z,3.48,x-z,shoe,r=.534)
    slab(a,key+'.base',BRONZE,51,15.46,2.8,3.19,99.18,.91,.35,.08,'walnut')
    for x in (4.39,99.91):
        if x<5 and key=='back':
            continue
        rail=slab(a,f'{key}.groove.{x}',BRONZE,x,116.8,2.8,3.24,2.21,199.63,.93,.14,'walnut')
        slab(a,rail+'.inlay',BRASS,x,116.8,3.24,3.55,.93,193.5,.403,.14,rail)
        for z in (18.38,215.18):
            screw(a,f'{rail}.stud.{z}',x,z,3.24,x+z,rail,r=.698)
    for x in (14.5,77.5):
        FRAME['burst'](a,f'{key}.star.{x}',x,205,2.8,3.54,5.62,'walnut')

def pull(a,key):
    x=92.
    plate=slab(a,key+'.plate',BRASS,x,111,2.8,3.83,12,118,5.87,.27,'walnut')
    bed=slab(a,key+'.enamel',INK,x,111,3.83,4.05,10.48,116.48,5.16,.093,plate)
    for i in (-1,1):
        slab(a,f'{key}.fillet.{i}',BRASS,x+4.41*i,111,4.05,4.24,.295,73.45,.14,.074,bed)

    def turned(slot,k,profile,*parents,flat=False):
        rings=[]
        for h,r in sorted(profile):
            ring=[]
            for j in range(48):
                y=-12.35+r*sin(j*tau/48)
                ring.append((x+r*cos(j*tau/48),min(-10.52,y) if flat else y,111+h))
            rings.append(ring)
        a.m.loft(slot,rings)
        return a.mark(k,*parents)

    shape=[(0,1.82),(7,1.846),(16,1.918),(23,2.048),(29,2.18),(31.53,2.15),(32,2.084)]
    handle=turned(WOOD,key+'.grip',[(-h,r) for h,r in shape[1:]]+shape)
    for s in (-1,1):
        z=111+s*43
        tag=f'{key}.end.{s}'
        screw(a,tag+'.bolt',x,111+s*54,4.05,26*s,bed,r=.77)
        for u in (-2.96,2.96):
            for d in (-4.2,4.2):
                screw(a,f'{tag}.fix.{u}.{d}',x+u,z+d,4.05,32*d,bed,r=.54)
        a.lathe(BRASS,x,z,[(4.05,4.42),(4.13,4.58),(4.35,4.58),(4.49,4.41),
                          (4.49,4.14),(4.05,4.14)],64,True)
        a.mark(tag+'.ring',bed)
        base=bed
        for i,(slot,profile) in enumerate((
            (BRASS,[(4.05,3.92),(4.18,4.01),(4.57,4.01),(4.74,3.96),(4.92,3.72),(5.,3.44)]),
            (BRONZE,[(5.,3.39),(5.16,3.39),(5.31,3.25)]),
            (BRASS,[(5.31,3.19),(5.48,3.23),(5.66,3.14),(5.83,2.76),(6.1,1.82),(6.27,1.55),
                    (6.6,1.48),(6.7,1.32),(9.7,1.32),(9.84,1.42),(10.1,1.42),(10.23,1.15),(10.52,1.15)]))):
            a.lathe(slot,x,z,profile,48)
            base=a.mark(f'{tag}.arm.{i}',base)
        parent=handle
        for i in range(4):
            h=32+.72*i
            for j,(slot,profile) in enumerate((
                (BRONZE,[(h,2.054),(h+.29,2.054)]),
                (BRASS,[(h+.29,2.061),(h+.365,2.18),(h+.57,2.206),(h+.72,2.084)]))):
                parent=turned(slot,f'{tag}.knurl.{i}.{j}',[(s*v,r) for v,r in profile],parent)
        for i,(slot,profile) in enumerate((
            (BRONZE,[(34.88,2.021),(35.14,2.021)]),
            (BRASS,[(35.14,2.04),(35.24,2.22),(35.81,2.22),(36.32,1.98),(37.38,1.98)]),
            (BRONZE,[(37.38,2.01),(37.5,2.052),(37.93,2.052),(38.1,2.01)]),
            (BRASS,[(38.1,1.98),(40.76,1.98),(41.1,2.11),(41.52,2.38),(44.53,2.38),
                    (44.88,2.344),(45.55,2.057),(46.11,1.574),(46.4,1.042),(46.58,.32)]))):
            parent=turned(slot,f'{tag}.cap.{i}',[(s*h,r) for h,r in profile],
                          parent,*([base] if i==3 else []),flat=i==3)


def hinges(a):
    for z in STATIONS:
        key=f'hinge.{z}'
        wing=slab(a,key+'.wing',BRONZE,3.7,z,-3.42,-2.8,6.88,15.32,.58,.128,'walnut')
        for k in (-1,0,1):
            screw(a,f'{key}.bolt.{k}',5.34,z+5.85*k,-3.42,z+k,wing,-1,r=.762)
        # La testa del collo prende sul piano fresato del manicotto, a X 1,19.
        a.m.box(BRASS,(2.405,4.935,z),(2.43,3.03,6.31),.35,.14,5)
        tab=a.mark(key+'.bridge',wing)
        parent=None
        for i,(slot,profile) in enumerate((
            (BRASS,[(-4.25,1.19),(-4.11,1.32),(-3.64,1.32)]),
            (BRONZE,[(-3.64,1.32),(-3.57,1.37),(-3.33,1.37),(-3.25,1.31)]),
            (BRASS,[(-3.25,1.29),(-3.17,1.32),(3.17,1.32),(3.25,1.29)]),
            (BRONZE,[(3.25,1.31),(3.33,1.37),(3.57,1.37),(3.64,1.32)]),
            (BRASS,[(3.64,1.32),(4.11,1.32),(4.25,1.19)]))):
            profile=profile+[(profile[-1][0],.642),(profile[0][0],.642)]
            first=len(a.m.faces)
            rings=[[(min(1.19,r*cos(j*tau/48)),HINGE+r*sin(j*tau/48),z+h)
                   for j in range(48)] for h,r in profile]
            a.m.loft(slot,rings,closed=True)
            for k in (len(rings)-3,len(rings)-1):
                a.m.surface[first+k*48:first+(k+1)*48]=[(slot,False)]*48
            parent=a.mark(f'{key}.barrel.{i}',*([parent] if parent else []),*([tab] if i==2 else []))


def face(a,key):
    grille(a,key,bead(a,key))
    skirt(a,key)
    pull(a,key+'.pull')


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    frame(a)
    pane(a)
    face(a,'front')
    reverse(a.m,lambda:face(a,'back'))
    hinges(a)
    for v in a.m.vertices:
        v.y-=HINGE
    obj=a.m.finish(name,230000)
    data=obj.data
    uv=data.uv_layers.active.data
    tags=[]
    for key,n,_ in a.spans:
        tags.extend([key]*(n-len(tags)))
    for p in data.polygons:
        key=tags[p.vertices[0]]
        mat=a.m.surface[p.index][0]
        if mat==WOOD and abs(p.normal.z)<.7:
            shift=.193*int(key.split('.')[-1]) if '.reed.' in key else 0
            for i in p.loop_indices:
                u,v=uv[i].uv
                uv[i].uv=(v+shift,-u)
        elif mat==GLASS:
            for i in p.loop_indices:
                pos=data.vertices[data.loops[i].vertex_index].co
                uv[i].uv=(pos.x*1.72,(pos.z-.50)/1.615)
    return obj


if __name__=="__main__":
    export_static(__file__,build)
