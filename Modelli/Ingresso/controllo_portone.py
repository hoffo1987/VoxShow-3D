"""Collaudo geometrico in Blender, in centimetri, prima dell'esportazione."""
from math import cos, sin, radians
from mathutils.bvhtree import BVHTree


def check_swing(frame, leaf, half, hinge, increment=1):
    """I triangoli di un'anta sono testati contro l'intero telaio.
    Per l'anta speculare basta il semispazio libero oltre la mezzeria.
    """
    fv,ff=frame
    lv,lf=leaf
    barrier = BVHTree.FromPolygons(fv,ff)
    # I due raccordi col muro sporgono fino a 23,7 cm oltre il fondo del telaio.
    # Il vano nella muratura misura 208 x 222 cm.
    gap = 2.
    for angle in range(0,91,increment):
        c,s = cos(radians(angle)),sin(radians(angle))
        points = [(x*c-y*s-half,x*s+y*c+hinge,z) for x,y,z in lv]
        gap = min(gap,-2*max(p[0] for p in points))
        if gap<.19:
            raise ValueError(f"{angle}°: fuga fra ante di {gap*10:.3f} mm")
        wall = next((p for p in points if abs(p[0])>104 and 4.55<=p[1]<=24.55),None)
        if wall:
            raise ValueError(f"{angle}°: contatto con la spalla {wall}")
        hits = barrier.overlap(BVHTree.FromPolygons(points,lf))
        if hits:
            f,l=hits[0]
            a,b=fv[ff[f][0]],points[lf[l][0]]
            raise ValueError(f"{angle}°: {len(hits)} intersezioni. Telaio {tuple(a)}, anta {tuple(b)}")
    foot = min(p[2] for p in lv)-.3625
    head = 221.6-max(p[2] for p in lv)
    if foot < .2 or head<.32:
        raise ValueError(f"Gioco alla base {foot} o in testa {head} insufficiente")
    return dict(posizioni=1+90//increment, centro_mm=round(gap*10,3),
                soglia_mm=round(foot*10,3), traverso_mm=round(head*10,3))


def validate_objects(frame, leaf):
    from SM_Portone import HALF,HINGE
    def geometry(obj):
        data = obj.data
        return [v.co*100 for v in data.vertices],[tuple(f.vertices) for f in data.polygons]
    return check_swing(geometry(frame),geometry(leaf),HALF,HINGE)
