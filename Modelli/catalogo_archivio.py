"""Indici e gabbia tipografica dell'archivio. Coordinate dei riquadri in pixel."""

CLOTH=('MI_TelaLaguna','MI_TelaMattone','MI_TelaMiele','MI_TelaBlu','MI_TelaLino','MI_TelaPino')
TINTS=((.016,.134,.139),(.409,.077,.034),(.661,.325,.061),(.03,.055,.092),
       (.693,.531,.346),(.052,.13,.087))
COVERS=('#225e5d','#ab4832','#cf8939','#20374a','#dac399','#36534b')
FILES=('Provini','Interpreti','Direzione','Adattamenti','Dialoghi',
       'Sala uno','Sala due','Esterni','Richiami','Consegne')
BOOKS=(
    ('DIZIONE',1),('LA VOCE',3),('IL RITMO',4),('TEATRO',0),
    ('IL RESPIRO',2),('FONETICA',5),('LETTURE',1),('ACUSTICA',3),('LA SCENA',4),
    ('REGIA',0),('DIALOGHI',4),('IL SUONO',1),('IL GESTO',3),('MICROFONI',2),
    ('MONTAGGIO',5),('LE VOCI',0),('IL TRAGHETTO',1),('APPUNTI',4))
TAPES=('PORTO','IL MOLO','LA SIRENA','VOCI','LA ROTTA','VENTO','I PASSI','RESPIRO','REPLICHE','FINALE')
CASES=('COPIONI','PROVINI','APPUNTI','CONTRATTI')
SERIES=('COPIONI','NASTRI','PROVINI','ORIGINALI')
SIZE=4096


def layout():
    # Otto pixel di guardia per lato. Le lastre si leggono da in alto a sinistra.
    table={}
    def add(key,x,y,w,h):
        table[key]=(x+8,y+8,w-16,h-16)
    for i in range(2):
        add('art'+str(i),i*1512,0,1512,1512)
    for i in range(10):
        add('file'+str(i),3024+(i%3)*352,(i//3)*748,352,748)
    for i in range(18):
        add('book'+str(i),(i%18)*168,1512,168,1432)
    for i in range(10):
        add('tape'+str(i),i*188,2992,188,1104)
    for i in range(4):
        add('case'+str(i),1880,2992+270*i,792,270)
        add('index'+str(i),2672,2992+156*i,716,156)
    for i in range(2):
        add('door'+str(i),3388,2992+252*i,708,252)
    for i in range(3):
        add('roll'+str(i),3388,3500+166*i,708,166)
    add('badge',2672,3624,716,198)
    add('service',2672,3830,716,266)
    return table


ATLAS=layout()
