"""Dracaena trifasciata 'Laurentii'. Tre rosette, diciotto lamine succulente."""
from math import cos, sin, tau, radians, pi
from random import Random

import numpy as np
from mathutils import Vector

FIELDS = {str(i):(256*i,0,256,2048) for i in range(8)}


def paint(kind, u, v, noise):
    """Le bande trasversali si spezzano sulle fibre verticali della lamina."""
    k = int(kind)
    old = k in (0,3,6)
    young = k in (2,5)
    x = 2*u-1
    edge = np.abs(x)
    patch = noise(6,35)
    strand = noise(102,8)
    fine = noise(227,124)
    dots = noise(219,1801)
    stain = noise(43,330)
    # Le fasce non sono anelli continui. Le punte a denti di sega
    # si sfaldano e si ricompongono a distanze diverse sui due lati.
    h = (23+k*1.72)*v+.32*np.sin(21*v+k)+.14*x+.15*edge
    h += .26*noise(4,17)+.14*noise(16,54)+.075*noise(70,167)+.07*strand
    marks = np.sin(2*pi*h)+.43*np.sin(4*pi*h+.79)+.27*patch+.46*stain
    bars = .5+.5*np.tanh(2.5*(marks+.09*dots+.22*fine))
    freckles = np.clip(.66*(noise(78,432)+.56*dots-1.6),0,1)
    bars = np.clip(.88*bars+.16*patch+.5*freckles,0,1)
    deep = (.021,.086,.041) if old else (.032,.134,.061)
    mist = (.148,.285,.178) if not young else (.205,.35,.177)
    # Le due fasce gialle hanno larghezza e inserzioni verdi diverse.
    width = .138+.032*np.sin(k+2*x)+.025*noise(2,6)+.012*strand
    border = .5+.5*np.tanh(89*(edge-1+width+.01*fine))
    green = np.exp(-((edge-1+width+.024)/.023)**2)
    rim = np.clip((edge-.975)*42.,0,1)
    gold = (.71,.53,.067) if old else (.66,.575,.096)
    fibre = .039*strand+.025*fine+.013*dots+.045*noise(12,75)
    light = (.79+.14*v+.075*edge+.055*patch+fibre)*(1-.18*green)
    if young:
        light += .12
    tip = np.clip((v-.987+.002*stain)*103.,0,1)
    damage = np.maximum(tip,np.clip((stain+.32*dots-2.34)*1.3,0,1)*rim*old)
    rgb = []
    for a,b,y,r,d in zip(deep,mist,gold,(.69,.55,.204),(.21,.097,.038)):
        leaf = (a+(b-a)*bars)*(1-border)+y*border
        leaf = (leaf*(1-.45*rim)+.45*r*rim)*light
        rgb.append(leaf*(1-damage)+d*damage)
    relief = .32*noise(26,7)+.096*strand+.033*fine+.021*dots+.22*border+.10*bars-.19*damage
    rough = .425+.043*old+.036*bars+.013*fine+.021*patch+.1*damage
    return rgb,relief,rough


