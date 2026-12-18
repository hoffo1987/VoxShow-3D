"""Monitor attivo a due vie. Il piano d'appoggio coincide con Z zero."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import (
    STEEL, DARK, RUBBER, GOLD, PAPER, TEAL, WOOD, BLUE, FRONT, FINISHES, Rack
)
from trasduttori import basket, woofer, tweeter, screw, WOOFER, TWEETER, CONE
from amplificatore import amplifier, LABEL

COATS = {
    **FINISHES,
    LABEL: ((1.,1.,1.),.399,.31),
    CONE: ((1.,1.,1.),.638,0.)
}


def cabinet(m):
    """Impiallacciatura continua sui quattro raccordi. Filetti inseriti nella sezione."""
    def frame(y,w,h,r):
        return [(sx*(w-r)+r*cos(a),y,16.05+sz*(h-r)+r*sin(a))
                for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for a in ((i+j/14)*tau/4 for j in range(15))]
    body = []
    for y,inset in ((8.94,.398),(8.903,.206),(8.755,.065),(8.546,0),
                     (8.311,0),(8.254,.019),(8.112,.019),(8.055,0),
                     (-6.51,0),(-6.562,.031),(-6.631,.031),(-6.692,0),
                     (-6.773,0),(-6.812,.015),(-7.018,.015),(-7.073,0),
                     (-7.305,0),(-7.528,.063),(-7.718,.264),(-7.819,.486)):
        body.append(frame(y,8.856-inset,14.95-inset,1.608-inset))
    body.extend((frame(-7.819,8.209,14.201,.944),frame(-7.749,8.093,14.085,.866),
                 frame(-7.558,7.991,13.984,.789),frame(8.773,7.991,13.984,.789),
                 frame(8.94,8.155,14.147,.948)))
    start = len(m.faces)
    m.loft(WOOD,body,closed=True)
    for k,slot in ((5,GOLD),(9,DARK),(13,GOLD),(20,GOLD),(21,DARK),(22,DARK),(23,GOLD)):
        for j in range(len(body[0])):
            m.surface[start+k*len(body[0])+j] = (slot,True)
    # Fondello e guarnizione per la vaschetta dei connettori.
    m.box(DARK,(0,4.611,16.05),(16.123,28.157,.619),.853,.127,6,FRONT)
    for side in (-1,1):
        for end in (-1,1):
            x,y = 6.15*side,5.24*end
            # Piedini a tre elementi. La parte elastica rimane in vista dentro il collare.
            for slot,profile in (
                (RUBBER,((0,1.279),(.046,1.435),(.141,1.51),(.258,1.527),(.333,1.496))),
                (DARK,((.274,1.541),(.392,1.673),(.566,1.678),(.611,1.583))),
                (RUBBER,((.547,1.285),(.685,1.166),(.795,1.238),(.828,1.317))),
                (DARK,((.733,1.496),(.804,1.689),(.933,1.699),(1.044,1.616),(1.174,1.587)))):
                m.tube(slot,[(x,y,h,r) for h,r in profile],48)
            m.collar(GOLD,(x,y,.847),(0,0,1),1.713,1.644,.089,48)
            m.collar(TEAL,(x,y,.481),(0,0,1),1.689,1.637,.063,48)
            m.rod(DARK,(x,y,.003),(x,y,.037),.843,32)
    # Insegna a losanga smaltata con il segno originale dello studio.
    for side in (-1,1):
        x = side*8.859
        m.box(DARK,(x,-3.673,5.109),(5.014,2.214,.073),.636,.03,6,(90,0,90))
        m.box(TEAL,(x+side*.048,-3.673,5.109),(4.885,2.086,.072),.563,.031,6,(90,0,90))
        for j,h in enumerate((.33,.79,1.231,.602,1.51,.946,.484)):
            m.box(GOLD,(x+side*.099,-3.673+side*(j-3)*.417,5.109),(.229,h,.084),
                  .11,.029,3,(90,0,90))


def hole(m,center,low,high,opening):
    """Una porzione di baffle con contorno rettangolare e foro reale."""
    perimeter = []
    for a,b in (((8.061,high),(-8.061,high)),((-8.061,high),(-8.061,low)),
                ((-8.061,low),(8.061,low)),((8.061,low),(8.061,high))):
        for j in range(32):
            perimeter.append(tuple(u+(v-u)*j/32 for u,v in zip(a,b)))
    def outside(d):
        return [(x,-d,z) for x,z in perimeter]
    def inside(d):
        return [(x,-d,center+z) for x,z in opening]
    m.loft(DARK,[outside(6.946),outside(7.809),inside(7.809),inside(6.946)],False,closed=True)


def mouth(w,h,p):
    corners = []
    for i in range(128):
        a = (i+16)*tau/128
        x,z = cos(a),sin(a)
        k = (abs(x)**p+abs(z)**p)**(-1/p)
        corners.append((x*k*w,z*k*h))
    return corners


def baffle(m):
    hole(m,3.478,1.984,4.526,mouth(5.183,.931,6))
    hole(m,WOOFER,4.526,19.927,mouth(6.837,6.837,2))
    hole(m,TWEETER,19.927,30.116,mouth(6.93,3.856,2.707))
    # Condotto svasato, galleria e setti arretrati.
    def throat(w,h,d):
        return [(x,-d,z+3.478) for x,z in mouth(w,h,6)]
    m.loft(TEAL,[throat(w,h,d) for w,h,d in (
        (5.223,.946,7.501),(5.571,1.052,7.843),(5.487,.976,8.163),
        (5.302,.894,8.249),(5.146,.815,8.211),(4.979,.691,8.092),
        (4.865,.587,7.954),(4.801,.534,7.705),(4.799,.533,7.32))],closed=True)
    m.loft(RUBBER,[throat(w,h,d) for w,h,d in (
        (4.96,.663,-1.34),(4.96,.663,7.691),(4.791,.523,7.691),
        (4.786,.503,1.43),(4.773,.378,-1.34))],closed=True)
    m.box(RUBBER,(0,1.31,3.478),(9.591,1.008,.203),.418,.077,5,FRONT)
    for j in range(-3,4):
        m.box(DARK,(j*1.229,-6.524,3.478),(.093,1.162,2.174),.045,.032,2,FRONT)
    # Controllo di livello e spia per il comando dei monitor.
    for side in (-1,1):
        x = side*6.71
        for z in (2.559,29.604):
            screw(m,side*7.327,-7.809,z,.314)
        m.collar(STEEL,(x,-7.956,3.89),(0,-1,0),.703,.416,.337,40)
    m.collar(GOLD,(6.71,-8.067,3.89),(0,-1,0),.533,.332,.233,40)
    m.tube(BLUE,[(6.71,-d,3.89,r) for d,r in (
        (7.77,.361),(8.142,.364),(8.225,.293),(8.271,.161),(8.28,.071))],32)
    x = -6.71
    m.tube(DARK,[(x,-d,3.89,r) for d,r in (
        (7.785,.537),(8.173,.608),(8.571,.602),(8.659,.549))],40)
    for j in range(18):
        dx,dz = .585*sin(tau*j/18),.585*cos(tau*j/18)
        m.rod(DARK,(x+dx,-8.164,3.89+dz),(x+dx,-8.548,3.89+dz),.057,8)
    m.rod(GOLD,(x-.066,-8.661,4.018),(x-.219,-8.661,4.34),.043,8)
    for i in range(-5,6):
        a = i*.419
        w = 1.035 if i%5==0 else .932
        m.rod(PAPER,(x+.794*sin(a),-7.821,3.89+.794*cos(a)),
              (x+w*sin(a),-7.821,3.89+w*cos(a)),.03,6)
    # La targhetta usa il margine libero dell'atlante posteriore.
    m.box(GOLD,(0,-7.847,20.149),(4.717,.742,.159),.207,.069,4,FRONT)
    m.box(LABEL,(0,-7.935,20.149),(4.56,.638,.062),.17,.026,4,FRONT)


def complete(m,name):
    obj = m.coat(name,COATS,370000)
    data = obj.data
    uv = data.uv_layers.active.data
    wood,ink,linen = [data.materials.find(t) for t in (WOOD,LABEL,CONE)]
    for face in data.polygons:
        slot = face.material_index
        if slot not in (wood,ink,linen):
            for i in face.loop_indices:
                uv[i].uv *= 4.65
            continue
        cx,cy,cz = face.center
        for i in face.loop_indices:
            x,y,z = data.vertices[data.loops[i].vertex_index].co
            if slot==wood:
                # La vena segue la lunghezza dei fianchi e attraversa i raccordi.
                if abs(cx)>.077 and .024<cz<.298:
                    u,v = z/.325,.509+(.004-y+.514*(abs(x)-.09))/.242
                    if x<0:
                        u,v = 1-u,1-v
                elif .06<cz<.277:
                    u,v = z/.325,.536+x/.205
                else:
                    u,v = .5+x/.266,.5+(y-.005+.412*(z-(.31 if z>.16 else .011)))/.234
            elif slot==linen:
                u,v = .5+x/.106,.5+(z-.1222)/.106
            elif cy<0:
                u,v = .5+x/.16,(z-.20149+.0093)/.32
            else:
                u,v = .5-x/.16,z/.32
            uv[i].uv = (u,v)
    m.map_looms(data,uv)
    return obj


def build(name,sections=None):
    m = Rack()
    for part in (cabinet,baffle,basket,woofer,tweeter,amplifier):
        start = len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__] = range(start,len(m.vertices))
    m.collision((0,0,15.5),(18,18,31))
    return complete(m,name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_diffusore import generate as finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
