"""102 · Prima inventario numerato e totali. Una voce per sessione, fotografie e brief
prima di modellare. Sempre Blender via MCP, anche per le varianti. Ogni parte da
primo piano. UE e partita solo a foyer finito e su richiesta esplicita.
Nuvola luminosa della sala. Quote in centimetri, profondità D positiva
verso il pavimento. La conversione finale da (X,-D,V) a (X,-V,-D) è rigida.
"""
import sys
import runpy
from pathlib import Path
from math import cos,sin,pi,tau,hypot

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE))
from comune import Model, export_static
from SM_Accordo import Relief, rounded, turn, screw

burst=runpy.run_path(str(HERE/'SM_Portone.py'))['burst']
DARK,GLOW,WALNUT='MI_Metallo','MI_Opale','MI_Noce'
BRASS,FELT,OAK='MI_Ottone','MI_Petrolio','MI_Legno'


def block(a,key,slot,x,v,back,front,w,h,r,b,*links,n=5):
    a.block(slot,x,v,back,front,w,h,r,b,n)
    return a.mark(key,*links)


def plate(a,key,slot,x,v,profile,*links,n=40):
    a.lathe(slot,x,v,profile,n)
    return a.mark(key,*links)


def outline(r,n=32):
    return list(rounded(206+2*r,111+2*r,r,n))


def mould(a,key,slot,profile,*links,closed=False):
    """I quattro centri dei raggi restano fermi. La vena segue tutto lo sviluppo."""
    first=len(a.m.faces)
    rings=[[(x,-d,v) for x,v in outline(r)] for d,r in profile]
    n=len(rings[0])
    a.m.loft(slot,rings,closed=closed)
    t=0.
    for i,((d,r),(e,s)) in enumerate(zip(profile,profile[1:]+profile[:int(closed)])):
        x0=0.
        end=t+hypot(e-d,s-r)
        for j,((x,v),(u,w)) in enumerate(zip(a.loop,a.loop[1:]+a.loop[:1])):
            f=first+i*n+j
            if abs(d-e)<1e-6:
                a.m.surface[f]=(slot,False)
            x1=x0+hypot(u-x,w-v)
            a.wrapped[f]=[(x0,t),(x1,t),(x1,end),(x0,end)]
            x0=x1
        t=end
    return a.mark(key,*links)


def rail(a,key,r,width,d,seat):
    side=width*.5
    p=[(d,r+side-.072),(d+.082,r+side),(d+.191,r+side-.054),
       (d+.236,r+side-.112),(d+.236,r-side+.112),(d+.191,r-side+.054),
       (d+.082,r-side),(d,r-side+.072)]
    return mould(a,key,BRASS,p,seat,closed=True)


