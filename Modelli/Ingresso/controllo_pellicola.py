"""095 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
"""
from pathlib import Path
import runpy
import json
from math import cos,sin,pi,tau
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/095'
QA=runpy.run_path(str(HERE/'controllo_setto.py'))
CUP=runpy.run_path(str(HERE/'controllo_caffe.py'))


def openings(mesh,spans):
    """Verificare il passaggio attraverso il nastro anche dove la flangia lo copre."""
    start=0
    for name,end,_ in spans:
        if name=='film':
            break
        start=end
    vertices=[v.co*100 for v in mesh.vertices]
    faces=[tuple(t.vertices) for t in mesh.loop_triangles]
    reel=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    tape=BVHTree.FromPolygons(vertices,[t for t in faces if start<=t[0]<end],all_triangles=True)
    def free(bvh,x,z):
        return bvh.ray_cast((x,-10,z),(0,1,0),20)[0] is None
    exposed=0
    for i in range(-25,28):
        x=1.47+1.1875*(i+.5)
        z=-54.96+2.42*cos((x-3.1)*pi/65)**2
        for sign in (-1,1):
            v=z+sign*2.99
            assert not free(tape,x,v+.57)
            for u in (-.17,0,.17):
                for w in (-.21,0,.21):
                    assert free(tape,x+u,v+w),(x+u,v+w)
            exposed+=free(reel,x,v)
    for i in range(5):
        a=pi/2+tau*i/5
        x,z=-33+34*cos(a),34*sin(a)
        assert free(reel,x,z)
        for k in range(72):
            t=tau*k/72
            assert free(reel,x+14.5*cos(t),z+14.5*sin(t))
            assert not free(reel,x+15.2*cos(t),z+15.2*sin(t))
    assert free(reel,-33,0) and free(reel,-33,8.35)
    assert not free(reel,-33,9.3)
    return exposed


def audit(obj,spans,label):
    result=QA['inspect'](obj,spans,label,OUT,.571,.19/.571,169,166)
    def applied(key,parent):
        return (parent in ('ivory','hub.step','hub.recess','film')
                or parent.startswith(('frame.','ray.','hub.bolt.')))
    margins=CUP['check_outline'](obj.data,spans,label,applied,OUT)
    result['riporti']=len(margins)
    result['margine_riporti_mm']=min(margins.values())
    result['sporgenze']=[key for key,v in margins.items() if v<=0]
    result['finestre']=5
    result['perforazioni']=106
    result['perforazioni_visibili']=openings(obj.data,spans)
    start=0
    for key,end,_ in spans:
        if key=='arrow.brass':
            tip=max((p.co.x,p.co.z) for p in list(obj.data.vertices)[start:end])
            assert abs(tip[0]-.92)<.00001 and abs(tip[1])<.00001,tip
            break
        start=end
    else:
        raise AssertionError('Freccia mancante')
    path=OUT/(label+'.json')
    data=json.loads(path.read_text(encoding="utf-8"))
    data['riepilogo']=result
    path.write_text(json.dumps(data,indent=1),encoding='utf-8')
    return result


def verify(stats):
    QA['verify'](stats)
    assert stats['sporgenza_cm']<=4
    assert stats['attacchi']==11 and stats['perforazioni_visibili']>=56
    assert not stats['sporgenze'],stats['sporgenze']


def roundtrip(scene):
    return QA['roundtrip'](scene,'SM_Pellicola',OUT,audit,verify)
