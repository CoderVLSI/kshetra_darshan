"""Stone studies for the Gayatri Mandapam and northern bank of the pushkarini."""

import math
import random

from mathutils import Matrix, Vector

from deity_detail import Sculpture
from kanchi_precinct import cube
from present_day_sites import anchor


def arupa_lakshmi(position, angle):
    # Devi Kamakshi in Kanchi, pp. 47–48 describes a worn seated form with
    # a central channel descending from the face to the folded knees.
    relief = Sculpture()
    granite = relief.material("Kanchi_Anjana_Granite", (.152,.119,.090), 0, .76)
    worn = relief.material("Kanchi_Anjana_Highlights", (.204,.155,.112), 0, .83)
    red = relief.material("Kanchi_Anjana_Vermilion", (.57,.034,.013), 0, .96)
    ochre = relief.material("Kanchi_Anjana_Sindoor", (.72,.083,.016), 0, .97)

    # Vary the shoulder and lap widths continuously. The groove is part of
    # the stone itself, with a softer, irregular lip at its worn edges.
    contours = [
        (.00,.47,.195),(.05,.53,.252),(.13,.55,.277),(.20,.51,.256),
        (.26,.42,.216),(.30,.34,.193),(.39,.294,.183),(.48,.274,.184),
        (.58,.282,.185),(.68,.302,.172),(.74,.295,.155),(.80,.213,.14),
        (.85,.161,.117),(.90,.188,.133),(.99,.198,.149),(1.08,.191,.143),
        (1.16,.153,.133),(1.22,.127,.101),(1.26,.077,.065),(1.28,.025,.02)]
    samples = 108
    for row, (z,width,depth) in enumerate(contours):
        for k in range(samples):
            a = math.tau*k/samples
            x = width*math.sin(a)
            y = -depth*math.cos(a)
            if math.cos(a) > 0:
                channel = math.exp(-((x+.006*math.cos(z*17))/.048)**2)
                y += min(.088,depth*.65)*channel*min(1,max(0,(1.19-z)*14))
                y += .0028*math.sin(x*34+4*z)*math.cos(63*z-5*x)
            relief.vertices.append((x,y,z))
            if row:
                i = (row-1)*samples+k
                j = (row-1)*samples+(k+1)%samples
                relief.faces.append((i,j,j+samples,i+samples))
                relief.face_materials.append(granite)
    for side in (-1,1):
        relief.ellipsoid((side*.353,-.071,.161),(.202,.188,.13),granite,36,18)
        relief.tube([(side*.27,-.066,.692),(side*.337,-.078,.55),
                     (side*.353,-.113,.364),(side*.268,-.162,.291)],.056,granite,16)
        relief.ellipsoid((side*.255,-.151,.288),(.092,.061,.048),worn)
        relief.ellipsoid((side*.187,-.022,.971),(.034,.049,.091),granite)
        for i in range(3):
            x = side*(.08+i*.012)
            relief.tube([(x,-.246,.102),(side*.18,-.256,.136+i*.02),
                         (side*.289,-.237,.154+i*.028)],.009,worn,7)
        # The powder collects on the lap, where it is returned as prasadam.
        relief.ellipsoid((side*.16,-.183,.258),(.131,.087,.031),red,24,12)
    rng = random.Random(599)
    for _ in range(96):
        side = rng.choice((-1,1))
        x = rng.uniform(.046,.295)
        radius = rng.uniform(.006,.020)
        relief.ellipsoid((side*x,rng.uniform(-.252,-.146),.272+.009*math.sin(22*x)),
                         (radius,radius*.84,radius*.59),rng.choice((red,red,ochre)),7,4)
    relief.finish("Arupa_Lakshmi_Folded_Lap_Study",position).rotation_euler.z = angle


