"""Koneswaram's paired sanctuary and documented outer-wall sequence."""

import math

from common_geometry import create_deepam
from deity_detail import Sculpture
from koneswaram_bronzes import koneswarar_surround
from present_day_sites import anchor, box, linga, material


def relief_study(key, origin, turn):
    s=Sculpture()
    skin=s.material("Koneswaram_Stucco_Saffron",(.69,.315,.142),0,.72)
    gold=s.material("Koneswaram_Stucco_Gold",(.77,.42,.083),.23,.64)
    rose=s.material("Koneswaram_Stucco_Rose",(.61,.065,.156),0,.74)
    blue=s.material("Koneswaram_Stucco_Blue",(.115,.27,.50),0,.74)
    green=s.material("Koneswaram_Stucco_Green",(.13,.31,.18),0,.78)
    stone=s.material("Koneswaram_Stucco_Flame_Column",(.205,.163,.28),0,.8)
    dark=s.material("Koneswaram_Stucco_Detail",(.09,.047,.028),0,.82)

    def arm(points):
        s.tube([(x,-.14,z) for x,z in points],.045,skin,12)
        x,z=points[-1]
        s.ellipsoid((x,-.147,z),(.039,.039,.055),skin,16,11)
        s.ellipsoid((points[0][0],-.14,points[0][1]),(.054,.048,.052),gold,16,11)

    def head(x,z,size=1):
        s.ellipsoid((x,-.12,z),(.106*size,.079*size,.119*size),skin,24,18)
        s.ellipsoid((x,-.167,z+.101*size),(.104*size,.065*size,.051*size),gold,24,18)
        s.ellipsoid((x,-.137,z+.164*size),(.071*size,.055*size,.071*size),gold,22,15)
        for side in (-1,1):
            s.ellipsoid((x+side*.044*size,-.194,z+.015*size),(.021*size,.009,.009*size),dark,13,9)

    def mace(x,z):
        s.tube([(x,-.16,z-.29),(x,-.16,z+.08)],.016,gold,10)
        s.ellipsoid((x,-.16,z+.087),(.057,.039,.070),gold,18,12)

    s.ellipsoid((0,.025,.105),(.41,.16,.095),rose,27,16)
    if key=="lingodbhava":
        s.ellipsoid((0,.039,.795),(.355,.149,.667),stone,36,28)
        for side in (-1,1):
            for i in range(9):
                z=.25+i*.126
                w=.324*math.sqrt(max(.19,1-((z-.79)/.68)**2))
                s.tube([(side*w,-.072,z),(side*(w+.052),-.069,z+.057),
                        (side*(w+.012),-.068,z+.104)],.018,rose,9)
        s.ellipsoid((0,-.11,.801),(.154,.096,.282),skin,28,19)
        head(0,1.132,.80)
        for side in (-1,1):
            arm([(side*.112,.962),(side*.212,.896),(side*.216,1.058)])
            arm([(side*.112,.895),(side*.191,.719),(side*.103,.683)])
        s.ellipsoid((0,-.16,.663),(.143,.086,.101),blue,26,17)
    elif key=="dakshinamurti":
        for branch in (-1,0,1):
            s.tube([(0,.107,.31),(branch*.10,.107,1.02),(branch*.30,.08,1.32)],.045,gold,11)
        for i in range(15):
            a=math.pi*i/14
            s.ellipsoid((.405*math.cos(a),.075,1.15+.28*math.sin(a)),(.107,.057,.093),green,19,12)
        s.ellipsoid((0,-.10,.732),(.172,.105,.230),skin,30,20)
        s.ellipsoid((-.137,-.12,.46),(.230,.105,.094),rose,28,18)
        s.tube([(.029,-.12,.495),(.240,-.146,.398),(.232,-.157,.245)],.068,rose,13)
        head(0,1.018)
        arm([(-.129,.874),(-.276,.765),(-.224,.883)])
        arm([(.129,.874),(.246,.749),(.223,.594)])
        for side in (-1,1):
            s.ellipsoid((side*.348,-.08,.272),(.090,.064,.132),skin,18,12)
            s.ellipsoid((side*.349,-.107,.427),(.047,.039,.064),gold,18,12)
    elif key=="narthana_vinayagar":
        s.ellipsoid((0,-.11,.717),(.228,.159,.231),skin,35,24)
        s.ellipsoid((0,-.084,1.083),(.166,.143,.151),skin,29,19)
        s.ellipsoid((0,-.112,1.243),(.104,.077,.084),gold,24,17)
        s.tube([(0,-.205,1.052),(0,-.247,.941),(.094,-.242,.879),(.171,-.188,.926)],.041,skin,13)
        for side in (-1,1):
            s.ellipsoid((side*.159,-.085,1.078),(.101,.042,.129),skin,23,16)
            s.tube([(side*.063,-.193,1.029),(side*.089,-.220,.967)],.016,gold,10)
            arm([(side*.148,.884),(side*.315,.959),(side*.355,1.098)])
            arm([(side*.144,.829),(side*.291,.684),(side*.393,.764)])
        s.tube([(-.079,-.13,.571),(-.233,-.16,.386),(-.148,-.176,.188)],.069,rose,14)
        s.tube([(.071,-.13,.575),(.244,-.159,.598),(.318,-.189,.439)],.069,rose,14)
    else:
        # Brahma's three visible heads and Durga's disc and conch distinguish
        # these wall niches. The nearby photographs establish the painted
        # architecture rather than the fine details of these installed forms.
        brahma=key=="brahma"
        s.ellipsoid((0,-.10,.806),(.165,.102,.253),skin,28,19)
        s.ellipsoid((0,-.102,.455),(.178,.111,.244),rose if brahma else blue,30,20)
        if brahma:
            head(-.125,1.078,.75)
            head(.125,1.078,.75)
        head(0,1.127)
        for side in (-1,1):
            arm([(side*.112,.960),(side*.258,.903),(side*.290,1.047)])
            arm([(side*.112,.900),(side*.246,.762),(side*.225,.645)])
            s.tube([(side*.069,-.12,.597),(side*.107,-.14,.348),(side*.104,-.16,.180)],.058,skin,12)
        if brahma:
            mace(-.29,1.06)
            s.ellipsoid((.235,-.170,.646),(.059,.045,.070),gold,18,12)
        else:
            s.rosette((-.29,-.165,1.113),.074,gold,dark,10)
            s.ellipsoid((.293,-.157,1.103),(.040,.038,.071),gold,20,14)
            s.tube([(.271,-.172,1.049),(.315,-.168,1.115)],.014,skin,8)
    s.tube([(-.122,-.155,.943),(0,-.214,.814),(.122,-.155,.943)],.010,gold,12)
    obj=s.finish("OrnamentDetail_Koneswaram_"+key,origin)
    obj.rotation_euler.z=turn