def blade(c, rng, group, center, azimuth, base, height, reach, width, twist, paint_id):
    """La scanalatura del piede si distende progressivamente nella punta."""
    axis = Vector((0,0,1))
    out = Vector((cos(azimuth),sin(azimuth),0))
    right = axis.cross(out)
    start = Vector((*center,0))+out*base
    c.root(start.x,start.y,.83)
    phase = rng.uniform(0,tau)
    drift = rng.uniform(-5.,5.)
    bow = rng.uniform(1.,4.)
    skew = rng.uniform(-.22,.22)
    front = str(paint_id)
    back = str((paint_id+4)%8)

    def centerline(t):
        lean = reach*(.36*t+.64*t*t)+bow*sin(pi*t)
        wave = drift*t*t+1.23*sin(1.93*pi*t+phase)*t
        return start+out*lean+right*wave+axis*(30.25+height*t)

    steps = 74
    # Passo più fitto verso l'apice.
    profile = [-1.,-.993,-.973,-.916,-.84,-.74,-.61,-.48,-.35,-.23,-.115,0.,
               .115,.23,.35,.48,.61,.74,.84,.916,.973,.993,1.]
    stations = [i/steps for i in range(steps+1)]
    stations = [1-(1-v)**1.32 for v in stations]
    for j,t in enumerate(stations):
        p = centerline(t)
        tangent = (centerline(t+.001)-centerline(t-.001)).normalized()
        a = twist*(.4*t+.6*t*t)+.112*sin(3*pi*t+phase)
        w = (right*cos(a)+out*sin(a))
        w = (w-tangent*w.dot(tangent)).normalized()
        normal = tangent.cross(w)
        collar = 1-(1-min(1.,t/.29))**2
        taper = max(.008,1-t**6.8)**.72
        thick = (.36-.22*t)*max(.036,1-t**14)**.53
        radius = width*(.36+.64*collar)*taper*(1+.029*sin(15*t+phase))
        ring = []
        # Le due pagine si ricongiungono sul bordo arrotondato.
        for face,seq in ((1,profile),(-1,profile[-2:0:-1])):
            for s in seq:
                d = abs(s)
                variance = 1+skew*s*(1-t)*.33+.022*sin(20*t+phase+s*2.7)*d**3
                fold = (.39-.21*t)*s*s + .39*(1-collar)*d
                fold += .057*sin(12*t+phase+2*s)*s*s-.086*(1-d)**2
                depth = fold*radius+face*thick*(1-s*s)**.49
                q = p+w*(s*radius*variance)+normal*depth
                idx = c.vertex(q,group,(max(0,t-.05)/.95)**1.27,t,s)
                ring.append((idx,(.5+.5*s,t)))
        if j:
            for i,(a,uv_a) in enumerate(ring):
                k = (i+1)%len(ring)
                b,uv_b = ring[k]
                d,uv_d = previous[i]
                e,uv_e = previous[k]
                field = front if i<len(profile)-1 else back
                c.face((d,a,b),field,(uv_d,uv_a,uv_b))
                c.face((d,b,e),field,(uv_d,uv_b,uv_e))
        if j==0 or j==steps:
            # Due ventagli per chiudere la base e la punta.
            mid = c.vertex(p-normal*.05*radius,group,t,t,0.)
            for i,(idx,uv) in enumerate(ring):
                other,uv2 = ring[(i+1)%len(ring)]
                face = (mid,idx,other)
                uvw = ((.5,.008 if j==0 else .992),uv,uv2)
                if j:
                    face,uvw = face[::-1],uvw[::-1]
                c.face(face,front,uvw,False)
        previous = ring


def grow(c):
    rng = Random(7519)
    # Colletti sfalsati. Le foglie esterne sono più corte e aperte.
    clumps = (
        ((-6.3,-2.8),152,((52,21,3.8,28),(69,16,3.9,-41),(60,14,3.3,40),
                          (84,11,3.5,31),(94,6,3.08,-22),(49,4,2.1,19))),
        ((5.5,-4.),-57,((57,22,3.75,-25),(39,16,3.55,27),(74,15,3.62,-35),
                         (66,10,3.13,39),(83,8,3.45,-28),(36,5,2.12,26))),
        ((1.2,6.6),68,((81,17,3.84,33),(73,19,3.73,-34),(88,14,3.43,43),
                         (103,13,3.76,-21),(115,6,3.54,39),(89,5,2.73,-24))),
    )
    i = 0
    for center,azimuth,specs in clumps:
        for j,(height,reach,width,twist) in enumerate(specs):
            angle = radians(azimuth+137.5*j+rng.uniform(-7.,7.))
            blade(c,rng,i+1,center,angle,4.35-.64*j,height,reach,width,radians(twist),
                  (0,3,6,1,4,2)[j] if i<6 else (j+2*i)%8)
            i += 1