def vishnu(name, position, angle, pose, scale=1):
    s = Sculpture()
    stone = s.material("Kanchi_Vishnu_Stone",(.085,.079,.065),0,.54)
    glint = s.material("Kanchi_Vishnu_Worn_Edges",(.148,.131,.088),0,.61)
    gold = s.material("Kanchi_Vishnu_Gilt",(.72,.422,.105),.52,.4)
    cream = s.material("Kanchi_Vishnu_Tiruman",(.78,.737,.61),0,.75)
    vermilion = s.material("Kanchi_Vishnu_Sri_Churnam",(.62,.050,.013),0,.69)
    silk = s.material("Kanchi_Vishnu_Drapery",(.161,.103,.054),.05,.83)
    # The upper body uses the same local coordinate system for all three
    # poses. The hips and knees change independently in each composition.
    s.ellipsoid((0,0,.786),(.164,.109,.207),stone,36,22)
    s.ellipsoid((0,.013,.939),(.228,.124,.153),stone,36,22)
    s.ellipsoid((0,.002,1.069),(.081,.077,.107),stone)
    s.ellipsoid((0,-.023,1.196),(.125,.111,.154),stone,40,30)
    s.ellipsoid((0,-.127,1.183),(.019,.033,.045),stone,20,14)
    s.tube([(-.035,-.126,1.143),(0,-.138,1.138),(.035,-.126,1.143)],.008,glint)
    for side in (-1,1):
        s.ellipsoid((side*.053,-.125,1.211),(.032,.011,.009),glint)
        s.tube([(side*.019,-.136,1.23),(side*.053,-.129,1.242),
                (side*.094,-.103,1.23)],.008,glint)
        s.ellipsoid((side*.126,-.012,1.183),(.025,.035,.061),stone)
        s.rosette((side*.132,-.052,1.131),.033,gold,vermilion)
        s.tube([(side*.029,-.122,1.292),(side*.017,-.137,1.247),
                (0,-.139,1.237)],.006,cream)
    s.tube([(0,-.138,1.284),(0,-.142,1.246)],.005,vermilion)
    for row in range(7):
        radius = .151-row*.014
        z = 1.31+row*.03
        s.ellipsoid((0,-.005,z),(radius,radius*.82,.034),glint,30,10)
        s.tube([(radius*math.cos(a),-.006+.835*radius*math.sin(a),z)
                for a in (math.tau*k/32 for k in range(33))],.009,gold)
    s.ellipsoid((0,-.003,1.531),(.037,.037,.038),gold)
    for row in range(3):
        s.tube([(.145*math.cos(t),-.126,1.034-(.099+.045*row)*math.sin(t))
                for t in (math.pi*k/28 for k in range(29))],.007,gold)
    s.rosette((0,-.132,.831),.035,gold,vermilion)
    for side in (-1,1):
        # Upper pair with chakra and conch. Lower pair remains distinct.
        s.tube([(side*.163,.026,.979),(side*.312,.015,.835),
                (side*.333,-.024,1.079)],.045,stone,12)
        s.ellipsoid((side*.333,-.032,1.088),(.047,.043,.060),stone)
        raised = side == -1
        hand = (side*.225,-.152,.958 if raised else .614)
        s.tube([(side*.176,-.008,.962),(side*.265,-.082,.748),hand],.046,stone,12)
        s.ellipsoid(hand,(.055,.033,.061),stone)
        for i in range(4):
            x = hand[0]+(i-1.5)*.021
            z = hand[2] + (1 if raised else -1)*(.088-.007*abs(i-1.6))
            s.tube([(x,-.163,hand[2]),(x,-.161,z)],.010,glint)
        s.ellipsoid((side*.329,-.018,1.011),(.056,.055,.017),gold)
        s.ellipsoid((side*.241,-.131,.857 if raised else .682),(.053,.049,.015),gold)
    s.tube([(-.333+.082*math.cos(a),-.052,1.208+.082*math.sin(a))
            for a in (math.tau*i/40 for i in range(41))],.016,gold)
    for k in range(8):
        a = math.tau*k/8
        s.tube([(-.333,-.052,1.208),(-.333+.09*math.cos(a),-.052,1.208+.09*math.sin(a))],
               .006,gold)
    s.ellipsoid((.333,-.042,1.205),(.058,.045,.071),cream)
    for k in range(5):
        s.ellipsoid((.35+k*.004,-.044,1.248+k*.013),(.041-.006*k,.033-.005*k,.017),cream)
    s.ellipsoid((0,0,.647),(.178,.113,.127),silk)
    s.ellipsoid((0,0,.717),(.181,.121,.026),gold)
    for side in (-1,1):
        if pose == "seated":
            s.ellipsoid((side*.172,-.03,.548),(.206,.132,.108),silk)
            s.tube([(side*.321,-.08,.55),(side*.17,-.179,.49),(0,-.197,.56)],.055,stone,12)
        else:
            s.tube([(side*.081,0,.649),(side*.111,-.005,.336),
                    (side*.102,.01,.093)],.073,silk,16)
            s.ellipsoid((side*.11,-.052,.066),(.076,.14,.051),stone)
            for k in range(5):
                x = side*(.021+k*.033)
                s.tube([(x,-.092,.648),(x*1.11,-.085,.323),(x*1.07,-.079,.129)],
                       .007,glint)
            s.ellipsoid((side*.102,.008,.117),(.081,.088,.017),gold)
    if pose == "seated":
        s.vertices = [(x,y,z-.42) for x,y,z in s.vertices]
    elif pose == "reclining":
        s.vertices = [(.79-z,y,.23+x+.10*max(0,z-.8)) for x,y,z in s.vertices]
        for row in range(2):
            s.ellipsoid((0,0,.08+row*.07),(.84,.179,.061),stone,44,14)
        s.ellipsoid((-.43,.003,.214),(.18,.151,.078),silk)
    s.finish(name,position,scale).rotation_euler.z = angle