def service(a):
    feet=[]
    for s in (-1,1):
        for x,v in ((-115,78),(-36,98),(36,98),(115,78)):
            k=f'foot.{x}.{s}'
            foot=plate(a,k+'.ceiling',DARK,x,v*s,
                       [(-1.1,5.75),(-1.02,5.84),(-.86,5.84),(-.79,5.72)])
            feet.append(plate(a,k+'.cup',BRASS,x,v*s,
                [(-.79,5.65),(-.75,5.71),(-.69,5.72),(-.59,5.63),(-.56,5.42),
                 (-.45,5.35),(-.31,5.18),(-.22,4.78),(-.15,3.54),(0,3.49)],foot))
    feed=plate(a,'feed.ceiling',DARK,0,0,
               [(-1.1,7.63),(-1.02,7.75),(-.88,7.72),(-.81,7.51)],n=64)
    seat=plate(a,'feed.neck',BRASS,0,0,
               [(-.81,6.85),(-.69,6.94),(-.57,6.83),(-.43,5.03),(-.34,4.87)],feed,n=64)
    lid=block(a,'feed.lid',DARK,0,0,-.34,0,28,21,3.2,.118,seat,n=9)
    for s in (-1,1):
        for t in (-1,1):
            screw(a,f'feed.screw.{s}.{t}',s*11.41,t*7.9,-.34,s+t*.36,lid,sign=-1,r=.645)
    tray=mould(a,'pan',DARK,[(0,65.35),(.21,65.66),(.39,65.76),
               (1.22,65.76),(1.43,65.65),(1.6,65.39)],lid,*feet)
    # Due sportelli traforati sul carter. Sotto le aperture si legge il fondo scuro.
    for side in (-1,1):
        x=side*76
        key='hatch.'+str(side)
        def contour(bevel):
            outer=turn(rounded(97-2*bevel,56-2*bevel,6-bevel,9),x,0,0)
            slots=[turn(rounded(2.5+2*bevel,26.-.227*j*j+2*bevel,1.11+bevel,5),x+j*5.7,0,0)[::-1]
                   for j in range(-6,7)]
            return [outer,*slots]
        a.pierced(DARK,[(d,contour(b)) for d,b in ((-.37,.12),(-.27,0),(-.085,0),(0,.065))])
        a.mark(key,tray)
        for t in (-1,1):
            for j in (-1,1):
                screw(a,f'{key}.fix.{t}.{j}',x+t*44.23,j*23.42,-.37,t*.9+j,key,sign=-1,r=.67)
            block(a,f'{key}.fillet.{t}',BRASS,x,19*t,-.53,-.37,73,.718,.32,.052,key)
        for j in range(-3,4):
            block(a,f'{key}.mark.{j}',BRASS,x+j*1.93,23,-.52,-.37,.742,1.57+1.36*cos(j*.76),.10,.033,key,n=3)
    for sign in (-1,1):
        for j in (-1,1):
            x=sign*65
            v=j*66
            strip=block(a,f'strap.{sign}.{j}',DARK,x,v,-.312,0,108,5,2.1,.11,tray,n=6)
            for i in (-1,0,1):
                screw(a,strip+f'.screw.{i}',x+49*i,v,-.312,i*.85+.51,strip,sign=-1,r=.852)
    return tray


def prismatic(a,pan,lip):
    """Coste verticali vere. Nei raccordi si infittisce il passo angolare."""
    stations=[]
    for k,(sx,sv) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        x,v=sx*103,sv*55.5
        for line,count in ((False,24),(True,48 if k%2==0 else 26)):
            for j in range(count*6):
                f=j/(count*6)
                phi=(k+(1 if line else f))*pi/2
                u=x*(1-2*f) if line and k%2==0 else x
                w=v*(1-2*f) if line and k%2==1 else v
                stations.append((u,w,cos(phi),sin(phi),.5-.5*cos(tau*j/6)))
    profile=[(1.6,64.63,0),(1.68,64.77,.13),(1.84,64.82,.33),
             (3.34,64.82,.33),(3.51,64.77,.13),(3.61,64.63,0),
             (3.61,62.93,0),(3.48,62.76,0),(1.73,62.76,0),(1.6,62.93,0)]
    first=len(a.m.faces)
    rows=[[(x+(r+h*f)*c,-d,v+(r+h*f)*s) for x,v,c,s,f in stations] for d,r,h in profile]
    a.m.loft(GLOW,rows,closed=True)
    for i in (5,9):
        n=len(stations)
        a.m.surface[first+i*n:first+(i+1)*n]=[(GLOW,False)]*n
    a.mark('prism',pan,lip)


