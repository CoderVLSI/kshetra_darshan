"""Photographed silver surrounds, Vasantha shrine and the recorded Nayanmar row."""

import math

from deity_detail import Sculpture
from present_day_sites import anchor, box, material


def silver_arch(name, origin, width, spring, rise, turn=0):
    s=Sculpture()
    silver=s.material("Koneswaram_Repousse_Silver",(.54,.57,.59),.66,.42)
    highlight=s.material("Koneswaram_Repousse_Highlights",(.75,.73,.66),.62,.44)
    shadow=s.material("Koneswaram_Repousse_Grooves",(.25,.27,.28),.47,.57)
    for band in range(3):
        radius=width+band*.053
        path=[(radius*math.cos(a),-.057+band*.012,spring+(rise+band*.052)*math.sin(a))
              for a in (i*math.pi/56 for i in range(57))]
        s.tube(path,.022+band*.003,silver if band!=1 else shadow,11)
        for side in (-1,1):
            s.tube([(side*radius,-.057+band*.012,.032),
                    (side*radius,-.057+band*.012,spring)],.023,silver if band!=1 else shadow,10)
    for i in range(23):
        angle=(i+.5)*math.pi/23
        xx=(width+.139)*math.cos(angle)
        zz=spring+(rise+.126)*math.sin(angle)
        s.rosette((xx,-.075,zz),.047,highlight,shadow,7)
    for side in (-1,1):
        for i in range(9):
            s.rosette((side*(width+.101),-.081,.14+i*(spring-.19)/9),.041,highlight,shadow,7)
    s.rosette((0,-.08,spring+rise+.178),.104,highlight,shadow,10)
    arch=s.finish("OrnamentDetail_"+name,origin)
    arch.rotation_euler.z=turn


def koneswarar_surround(east,y,floor):
    # In the 2005 photograph an outer silver arch frames a smaller arch and
    # a rear metal surround. Their receding positions are modeled in depth.
    for x,w,spring,rise in ((east+.23,1.073,1.81,.65),(east-.74,.846,1.57,.54),(east-2.49,.706,1.49,.45)):
        silver_arch("Koneswarar_Silver_Portal",(x,y,floor+.07),w,spring,rise,math.pi/2)
    ochre=material("Koneswarar_Inner_Alcove_Ochre",(.48,.329,.122),.83)
    black=material("Koneswarar_Altar_Black_Plinth",(.077,.088,.076),.62)
    box("Koneswarar_Inner_Alcove_Back",(.42,y,floor+1.43),(.21,2.78,2.86),ochre,.021)
    box("Koneswarar_Sanctum_Stone_Sill",(east-.04,y,floor+.045),(.38,2.66,.09),black,.018)


def festival_figure(name,origin,scale,standing,accent):
    s=Sculpture()
    bronze=s.material("Vasantha_Figure_Polished_Bronze",(.44,.255,.102),.55,.47)
    gold=s.material("Vasantha_Crown_Gold",(.75,.51,.157),.63,.44)
    red=s.material("Vasantha_Festival_Cloth",accent,0,.73)
    white=s.material("Vasantha_Floral_White",(.83,.77,.55),0,.78)
    yellow=s.material("Vasantha_Floral_Yellow",(.84,.56,.063),0,.78)
    leaf=s.material("Vasantha_Floral_Green",(.10,.261,.093),0,.81)
    center=.67 if standing else .52
    s.ellipsoid((0,.0,center-.31),(.252,.147,.252),red,35,24)
    s.ellipsoid((0,-.025,center),(.142,.095,.235),red,35,24)
    s.ellipsoid((0,-.098,center+.258),(.103,.062,.121),bronze,42,27)
    s.ellipsoid((0,-.154,center+.247),(.020,.027,.040),bronze,21,15)
    for side in (-1,1):
        s.ellipsoid((side*.047,-.147,center+.279),(.020,.009,.008),gold,17,11)
        s.rosette((side*.093,-.129,center+.222),.027,gold,petals=7)
        for fold in range(5):
            x=side*(.025+fold*.033)
            s.tube([(x,-.137,center-.145),(x+side*.046,-.165,center-.322),
                    (x+side*.073,-.110,center-.501)],.008,gold,9)
    for z,w,h in ((.342,.106,.044),(.410,.083,.063),(.491,.051,.056)):
        s.ellipsoid((0,-.081,center+z),(w,w*.70,h),gold,28,19)
    for row in range(3):
        for i in range(33):
            a=math.pi*i/32
            x=(.146+.035*row)*math.cos(a)
            z=center+.159-(.24+.118*row)*math.sin(a)
            s.ellipsoid((x,-.146-.038*row,z),(.017,.026,.019),
                        leaf if (i+row*5)%11==0 else (white if i%8<5 else yellow),13,9)
    s.finish("OrnamentDetail_Vasantha_"+name,origin,scale)


