"""High-relief figures and pilasters of Kamakhya's stone jangha."""

import math

from deity_detail import Sculpture


def standing_panel(name, origin, facing, form, m):
    # IIT Guwahati TH-2265, chapter 5 and the sculpture catalogue. The offsets
    # through shoulders, waist and bent knee describe the recorded tribhanga.
    relief = Sculpture()
    relief.materials.extend([m['stone'],m['trim'],m['rock']])

    def oval(center, radii, color=0):
        relief.ellipsoid(center,radii,color,12,8)

    def curve(points, radius, color=0):
        relief.tube(points,radius,color,8)

    for side in (-1,1):
        px = .476*side
        curve([(px,0,.055),(px,0,1.55)],.049,1)
        for z in (.09,.17,1.42,1.50):
            oval((px,0,z),(.073,.075,.037),1)
        curve([(px,0,1.51),(side*.43,0,1.63),(side*.29,0,1.67),
               (side*.23,0,1.76),(side*.12,0,1.80),(0,0,1.88)],.051,1)
    curve([(-.54,.014,.062),(.54,.014,.062)],.06,1)
    for i in range(9):
        oval(((i-4)*.083,-.092,.103),(.052,.061,.071),1)
    curve([(-.356,-.079,.159),(.356,-.079,.159)],.026,1)

    # One leg takes the weight, the other crosses towards the supporting ankle.
    for hip, knee, ankle in [(-.131,-.123,-.106),(.069,.142,.038)]:
        curve([(hip,-.068,.791),(knee,-.078,.514),(ankle,-.074,.239)],.073)
        oval((hip,-.057,.692),(.099,.086,.181))
        oval((ankle,-.109,.207),(.087,.108,.042))
        oval((ankle,-.075,.282),(.082,.080,.028),1)
    oval((-.042,-.061,.812),(.191,.108,.161))
    oval((.004,-.062,.981),(.139,.098,.238))
    oval((.041,-.057,1.142),(.207,.117,.152))
    for height in (.78,.834):
        curve([(-.222,-.090,height+.044),(-.11,-.168,height+.01),
               (.022,-.182,height),(.138,-.115,height+.055)],.017,1)
    for i in range(5):
        x=(i-2)*.04
        curve([(x-.042,-.154,.78),(x+.003,-.147,.58),
               (x-.046,-.153,.334)],.012,1)
    oval((.027,-.076,1.287),(.081,.077,.102))
    oval((.003,-.09,1.407),(.124,.115,.147))
    for side in (-1,1):
        oval((.003+side*.045,-.196,1.415),(.032,.012,.011),2)
        curve([(side*.009,-.202,1.433),(side*.053,-.201,1.448),
               (side*.084,-.181,1.438)],.009,1)
        oval((side*.129,-.119,1.357),(.029,.027,.063),1)
    oval((.003,-.203,1.389),(.019,.021,.035),1)
    curve([(-.03,-.194,1.351),(0,-.201,1.348),(.035,-.193,1.351)],.009,1)
    for k in range(5):
        r=.145-.018*k
        oval((.004,-.074,1.515+.044*k),(r,r*.82,.053),1 if k%2==0 else 0)
    for i in range(13):
        a=math.pi*i/12
        oval((.035+.123*math.cos(a),-.171,1.223-.168*math.sin(a)),(.018,.022,.021),1)

    # The yakshini holds a fly-whisk. The other figures have an upper pair
    # of arms supporting their attributes and a lower hand at the girdle.
    curve([(.188,-.052,1.188),(.316,-.092,.971),(.143,-.175,.882)],.051)
    curve([(-.11,-.065,1.167),(-.205,-.096,.98),(-.279,-.167,1.128)],.051)
    for x,z in [(.147,.891),(-.275,1.135)]:
        oval((x,-.158,z),(.053,.051,.066))
        oval((x,-.154,z-.048),(.059,.055,.017),1)
    if form == 'yakshini':
        curve([(-.27,-.165,1.08),(-.318,-.157,1.365)],.016,1)
        for i in range(6):
            curve([(-.318,-.157,1.333),(-.355+i*.019,-.153,1.448),
                   (-.32+i*.021,-.118,1.512)],.014,1)
    else:
        for side in (-1,1):
            curve([(side*.127,-.034,1.176),(side*.298,-.045,1.098),
                   (side*.346,-.105,1.285)],.041)
            oval((side*.346,-.108,1.288),(.049,.041,.052))
            if form == 'surya':
                curve([(side*.346,-.126,1.25),(side*.348,-.125,1.432)],.013,1)
                for j in range(3):
                    oval((side*.345+(j-1)*.028,-.128,1.453),(.024,.026,.059),1)
            elif form == 'isha' and side == -1:
                curve([(-.363,-.132,.87),(-.363,-.132,1.44)],.014,1)
                for i in (-1,0,1):
                    curve([(-.363,-.132,1.365),(-.363+i*.046,-.141,1.417),
                           (-.363+i*.05,-.141,1.47)],.012,1)
            elif form == 'kubera' and side == 1:
                oval((.343,-.112,1.39),(.074,.068,.069),1)
                oval((.343,-.112,1.458),(.055,.048,.022),1)
    obj=relief.finish(name+'_Tribhanga-renderonly',origin)
    obj.rotation_euler.z=facing