def frame(a):
    pan=service(a)
    hub=mould(a,'recess',DARK,[(1.6,61.25),(1.78,61.47),(3.94,61.47),(4.1,61.25)],pan)
    wood=mould(a,'skirt',WALNUT,
          [(4.1,65.91),(4.26,66.45),(4.53,66.79),(4.87,67),(5.38,67),(5.62,66.88),
           (5.83,66.42),(6.13,66.34),(6.38,66.38),(6.66,66.71),(7.47,66.71),
           (7.94,66.56),(8.44,66.13),(8.72,65.21),(9.05,64.97),(9.2,64.68)],hub)
    lip=mould(a,'upper',BRASS,[(3.61,65.26),(3.74,65.42),(3.96,65.39),(4.1,65.28),
                             (4.1,62.13),(3.94,62.08),(3.75,62.08),(3.61,62.21)],wood,closed=True)
    prismatic(a,pan,lip)
    ring=mould(a,'sill',BRASS,[(9.2,64.5),(9.32,64.62),(9.63,64.62),
                               (9.82,64.44),(9.93,64.29)],wood)
    felt=mould(a,'felt',FELT,[(9.93,63.74),(10.05,63.84),(10.47,63.83),(10.62,63.55)],ring)
    rail(a,'band.outer',61.45,.76,10.62,felt)
    rail(a,'band.inner',46.34,.53,10.62,felt)
    field=mould(a,'field',WALNUT,[(10.62,43.97),(10.83,44.22),(11.17,44.24),
                  (11.54,44.15),(11.93,43.82),(12.48,42.96),(12.61,42.73)],felt)
    rim=mould(a,'rim',BRASS,[(12.61,42.13),(12.75,42.25),(12.95,42.24),(13.11,42.11)],field)
    mount=mould(a,'backplate',DARK,[(13.11,40.93),(13.18,41.02),(13.41,40.94),(13.54,40.68)],rim)
    return felt,mount

def inlay(a,seat):
    for i,(sx,sv) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        x,v=sx*103,sv*55.5
        base=f'corner.{i}'
        for j in range(-5,6):
            phi=(i+.5)*pi/2+j*.129
            u,w=x+53.92*cos(phi),v+53.92*sin(phi)
            key=base+f'.ray.{j}'
            if not j:
                plate(a,key,BRASS,u,w,[(10.62,5.51),(10.75,5.65),(10.95,5.65),(11.13,5.48)],seat,n=64)
                dial=plate(a,key+'.dial',DARK,u,w,[(11.13,4.95),(11.29,4.95),(11.39,4.86)],key,n=64)
                burst(a,key+'.star',u,w,11.39,3.98,3.98,dial)
            elif abs(j)==4:
                plate(a,key,DARK,u,w,[(10.62,1.56),(10.72,1.63),(10.89,1.53)],seat)
                screw(a,key+'.fix',u,w,10.89,phi+.6,key,r=1.09)
            else:
                size={1:5.9,2:4.7,3:3.52,5:2.68}[abs(j)]
                rows=[]
                for d,b in ((10.62,.052),(10.72,0),(10.86,.066)):
                    line=turn(rounded(size-2*b,.84-2*b,.37-b,4),u,w,phi)
                    rows.append([(px,-d,py) for px,py in line])
                a.m.loft(BRASS,rows)
                a.mark(key,seat)
        # Due coppie di profili che riprendono le ali della chiave sul portale.
        for axis in (0,1):
            for j in (-1,0,1):
                offset=j*2.52
                size=(87.3-abs(j)*14.) if axis==0 else (39.7-abs(j)*8.)
                width=1.19 if not j else .66
                u,w=((sx*(102.85-.5*size),sv*(109.42+offset)) if not axis else
                     (sx*(156.92+offset),sv*(55.2-.5*size)))
                block(a,f'{base}.wing.{axis}.{j}',BRASS,u,w,10.62,10.91,
                      *((size,width) if not axis else (width,size)),.3,.091,seat,n=5)
    for k in range(4):
        t=k*pi/2
        u,w=156.92*cos(t),109.42*sin(t)
        key=f'socket.{k}'
        plate(a,key,BRASS,u,w,[(10.62,3.64),(10.77,3.73),(10.9,3.71),
                     (11.12,3.43),(11.32,2.77),(11.46,2.57)],seat,n=48)
        pad=plate(a,key+'.bed',DARK,u,w,[(11.46,2.21),(11.59,2.21),(11.74,2.06)],key)
        screw(a,key+'.fix',u,w,11.74,t+.52,pad,r=1.57)


