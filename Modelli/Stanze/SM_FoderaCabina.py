"""Due rivestimenti smontabili per l'anta mobile della sola cabina."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, PANEL_DEPTH, BOTTOM_GAP, door_dimensions, export_static

oak, walnut, brass = "MI_Legno", "MI_Noce", "MI_Ottone"
iron, felt, metal = "MI_Metallo", "MI_Parete", "MI_Alluminio"
front = (90,0,0)


def build(name):
    m = Model()
    w,h = [100*v for v in door_dimensions()[3:]]
    depth = 100*PANEL_DEPTH
    bottom = BOTTOM_GAP*100
    # Entrambe le facce terminano all'interno dei listelli dell'anta.
    # Fra la fodera e la piastra della maniglia rimane legno a vista.
    for s in (-1,1):
        plane = -depth if s < 0 else 0
        def piece(mat,x,z,y,width,height,thickness,r,b):
            m.box(mat,(x,plane+s*y,z+bottom),(width,height,thickness),r,b,3,front)
        def stud(x,z,y):
            def pin(mat,d,r,h,n):
                m.rod(mat,(x,plane+s*(y+d),z+bottom),
                      (x,plane+s*(y+d+h),z+bottom),r,n)
            pin(iron,0,.68,.19,16)
            pin(metal,.154,.47,.064,14)
            pin(walnut,.18,.21,.091,6)
        center = w*.5-5
        width = w-26
        for z,height in ((66,76),(h/2+50,h-126)):
            piece(iron,center,z,.205,width,height,.53,5,.176)
            piece(brass,center,z,.465,width-1.42,height-1.42,.24,4.52,.083)
            piece(walnut,center,z,.606,width-2.53,height-2.53,.39,3.98,.14)
            piece(felt,center,z,.786,width-5.67,height-5.67,.66,3.36,.261)
            # Doppio cordoncino verticale decentrato verso il montante fisso.
            for k in (-1,1):
                piece(walnut,center-width*.32+k*1.52,z,1.103,.94,height-9,.31,.4,.14)
            # Traverse imbottite, separate dal risvolto in passamaneria.
            for k in (-1,0,1):
                piece(felt,center+width*.079,z+(height-13)*k/3,1.38,
                      width*.58,(height-13)/3-1.11,1.04,3.6,.491)
                piece(iron,center+width*.079,z+(height-13)*(k+.5)/3,1.151,
                      width*.49,.29,.12,.13,.046)
            piece(brass,center-width*.32,z,1.209,.36,height-12,.22,.17,.086)
            for dx in (-1,1):
                for dz in (-1,1):
                    stud(center+dx*(width/2-5.64),z+dz*(height/2-5.64),1.08)
        piece(iron,w/2,14,.195,w-13.84,16.91,.54,1.41,.2)
        piece(metal,w/2,14,.466,w-15,15.72,.34,.92,.136)
        for k in (-1,0,1):
            piece(iron,w/2,14+k*2.7,.645,w-25,.94,.18,.42,.072)
        for x in (11,w-11):
            for z in (9.21,18.79):
                stud(x,z,.57)
        # Risvolto diviso in due per lasciare libero il cilindro.
        for z,height in ((56,55),(165,93)):
            piece(oak,w-10,z,.26,6.52,height,.576,1.11,.2)
            piece(walnut,w-10,z,.54,2.4,height-1.51,.25,.68,.08)
            piece(brass,w-10,z,.687,.56,height-3.41,.117,.23,.041)
    m.collision((w/2,-depth/2,110),(75,1,190))
    return m.finish(name,26000)


if __name__ == "__main__":
    export_static(__file__,build)
