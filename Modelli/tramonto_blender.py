"""089 · Inventario e totali prima di modellare. Una voce per sessione, fotografie e brief.
Blender MCP anche per varianti, controlli e macro. UE e partita solo a foyer finito, su richiesta.
Eseguire con runpy da Blender MCP. Ogni costruzione apre scene indipendenti.
"""
from pathlib import Path
import json
import runpy
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/089'
OUT.mkdir(exist_ok=True,parents=True)
NAME='SM_Tramonto'
BANK=runpy.run_path(str(HERE/'Ingresso/banco_blender.py'))
CHECK=runpy.run_path(str(HERE/'Ingresso/controllo_banco.py'))


def assemble():
    assert bpy.context.mode=='OBJECT'
    s=bpy.data.scenes.new("089 · Lago")
    bpy.context.window.scene=s
    s.unit_settings.system='METRIC'
    paths=sys.path[:]
    try:
        script=runpy.run_path(str(HERE/'Ingresso'/f'{NAME}.py'))
    finally:
        sys.path[:]=paths
    script['build'].__globals__['Model']=BANK['private_model']()
    parts=[]
    obj=script['build'](NAME,parts)
    for m in obj.data.materials:
        m.name=m.name.replace('083','089')
    bpy.context.view_layer.update()
    s['parts']=json.dumps(parts)
    return s,obj


def key(mat):
    return mat.name.split(' · ')[-1].split('.')[0]


def paint(obj):
    BANK['ensure_maps']()
    palette={
        'MI_Schermo':(.008,.015,.022), 'MI_Parete':(.102,.093,.163),
        'MI_Petrolio':(.021,.10,.121), 'MI_Smalto':(.057,.287,.281),
        'MI_Argilla':(.60,.12,.069), 'MI_Miele':(.94,.288,.067),
        'MI_Ocra':(.99,.55,.108), 'MI_Avorio':(.99,.832,.56)}
    for mat in obj.data.materials:
        k=key(mat)
        if k not in palette:
            BANK['finish'](mat,k)
            for node in mat.node_tree.nodes:
                if node.type=='VECT_MATH' and node.operation=='MULTIPLY' and k=='MI_Ottone':
                    node.inputs[1].default_value=(11.4,11.4,1)
            continue
        tree=mat.node_tree
        n=tree.nodes.new
        link=tree.links.new
        bs=next(v for v in tree.nodes if v.type=='BSDF_PRINCIPLED')
        mat.diffuse_color=(*palette[k],1)
        bs.inputs['Roughness'].default_value=.38
        bs.inputs['Coat Weight'].default_value=.142
        bs.inputs['Coat Roughness'].default_value=.225
        uv=n('ShaderNodeTexCoord')
        stretch=n('ShaderNodeVectorMath')
        stretch.operation='MULTIPLY'
        link(uv.outputs['UV'],stretch.inputs[0])
        f=.24 if k in ('MI_Parete','MI_Petrolio','MI_Ocra') else 1
        stretch.inputs[1].default_value=(f*4,f*142,1)
        noise=n('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=1.98
        noise.inputs['Detail'].default_value=4.5
        noise.inputs['Distortion'].default_value=.18
        link(stretch.outputs[0],noise.inputs[0])
        tint=n('ShaderNodeMixRGB')
        tint.inputs[1].default_value=(*(v*.49 for v in palette[k]),1)
        tint.inputs[2].default_value=(*(v*1.52 for v in palette[k]),1)
        link(noise.outputs[0],tint.inputs[0])
        link(tint.outputs[0],bs.inputs['Base Color'])
        bump=n('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.00014
        bump.inputs['Strength'].default_value=.23
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])


# Posizione e bersaglio in metri, larghezza inquadrata al bersaglio, pixel.
VIEWS={
    '01-tramonto':((0,-4.8,0),(0,0,0),2.139,2220,1200),
    '02-taglio':((-1.7,-2.62,.68),(-.156,0,.01),1.99,1696,1264),
    '03-retro':((.83,3.83,.38),(.053,0,.01),2.12,1920,1144),
    '04-faro':((-.97,-1.15,.42),(-.67,-.032,.085),.509,1240,1480),
    '05-traghetto':((.092,-.69,.06),(-.13,-.035,-.155),.361,1416,1192),
    '06-borgo':((.98,-1.16,.19),(.697,-.035,.059),.566,1384,1304),
    '07-sole':((-.25,-1.02,.04),(0,-.031,.154),.592,1312,1240),
    '08-cornice':((-.07,-.39,.58),(-.322,-.034,.444),.252,1392,1224),
    '09-staffa':((.303,.166,.428),(.119,.012,.369),.148,1464,1144),
    '10-tampone':((.361,.193,-.469),(.213,.006,-.4),.112,1240,1192),
    '11-fondo':((.475,-.968,-1.206),(.005,-.015,-.44),1.13,1800,1024),
    '12-salotto':((1.21,-4.94,1.61),(.329,0,1.12),4.328,1840,1360),
    '13-ordine':((-.165,.295,-.283),(0,.003,-.37),.147,1256,1064)
}