def grid(a,back):
    def contour(b):
        body=outline(39.56-b)
        holes=[turn(rounded(238+2*b,4.94+2*b,1.88+b,8),0,s*26,0)[::-1] for s in (-1,1)]
        return [body,*holes]
    a.pierced(GLOW,[(d,contour(b)) for d,b in ((13.54,.12),(13.69,0),(14.29,0),
                            (14.57,.097),(14.72,.26),(14.79,.43))])
    a.mark('diffuser',back)
    for s in (-1,1):
        key='rail.'+str(s)
        block(a,key,DARK,0,s*26,13.54,15.0,237.4,4.31,1.64,.173,back,n=8)
        for t in (-1,1):
            bx=114.05*t
            name=key+'.collar.'+str(t)
            plate(a,name,BRASS,bx,s*26,[(15.,1.62),(15.11,1.71),(15.35,1.71),(15.48,1.62)],key)
            screw(a,name+'.bolt',bx,s*26,15.48,s+t*.612,name,r=1.03)
        for i in range(-9,9):
            block(a,key+f'.tie.{i}',BRASS,i*12+6,s*26,15.,15.17,6.36,.71,.32,.053,key)
    for i in range(-9,10):
        x=12*i
        length=68+64*(.5+.5*cos(i*.76))+23*cos(i*pi/18)
        key='bar.'+str(i)
        feet=[]
        for s in (-1,1):
            pad=plate(a,key+f'.pad.{s}',BRASS,x,s*26,
                      [(15,1.53),(15.1,1.61),(15.21,1.59),(15.38,1.43)],'rail.'+str(s))
            feet.append(pad)
        block(a,key,OAK if i%4 else WALNUT,x,0,15.38,18.09,4.26,length,2.08,.472,*feet,n=9)
        for s in (-1,1):
            # Le due viti sono coassiali con le boccole dietro la doga.
            boss=plate(a,key+f'.rose.{s}',BRASS,x,s*26,
                       [(18.09,.986),(18.148,1.021),(18.2,.95)],key,n=28)
            screw(a,key+f'.screw.{s}',x,s*26,18.2,i*.73+s*.4,boss,r=.493)
            plate(a,key+f'.button.{s}',BRASS,x,s*(length/2-2.67),
                  [(18.09,.792),(18.15,.84),(18.21,.81),(18.28,.732),(18.32,.624)],key,n=28)
            if not i%4:
                end=length/2-5.31
                block(a,key+f'.line.{s}',BRASS,x,s*(end+28.6)/2,18.09,18.26,.617,
                      end-28.6,.295,.06,key)
        if not i%4:
            block(a,key+'.line',BRASS,x,0,18.09,18.26,.617,47,.295,.06,key)


def finish(a,name):
    for p in a.m.vertices:
        x,d,v=p
        p.xyz=x,-v,d
    ob=a.m.finish(name,245000)
    mesh=ob.data
    uv=mesh.uv_layers.active.data
    tags=[]
    for tag,n,_ in a.spans:
        tags.extend([tag]*(n-len(tags)))
    for p in mesh.polygons:
        material=a.m.surface[p.index][0]
        key=tags[p.vertices[0]]
        if p.index in a.wrapped:
            for j,(u,v) in zip(p.loop_indices,a.wrapped[p.index]):
                uv[j].uv=(u*.01,v*.01)
        elif key.startswith('bar.') and material in (OAK,WALNUT):
            offset=int(key.split('.')[1])*.073
            for j,i in zip(p.loop_indices,p.vertices):
                x,y,z=mesh.vertices[i].co
                # Proiezione obliqua continua fra faccia, bisello e testa tonda.
                # La vena corre lungo Y e il taglio cambia con la profondità.
                depth=z+.1809
                u,v=y+.313*depth,x+.732*depth
                uv[j].uv=u+offset,v+offset*.57
        elif material==BRASS:
            for j in p.loop_indices:
                u,v=uv[j].uv
                uv[j].uv=u*1.72,v*5.13
    for loop in uv:
        u,v=loop.uv
        if not u or not v:
            loop.uv=u or 0.,v or 0.
    return ob


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    a.wrapped={}
    a.loop=outline(64)
    seat,bed=frame(a)
    inlay(a,seat)
    grid(a,bed)
    return finish(a,name)


if __name__=='__main__':
    export_static(__file__,build)
