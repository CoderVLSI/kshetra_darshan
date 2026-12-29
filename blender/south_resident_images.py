"""Supplementary carved groups. See research/2026-12-17/south.md.

These are comparative studies in existing schematic bays. Only the group
descriptions and the listed attributes derive from the site inventories.
"""
import math
from deity_detail import Sculpture


def carved_figure(name, position, yaw, size, pose, adorn=False):
    s=Sculpture()
    stone=s.material('Carved_Dark_Stone',(.129,.109,.092),0,.62)
    rim=s.material('Worn_Stone_Light',(.207,.181,.144),0,.71)
    shade=s.material('Carved_Recess',(.04,.031,.024),0,.83)
    def oval(x,y,z,a,b,c,mat=stone):
        s.ellipsoid((x,y,z),(a,b,c),mat,14,9)
    def line(points,r,mat=stone):
        s.tube(points,r,mat,9)
    def circle(x,y,z,w,h,r):
        line([(x+w*math.sin(i*math.pi/16),y,z+h*math.cos(i*math.pi/16))
              for i in range(33)],r,rim)

    seated=pose in ('teacher','mother','boar','brahmi','guardian')
    oval(0,0,.047,.342,.213,.052)
    oval(0,0,.108,.296,.188,.043,rim)
    oval(0,.011,.486,.175,.113,.152)
    oval(0,.012,.65,.151,.096,.195)
    oval(0,.015,.802,.197,.097,.105)
    oval(0,.01,.882,.072,.061,.07)
    oval(0,-.018,1.01,.106,.096,.129)
    oval(0,-.113,1.001,.019,.026,.034)
    oval(0,-.111,.957,.029,.012,.007,rim)
    oval(0,.01,.516,.168,.12,.027,rim)
    if pose=='boar':
        oval(0,-.135,.984,.063,.064,.042)
        for side in (-1,1):
            oval(side*.026,-.19,.981,.012,.008,.009,shade)
    if pose=='brahmi':
        for side in (-1,1):
            oval(side*.096,.02,1.01,.071,.077,.106)
            oval(side*.106,.02,1.119,.062,.07,.055,rim)
    if pose=='bhairava':
        for i in range(11):
            a=math.pi*i/10
            line([(0,.02,1.01),(.161*math.cos(a),.012,1.01+.144*math.sin(a)),
                  (.195*math.cos(a),.012,1.09+.174*math.sin(a))],.02)
    else:
        for i in range(5):
            r=.111-.018*i
            oval(0,0,1.11+.032*i,r,r,.035,rim if i%2==0 else stone)
    for side in (-1,1):
        oval(side*.044,-.101,1.029,.024,.01,.007,shade)
        oval(side*.103,-.026,.99,.019,.017,.046)
        circle(side*.103,-.033,.942,.02,.028,.007)
        if seated:
            oval(0,.016,.257,.187,.16,.175)
            if pose=='teacher' and side==-1:
                line([(-.107,0,.465),(-.159,-.112,.32),(-.154,-.123,.166)],.064)
                oval(-.154,-.158,.16,.078,.081,.038)
            else:
                line([(side*.115,0,.444),(side*.247,-.067,.319),
                      (-side*.03,-.154,.29)],.071)
                oval(side*.241,-.067,.32,.076,.07,.072)
                oval(-side*.056,-.152,.307,.083,.053,.04,rim)
        else:
            line([(side*.086,0,.47),(side*.134,-.015,.281),
                  (side*.133,-.026,.161)],.065)
            oval(side*.133,-.064,.165,.073,.08,.038)
        # Lower hands, except for the teacher's raised teaching gesture.
        px,pz=side*.19,.558
        if pose=='teacher' and side==-1:
            px,pz=-.156,.73
        line([(side*.159,0,.818),(side*.246,-.051,.628),(px,-.15,pz)],.04)
        oval(px,-.15,pz,.045,.031,.053)
        oval(px,-.15,pz+.023,.049,.038,.012,rim)
        if pose in ('teacher','bhairava','kumara','virabhadra'):
            for j in range(4 if pose=='virabhadra' else 1):
                x=side*(.481-.069*j) if pose=='virabhadra' else side*.322
                z=.57+.167*j if pose=='virabhadra' else .901
                line([(side*.136,.036,.81),(x*.89,.024,z-.122),(x,-.043,z)],.033)
                oval(x,-.043,z,.043,.032,.052)
    for i in range(2):
        line([(.121*math.cos(j*math.pi/16),-.096,.841-(.085+.052*i)*math.sin(j*math.pi/16))
              for j in range(17)],.008,rim)
    s.rosette((0,-.104,.704),.031,rim,shade)

    if pose in ('bhairava','virabhadra','kumara'):
        x=-.274 if pose=='virabhadra' else -.322
        line([(x,-.081,.65),(x,-.081,1.258)],.014,rim)
        for side in (-1,1):
            line([(x,-.081,1.128),(x+side*.067,-.081,1.152),
                  (x+side*.069,-.081,1.235)],.011,rim)
    if pose=='virabhadra':
        # Rama Rao pp. 26–27. Do not guess the unidentified objects.
        for side in (-1,1):
            oval(.274+side*.03,-.064,1.153,.027,.028,.045,rim)
        line([(.344,-.062,.856),(.395,-.055,1.116)],.013,rim)
        oval(.418,-.063,1.117,.047,.017,.058,rim)
        oval(.413,-.099,.738,.103,.028,.102)
        circle(.413,-.129,.738,.082,.082,.009)
        line([(.481+.084*math.sin(math.pi*j/18),-.064,.316+.028*j)
              for j in range(19)],.013,rim)
        line([(.481,-.062,.316),(.481,-.062,.82)],.005,rim)
        line([(-.185,-.157,.615),(-.356,-.155,.272)],.021,rim)
        circle(.19,-.183,.558,.021,.021,.006)
    elif pose=='teacher':
        for j in range(4):
            line([(.111,-.176,.514+j*.017),(.288,-.163,.541+j*.017)],.009,rim)
        circle(-.155,-.179,.785,.022,.021,.007)
        # Banyan canopy and hanging roots after the comparative sculpture.
        for side in (-1,1):
            line([(side*.353,.128,.101),(side*.406,.107,.874),
                  (side*.325,.095,1.193),(0,.083,1.37)],.044)
            for i in range(9):
                x=side*(.046*i+.027)
                z=1.36-.90*x*x
                oval(x,.075,z,.083,.063,.063,rim)
                if i>4:
                    line([(x,.095,z),(x+.014,.094,z-.24-.102*(i%3))],.008)
    elif pose=='bhairava':
        oval(.349,-.048,.204,.123,.048,.058)
        oval(.259,-.069,.294,.054,.041,.057)
        oval(.21,-.08,.275,.042,.035,.02)
        line([(.259,-.054,.29),(.305,-.043,.203)],.034)
        for x in (.29,.429):
            line([(x,-.056,.204),(x,-.071,.08)],.021)
        line([(.439,-.044,.213),(.511,-.05,.29),(.479,-.048,.343)],.014)
    elif pose=='kumara':
        # Five hoods described on one Kumara in the inner enclosure. The
        # group itself follows the gallery inventory with its two Devis.
        for i in range(-2,3):
            x=i*.101
            z=1.348-.043*abs(i)
            line([(0,.112,.858),(x,.115,z-.06)],.024)
            oval(x,.101,z,.063,.044,.101)
            oval(x,.055,z,.033,.015,.052,rim)
    if adorn:
        kumkum=s.material('Resident_Vermilion',(.53,.031,.014),0,.63)
        flowers=s.material('Resident_Jasmine',(.78,.66,.44),0,.71)
        oval(0,-.109,1.066,.012,.007,.014,kumkum)
        for i in range(25):
            a=math.pi*i/24
            oval(.201*math.cos(a),-.185,.825-.441*math.sin(a),.029,.025,.031,
                 kumkum if i%8<2 else flowers)
    obj=s.finish(name+'_OrnamentDetail',position,size)
    obj.rotation_euler.z=yaw