def stage(s,room=False):
    s.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        s.cycles.device='GPU'
    s.cycles.use_denoising=True
    s.cycles.max_bounces=5
    s.cycles.adaptive_threshold=.016
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Very High Contrast'
    s.view_settings.exposure=-1.24
    s.world=bpy.data.worlds.new("089 · Ambiente")
    s.world.color=(.162,.19,.207)

    def link(label,data,location):
        ob=bpy.data.objects.new('089 · '+label,data)
        s.collection.objects.link(ob)
        ob.location=location
        return ob
    mesh=bpy.data.meshes.new("089 · Parete")
    verts=[(-7,0,-6),(7,0,-6),(7,0,6),(-7,0,6)]
    mesh.from_pydata(verts,[],[(0,1,2,3)])
    wall=link('Parete',mesh,(0,.45 if room else .02,0))
    wall['wall']=True
    mat=bpy.data.materials.new('089 · Fondo')
    BANK['finish'](mat,'Sfondo')
    mesh.materials.append(mat)
    if room:
        mesh=bpy.data.meshes.new("089 · Pavimento")
        mesh.from_pydata([(x,z,0) for x,y,z in verts],[],[(0,1,2,3)])
        link('Pavimento',mesh,(0,0,0))
        mat=bpy.data.materials.new('089 · Graniglia')
        BANK['finish'](mat,'MI_Ceramica')
        mesh.materials.append(mat)
    for label,pos,power,w,h,color in (
        ('Sole',(-1.48,-1.46,1.94),185,1.2,1.46,(1,.849,.69)),
        ('Luce destra',(1.83,-.91,.51),97,.61,1.87,(.79,.891,1)),
        ('Riflesso',(-.81,1.63,.93),119,1.65,1.5,(1,.88,.79)),
        ('Controluce',(1.74,1.02,-.48),103,.75,1.69,(.79,.88,1)),
        ('Dal basso',(-.71,-1.82,-1.61),76,1.85,1.13,(1,.89,.73))):
        if room and label in ('Riflesso','Controluce'):
            continue
        data=bpy.data.lights.new(label,'AREA')
        data.shape='RECTANGLE'
        data.energy=power*(1.68 if room else 1)
        data.color=color
        data.size=w
        data.size_y=h
        offset=Vector((0,-.90,1.52) if room else (0,0,0))
        lamp=link(label,data,Vector(pos)+offset)
        BANK['aim'](lamp,offset)
    for label,(pos,target,span,_,_) in VIEWS.items():
        if room!=(label=='12-salotto'):
            continue
        data=bpy.data.cameras.new(label)
        data.lens=36*(Vector(pos)-Vector(target)).length/span
        data.clip_start=.002
        data.sensor_fit='HORIZONTAL'
        cam=link(label,data,pos)
        cam['view']=label
        BANK['aim'](cam,target)
    set_view(s,12 if room else 1)


def set_view(s,index,quick=False):
    label=list(VIEWS)[index-1]
    s.camera=next(ob for ob in s.objects if ob.get('view')==label)
    _,_,_,w,h=VIEWS[label]
    for ob in s.objects:
        if ob.get('wall'):
            ob.hide_render=index in (3,9,10,11,13)
    r=s.render
    r.resolution_x=w
    r.resolution_y=h
    r.resolution_percentage=43 if quick else 100
    r.filepath=str(OUT/(('bozza-' if quick else '')+label+'.png'))
    s.cycles.samples=4 if quick else (18 if index in (1,4,5,6) else 12)


def images(s,indices,quick=False):
    bpy.context.window.scene=s
    for i in indices:
        set_view(s,i,quick)
        bpy.ops.render.render(write_still=True,scene=s.name)
    set_view(s,12 if 12 in indices else 1)


def area(p):
    return abs(sum(x*v-u*y for (x,y),(u,v) in zip(p,p[1:]+p[:1])))*.5


