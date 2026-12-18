"""Schermo avvolgibile della sala di doppiaggio. Geometria in centimetri."""

from math import cos, sin, tau, pi
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from proiezione import BLACK, WALL, Projection, front, generate, knob, screw, section
from regia import DARK, GOLD, RUBBER, STEEL, TEAL
from telo import borders, fabric, handle, weight

Y, Z = -1.22, 140.085


def roller(m):
    # La generatrice anteriore del telo avvolto coincide con la faccia di proiezione.
    m.rod(STEEL,(-125.66,Y,Z),(125.66,Y,Z),.47,44)
    m.collar(DARK,(-8.6,Y,Z),(1,0,0),2.096,1.888,228.04,64)
    for r in (2.133,2.185,2.237,2.289,2.341):
        m.collar(BLACK,(0,Y,Z),(1,0,0),r,r-.054,245.981,72)
    for s in (-1,1):
        for x,r,w,t in ((123.011,2.372,.274,DARK),(123.204,2.227,.146,GOLD),
                        (123.481,2.131,.449,STEEL),(123.822,1.642,.317,DARK),
                        (124.233,1.252,.491,GOLD),(124.678,.821,.498,STEEL)):
            m.collar(t,(s*x,Y,Z),(1,0,0),r,.458,w,44)
        for k in range(8):
            a = tau*k/8
            screw(m,(s*123.708,Y+1.86*cos(a),Z+1.86*sin(a)),(s,0,0),.141)
    # Richiamo sull'albero. I due uncini si chiudono nei collari della molla.
    points = [(105.149,Y+1.291,Z,.137)]
    for k in range(901):
        a=tau*k/30
        points.append((105.703+k*.01838,Y+1.241*cos(a),Z+1.241*sin(a),.136))
    points.append((122.936,Y+1.307,Z,.137))
    m.tube(STEEL,points,10)
    for x in (104.946,122.748):
        m.collar(GOLD,(x,Y,Z),(1,0,0),1.831,.452,.783,48)
        m.collar(DARK,(x,Y,Z),(1,0,0),1.908,1.799,.251,48)


def shell(m):
    # Lamiere distinte per mostrare in sezione il passaggio della tela.
    # Profilo del coperchio. Un arco anteriore lascia un invito sotto la bocca.
    def arc(radius):
        return [(-2.482+radius*cos(a),140.044+radius*sin(a))
                for a in [pi/2+j*2.35/32 for j in range(33)]]
    rim = [(4.282,137.102),(4.282,142.47),(4.185,142.722),
           (3.986,142.897),(3.674,142.987)]+arc(2.943)
    inner = [(4.009,137.102),(4.009,142.35),(3.932,142.545),
             (3.67,142.708)]+arc(2.664)
    section(m,TEAL,-124.48,124.48,rim+inner[::-1],True)
    # Filetto lucido e labbri della bocca di avvolgimento.
    for y,z,r,slot in ((-4.493,137.961,.166,DARK),(-4.769,138.287,.081,GOLD),
                       (-4.541,142.161,.052,GOLD),(-5.329,139.421,.089,DARK),
                       (-5.309,139.297,.043,GOLD)):
        m.rod(slot,(-124.54,y,z),(124.54,y,z),r,16)
    section(m,DARK,-124.5,124.5,[(-3.079,137.294),(-3.079,137.582),(4.199,137.582),
                                 (4.199,136.861),(3.979,136.652),(-1.24,136.652)])
    m.rod(RUBBER,(-124.5,-3.102,137.429),(124.5,-3.102,137.429),.204,28)
    for y in (-.318,1.571):
        m.box(DARK,(0,y,142.995),(248.723,.433,.076),.212,.031,5)
    # Emblema in una cornice costruita sopra il profilo smaltato.
    for x,w,h,key in ((0,20.47,2.638,'logo'),(-108.162,12.178,1.889,'type')):
        front(m,DARK,x,-5.375,140.28,w+2.318,h+.565,.738,.852,.291)
        front(m,GOLD,x,-5.746,140.28,w+2.134,h+.365,.129,.791,.058)
        front(m,DARK,x,-5.827,140.28,w+1.907,h+.178,.077,.691,.029)
        m.sign(key,x,-5.875,140.281,w,h)
        for s in (-1,1):
            screw(m,(x+s*(w/2+.451),-5.859,140.28),(0,-1,0),.202,GOLD)
    for s in (-1,1):
        for j in range(3):
            x=s*(119.081+1.076*j)
            front(m,DARK,x,-5.374,140.291,.617,2.263,.421,.304,.101)
            front(m,GOLD,x,-5.579,140.291,.248,1.961,.085,.118,.039)
    # Targhetta del costruttore sul retro.
    front(m,DARK,0,4.313,139.976,15.872,4.96,.204,.419,.087)
    front(m,GOLD,0,4.43,139.976,15.526,4.736,.082,.388,.031)
    m.sign('service',0,4.481,139.976,14.18,4.452,True)
    for s in (-1,1):
        screw(m,(s*7.418,4.452,139.976),(0,1,0),.197)


