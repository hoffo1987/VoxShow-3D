"""Lastra per il primo piano Cycles. Una sola geometria condivisa fra i 64 campi."""
import math
import bpy


def perforated(root,pieces,wall):
    for ob in pieces:
        if ob.name.startswith('Gesso · campo'):
            ob.hide_render=True
            ob.hide_set(True)
    mat=wall.copy()
    mat.name='Gesso · grana della pittura'
    nodes=mat.node_tree.nodes
    surface=nodes['Principled BSDF']
    surface.inputs['Base Color'].default_value=(.273,.287,.296,1.)
    surface.inputs['Roughness'].default_value=.84
    nodes.get('Noise Texture').inputs['Scale'].default_value=2727
    nodes.get('Bump').inputs['Strength'].default_value=.31
    nodes.get('Bump').inputs['Distance'].default_value=.000124
    inside=mat.copy()
    inside.name='Gesso · interno tagliato'
    inside.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.129,.134,.14,1.)
    mesh=bpy.data.meshes.new('Modulo forato 8/18 R')
    verts=[]
    faces=[]
    # Ogni cella termina su un quadrato. Gli indici lungo il bordo sono condivisi.
    border={}
    sides=16
    rays=[]
    for i in range(sides):
        t=i*math.tau/sides
        c,s=math.cos(t),math.sin(t)
        rays.append((c,s,c/max(abs(c),abs(s)),s/max(abs(c),abs(s))))
    for row in range(58):
        for col in range(58):
            x=(col-28.5)*.018
            y=(row-28.5)*.018
            outer=[]
            for c,s,dx,dy in rays:
                ax=round(x+dx*.009 if abs(dx)<.999 or round(col+dx) not in (-1,58) else .5385*dx,8)
                ay=round(y+dy*.009 if abs(dy)<.999 or round(row+dy) not in (-1,58) else .5385*dy,8)
                if (ax,ay) not in border:
                    border[ax,ay]=len(verts)
                    verts.append((ax,ay,0.))
                outer.append(border[ax,ay])
            for radius,z in ((.00422,0.),(.004,.00025),(.004,.0125)):
                n=len(verts)
                verts.extend((x+radius*c,y+radius*s,z) for c,s,dx,dy in rays)
                inner=range(n,n+sides)
                for k in range(sides):
                    faces.append((outer[k],outer[k-1],inner[k-1],inner[k]))
                outer=inner
    # Risvolti sulle quattro coste dei giunti.
    for sign in (-1,1):
        for axis in (0,1):
            order=sorted(((p[1-axis],j) for p,j in border.items() if p[axis]==.5385*sign),
                         reverse=(sign==-1)^(axis==1))
            for (_,a),(_,b) in zip(order,order[1:]):
                n=len(verts)
                verts.extend([(*verts[q][:2],.0125) for q in (a,b)])
                faces.append((a,b,n+1,n))
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    mesh.materials.append(inside)
    for f in mesh.polygons:
        if f.index<58*58*3*sides and (f.index//sides)%3==2:
            f.material_index=1
            f.use_smooth=True
    mesh.update()
    assert not mesh.validate()
    for i in range(8):
        for j in range(8):
            panel=bpy.data.objects.new(f'Lastra {i+1} · {j+1}',mesh)
            bpy.context.scene.collection.objects.link(panel)
            panel.parent=root
            panel.location=((i-3.5)*1.08,(j-3.5)*1.08+.60,3.165)
    print('Fori passanti',58*58*64,flush=True)