def clipped_area(p,q):
    # Intersezione di due triangoli XZ. Include i casi coplanari con
    # soli lati incidenti, in cui il controllo sui vertici non basta.
    for (x,y),(u,v) in zip(q,q[1:]+q[:1]):
        def dist(t):
            return (t[0]-x)*(v-y)-(t[1]-y)*(u-x)
        out=[]
        for a,b in zip(p,p[1:]+p[:1]):
            l,r=dist(a),dist(b)
            if l>=0:
                out.append(a)
            if l*r<0:
                k=l/(l-r)
                out.append((a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1])))
        p=out
        if not p:
            return 0
    return area(p)


def audit(obj,parts,label):
    import bmesh
    from collections import defaultdict
    mesh=obj.data
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_contiguous for e in bm.edges)
    bm.free()
    assert all(t.area>=1e-12 for t in mesh.loop_triangles)
    ids=[]
    for i,(start,_,_) in enumerate(parts):
        last=parts[i+1][0] if i+1<len(parts) else len(mesh.vertices)
        ids.extend([i]*(last-start))
    stats,rep=CHECK['contacts'](mesh,ids)
    assert not stats['ripiegati'] and not stats['invertiti']
    assert len(rep)==len(parts)
    # L'ordine di visita dei triangoli può cambiare con la triangolazione FBX.
    lookup={r['gruppo']:i for i,r in enumerate(rep)}
    for r in rep:
        r['nome']=parts[r['gruppo']][1]
    first=next(i for i,(_,group,_) in enumerate(parts) if group=='cielo')
    back,front=defaultdict(list),defaultdict(list)
    for t in mesh.loop_triangles:
        i=lookup[ids[t.vertices[0]]]
        if abs(t.normal.y)<.999999:
            continue
        p=[mesh.vertices[v].co*100 for v in t.vertices]
        y=p[0].y
        lo,hi=rep[i]['estremi']
        if abs(y-hi[1])<.0002:
            dest=back
        elif abs(y-lo[1])<.0002:
            dest=front
        else:
            continue
        q=[(v.x,v.z) for v in p]
        if (q[1][0]-q[0][0])*(q[2][1]-q[0][1])>(q[2][0]-q[0][0])*(q[1][1]-q[0][1]):
            q.reverse()
        dest[i].append(q)

    unsupported=[]
    for i,r in enumerate(rep):
        lo,hi=r['estremi']
        if r['gruppo']<first:
            continue
        seat=0
        for j,s in enumerate(rep):
            u,v=s['estremi']
            if min(hi[0],v[0])-max(lo[0],u[0])<.0002 or min(hi[2],v[2])-max(lo[2],u[2])<.0002:
                continue
            if abs(hi[1]-u[1])<.0002:
                overlap=sum(clipped_area(a,b) for a in back[i] for b in front[j])
                if overlap>1e-8:
                    seat+=overlap
                    if j not in r['contatti']:
                        r['contatti'].append(j)
                        s['contatti'].append(i)
            elif j!=i and j in r['contatti'] and min(hi[1],v[1])-max(lo[1],u[1])>.0002:
                raise ValueError(('compenetrazione',r,s))
        r['appoggio_mm2']=round(seat*100,5)
        if seat<.0001:
            unsupported.append((r['gruppo'],r['nome'],seat))
    # Radici solo sulla faccia del muro. Tre componenti separate, ciascuna
    # con due staffe e due feltri. Nessun contatto fra tavole diverse.
    panels=[]
    joints=[-1140+k*712/9+683 for k in range(1,9)]
    clearance=[]
    for c in (-67,0,67):
        pieces=set()
        roots=set()
        for i,r in enumerate(rep):
            lo,hi=r['estremi']
            if not c-31.001<=lo[0]<=hi[0]<=c+31.001:
                continue
            assert -50.001<=lo[2]<=hi[2]<=50.001 and -4.711<=lo[1]<=hi[1]<=2.001
            pieces.add(i)
            if hi[1]>=1.57:
                clearance.extend(max(lo[0]-x-.24,x-.24-hi[0]) for x in joints)
            if hi[1]>=1.9998:
                roots.add(i)
        assert sorted(rep[i]['nome'] for i in roots)==['feltro']*2+['staffa parete']*2
        seen={min(roots)}
        todo=list(seen)
        while todo:
            k=todo.pop()
            others=set(rep[k]['contatti'])-seen
            todo.extend(others)
            seen.update(others)
        panels.append((len(pieces),len(seen),len(roots)))
        if not unsupported:
            assert pieces==seen,sorted(pieces^seen)
    assert sum(x for x,_,_ in panels)==len(parts) and min(clearance)>0
    result=dict(tavole=panels,volumi=len(rep),triangoli=len(mesh.loop_triangles),
                isolati=unsupported,giunto_cm=round(min(clearance),4),
                appoggio_min_mm2=min(r['appoggio_mm2'] for r in rep if 'appoggio_mm2' in r))
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=result,parti=rep),indent=1),encoding='utf8')
    return result

