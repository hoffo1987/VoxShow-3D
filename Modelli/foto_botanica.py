"""Materiali e set comuni alle tavole botaniche in Blender MCP."""
from math import cos, sin, pi
import bpy
from mathutils import Vector


def finish(mat, surface, folder):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Specular IOR Level'].default_value = .33 if surface.startswith('Gres') else .23
    if not surface.startswith('Gres'):
        bs.inputs['Subsurface Weight'].default_value = .045
        bs.inputs['Subsurface Scale'].default_value = .001
        bs.inputs['Coat Weight'].default_value = .075
        bs.inputs['Coat Roughness'].default_value = .35

    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = (x,y)
        return n

    def tex(kind,y):
        t = node('TexImage',-1150,y)
        t.image = bpy.data.images.load(str(folder/f"T_{surface}_{kind}.png"),check_existing=False)
        if kind!='Tinta':
            t.image.colorspace_settings.name = 'Non-Color'
        return t.outputs[0]
    link(tex('Tinta',290),bs.inputs['Base Color'])
    adjust = node("Math",-630,-44)
    adjust.operation = 'MULTIPLY_ADD'
    adjust.inputs[1].default_value = .55
    adjust.inputs[2].default_value = .48-.55*128/255
    link(tex('Ruvido',-35),adjust.inputs[0])
    link(adjust.outputs[0],bs.inputs['Roughness'])
    # Converti la normale DirectX in spazio tangente Blender invertendo il verde.
    invert = node('VectorMath',-790,-450)
    invert.operation = 'MULTIPLY_ADD'
    invert.inputs[1].default_value = (1,-1,1)
    invert.inputs[2].default_value = (0,1,0)
    link(tex('Rilievo',-402),invert.inputs[0])
    normal = node("NormalMap",-524,-344)
    link(invert.outputs[0],normal.inputs['Color'])
    link(normal.outputs[0],bs.inputs['Normal'])
    nodes.active = next(n for n in nodes if n.type=='TEX_IMAGE' and 'Tinta' in n.image.name)


def point(obj,target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def softbox(scene,name,pos,target,power,size,rgb):
    lamp = bpy.data.lights.new(name,'AREA')
    lamp.shape = 'DISK'
    lamp.size = size
    lamp.energy = power
    lamp.color = rgb
    obj = bpy.data.objects.new(name,lamp)
    scene.collection.objects.link(obj)
    obj.location = pos
    point(obj,target)
    return obj


def stage(scene):
    # Fondale continuo opaco con una leggera grana minerale.
    profile = [(-8,-.002),(1.2,-.002)]
    for i in range(1,33):
        a = i*pi/64
        profile.append((1.2+.65*sin(a),.648-.65*cos(a)))
    profile.append((1.85,8.))
    mesh = bpy.data.meshes.new("Fondale")
    mesh.from_pydata([(x,y,z) for y,z in profile for x in (-12,12)],[],
                    [(i,i+1,i+3,i+2) for i in range(0,2*len(profile)-2,2)])
    for p in mesh.polygons:
        p.use_smooth=True
    obj = bpy.data.objects.new("Fondale",mesh)
    scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("Pietra petrolio")
    mesh.materials.append(mat)
    mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.73
    bs.inputs['Base Color'].default_value=(.016,.031,.035,1)
    noise = mat.node_tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=720.
    noise.location=(-850,-120)
    grain = mat.node_tree.nodes.new('ShaderNodeBump')
    grain.location=(-490,-120)
    grain.inputs['Strength'].default_value=.15
    grain.inputs['Distance'].default_value=.009
    mat.node_tree.links.new(noise.outputs['Fac'],grain.inputs['Height'])
    mat.node_tree.links.new(grain.outputs[0],bs.inputs['Normal'])
    lights = []
    lights.append(softbox(scene,'Finestra',(-1.84,-2.15,3.33),(0,0,.92),265,2.1,(1.,.876,.715)))
    lights.append(softbox(scene,'Rimbalzo',(2.48,-1.7,1.77),(0,0,.9),120,2.45,(.72,.87,1.)))
    lights.append(softbox(scene,'Taglio',(1.37,1.12,2.9),(0,0,1),196,1.45,(1.,.844,.616)))
    lights.append(softbox(scene,'Riflesso',(-1.83,.56,1.75),(0,0,1.1),108,1.4,(.62,.858,1.)))

    return lights