def mathumai_festival_study(origin):
    # The temple's August 2015 chariot album shows the portable, adorned form.
    s=Sculpture()
    gold=s.material("Mathumai_Festival_Gold",(.75,.43,.097),.60,.48)
    maroon=s.material("Mathumai_Festival_Brocade",(.26,.053,.075),.10,.74)
    yellow=s.material("Mathumai_Festival_Yellow",(.77,.51,.041),0,.72)
    white=s.material("Mathumai_Festival_Jasmine",(.79,.74,.57),0,.79)
    green=s.material("Mathumai_Festival_Green_Ornaments",(.045,.29,.14),.32,.56)
    red=s.material("Mathumai_Festival_Red_Ornaments",(.52,.031,.099),.25,.56)
    s.ellipsoid((0,-.016,.335),(.255,.142,.308),maroon,35,24)
    s.ellipsoid((0,-.027,.688),(.191,.104,.195),maroon,35,24)
    s.ellipsoid((0,-.097,.876),(.088,.063,.111),gold,44,28)
    s.ellipsoid((0,-.151,.866),(.018,.024,.035),gold,23,15)
    s.ellipsoid((0,-.165,.910),(.013,.007,.025),red,20,14)
    for side in (-1,1):
        s.ellipsoid((side*.039,-.150,.898),(.018,.012,.010),gold,18,12)
        s.rosette((side*.085,-.142,.837),.029,gold,red,8)
        for fold in range(5):
            w=.156+fold*.025
            s.tube([(side*(w*.8),-.09,.76),(side*w,-.149,.56),
                    (side*(w+.026),-.141,.331),(side*(w+.068),-.111,.095)],.018,yellow,12)
    s.ellipsoid((0,-.078,1.024),(.110,.087,.085),gold,33,22)
    s.ellipsoid((0,-.077,1.118),(.087,.063,.067),gold,28,21)
    for i in range(18):
        x=(i-8.5)*.011
        s.ellipsoid((x,-.143,.993+.029*(1-(x/.103)**2)),(.024,.021,.019),white,14,9)
    for row in range(3):
        points=[]
        for i in range(49):
            a=math.pi*i/48
            r=.250+row*.054
            points.append((r*math.cos(a),.022+row*.013,.835+(r+.071)*math.sin(a)))
            if row==1 and i%3==0:
                s.ellipsoid((r*math.cos(a),-.006,.835+(r+.071)*math.sin(a)),(.017,.021,.022),
                            (red,green,yellow)[(i//3)%3],15,11)
        s.tube(points,.018 if row!=1 else .012,gold,11)
    for ring in range(3):
        for i in range(37):
            a=math.pi*i/36
            s.ellipsoid(((.136+ring*.034)*math.cos(a),-.175-ring*.014,
                         .813-(.23+ring*.105)*math.sin(a)),(.018,.022,.021),
                        yellow if ring==2 else white,12,8)
    s.finish("OrnamentDetail_Mathumai_2015_Festival_Study",origin,1.08)


def sanctuary(floor,rock,gold,flame):
    cream=material("Koneswaram_Sanctuary_Pale_Pink",(.76,.459,.421))
    blue=material("Koneswaram_Sanctuary_Painted_Blue",(.082,.243,.404))
    teal=material("Koneswaram_Sanctuary_Painted_Teal",(.049,.333,.295))
    pink=material("Koneswaram_Sanctuary_Coral",(.63,.15,.216))
    purple=material("Koneswaram_Sanctuary_Purple_Frieze",(.386,.159,.344))
    yellow=material("Koneswaram_Sanctuary_Yellow_Trim",(.76,.481,.127))
    paint=[blue,purple,teal,cream,pink,yellow]
    west,east,south,north=-7.6,4.62,4.68,14.30
    amman=-2.24
    shiva=11.24
    doorway_half=1.27

    def wall(name,x,y,sx,sy):
        box("Koneswaram_Moolasthanam_"+name,(x,y,floor+1.43),(sx,sy,2.86),blue,.021)
        for z,h,mat in ((.13,.11,pink),(.30,.12,teal),(2.38,.11,yellow),(2.54,.17,pink),(2.72,.16,purple)):
            box("Koneswaram_Moolasthanam_Paint_Band",(x,y,floor+z),(sx+.06,sy+.09,h),mat,.013)

    wall("West_Wall",west,(south+north)/2,.31,north-south)
    wall("North_Wall",(west+east)/2,north,east-west,.31)
    wall("Amman_West_Jamb",(west+amman-doorway_half)/2,south,amman-doorway_half-west,.31)
    wall("Amman_East_Jamb",(east+amman+doorway_half)/2,south,east-amman-doorway_half,.31)
    wall("Shiva_South_Jamb",east,(south+shiva-doorway_half)/2,.31,shiva-doorway_half-south)
    wall("Shiva_North_Jamb",east,(north+shiva+doorway_half)/2,.31,north-shiva-doorway_half)
    box("Koneswaram_Sanctum_Interior_Partition",((west+east)/2,8.13,floor+1.44),(east-west,.24,2.88),blue)
    box("Koneswaram_Moolasthanam_Roof_Slab",((west+east)/2,(south+north)/2,floor+2.91),
        (east-west+.40,north-south+.40,.22),purple,.024)
    for i in range(4):
        box("Koneswaram_Roof_Painted_Tala",((west+east)/2,(south+north)/2,floor+3.04+i*.17),
            (east-west+.32-i*.19,north-south+.34-i*.19,.123),paint[i+1],.029)

    def facade(x,y,turn):
        c,s=math.cos(turn),math.sin(turn)
        def p(u,v,w):
            return x+c*u-s*v,y+s*u+c*v,floor+w
        def block(name,u,v,w,width,depth,height,mat):
            ob=box("Koneswaram_"+name,p(u,v,w),(width,depth,height),mat,.018)
            ob.rotation_euler.z=turn
        for side in (-1,1):
            block("Shrine_Square_Painted_Post",side*1.27,-.16,1.22,.205,.27,2.44,cream)
            for i in range(7):
                block("Shrine_Post_Colour_Band",side*1.27,-.19,.25+i*.32,.27,.31,.093,paint[i%6])
        block("Shrine_Carved_Lintel",0,-.15,2.51,2.88,.37,.26,cream)
        for i in range(4):
            block("Shrine_Lintel_Painted_Band",0,-.21,2.59+i*.12,2.97-i*.13,.43,.074,paint[i+1])
        for i in range(10):
            block("Shrine_Lintel_Console",(i-4.5)*.265,-.273,2.71,.103,.22,.190,yellow)

    facade(east,shiva,math.pi/2)
    facade(amman,south,0)
    box("Koneswarar_Stone_Altar",(1.31,shiva,floor+.208),(2.0,1.66,.416),rock,.049)
    linga("Koneswaram_Sanctum_Linga",(1.29,shiva,floor+.42),1.03,rock)
    koneswarar_surround(east,shiva,floor)
    anchor("Landing_Koneswaram_Sanctum",(7.59,shiva,floor))
    anchor("Sanctum_Lamp_Position",(3.18,shiva-.74,floor+1.94))
    for y in (shiva-.94,shiva+.94):
        create_deepam("Koneswaram_Darshan_Deepam",(3.16,y,floor),mat_brass=gold,mat_flame=flame)
    box("Mathumai_Stone_Altar",(amman,6.81,floor+.22),(1.78,1.35,.44),rock,.055)
    mathumai_festival_study((amman,6.73,floor+.45))
    anchor("Mathumai_Amman_Anchor",(amman,6.76,floor+1.08))
    anchor("Landing_Mathumai_Amman",(amman,1.73,floor))

    # The eyewitness record gives the clockwise sequence. Positions use that
    # relationship and the usual south/west/north shrine-wall arrangement.
    niches=(("narthana_vinayagar",east,6.85,math.pi/2),
            ("dakshinamurti",-5.62,south,0),
            ("lingodbhava",west,9.14,-math.pi/2),
            ("brahma",-4.93,north,math.pi),
            ("durga_koshta",.4,north,math.pi))
    for key,x,y,turn in niches:
        sin,cos=math.sin(turn),math.cos(turn)
        face=(sin,-cos)
        for side in (-1,1):
            jamb=box("Koneswaram_Niche_Painted_Pilaster",(x+face[0]*.258+side*cos*.61,
                     y+face[1]*.258+side*sin*.61,floor+1.28),(.16,.21,1.58),cream,.023)
            jamb.rotation_euler.z=turn
        for z,h,mat in ((.44,.14,teal),(.55,.09,pink),(2.06,.14,cream),(2.19,.09,pink),(2.26,.06,yellow)):
            border=box("Koneswaram_Niche_Painted_Cornice",(x+face[0]*.244,
                       y+face[1]*.244,floor+z),(1.36,.24,h),mat,.013)
            border.rotation_euler.z=turn
        relief_study(key,(x+face[0]*.30,y+face[1]*.30,floor+.54),turn)
        anchor("Koneswaram_Koshta_"+key,(x+face[0]*.40,y+face[1]*.40,floor+1.35))
        anchor("Landing_Koneswaram_Koshta_"+key,(x+face[0]*2.04,y+face[1]*2.04,floor))