def export(s,obj):
    # Istanza privata dell'esportatore di Blender. I nomi locali del set fotografico
    # vengono tradotti nei nomi di contratto solo sull'FBX, senza rinominare materiali.
    import importlib.util
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.lake089',source.__file__)
    writer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(writer)
    def name_class(raw,kind):
        if kind==b'Material':
            raw=raw.decode().split(' · ')[-1].split('.')[0].encode()
        elif kind in (b'Model',b'Geometry'):
            raw=raw.split(b'.')[0]
        return source.fbx_name_class(raw,kind)
    writer.fbx_name_class=name_class
    class Report:
        def report(self,kind,info):
            if 'ERROR' in kind:
                raise RuntimeError(info)
    assert not any(ob.name.startswith("UCX_") for ob in s.objects)
    bpy.context.view_layer.update()
    status=writer.save_single(Report(),s,bpy.context.evaluated_depsgraph_get(),
           filepath=str(OUT/(NAME+'.fbx')),context_objects=[obj],
           object_types={'MESH'},bake_anim=False,axis_forward='Y',axis_up='Z',
           apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_tspace=False,
           use_mesh_modifiers=True,use_triangles=True,mesh_smooth_type='FACE',add_leaf_bones=False)
    assert 'FINISHED' in status


def verify(s,obj):
    bpy.context.window.scene=s
    parts=json.loads(s['parts'])
    before=audit(obj,parts,'modello')
    assert not before['isolati']
    export(s,obj)
    check=bpy.data.scenes.new("089 · Ritorno FBX")
    bpy.context.window.scene=check
    assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(OUT/(NAME+'.fbx')))
    bpy.context.view_layer.update()
    actual,=check.objects
    assert actual.name.split('.')[0]==NAME and len(actual.data.uv_layers)==1
    slots=[key(m) for m in actual.data.materials]
    assert slots==[key(m) for m in obj.data.materials] and len(slots)==10
    err=CHECK['compare'](obj,actual)
    assert err<.001,err
    after=audit(actual,parts,'ritorno')
    assert not after['isolati'] and after['tavole']==before['tavole']
    report=dict(scarto_mm=err,slot=slots,esito=after,scena=check.name,
                appoggi=[bearings(o,parts) for o in (obj,actual)])
    (OUT/'esportazione.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    uv=runpy.run_path(str(HERE/'controllo_felce.py'))['verify_uv']
    uv.__globals__.update(OUT=OUT,NAME=NAME)
    report['uv']=uv(s.name)
    # I materiali per i render vengono associati solo dopo il confronto.
    for i,mat in enumerate(obj.data.materials):
        actual.data.materials[i]=mat
    hardware([obj,actual],parts)
    stage(check)
    return check,actual,report

def lounge(art,source="087 · Felce e salotto"):
    """Solo una copia delle geometrie dell'allestimento con gli FBX 03–05."""
    s=bpy.data.scenes.new("089 · Sul divano")
    bpy.context.window.scene=s
    def add(obj):
        other=obj.copy()
        other.data=obj.data.copy()
        s.collection.objects.link(other)
        return other
    panel=add(art)
    panel.location=(-.06,.43,1.76)
    furniture={key(o):add(o) for o in bpy.data.scenes[source].objects if o.name.startswith('SM_')}
    assert set(furniture)=={'SM_Salotto','SM_TavoloLettura','SM_Felce'}
    bpy.context.view_layer.update()
    def bounds(ob):
        points=[ob.matrix_world@v.co for v in ob.data.vertices]
        return tuple(map(min,zip(*points))),tuple(map(max,zip(*points)))
    lo,hi=bounds(panel)
    margin=dict(muro_cm=100*(.45-hi[1]),applique_cm=130-22-98)
    for k,obj in furniture.items():
        a,b=bounds(obj)
        margin[k]=round(100*max(max(v-u for u,v in zip(b,lo)),max(v-u for u,v in zip(hi,a))),3)
        assert margin[k]>0
    assert abs(margin['muro_cm'])<.0002
    (OUT/'posa.json').write_text(json.dumps(margin,indent=2),encoding='utf-8')
    stage(s,True)
    return s,margin


def save(s,check,room):
    for scene in (s,check,room):
        set_view(scene,12 if scene==room else 1)
    bpy.data.libraries.write(str(OUT/'Tramonto.blend'),{s,check,room},fake_user=True,compress=True)


def bearings(obj,parts):
    """Ripiano delle staffe in XY e superfici piane di contatto, in cm²."""
    from collections import defaultdict
    ids=[]
    for i,(start,label,_) in enumerate(parts):
        last=parts[i+1][0] if i+1<len(parts) else len(obj.data.vertices)
        ids.extend([(i,label)]*(last-start))
    patches=defaultdict(list)
    for t in obj.data.loop_triangles:
        i,label=ids[t.vertices[0]]
        v=[obj.data.vertices[n].co*100 for n in t.vertices]
        if all(abs(q.y-2)<.0002 for q in v):
            patches['muro',i,label].append(t.area*10000)
        if label.startswith("staffa"):
            for z in (36.5,37.5):
                if all(abs(q.z-z)<.0002 for q in v):
                    points=tuple((round(q.x,4),round(q.y,4)) for q in v)
                    patches[z,i,label].append(points)
    pads={'staffa parete':[],'feltro':[]}
    for (axis,i,name),areas in patches.items():
        if axis=='muro':
            pads[name].append(round(sum(areas),4))
    assert all(len(v)==6 and min(v)>3 for v in pads.values())
    shelves=[]
    for z in (36.5,37.5):
        sides=[[(i,t) for (a,i,n),triangles in patches.items() if a==z and n=='staffa '+side
                for t in triangles] for side in ('parete','tavola')]
        joint=defaultdict(float)
        for i,p in sides[0]:
            for j,q in sides[1]:
                a,b,c=q
                if (b[0]-a[0])*(c[1]-a[1])>(b[1]-a[1])*(c[0]-a[0]):
                    q=q[::-1]
                shared=clipped_area(p,q)
                if shared>.0001:
                    joint[i,j]+=shared
        assert len(joint)==6 and all(abs(v-3.52)<.0004 for v in joint.values()),joint
        shelves.extend(round(a,4) for a in joint.values())
    return dict(muro_cm2=pads,battute_cm2=shelves)

def hardware(objects,parts):
    """Finiture per il set fotografico applicate dopo il confronto tra mesh e FBX."""
    for obj in objects:
        attr=obj.data.attributes.new('Ferramenta','FLOAT','POINT')
        weights=[]
        for i,(start,label,_) in enumerate(parts):
            last=parts[i+1][0] if i+1<len(parts) else len(obj.data.vertices)
            f=1 if label in ('feltro','viti','ordine') else .84 if label.startswith(('staffa','distanziale')) else 0
            weights.extend([f]*(last-start))
        attr.data.foreach_set('value',weights)
    for mat in objects[0].data.materials:
        if key(mat) not in ('MI_Schermo','MI_Ottone'):
            continue
        gold=key(mat)=='MI_Ottone'
        tree=mat.node_tree
        n=tree.nodes.new
        link=tree.links.new
        mix=n('ShaderNodeMixShader')
        attr=n('ShaderNodeAttribute')
        attr.attribute_name='Ferramenta'
        link(attr.outputs['Fac'],mix.inputs[0])
        out=next(t for t in tree.nodes if t.type=='OUTPUT_MATERIAL')
        link(out.inputs[0].links[0].from_socket,mix.inputs[1])
        bs=n('ShaderNodeBsdfPrincipled')
        bs.inputs['Roughness'].default_value=.31 if gold else .88
        bs.inputs['Metallic'].default_value=.92 if gold else 0
        bs.inputs['Sheen Weight'].default_value=0 if gold else .27
        link(bs.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out.inputs[0])
        scale=n('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(365,3700,5300) if gold else (3910,3910,3910)
        link(n('ShaderNodeTexCoord').outputs['Object'],scale.inputs[0])
        noise=n('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=1
        noise.inputs['Detail'].default_value=3.6
        link(scale.outputs[0],noise.inputs[0])
        color=n('ShaderNodeMixRGB')
        color.inputs[1].default_value=(.51,.205,.048,1) if gold else (.002,.001,.001,1)
        color.inputs[2].default_value=(1,.71,.3,1) if gold else (.105,.09,.075,1)
        link(noise.outputs[0],color.inputs[0])
        link(color.outputs[0],bs.inputs['Base Color'])
        bump=n('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.000045 if gold else .00036
        bump.inputs['Strength'].default_value=.23 if gold else .61
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])


def run():
    old=bpy.context.window.scene
    try:
        s,obj=assemble()
        paint(obj)
        stage(s)
        check,model,report=verify(s,obj)
        room,margin=lounge(model)
        save(s,check,room)
        images(check,[i for i in range(1,len(VIEWS)+1) if i!=12])
        images(room,[12])
        return report,margin
    finally:
        bpy.context.window.scene=old
