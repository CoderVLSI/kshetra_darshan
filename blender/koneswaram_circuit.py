"""Studies of the documented secondary stops on Koneswaram's interior circuit."""

import math

from deity_detail import Sculpture
from koneswaram_bronzes import silver_arch
from present_day_sites import anchor, box, linga, material


def bronze_study(key, origin, turn):
    s=Sculpture()
    body=s.material("Koneswaram_Circuit_Patinated_Bronze",(.31,.167,.061),.47,.54)
    relief=s.material("Koneswaram_Circuit_Bronze_Highlight",(.49,.280,.078),.59,.48)
    dark=s.material("Koneswaram_Circuit_Bronze_Recess",(.132,.074,.035),.36,.65)

    def limb(points,radius):
        coords=[(x,-.115,z) for x,z in points]
        s.tube(coords,radius,body,13)
        for x,y,z in coords[1:-1]:
            s.ellipsoid((x,y,z),(radius,radius*.91,radius),body,16,11)

    def hand(x,z,r=.036):
        s.ellipsoid((x,-.133,z),(r,r*.67,r*1.48),body,20,13)
        for i in range(4):
            xx=x+(i-1.5)*r*.48
            s.tube([(xx,-.139,z+r*.52),(xx,-.159,z+r*(1.11-.1*abs(i-1.5)))],r*.17,relief,7)

    def head(x,z,headdress=True):
        s.ellipsoid((x,-.063,z),(.091,.077,.110),body,45,32)
        s.ellipsoid((x,-.139,z-.016),(.018,.017,.033),body,23,17)
        for side in (-1,1):
            xx=x+side*.037
            s.ellipsoid((xx,-.132,z+.020),(.019,.010,.007),dark,18,12)
            s.rosette((x+side*.087,-.115,z-.033),.027,relief,dark,8)
        s.tube([(x-.032,-.133,z-.048),(x,-.144,z-.052),(x+.032,-.133,z-.048)],.0045,dark,8)
        if headdress:
            for i in range(4):
                width=.099-i*.016
                s.ellipsoid((x,-.047,z+.087+i*.044),(width,width*.77,.041),relief,27,19)

    def torso(x,z):
        s.ellipsoid((x,-.032,z),(.143,.088,.189),body,36,25)
        s.ellipsoid((x,-.057,z+.100),(.160,.072,.100),body,32,23)
        s.tube([(x-.11,-.097,z+.157),(x,-.136,z+.036),(x+.107,-.096,z+.157)],.010,relief,11)
        for i in range(9):
            a=math.pi*i/8
            s.ellipsoid((x+.086*math.cos(a),-.139,z+.123-.057*math.sin(a)),(.014,.010,.015),relief,12,8)

    def hips(x,z):
        s.ellipsoid((x,-.025,z),(.158,.084,.125),body,36,24)
        s.tube([(x-.134,-.067,z+.053),(x,-.111,z+.025),(x+.134,-.066,z+.053)],.015,relief,11)
        for i in range(7):
            xx=x+(i-3)*.037
            s.tube([(xx,-.098,z+.025),(xx+.016,-.110,z-.081),(xx+.028,-.074,z-.162)],.008,relief,9)

    def drum(x,z):
        s.ellipsoid((x,-.131,z),(.032,.027,.041),body,20,15)
        for sign in (-1,1):
            s.ellipsoid((x+sign*.042,-.130,z),(.022,.043,.054),relief,21,15)
            s.tube([(x+sign*.055,-.160,z-.036),(x,-.161,z),(x-sign*.053,-.161,z+.040)],.006,relief,8)

    s.ellipsoid((0,.005,.091),(.285,.167,.083),body,31,21)
    s.ellipsoid((0,-.014,.146),(.234,.135,.053),relief,29,19)
    if key=="nataraja":
        # The right foot rests on Apasmara, the left leg crosses and rises.
        s.ellipsoid((.105,-.012,.230),(.232,.095,.075),dark,33,21)
        s.ellipsoid((.292,-.054,.247),(.057,.054,.053),body,22,16)
        torso(-.027,.895)
        hips(.007,.623)
        limb([(-.060,.627),(.077,.436),(.061,.268)],.056)
        limb([(.071,.616),(-.175,.538),(-.370,.653)],.048)
        s.ellipsoid((-.383,-.108,.643),(.073,.035,.030),body,23,15)
        for points in (((-.138,.979),(-.29,1.015),(-.386,1.142)),
                       ((.106,.979),(.304,1.019),(.382,1.159)),
                       ((-.138,.938),(-.269,.837),(-.263,.972)),
                       ((.106,.944),(.174,.820),(-.123,.675))):
            limb(points,.038)
            hand(*points[-1],.029)
        drum(-.386,1.214)
        for i in range(3):
            x=.362+i*.023
            s.tube([(x,-.139,1.185),(x+.017,-.138,1.231),(x+.006,-.139,1.284-i*.023)],.008,relief,9)
        head(-.046,1.164,False)
        s.ellipsoid((-.044,-.032,1.257),(.113,.079,.064),relief,30,22)
        for sign in (-1,1):
            for i in range(6):
                s.tube([(-.046+sign*.077,-.023,1.244-i*.017),
                        (-.05+sign*.214,.003,1.245-i*.028),
                        (-.05+sign*.350,.019,1.272-i*.031)],.011,body,10)
        halo=[(.642*math.cos(i*math.tau/95),.023,.856+.660*math.sin(i*math.tau/95)) for i in range(96)]
        s.tube(halo,.021,relief,12)
        for i in range(34):
            a=i*math.tau/34
            x,z=.642*math.cos(a),.856+.660*math.sin(a)
            s.tube([(x,.020,z),(x+.041*math.cos(a),.020,z+.043*math.sin(a)),
                    (x+.083*math.cos(a+.18),.017,z+.089*math.sin(a+.18))],.009,relief,9)
    elif key=="parvati_amman":
        torso(-.035,.799)
        hips(.041,.532)
        s.ellipsoid((.020,-.031,.440),(.136,.085,.192),body,33,24)
        limb([(-.026,.459),(-.089,.322),(-.073,.170)],.048)
        limb([(.066,.462),(.115,.339),(.081,.170)],.052)
        limb([(-.160,.876),(-.248,.774),(-.259,.936)],.037)
        limb([(.099,.891),(.206,.734),(.182,.544)],.039)
        hand(-.259,.930)
        hand(.182,.546)
        s.tube([(-.259,-.138,.930),(-.283,-.141,1.049)],.009,relief,8)
        s.rosette((-.290,-.147,1.060),.062,relief,dark,8)
        head(-.071,1.067)
    elif key=="sandeswarar":
        torso(0,.609)
        hips(0,.411)
        s.ellipsoid((-.107,-.075,.325),(.182,.090,.083),body,31,22)
        s.ellipsoid((.119,-.055,.345),(.166,.088,.091),body,29,20)
        limb([(.173,.392),(.193,.305),(.201,.183)],.052)
        for side in (-1,1):
            limb([(side*.123,.709),(side*.161,.593),(side*.025,.682)],.041)
            hand(side*.019,.714,.027)
        s.tube([(.124,-.115,.491),(.176,-.106,.744),(.227,-.094,.971)],.014,relief,11)
        s.tube([(.224,-.094,.967),(.261,-.102,.999),(.300,-.109,.980),(.309,-.106,.939)],.020,body,11)
        head(0,.893)
    else:  # Vairavar, with a small companion dog and Shaiva guardian attributes.
        torso(0,.823)
        hips(0,.523)
        for sign in (-1,1):
            limb([(sign*.073,.471),(sign*.108,.324),(sign*.099,.164)],.052)
            arm=[(sign*.134,.938),(sign*.271,.891),(sign*.298,1.025)]
            limb(arm,.038)
            hand(*arm[-1],.031)
            limb([(sign*.132,.877),(sign*.207,.702),(sign*.258,.670)],.035)
            hand(sign*.260,.665,.029)
        drum(-.300,1.087)
        s.tube([(.298,-.126,.316),(.298,-.128,1.202)],.015,relief,12)
        for side in (-1,0,1):
            s.tube([(.298,-.127,1.183),(.298+side*.095,-.131,1.217),
                    (.298+side*.070,-.133,1.337-abs(side)*.033)],.010,relief,9)
        s.ellipsoid((-.255,-.127,.672),(.062,.039,.029),relief,24,17)
        head(0,1.094,False)
        for i in range(11):
            q=(i-5)*.020
            s.tube([(q,-.025,1.177),(q*1.35,-.031,1.249),(q*1.18-.013,-.008,1.294-abs(q)*.35)],.010,relief,9)
        s.ellipsoid((.338,-.070,.253),(.158,.058,.074),dark,29,21)
        s.ellipsoid((.450,-.073,.336),(.063,.049,.062),body,21,17)
        s.ellipsoid((.497,-.091,.317),(.054,.029,.026),dark,20,14)
        for x in (.247,.278,.379,.408):
            s.tube([(x,-.067,.238),(x+.010,-.071,.152)],.019,body,10)
        s.tube([(.217,-.065,.263),(.160,-.062,.322),(.170,-.052,.377)],.015,body,10)
    obj=s.finish("OrnamentDetail_Koneswaram_Study_"+key,origin)
    obj.rotation_euler.z=turn


