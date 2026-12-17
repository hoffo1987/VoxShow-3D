"""Dal varco della platea al parapetto in cabina. Quote riferite al centro della cabina."""
from pathlib import Path
import sys
import math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

black, iron, silver, brass = "MI_Tela","MI_Metallo","MI_Alluminio","MI_Ottone"
cloth, felt, oak, walnut, light = "MI_Petrolio","MI_Parete","MI_Legno","MI_Noce","MI_Opale"
front, side = (90,0,0),(90,0,90)


def build(name):
    m = Model()
    # Coordinate della pianta. Y di Blender corre dalla cima ai piedi.
    def part(mat,x,y,z,w,d,h,r=0,b=0,rot=(0,0,0)):
        m.box(mat,(x,-y,z),(w,d,h),r,b,3,rot)

    def wall(mat,x,y,z,w,h,d,r=0,b=0):
        part(mat,x,y,z,w,h,d,r,b,side)

    # La parete alta a destra della salita continua dal vano inferiore
    # fino al controsoffitto. Giunti neri fra i pannelli in panno.
    wall(black,299.45,0,-24,699,665,1)
    for i in range(10):
        y = 69.8*(i-4.5)
        for z,h in ((-244,229.3),(-7,241.5),(203,174.9)):
            wall(felt if (i%4 in (0,3)) else cloth,298.2,y,z,69.14,h,1.8,.85,.31)
        if i not in (0,9):
            wall(iron,297.09,y+34.89,-29,.83,623,.55)
    for z in (-128.4,114.6,293):
        wall(iron,296.95,0,z,698,2.4,1.12)
        wall(brass,296.29,0,z,697,.39,.39)
    # Listelli dietro le quattro lame di luce. Il paralume lascia liberi
    # la presa sul corrimano e gli imbocchi ai due pianerottoli.
    for i,y in enumerate((-209.4,-69.8,69.8,209.4)):
        z=.75*y+25
        wall(iron,295.8,y,z,25,196,1.21,.56,.27)
        for k in (-3,-2,2,3):
            wall(oak,294.5,y+3.38*k,z,2.18,194,2.22,.72,.44)
        wall(silver,293.64,y,z,7.4,187,3.98,2.2,.51)
        wall(black,291.5,y,z,6.53,185,1.2,2.1,.38)
        wall(light,290.81,y,z,3.24,173,1.23,1.5,.57)
        for s in (-1,1):
            wall(brass,290.91,y+s*2.74,z,.45,173,.61,.17,.08)
            for h in range(-3,4):
                wall(iron,290.06,y+s*2.01,z+h*23.58,2.14,.54,.73,.23)
        # Due alette piegate ai lati della lama restringono il ventaglio.
        for s in (-1,1):
            part(walnut,294.33,y+s*14.15,z,4.76,1.79,188,.67,.23,(0,0,s*21))
            wall(silver,292.11,y+s*15.05,z,.46,181,.52,.2,.08)
        for s in (-1,1):
            wall(brass,290.73,y,z+s*89.2,6.63,4.52,1.51,.94,.37)
            m.rod(iron,(289.96,-y,z+s*89.2),(289.7,-y,z+s*89.2),.62,10)
    # Parete bassa estesa in parapetto. La faccia superiore corre a 104 cm.
    for i in range(8):
        y=-208+56*i
        wall(cloth,155.43,y,-128,55.44,451,1.95,.81,.3)
        wall(walnut,140.42,y,51,55.65,97.3,1.69,.75,.32)
        for s in range(-2,3):
            wall(oak,139.14,y+10.2*s,50,8.4,93,1.5,.66,.29)
    # Fianchi rastremati che si esauriscono nel parapetto, con scuretto
    # dietro ai listelli. La fascia libera segue la linea delle mani.
    for i in range(65):
        y = -223+6.85*i
        z = .75*y-180
        low,high = z+112.6,min(90,z+227+12*math.cos(i*math.pi/8))
        if high-low > 7:
            depth = 1.65+.74*(1+math.cos(i*math.pi/4))
            wall(walnut if i%4==0 else oak,156.24+depth*.5,y,(low+high)*.5,
                 4.12,high-low,depth,.73,.22)
            wall(iron,157.35,y,low-1.42,4.16,2.21,2.08,.46)
    for h,mat,r in ((104.3,iron,1.36),(106.45,brass,.55),(39,iron,.89)):
        m.rod(mat,(156.97,229,-351.75+h),(156.97,-217,-17.25+h),r,12)
    # Lance di feltro fra corrimano e battiscopa sul lato alto.
    for j in range(6):
        y = -174.5+69.8*j
        z = .75*y-180
        for k in (-1,0,1):
            pos = y+k*8.46
            wall(black,296.5,pos,z+151+k*6.345,7.58,95,2,.81,.19)
            wall(oak if k==0 else felt,295.29,pos,z+151+k*6.345,6.51,93,1.41,.63,.24)
    for x in (138.43,156.85):
        wall(iron,x,0,95,479,7,1.18,.54,.23)
        wall(light,x+(-.65 if x<140 else .65),0,94.3,475,.94,.56)
    part(walnut,148,0,101.2,22,483,5.6,3.2,1.56)
    part(brass,148,0,98.61,21,481,.78,2,.22)
    for y in (-235,235):
        wall(iron,148,y,50.4,10,101,17,1.83,.58)
    part(iron,225,-245,50,150,10,100,2,.5)
    part(walnut,227,-245,101.46,146,14,5,2,.75)
    for i in range(13):
        part(oak,158+i*11,-250.66,49,9.3,94,1.73,.63,.3,front)

    # Soglia e stipiti. Lo stipite destro resta dentro lo spessore
    # della parete, fuori dal passaggio utile di 112 cm.
    for s in (-1,1):
        y=-296+s*58.2
        part(iron,144.1,y,-232,31,5.3,256,1,.4)
        wall(silver,128.36,y,-232,5.25,255,.82)
        wall(brass,127.89,y,-232,1.09,245,.47)
    part(iron,143,-296,-103.7,30,122,5,1.28,.6)
    part(silver,144,-296,-359.71,30,110,.48)
    for i in range(-3,4):
        part(black,144+3.84*i,-296,-359.43,1.37,109,.18)
    # Cartelli sui due sbarchi, con fregio asimmetrico e freccia in ottone.
    for end,z in ((-1,-204),(1,159)):
        y=345*end
        for k in range(-9,10):
            # Doghe verticali dietro le indicazioni sui due pianerottoli.
            part(walnut if k%4 else oak,226+7.13*k,348.55*end,z-2,
                 5.19,2.44,201.5,.86,.27)
        for h in (-102,99):
            part(iron,226,347.53*end,z+h,137.46,4.14,3.1,.71,.24)
            part(brass,226,345.12*end,z+h,134,.86,.73,.32,.11)
        part(iron,226,y,z,124,59,5.4,5,1.05,front)
        part(brass,226,y-2.65*end,z,121,56,1.84,4.36,.74,front)
        part(cloth,226,y-3.52*end,z,119,54,1.53,4,.63,front)
        part(light,226,y-4.5*end,z+21.4,85,1.07,.59,.48,.21,front)
        x=181
        part(brass,x,y-4.36*end,z,15.2,1.72,.87,.61,.27,front)
        for s in (-1,1):
            m.rod(brass,(x-7.5,-y+4.4*end,z),(x-.8,-y+4.4*end,z+6.6*s),1.02,12)
        for x in (171,281):
            for h in (-20,20):
                m.rod(silver,(x,-y+4.26*end,z+h),(x,-y+4.69*end,z+h),.75,10)
    # Cielo sul pianerottolo basso, con ottica arretrata e griglia di ritorno.
    part(iron,225,-296,-12.1,142,107,4,1.7,.45)
    part(felt,225,-295,-14.1,139,103,1.1,1.4,.4)
    for x in (184,265):
        m.collar(silver,(x,294,-15),(0,0,1),10,8.3,2.61,32)
        m.rod(light,(x,294,-14),(x,294,-15.58),8.35,32)
    for i in range(-8,9):
        part(black,225,-295+2.2*i,-14.73,34,1.36,.52,.62,.22)
    # Rinvio ottico sul lato interno del parapetto. La finestra è in asse
    # con l'obiettivo della macchina e la colonna scende alla lanterna in sala.
    part(iron,118,0,4,36,61,8,4,1.31)
    part(black,119,0,59,32,49,114,4,1.68)
    for s in (-1,1):
        part(walnut,120,s*24.4,61,30,3.54,107,1.67,.66)
        for i in range(-2,3):
            part(silver,120+4.8*i,s*26.1,61,1.06,1.16,101,.44,.28)
    wall(iron,119,0,139,56,55,33,7,2)
    wall(silver,102,0,139,48,47,3.7,5.5,1.37)
    for x,r,inside,mat in ((100,21.3,18.3,iron),(98.4,19.5,17.1,brass),
                            (97.5,18.62,16.3,black)):
        m.collar(mat,(x,0,139),(1,0,0),r,inside,2.4,64)
    m.rod("MI_Smalto",(97.8,0,139),(100.5,0,139),16.7,64)
    # Paraluce multistrato e serraggio del rinvio a specchio.
    for i in range(4):
        x=96.73-i*.84
        m.collar(black,(x,0,139),(1,0,0),17.81-i*.22,16.05-i*.22,1.09,56)
    for i in range(8):
        a=i*math.pi/4
        y,z=20.04*math.cos(a),139+20.04*math.sin(a)
        m.rod(silver,(99.43,y,z),(98.47,y,z),.89,12)
        m.rod(black,(98.57,y,z),(98.37,y,z),.44,6)
    for s in (-1,1):
        part(silver,119,27.87*s,139,24,31,1.4,2,.52,front)
        for j in range(-3,4):
            part(black,119,28.6*s,139+3*j,18,1.57,.82,.6,.23,front)
    m.collision((298,0,-12),(3,695,601))
    return m.finish(name, 99000)


if __name__ == "__main__":
    export_static(__file__,build)