def vasantha_mandapam(floor,stone):
    # TamilNet's dated photograph shows three groups on one raised red altar,
    # silver prabhavali frames and the central recovered processional pair.
    x,y=14.71,17.06
    warm=material("Vasantha_Painted_Ochre",(.49,.314,.104),.83)
    red=material("Vasantha_Red_Altar_Cloth",(.41,.033,.054),.76)
    blue=material("Vasantha_Painted_Indigo",(.088,.286,.432),.75)
    gold=material("Vasantha_Embossed_Ceiling_Gold",(.71,.43,.096),.49,.50)
    pink=material("Vasantha_Painted_Rose",(.47,.091,.208),.76)
    box("Vasantha_Mandapam_Plinth",(x,y,floor+.123),(5.78,2.40,.246),stone,.031)
    box("Vasantha_Back_Wall",(x,y+.86,floor+1.47),(5.58,.24,2.94),warm,.021)
    for side in (-1,1):
        xx=x+side*2.70
        box("Vasantha_Side_Wall",(xx,y+.05,floor+1.36),(.23,1.63,2.72),blue,.015)
        for z,mat in ((.31,gold),(.64,pink),(2.31,pink),(2.63,gold)):
            box("Vasantha_Front_Pilaster_Band",(xx,y-.812,floor+z),(.36,.38,.136),mat,.02)
    for h,depth,mat in ((2.78,2.33,pink),(2.94,2.39,blue),(3.07,2.46,gold)):
        box("Vasantha_Roof_Band",(x,y,floor+h),(5.86,depth,.127),mat,.022)
    box("Vasantha_Festival_Red_Altar",(x,y-.073,floor+.418),(5.02,1.31,.35),red,.042)
    box("Vasantha_Altar_Silver_Edge",(x,y-.746,floor+.312),(5.14,.056,.105),gold,.017)

    for offset,width,spring,rise in ((-1.69,.52,.93,.44),(0,.87,1.14,.51),(1.71,.58,1.01,.44)):
        silver_arch("Vasantha_Festival_Arch",(x+offset,y+.21,floor+.59),width,spring,rise)
    z=floor+.593
    festival_figure("Left_Processional_Image",(x-1.67,y-.045,z),.90,True,(.33,.065,.089))
    festival_figure("Konesar",(x-.37,y+.012,z),1.08,False,(.53,.087,.138))
    festival_figure("Mathumai",(x+.36,y-.035,z),.98,True,(.59,.081,.149))
    festival_figure("Right_Processional_Image",(x+1.69,y-.015,z),1.08,True,(.25,.092,.21))
    anchor("Koneswaram_Vasantha_Anchor",(x,y-.35,floor+1.57))
    anchor("Landing_Koneswaram_Vasantha",(x,13.45,floor))
    anchor("Koneswaram_Vasantha_Light",(x,y-1.3,floor+2.38))