def secondary_circuit(floor,stone):
    indigo=material("Koneswaram_Circuit_Altar_Blue",(.095,.245,.387),.81)
    red=material("Koneswaram_Circuit_Altar_Rose",(.48,.105,.175),.78)
    pale=material("Koneswaram_Circuit_Altar_Cream",(.71,.50,.368),.78)
    bronze=material("Koneswaram_Small_Linga_Bronze",(.31,.157,.055),.58,.47)
    # Clockwise placement follows the first-hand sequence. Wall measures and
    # exact coordinates for installed images remain a study.
    stops=(("bronze_lingam",3.87,18.16,0,1.02),
           ("nataraja",6.37,18.19,0,1.10),
           ("parvati_amman",8.99,18.17,0,1.00),
           ("sandeswarar",5.78,14.75,math.pi/2,.70),
           ("vairavar",17.25,9.55,-math.pi/2,1.0))
    for key,x,y,turn,scale in stops:
        sin,cos=math.sin(turn),math.cos(turn)
        def p(u,v,z):
            return x+cos*u-sin*v,y+sin*u+cos*v,floor+z
        def mass(name,u,v,z,width,depth,height,mat):
            item=box("Koneswaram_"+key+"_"+name,p(u,v,z),(scale*width,depth,height),mat,.022)
            item.rotation_euler.z=turn
        low=key=="sandeswarar"
        height=1.88 if low else 2.39
        mass("Platform",0,.005,.171,2.23,1.20,.342,stone)
        mass("Painted_Back",0,.46,height/2,2.13,.15,height,indigo)
        for sign in (-1,1):
            mass("Raised_Jamb",sign*scale*.99,-.35,height*.50,.16,.26,height,pale)
            for z in (.27,height-.24):
                mass("Jamb_Paint_Band",sign*scale*.99,-.382,z,.24,.31,.088,red)
        mass("Painted_Lintel",0,-.06,height,2.28,1.36,.15,red)
        mass("Lower_Cornice",0,-.451,.27,2.31,.17,.07,pale)
        if key=="bronze_lingam":
            linga("Koneswaram_Small_Bronze_Linga",p(0,-.10,.355),.70,bronze)
        else:
            bronze_study(key,p(0,-.042,.352),turn)
        if key in ("nataraja","parvati_amman"):
            silver_arch("Koneswaram_"+key+"_Burnished_Surround",p(0,.32,.35),.724,1.14,.48,turn)
        anchor("Koneswaram_Circuit_"+key,p(0,-.185,.99 if low else 1.16))
        # Approach Parvati off-axis to clear the neighboring Murugan jamb.
        offset=-.39 if key=="parvati_amman" else 0
        anchor("Landing_Koneswaram_Circuit_"+key,p(offset,-2.07,0))