def alampur_residents():
    # Modern pair. Neither carving is copied from the separate Bala Brahma temple.
    for name,side in [('Chandi',1),('Mundi',-1)]:
        carved_figure(name+'_Comparative',(-24.82,side*3.92,.937),
                      0 if side==1 else math.pi,.785,'attendant',True)


def draksharama_residents():
    carved_figure('Virabhadra_Survey',(26.86,10,.48),-math.pi/2,1.28,'virabhadra')
    for i in range(8):
        carved_figure('Dikpalakas_Comparative',(26.88,-6.3+(i-3.5)*.319,.48),
                      -math.pi/2,.448,'guardian')
    for i in range(7):
        carved_figure('Saptamatrikas_Comparative',(-26.88,9+(i-3)*.39,.48),
                      math.pi/2,.558,{0:'brahmi',4:'boar'}.get(i,'mother'))
    carved_figure('Kumara_Group_Study',(-26.87,1.8,.48),math.pi/2,1.156,'kumara')
    for side in (-1,1):
        carved_figure('Kumara_Group_Devi',(-26.86,1.8+side*.783,.48),math.pi/2,.911,'devi')
    carved_figure('Dakshinamurti_Comparative',(9.4,-21.93,.48),0,1.147,'teacher')
    carved_figure('Kala_Bhairava_Comparative',(51,45.34,.48),0,1.226,'bhairava')
    for side in (-1,1):
        carved_figure('Kala_Bhairava_Door_Guardian',(51+side*.90,43.896,.33),
                      0,.43,'guardian_post')