def tank_vishnu(stone, cream, gilt):
    # The plan's north gate is to the right of the page. Register the open
    # viewing face against the long axis of the northern tank steps.
    angle = math.radians(-98)
    center = Vector((33.25,51.6,0))
    rotation = Matrix.Rotation(angle,3,'Z')

    def place(x,y,z):
        return tuple(center+rotation@Vector((x,y,z)))

    def stonework(name,x,y,z,size,mat):
        cube("Kanchi_Tank_Vishnu_"+name,place(x,y,z),size,mat,.018).rotation_euler.z=angle

    stonework("Plinth",0,0,.19,(4.45,2.51,.38),stone)
    stonework("Back",0,.66,3.46,(3.98,.41,6.40),stone)
    for tier, pose in enumerate(("standing","seated","reclining")):
        base=.38+tier*2.14
        for side in (-1,1):
            stonework("Jamb",side*1.63,0,base+1.03,(.57,1.86,2.10),stone)
            stonework("Pilaster",side*1.53,-.96,base+.99,(.23,.18,1.98),cream)
            for h in (.13,1.86):
                stonework("Capital",side*1.53,-.96,base+h,(.35,.29,.19),cream)
        stonework("Cornice",0,0,base+2.03,(4.28,2.28,.21),cream)
        stonework("Bead",0,-1.14,base+1.99,(4.11,.056,.045),gilt)
        height = (.13,.22,.51)[tier]
        stonework("Seat",0,-.14,base+height/2,(2.48,1.56,height),stone)
        vishnu("Bhuta_Nigraha_Perumal_"+pose,place(0,-.62,base+height),
               angle,pose,(1.04,1.29,1.36)[tier])
    for i in range(3):
        stonework("Cap",0,0,6.88+i*.145,(4.19-i*.28,2.24-i*.22,.15),cream)
    anchor("Kanchi_Tank_Vishnu_Anchor",place(0,-.68,3.37))
    anchor("Kanchi_Tank_Vishnu_Landing",place(0,-6.29,.02))