def ends(m):
    # Terminale stampato. La parte inferiore circonda il guidafune.
    for s in (-1,1):
        def cap(slot,x0,x1,g):
            r=2.97+g
            outline=[(4.382+g,137.082),(4.382+g,142.422),(4.31+g,142.706+g),
                     (4.053+g,142.953+g),(3.85,143.014+g)]
            outline += [(-2.482+r*cos(pi/2+j*pi/26),140.044+r*sin(pi/2+j*pi/26))
                        for j in range(27)]
            outline += [(-1.267,136.515-g),(3.77,136.515-g),(4.131+g,136.682-g)]
            section(m,slot,x0*s,x1*s,outline,True)
        cap(DARK,124.371,125.819,.041)
        cap(GOLD,124.489,124.667,.087)
        cap(TEAL,125.795,126.063,-.123)
        cap(DARK,126.032,126.157,-.288)
        cap(TEAL,126.119,126.221,-.359)
        knob(m,s,126.203,Y,Z,1.862,60)
        for y,z in ((-4.286,140.117),(3.179,141.913),(3.179,137.762)):
            screw(m,(126.201*s,y,z),(s,0,0),.343,GOLD)
        for j in range(5):
            m.box(DARK,(126.226*s,1.489,138.615+j*.622),
                  (.208,1.205,.122),.094,.04,5)
        x=s*124.775
        m.collar(DARK,(x,-3.512,137.35),(0,0,1),.746,.485,.627,36)
        m.collar(GOLD,(x,-3.512,137.082),(0,0,1),.662,.431,.239,36)
        m.collar(RUBBER,(x,-3.512,136.961),(0,0,1),.491,.208,.218,36)


def plate(m,x):
    """Quattro asole a chiave ricavate nella piastra in lamiera."""
    from mathutils.geometry import tessellate_polygon
    loops=[]
    outline=[]
    for j,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(9):
            a=tau*(j+i/8)/4
            outline.append((x+sx*3.667+.911*cos(a),136.11+sz*5.736+.911*sin(a)))
    loops.append(outline)
    for dx in (-2.296,2.296):
        for z in (131.453,140.595):
            # Mezzo giro sulla gola e arco maggiore sul passaggio della testa.
            loop=[(x+dx+.373*cos(a),z+.582+.373*sin(a))
                  for a in [pi-k*pi/16 for k in range(17)]]
            loop += [(x+dx+.746*cos(a),z-.585+.746*sin(a))
                     for a in [pi/3-k*5*pi/96 for k in range(33)]]
            loops.append(loop)
    caps=[[],[]]
    for loop in loops:
        start=len(m.vertices)
        m.loft(TEAL,[[(a,y,b) for a,b in loop] for y in (WALL-.24,6.876)],False)
        del m.faces[-2:],m.surface[-2:]
        for j in (0,1):
            off=start+j*len(loop)
            caps[j].append(list(range(off,off+len(loop))))
    for j,profile in enumerate(caps):
        indices=[v for loop in profile for v in loop]
        rings=[[m.vertices[i] for i in loop] for loop in profile]
        for face in tessellate_polygon(rings):
            a,b,c=(indices[k] for k in face)
            u,v,w=(m.vertices[k] for k in (a,b,c))
            if ((v-u).cross(w-u).y<0)!=bool(j):
                b,c=c,b
            m.face((a,b,c),TEAL)
    # I pattini di appoggio lasciano visibili asole, registro e bordo della piastra.
    for sign in (-1,1):
        a=x+sign*3.981
        front(m,RUBBER,a,WALL-.136,136.119,.783,11.882,.272,.39,.098)
        for k in range(3):
            front(m,DARK,a+(k-1)*.172,WALL-.022,136.119,.094,10.204,.044,.043,.018)
        z=136.119+sign*2.365
        front(m,DARK,x,WALL-.214,z,6.321,.209,.121,.092,.032)
        front(m,STEEL,x,WALL-.153,z,5.957,.079,.049,.038,.019)
    for j in range(9):
        a=x+(j-4)*.577
        front(m,STEEL,a,WALL-.208,135.806,.096,1.916 if j%4==0 else .981,.104,.045,.029)
    front(m,GOLD,x,WALL-.208,137.289,.141,.812,.084,.064,.037)