def poet_figure(name,origin,turn):
    s=Sculpture()
    bronze=s.material("Koneswaram_Nayanmar_Patinated_Bronze",(.24,.141,.067),.42,.53)
    highlight=s.material("Koneswaram_Nayanmar_Relief_Highlights",(.39,.249,.092),.48,.55)
    dark=s.material("Koneswaram_Nayanmar_Hair",(.12,.073,.049),.35,.64)
    child=name=="sambandar"
    shaiva_mark=s.material("Koneswaram_Nayanmar_Forehead",(.57,.47,.31),.15,.68)
    s.ellipsoid((0,.017,.10),(.213,.136,.075),bronze,28,18)
    s.ellipsoid((0,-.018,.50),(.121,.082,.22),bronze,36,25)
    s.ellipsoid((0,-.025,.265),(.129,.088,.136),bronze,34,22)
    s.ellipsoid((0,-.051,.741),(.090,.078,.106),bronze,40,27)
    if name!="appar":
        s.ellipsoid((0,-.011,.835),(.096,.072,.063),dark,30,21)
        s.ellipsoid((.019,-.013,.884),(.051,.046,.051),highlight,23,17)
    else:
        s.ellipsoid((0,-.069,.685),(.051,.053,.054),dark,26,16)
    for row in range(3):
        s.tube([(-.048,-.118,.775+.008*row),(0,-.130,.781+.008*row),
                (.048,-.118,.775+.008*row)],.0037,shaiva_mark,8)
    for side in (-1,1):
        s.ellipsoid((side*.086,-.035,.745),(.024,.029,.045),bronze,23,17)
        s.ellipsoid((side*.036,-.121,.751),(.017,.008,.009),dark,17,11)
        s.tube([(side*.053,-.071,.327),(side*.073,-.072,.244),(side*.064,-.091,.145)],.040,bronze,12)
        s.ellipsoid((side*.065,-.102,.148),(.048,.062,.028),bronze,20,14)
    if name=="appar":
        arms=(((-.101,.592),(-.161,.485),(-.034,.574)),((.101,.592),(.161,.485),(.034,.574)))
        s.tube([(.122,-.073,.255),(.193,-.051,.611),(.243,-.045,.957)],.014,highlight,10)
        s.tube([(.236,-.050,.955),(.204,-.084,.982),(.173,-.105,.968)],.019,highlight,10)
    elif name=="manikkavasakar":
        arms=(((-.105,.595),(-.166,.495),(-.203,.647)),((.105,.595),(.170,.456),(.086,.493)))
        for i in range(5):
            s.tube([(.025,-.141,.490+i*.009),(.203,-.141,.480+i*.009)],.010,highlight,8)
    elif child:
        arms=(((-.105,.595),(-.178,.620),(-.178,.763)),((.105,.595),(.180,.502),(.210,.556)))
        s.tube([(-.179,-.143,.75),(-.176,-.147,.822)],.013,highlight,10)
        s.ellipsoid((.210,-.145,.568),(.040,.028,.022),highlight,18,14)
    else:
        arms=(((-.103,.599),(-.226,.518),(-.215,.649)),((.103,.596),(.188,.483),(.141,.408)))
        s.ellipsoid((0,-.103,.845),(.096,.021,.030),highlight,27,17)
    for limb in arms:
        s.tube([(x,-.103,z) for x,z in limb],.034,bronze,14)
        x,z=limb[-1]
        s.ellipsoid((x,-.134,z),(.034,.030,.050),bronze,18,14)
    s.tube([(-.098,-.107,.606),(0,-.133,.524),(.098,-.107,.606)],.008,highlight,10)
    obj=s.finish("OrnamentDetail_Koneswaram_Poet_"+name,origin,.94 if child else 1.22)
    obj.rotation_euler.z=turn


def nayanmar_gallery(floor,stone):
    # The temple account places a long four-saint bay to the left on entering
    # the main door. Spacing uses the modeled corridor rather than a survey.
    x,y=17.96,-.39
    blue=material("Koneswaram_Poet_Gallery_Blue",(.093,.274,.437),.78)
    cream=material("Koneswaram_Poet_Gallery_Cream",(.69,.49,.338),.78)
    rose=material("Koneswaram_Poet_Gallery_Rose",(.54,.117,.207),.82)
    box("Nayanmar_Gallery_Continuous_Plinth",(x,y,floor+.163),(1.74,5.72,.326),stone,.025)
    box("Nayanmar_Gallery_Back_Wall",(x+.69,y,floor+1.24),(.22,5.61,2.48),blue,.025)
    box("Nayanmar_Gallery_Canopy",(x,y,floor+2.45),(1.88,5.86,.18),cream,.029)
    box("Nayanmar_Gallery_Painted_Fascia",(x-.87,y,floor+2.36),(.14,5.94,.19),rose,.021)
    for offset in (-2.71,-1.37,0,1.37,2.71):
        box("Nayanmar_Gallery_Pilaster",(x-.69,y+offset,floor+1.24),(.202,.147,2.24),cream,.025)
    for i,name in enumerate(("sambandar","appar","sundarar","manikkavasakar")):
        yy=y+(i-1.5)*1.35
        box("Nayanmar_Individual_Pedestal",(x-.07,yy,floor+.408),(.86,1.04,.169),stone,.024)
        poet_figure(name,(x-.07,yy,floor+.49),-math.pi/2)
        anchor("Koneswaram_Poet_"+name,(x-.17,yy,floor+1.27))
        anchor("Landing_Koneswaram_Poet_"+name,(x-2.80,yy,floor))
