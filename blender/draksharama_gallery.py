"""Inner-wall groups after M. Rama Rao, pp. 26–27.

The survey distinguishes the gallery images from similarly named carvings
on the gate and before the main shrine. Dimensions and finishes are studies.
"""
import math
from deity_detail import Sculpture


def gallery_image(name, position, angle):
    s = Sculpture()
    stone = s.material('Draksha_Gallery_Dressed_Stone', (.147,.129,.112), 0, .66)
    edge = s.material('Draksha_Gallery_Highlights', (.235,.204,.170), 0, .71)
    inset = s.material('Draksha_Gallery_Recess', (.053,.045,.039), 0, .76)

    def oval(x,y,z,a,b,c,m=stone):
        s.ellipsoid((x,y,z),(a,b,c),m,18,11)

    def arc(x,y,z,w,h,r=.008,m=edge):
        s.tube([(x+w*math.cos(math.tau*j/36),y,z+h*math.sin(math.tau*j/36))
                for j in range(37)],r,m)

    def head(x,y,z,k=1):
        oval(x,y,z,.106*k,.097*k,.139*k)
        oval(x,y-.096*k,z-.009*k,.017*k,.024*k,.034*k)
        for side in (-1,1):
            oval(x+side*.045*k,y-.089*k,z+.018*k,.024*k,.009*k,.007*k,inset)
            oval(x+side*.105*k,y,z-.012*k,.022*k,.018*k,.052*k)
            arc(x+side*.105*k,y-.013*k,z-.072*k,.020*k,.026*k,.007*k)
        oval(x,y-.095*k,z-.055*k,.030*k,.009*k,.006*k,edge)
        for j in range(5):
            r=(.115-.017*j)*k
            oval(x,y,z+(.119+.031*j)*k,r,r,.032*k,edge if j in (0,4) else stone)

    def hand(x,z,elbow_x,elbow_z,y=-.174):
        side=1 if elbow_x>0 else -1
        s.tube([(side*.162,.001,.91),(elbow_x,-.059,elbow_z),(x,y,z)],.043,stone,12)
        oval(elbow_x,-.059,elbow_z,.047,.046,.046)
        oval(x,y,z,.053,.035,.065)
        oval(x,y,z-.035,.057,.039,.014,edge)

    def standing_leg(side,knee,foot):
        s.tube([(side*.10,.01,.548),knee,foot],.072,stone,13)
        oval(*knee,.076,.073,.075)
        x,y,z=foot
        oval(x,y-.015,z,.107,.085,.041)
        oval(x,y,z+.032,.081,.074,.018,edge)

    for i in range(2):
        oval(0,0,.046+i*.051,.49-i*.065,.294,.051,edge if i else stone)
    oval(0,0,.563,.19,.119,.142)
    oval(0,0,.740,.169,.121,.228)
    oval(0,0,.90,.221,.121,.122)
    oval(0,0,1.016,.076,.072,.088)
    oval(0,0,.566,.204,.134,.027,edge)
    head(0,-.01,1.15)
    for i in range(3):
        s.tube([(.134*math.cos(math.pi*j/22),-.126,
                 .954-(.077+.037*i)*math.sin(math.pi*j/22)) for j in range(23)],.008,edge)
    s.rosette((0,-.132,.792),.038,edge,inset)

    if name in ('Brahma','Lakshmi_Narayana'):
        # The left leg is folded beneath Lakshmi. Brahma sits on a lotus.
        for side in (-1,1):
            if name=='Lakshmi_Narayana' and side==-1:
                standing_leg(side,(-.241,-.106,.395),(-.239,-.146,.188))
            else:
                s.tube([(side*.085,0,.521),(side*.287,-.064,.437),
                        (-side*.043,-.151,.372)],.087,stone,12)
                oval(side*.28,-.065,.43,.09,.093,.084)
                oval(-side*.054,-.153,.391,.114,.058,.045,edge)
        oval(0,.04,.24,.391,.224,.136)
    if name=='Lakshmi_Narayana':
        hand(-.38,1.01,-.36,.824)
        hand(.405,1.01,.38,.841)
        hand(-.209,.841,-.255,.666,-.202)
        for i in range(4):
            x=-.24+.02*i
            s.tube([(x,-.206,.86),(x,-.212,.943-abs(i-1)*.01)],.009,stone)
        arc(-.38,-.171,1.126,.087,.087,.017)
        for i in range(8):
            a=i*math.pi/4
            s.tube([(-.38,-.171,1.126),(-.38+.085*math.cos(a),-.171,1.126+.085*math.sin(a))],.007,edge)
        oval(.405,-.174,1.112,.059,.04,.094,edge)
        arc(.411,-.21,1.128,.033,.033,.007,stone)
        # Companion seated on his left, with arms mutually encircling.
        s.tube([(.13,.035,.902),(.315,.042,.712),(.342,-.104,.647)],.041,stone)
        oval(.233,-.158,.652,.103,.088,.186)
        head(.231,-.16,.869,.61)
        s.tube([(.201,-.129,.733),(.157,.043,.796),(.053,.088,.755)],.023,stone)
        for i in range(2):
            s.tube([(.232,-.155,.549),(.30+i*.068,-.2,.449),
                    (.31+i*.062,-.208,.218)],.038,stone)
        s.tube([(.301,-.166,.738),(.355,-.21,.614),(.407,-.237,.681)],.024,stone)
        s.tube([(.399,-.24,.656),(.45,-.231,.816)],.008,edge)
        s.rosette((.45,-.23,.819),.052,edge,stone)
    elif name=='Brahma':
        for x,y in [(-.153,.027),(.153,.027),(0,.152)]:
            head(x,y,1.132,.86)
        for side in (-1,1):
            hand(side*.353,1.052,side*.349,.811)
            hand(side*.226,.658,side*.287,.703)
        arc(-.227,-.212,.567,.052,.096,.008)
        for j in range(18):
            a=j*math.tau/18
            oval(-.227+.052*math.cos(a),-.213,.567+.096*math.sin(a),.011,.011,.011,edge)
        s.tube([(.353,-.17,.951),(.372,-.17,1.303),(.396,-.17,1.38)],.018,edge)
        oval(.36,-.173,1.105,.071,.028,.012,edge)
        oval(.226,-.18,.519,.069,.062,.078,edge)
        arc(.226,-.18,.597,.037,.046,.008)
        for j in range(11):
            oval((j-5)*.058,-.168,.292,.041,.047,.075,edge)
        oval(.021,-.234,.15,.126,.045,.059)
        s.tube([(-.051,-.25,.143),(-.117,-.25,.193),(-.091,-.25,.26),
                (-.154,-.25,.276)],.021,stone)
        oval(-.157,-.249,.273,.032,.027,.022)
        oval(-.193,-.249,.267,.031,.016,.01,edge)
    elif name=='Nataraja':
        oval(.018,-.03,.156,.246,.118,.075)
        oval(.285,-.062,.16,.077,.074,.071)
        standing_leg(-1,(-.185,0,.406),(-.119,-.04,.259))
        standing_leg(1,(.079,-.139,.395),(-.31,-.202,.481))
        hand(-.399,1.043,-.34,.821)
        hand(.399,1.043,.34,.821)
        hand(-.199,.88,-.282,.737,-.231)
        hand(-.24,.628,.269,.746,-.222)
        for side in (-1,1):
            oval(-.397+side*.043,-.174,1.119,.04,.039,.061,edge)
        oval(.4,-.179,1.114,.071,.052,.041,edge)
        oval(.4,-.179,1.139,.07,.052,.01,inset)
        for i in range(4):
            x=-.229+i*.019
            s.tube([(x,-.232,.914),(x,-.234,.972-abs(i-1)*.009)],.009,stone)
    elif name=='Vatuka_Bhairava':
        for side in (-1,1):
            standing_leg(side,(side*.125,.004,.359),(side*.151,-.016,.163))
            hand(side*.352,1.018,side*.32,.773)
            for i in range(6):
                s.tube([(side*.05,.02,1.25),(side*.156,.02,1.267-.031*i),
                        (side*.248,.027,1.322-.054*i)],.015,stone)
        hand(-.283,.611,-.264,.713)
        s.tube([(.156,.015,.873),(.276,-.038,.708),(.238,-.115,.648)],.042,stone)
        arc(.354,-.173,1.135,.057,.095,.013)
        s.tube([(-.261,-.18,.698),(-.363,-.17,.359),(-.389,-.17,.315)],.021,edge)
        for j in range(21):
            a=math.pi*j/20
            x,z=.178*math.cos(a),.946-.58*math.sin(a)
            oval(x,-.171,z,.025,.024,.034,edge)
            for side in (-1,1):
                oval(x+side*.01,-.194,z+.007,.007,.004,.007,inset)
        oval(-.373,0,.203,.102,.048,.052)
        oval(-.296,-.018,.277,.054,.041,.044)
        oval(-.25,-.028,.269,.041,.03,.023)
        for x in (-.431,-.31):
            s.tube([(x,0,.208),(x,-.016,.102)],.02,stone)
        s.tube([(-.465,0,.212),(-.523,0,.263),(-.508,0,.308)],.014,stone)
        oval(.357,-.036,.191,.073,.06,.126)
        oval(.352,-.044,.345,.056,.052,.066)
        for side in (-1,1):
            s.tube([(.357+side*.055,-.021,.225),(.357+side*.084,-.079,.177),
                    (.357,-.111,.259)],.017,stone)
    else:
        # Inner gallery eight-armed goddess, distinct from the porch images.
        oval(-.074,0,.174,.311,.135,.083)
        oval(.245,-.02,.246,.106,.108,.112)
        oval(.277,-.114,.207,.071,.041,.05)
        for side in (-1,1):
            s.tube([(.245+side*.056,-.048,.26),(.245+side*.119,-.05,.303),
                    (.245+side*.15,-.052,.374)],.022,edge)
        standing_leg(-1,(-.147,.017,.436),(-.162,0,.285))
        standing_leg(1,(.198,-.089,.508),(.213,-.021,.386))
        oval(-.31,.125,.398,.147,.105,.182)
        oval(-.378,.098,.588,.136,.086,.132,edge)
        oval(-.38,.015,.576,.091,.066,.094)
        for side in (-1,1):
            oval(-.378+side*.074,.058,.684,.034,.025,.04)
            for j in range(3):
                hand(side*(.444-.075*j),.819+.172*j,side*(.37-.03*j),.674+.109*j)
        hand(-.209,.628,-.238,.668)
        hand(.371,.498,.329,.696)
        arc(-.296,-.178,1.238,.07,.07,.016)
        oval(.295,-.177,1.23,.055,.048,.091,edge)
        for side in (-1,1):
            s.tube([(side*.371,-.179,.935),(side*.457,-.176,1.25)],.018,edge)
        s.tube([(-.446,-.19,.827),(.24,-.191,.194)],.017,edge)
        s.tube([(.449+.098*math.sin(math.pi*j/22),-.17,.553+j*.023)
                for j in range(23)],.013,stone)
        s.tube([(.449,-.17,.553),(.449,-.17,1.059)],.006,edge)
        oval(.371,-.066,.429,.045,.04,.059)
        oval(.374,-.064,.34,.057,.044,.069)

    obj = s.finish(name+'_Gallery_OrnamentDetail',position,1.12)
    obj.rotation_euler.z = angle
