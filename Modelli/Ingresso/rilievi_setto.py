"""093 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Sedi e risvolti delle insegne sul setto. Centimetri, D = -Y verso la sala.
"""
from insegna import _contour
from SM_Accordo import BRASS, INK, Relief


def locator(a,key,x,z,r,wall,back):
    """Distanziale in tre pezzi, con due colli, spalla e impronta anulare."""
    t=wall+(back-wall)*.29
    q=wall+(back-wall)*.63
    def layer(slot,tag,profile,parent=None,closed=False):
        a.lathe(slot,x,z,[(d,r*radius) for d,radius in profile],32,closed)
        return a.mark(key+'.'+tag,*([parent] if parent else []))
    foot=layer(INK,'wall',[(wall,.91),(wall+.035,1),(t-.058,1),(t,.91),
              (t,.31),(wall+.047,.31),(wall,.38)],closed=True)
    shaft=layer(BRASS,'neck',[(t,.85),(t+.038,.89),(t+.085,.85),(t+.092,.66),
               (t+.145,.57),(q-.041,.57),(q,.62)],foot)
    return layer(INK,'seat',[(q,.63),(q+.046,.68),(back-.125,.68),
                 (back-.088,.88),(back-.035,.94),(back,.85)],shaft)


def surface(outline,holes=()):
    outline=[_contour(p,i>0) for i,p in enumerate([outline,*holes])]
    return lambda b:[[tuple(v+b*n) for v,n in ring] for ring in outline]


def channel(a,key,section,pegs,material,base,top,rim):
    """Fondello, costa in ottone, guarnizione e cappello bombato, senza superfici sovrapposte."""
    h=top-base
    rail=base+h*.14
    lip=base+h*.74
    seal=base+h*.78
    def piece(slot,profile):
        a.pierced(slot,[(d,section(q*rim)) for d,q in profile])
    piece(INK,[(base,.74),(base+.028,.59),(rail-.044,.59),(rail,.68)])
    shoe=a.mark(key+'.back',*pegs)
    piece(BRASS,[(rail,.42),(rail+.035,.17),(rail+.082,.06),(rail+.128,0),
            (lip-.096,0),(lip-.033,.071),(lip,.24)])
    casing=a.mark(key+'.brass',shoe)
    piece(INK,[(lip,.79),(seal,.79)])
    bed=a.mark(key+'.seal',casing)
    piece(material,[(seal,1),(top-.17,1),(top-.091,1.036),(top-.031,1.16),(top,1.41)])
    return a.mark(key+'.face',bed)