def mounts(m):
    # Guide longitudinali estruse e due piastre a scatto all'interasse di 1626 mm.
    for z in (138.008,141.863):
        for side in (-1,1):
            x0,x1=side*20.524,side*124.364
            section(m,DARK,x0,x1,[(4.151,z-.253),(4.617,z-.253),
                    (4.617,z-.513),(4.898,z-.513),(4.898,z+.511),
                    (4.624,z+.511),(4.624,z+.222),(4.151,z+.222)])
            m.rod(STEEL,(x0,4.858,z+.406),(x1,4.858,z+.406),.087,16)
            for x in (side*21.424,side*122.721):
                screw(m,(x,4.88,z),(0,1,0),.252)
    for x in (-81.3,81.3):
        plate(m,x)
        section(m,DARK,x-3.876,x+3.876,[(4.954,137.399),(6.994,137.399),(6.994,142.733),
                (4.497,142.733),(4.497,142.354),(4.954,142.354)])
        m.box(TEAL,(x,5.967,136.981),(7.783,2.271,.852),.481,.167,6)
        for s in (-1,1):
            for z in (131.453,140.595):
                a=x+s*2.296
                front(m,DARK,a,6.836,z,1.794,2.898,.164,.83,.07)
                m.rod(STEEL,(a,6.851,z+.427),(a,WALL-.289,z+.427),.291,28)
                m.rod(DARK,(a,WALL-.293,z+.427),(a,WALL-.251,z+.427),.241,20)
                m.collar(STEEL,(a,6.725,z+.427),(0,1,0),.799,.428,.121,36)
                screw(m,(a,6.665,z+.427),(0,-1,0),.547,GOLD)
            # Piegatura della lamiera di sgancio e nervature.
            a=x+s*3.76
            section(m,TEAL,a-.206,a+.206,[(4.433,138.616),(6.97,138.616),
                    (6.97,132.05),(6.534,132.393),(5.191,136.925),(4.433,137.211)])
        for k in range(5):
            a=x+(k-2)*1.116
            m.box(DARK,(a,5.779,136.521),(.531,1.467,.194),.217,.073,4)
        section(m,RUBBER,x-1.42,x+1.42,[(4.544,137.59),(5.111,137.447),
                (5.417,135.219),(4.674,134.857),(4.448,135.229),(4.933,135.47)])
        m.rod(GOLD,(x-1.452,4.583,135.047),(x+1.452,4.583,135.047),.164,16)
        m.box(DARK,(x,5.421,142.74),(7.421,3.682,.494),.448,.117,6)
        for s in (-1,1):
            screw(m,(x+2.476*s,5.591,142.957),(0,0,1),.385)


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        generate(fabric_folder)
    m=Projection()
    for part in (fabric,borders,weight,handle,roller,shell,ends,mounts):
        start=len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__]=range(start,len(m.vertices))
    return m.complete(name)


if __name__=='__main__':
    export_model(__file__,build,with_textures=True)
