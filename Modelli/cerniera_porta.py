"""Finiture e ferramenta comune ai due corpi rigidi della porta. Quote in cm."""

from math import cos, sin, tau

from mathutils import Vector

from regia import DARK, FINISHES, RUBBER, STEEL, WOOD, Rack

OAK, WALNUT, INLAY = "MI_Legno","MI_Noce","MI_Ottone"
IRON, LINER = "MI_Metallo","MI_Tela"
BRASS, VENEER = "MI_OttonePorta","MI_RoverePorta"
COATS = {
    **FINISHES,
    BRASS: ((.812,.492,.182),.349,.936),
    VENEER: ((1.,1.,1.),.401,0.),
    OAK: ((.476,.217,.078),.423,0.),
    WALNUT: ((.133,.054,.024),.394,0.),
    INLAY: ((.784,.451,.132),.263,.865),
    IRON: ((.049,.057,.063),.406,.618),
    LINER: ((.047,.046,.053),.791,0.),
}
EDGE = (0,90,0)


class Door(Rack):
    def __init__(self):
        super().__init__()
        self.sheets = []
        self.grips = []

    def complete(self,name,limit):
        obj = self.coat(name,COATS,limit)
        data = obj.data
        uv = data.uv_layers.active.data
        for p in data.polygons:
            mat = data.materials[p.material_index].name
            for i in p.loop_indices:
                idx = data.loops[i].vertex_index
                x,y,z = self.vertices[idx]
                if mat==VENEER:
                    for region,edge,sense,du,dv in self.sheets:
                        if idx in region:
                            uv[i].uv = du+sense*(x-edge)/42.,dv+z/230.
                            break
                elif mat==WOOD:
                    for region,xc,s,plane in self.grips:
                        if idx in region:
                            # La vena segue la presa, anche sulle guance.
                            v = z-103.5 if abs(p.normal.y)>.62 else (y-plane)*s
                            uv[i].uv = .693+(x-xc)/21.8,.489+v/15.9
                            break
                elif mat in (WALNUT,OAK):
                    if mat==WALNUT and abs(p.normal.z)<.71:
                        uv[i].uv = z/100,(x+.51*y)/100
                elif mat==BRASS:
                    uv[i].uv *= 9.8
                else:
                    uv[i].uv *= 4.65
        return obj


def screw(m,pos,axis,r,angle,mat=BRASS):
    """Testa svasata con sede esagonale cava, rondella scura e bordo addolcito."""
    point = Vector(pos)
    w = Vector(axis).normalized()
    u = w.orthogonal().normalized()
    v = w.cross(u)
    rings = []
    for h,rad in ((-.354,.691),(-.129,.956),(-.041,1.),(0,.943),
                  (0,.489),(-.046,.438),(-.212,.438)):
        ring = []
        for i in range(18):
            a = angle+tau*i/18
            # Raccordo fra i diciotto spicchi del disco e sei lati rettilinei.
            if rad<=.49:
                a = angle+tau*(i//3)/6
                factor = i%3/3
                x = (cos(a)*(1-factor)+cos(a+tau/6)*factor)*(1+.018*factor*(1-factor))
                y = (sin(a)*(1-factor)+sin(a+tau/6)*factor)*(1+.018*factor*(1-factor))
            else:
                x,y = cos(a),sin(a)
            ring.append(point+r*(h*w+rad*(x*u+y*v)))
        rings.append(ring)
    m.loft(mat,rings,False)
    m.surface[-1] = (DARK,False)
    for i in range(3,21):
        m.surface[-i] = (DARK,False)
    m.collar(DARK,point-.13*r*w,w,1.091*r,.856*r,.088*r,20)


def hinge(m,pivot,z,moving):
    """La cerniera aperta divide le cinque nocche fra montante e anta."""
    x,y = pivot
    sign = -1 if moving else 1
    plane = x+(-.138 if moving else -.399)
    m.box(BRASS,(plane-sign*.106,y-2.161,z),(10.02,3.124,.212),.319,.043,4,EDGE)
    for j,dz in enumerate((-3.881,-1.288,1.288,3.881)):
        dy = -2.141+(.414 if j in (1,2) else -.414)
        screw(m,(plane+sign*.097,y+dy,z+dz),(sign,0,0),.391,.86*j+z)
    if not moving:
        m.rod(STEEL,(x,y,z-5.15),(x,y,z+5.15),.289,24)
        for s in (-1,1):
            m.tube(BRASS,[(x,y,z+s*d,r) for d,r in
                          ((5.,.448),(5.066,.584),(5.16,.592),(5.238,.516),
                           (5.298,.415),(5.32,.293),(5.325,.136))],32)
            m.collar(IRON,(x,y,z+s*4.99),(0,0,1),.533,.29,.068,26)
    for i in range(-2,3):
        if bool(i%2)!=moving:
            continue
        mid = z+2*i
        profile = (
            (-.958,.468),(-.939,.527),(-.908,.55),(-.821,.55),
            (-.791,.523),(-.759,.55),(.759,.55),(.791,.523),
            (.821,.55),(.908,.55),(.939,.527),(.958,.468),(.958,.303),(-.958,.303))
        m.loft(BRASS,[[(x+r*cos(tau*j/32),y+r*sin(tau*j/32),mid+d) for j in range(32)]
                      for d,r in profile],closed=True)
        # La piega raccorda ogni nocca al piano della propria ala.
        offset = -.034 if moving else -.495
        m.box(BRASS,(x+offset,y-.591,mid),(.205,.49,1.843),.072,.048,2)
        if moving:
            for s in (-1,1):
                m.collar(DARK,(x,y,mid+.999*s),(0,0,1),.508,.293,.074,32)
                m.collar(STEEL,(x,y,mid+.999*s),(0,0,1),.515,.493,.033,32)
