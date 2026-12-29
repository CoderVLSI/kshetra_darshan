"""Comparative iconographic studies for named bays in the Ambabai precinct.

The map fixes names and relative locations only. Keep these meshes separately
identifiable and replaceable when photographs of the installations are available.
"""
from math import sin, cos, pi, tau
import bpy
from west_sanctum_relief import Relief


class CourtImage(Relief):
    def __init__(self, palette=None):
        if palette is None:
            super().__init__()
            self.p["basalt"]=self.material("Kolhapur_Soft_Basalt",(.075,.056,.043),0,.63)
            self.p["ochre"]=self.material("Kolhapur_Saffron",(.56,.135,.016),0,.65)
        else:
            self.vertices,self.faces,self.face_materials=[],[],[]
            self.materials,self.p=palette.materials,palette.p

    def volume(self,point,radii,color):
        self.ellipsoid(point,radii,self.p[color],14,9)

    def stroke(self,points,r,color):
        self.tube(points,r,self.p[color])

    def turned(self,rows,color,folds=0):
        # Contours from bottom to top. Slight axial fluting in the fabric.
        for (z,x,d),(zz,xx,dd) in zip(rows,rows[1:]):
            def surface(u,v):
                a=tau*u
                ripple=1+.046*cos(folds*a) if folds else 1
                return ((x+(xx-x)*v)*cos(a)*ripple,(d+(dd-d)*v)*sin(a)*ripple,z+(zz-z)*v)
            self.panel(surface,1,60 if folds else 28,color)

    def head(self,x,z,skin,ascetic=False):
        self.volume((x,-.011,z),(.128,.118,.166),skin)
        self.volume((x,-.122,z-.011),(.021,.029,.053),skin)
        self.volume((x,-.141,z-.039),(.026,.017,.018),skin)
        self.stroke([(x-.031,-.116,z-.074),(x,-.128,z-.078),(x+.031,-.116,z-.074)],.006,"wine")
        for side in (-1,1):
            self.volume((x+side*.124,0,z),(.03,.034,.064),skin)
            self.volume((x+side*.055,-.122,z+.014),(.032,.008,.011),"white")
            self.bead(x+side*.055,-.131,z+.015,.009,"black")
            self.arc(lambda t:(x+side*(.021+.069*t),-.128+.028*t*t,z+.042+.009*sin(pi*t)),.006,"black",8)
            if not ascetic:
                self.flower(x+side*.136,-.036,z-.062,.029,"gold","red",6)
        self.bead(x,-.125,z+.074,.016,"red")
        if not ascetic:
            for dz,r in ((.136,.146),(.169,.125),(.204,.104),(.238,.068),(.279,.029)):
                self.volume((x,0,z+dz),(r,r*.8,.043),"gold")
            self.flower(x,-.106,z+.17,.043,"gold","green")

    def hand(self,side,elbow,tip,skin,shoulder=1.035):
        self.stroke([(side*.17,0,shoulder),elbow,tip],.054,skin)
        self.bead(*elbow,.059,skin)
        self.volume(tip,(.05,.043,.061),skin)
        self.bead(*(v*.22+w*.78 for v,w in zip(elbow,tip)),.056,"gold")
        for j in range(4):
            self.volume((tip[0]+(j-1.5)*.017,tip[1]-.034,tip[2]+.009),
                        (.009,.013,.024),skin)

    def figure(self,role,cloth):
        sage=role in ("shankaracharya","swami_samarth","gajanan_maharaj")
        seated=sage or role in ("gajalakshmi","rama","sita","khandoba")
        skin={"maruti":"ochre","rama":"teal","khandoba":"gold"}.get(role,"basalt")
        if seated:
            for side in (-1,1):
                self.volume((.185*side,0,.248),(.262,.193,.15),cloth)
                self.stroke([(.361*side,-.063,.24),(.05*side,-.205,.183),
                             (-.164*side,-.206,.251)],.075,cloth)
                self.volume((-.16*side,-.205,.261),(.103,.052,.047),skin)
        else:
            for side in (-1,1):
                self.volume((.102*side,-.063,.145),(.085,.129,.046),skin)
            self.turned([(.16,.23,.14),(.204,.24,.156),(.58,.17,.12),(.728,.143,.109)],cloth,15)
            self.turned([(.187,.245,.16),(.216,.244,.16)],"gold",15)
        shift=.354 if seated else 0
        start=len(self.vertices)
        self.turned([(.64,.184,.127),(.73,.146,.119),(.903,.205,.146),
                     (1.009,.241,.14),(1.055,.215,.119),(1.112,.088,.079)],skin)
        self.turned([(.669,.18,.137),(.711,.169,.132)],"gold")
        self.volume((0,0,1.121),(.087,.088,.105),skin)
        self.stroke([(-.17,-.036,1.057),(-.118,-.128,.983),(.085,-.136,.818),
                     (.147,-.067,.719)],.044,cloth)
        if role=="gurudev_datta":
            for side in (-1,1):
                self.head(side*.216,1.209,skin)
        self.head(0,1.248,skin,sage)
        for k in range(2):
            self.arc(lambda t:(.161*cos(pi*t),-.074-.09*sin(pi*t),
                              1.068-(.168+.061*k)*sin(pi*t)),.013,"basalt" if sage else "gold",18)
        self.flower(0,-.18,.832,.049,cloth,"yellow")
        if sage:
            for side in (-1,1):
                self.hand(side,(side*.285,-.06,.85),(side*.334,-.16,.666),skin)
            if role=="shankaracharya":
                self.stroke([(-.327,-.208,.491),(-.327,-.208,1.648)],.019,"ochre")
                self.arc(lambda t:(.151*cos(pi*t),.021,1.196+.231*sin(pi*t)),.046,cloth,16)
            elif role=="swami_samarth":
                self.arc(lambda t:(.099*cos(pi*t),-.096,1.229-.139*sin(pi*t)),.023,"white",16)
            else:
                self.stroke([(-.081,-.115,1.303),(.081,-.115,1.303)],.009,"white")
        elif role=="krushna":
            self.hand(-1,(-.268,-.06,.96),(-.111,-.193,1.158),skin)
            self.hand(1,(.313,-.048,.982),(.198,-.195,1.112),skin)
            self.stroke([(-.232,-.207,1.19),(.383,-.207,1.084)],.017,"gold")
            self.volume((.102,0,1.53),(.045,.025,.11),"green")
            self.bead(.102,-.026,1.574,.022,"teal")
        else:
            for side in (-1,1):
                if role in ("bharata","shatrughna","maruti"):
                    hand=(side*.038,-.216,.956)
                elif role in ("vitthal","rakhmai"):
                    hand=(side*.171,-.102,.735)
                elif role in ("jay","vijay") and side==(-1 if role=="jay" else 1):
                    hand=(side*.343,-.132,.96)
                    self.stroke([(side*.343,-.147,.162),(side*.343,-.147,1.24)],.022,"gold")
                    self.volume((side*.343,-.147,1.246),(.091,.094,.135),"gold")
                else:
                    hand=(side*.269,-.172,.72 if side>0 else .934)
                self.hand(side,(side*.307,-.029,.803),hand,skin)
                if role in ("mahakali","katyayani","tulja_bhavani","mahishasuramardini",
                            "narayana","gurudev_datta","ekamukhi_datta","gajalakshmi",
                            "ravalnath","bhairava","shakambhari"):
                    self.hand(side,(side*.391,.024,.981),(side*.414,-.072,1.212),skin)
                    if role=="gajalakshmi" or (side==1 and role in ("katyayani","shakambhari")):
                        self.flower(.414*side,-.126,1.305,.079,"red","yellow")
                    elif role=="narayana" and side==1:
                        self.arc(lambda t:(.405+.084*cos(tau*t),-.103,1.313+.084*sin(tau*t)),.017,"gold",20)
                    elif side==1 and role in ("ravalnath","bhairava"):
                        for dz in (-1,1):
                            self.volume((.414,-.133,1.227+.033*dz),(.033,.032,.047),"ochre")
                            self.volume((.414,-.133,1.227+.069*dz),(.056,.057,.012),"gold")
                    elif side<0:
                        self.stroke([(-.414,-.12,.92),(-.414,-.12,1.489)],.016,"gold")
                        if role in ("mahakali","tulja_bhavani","katyayani","mahishasuramardini","ravalnath","bhairava"):
                            self.arc(lambda t:(-.414+.071*cos(pi*t),-.12,1.476-.084*sin(pi*t)),.012,"gold",16)
            if role=="maruti":
                self.volume((0,-.133,1.198),(.085,.063,.052),"ochre")
                self.arc(lambda t:(-.14-.31*sin(1.28*pi*t),.064,.31+1.27*t),.025,"ochre",28)
            if role=="shiva":
                self.volume((0,.029,1.527),(.111,.089,.119),"basalt")
                for j in range(3):
                    self.stroke([(-.064,-.123,1.308+j*.013),(.064,-.123,1.308+j*.013)],.004,"white")
            if role=="mahakali":
                for j in range(23):
                    a=pi*j/22
                    self.bead(.207*cos(a),-.186,1.051-.474*sin(a),.025,"white")
            if role in ("ravalnath","khandoba"):
                self.stroke([(-.267,-.231,.826),(-.267,-.231,1.04),(-.315,-.231,1.34)],.017,"silver")
                self.stroke([(-.342,-.231,1.01),(-.19,-.231,1.01)],.018,"gold")
            if role in ("ravalnath","bhairava"):
                self.volume((.269,-.213,.755),(.095,.086,.048),"gold")
                self.volume((.269,-.213,.791),(.081,.072,.016),"black")
            if role in ("rama","lakshmana","shatrughna"):
                self.arc(lambda t:(.28+.119*sin(pi*t),-.226,.48+1.06*t),.015,"gold",24)
                self.stroke([(.28,-.226,.48),(.28,-.226,1.54)],.005,"white")
            if role=="shakambhari":
                for i in range(13):
                    x=(i-6)*.039
                    self.volume((x,-.17,.566+.076*(x/.24)**2),(.036,.027,.092),"green")
                    self.bead(x,-.201,.516+.076*(x/.24)**2,.03,("orange","yellow","red")[i%3])
        if shift:
            for i in range(start,len(self.vertices)):
                x,y,z=self.vertices[i]
                self.vertices[i]=(x,y,z-shift)

    def transform_group(self,start,x,y,z,w,h=None):
        for i in range(start,len(self.vertices)):
            u,v,t=self.vertices[i]
            self.vertices[i]=x+w*u,y+w*v,z+(h or w)*t

    def ram_group(self):
        # Comparative western Indian print arrangement. The five members of
        # Rama's family are joined by the devotee Hanuman below the throne.
        self.volume((0,.074,.321),(.361,.211,.235),"wine")
        self.volume((0,.092,1.476),(.641,.156,.075),"ochre")
        self.bead(0,.083,1.567,.066,"gold")
        for side in (-1,1):
            self.stroke([(side*.61,.124,.122),(side*.61,.124,1.471)],.027,"gold")
        for role,c,x,y,z,w in (("bharata","green",-.439,.02,.09,.59),
                               ("shatrughna","red",.522,.026,.09,.485),
                               ("lakshmana","yellow",.303,-.037,.09,.533),
                               ("rama","yellow",-.097,-.077,.416,.768),
                               ("sita","red",.10,-.20,.506,.53),
                               ("maruti","white",-.31,-.254,.103,.319)):
            first=len(self.vertices)
            self.figure(role,c)
            self.transform_group(first,x,y,z,w*.65,w)

    def horse(self):
        self.volume((0,0,.624),(.468,.145,.175),"gold")
        self.stroke([(.283,0,.603),(.424,0,.963),(.603,0,.879)],.104,"gold")
        self.volume((.495,0,.984),(.143,.098,.111),"gold")
        self.volume((.417,0,1.082),(.043,.04,.092),"gold")
        self.bead(.52,-.098,.998,.022,"black")
        self.arc(lambda t:(-.351-.22*t,-.026,.681-.423*t+.067*sin(tau*t)),.038,"basalt")
        for side in (-1,1):
            for far in (-1,1):
                self.stroke([(.285*side,.081*far,.571),(.339*side+.089*far,.081*far,.334),
                             (.333*side+.109*far,.081*far,.12)],.045,"gold")
                self.volume((.333*side+.109*far,.081*far,.122),(.064,.061,.044),"black")
        self.arc(lambda t:(.519-.66*t,-.141,.88-.14*sin(pi*t)),.011,"red",20)
        first=len(self.vertices)
        self.figure("khandoba","ochre")
        self.transform_group(first,-.069,0,.609,.654,.842)

    def avatars(self):
        # Two rows of five comparative emblems. Several traditions differ in
        # their ninth avatar. This series follows the Salar Jung Museum list.
        for j in range(10):
            x=.293*(j%5-2)
            z=1.148-.633*(j//5)
            self.volume((x,0,z),(.146,.049,.311),"basalt")
            self.arc(lambda t:(x+.134*cos(tau*t),-.046,z+.291*sin(tau*t)),.009,"gold",32)
            first=len(self.vertices)
            if j==0: # fish
                self.volume((0,0,.045),(.071,.021,.138),"teal")
                self.stroke([(-.066,0,-.169),(0,0,-.071),(.066,0,-.169)],.021,"teal")
                self.bead(.026,-.024,.119,.012,"white")
            elif j==1: # tortoise
                self.volume((0,0,0),(.075,.05,.11),"green")
                self.bead(0,0,.124,.034,"green")
                for side in (-1,1):
                    for t in (-1,1):
                        self.bead(.07*side,0,t*.073,.029,"green")
            elif j in (2,3,8,9): # boar, lion, meditating head, horse
                if j==3:
                    self.flower(0,.016,0,.118,"ochre","gold",12)
                if j==8:
                    self.bead(0,0,.107,.043,"black")
                self.volume((0,0,0),(.073,.042,.109),"gold")
                for side in (-1,1):
                    self.bead(.031*side,-.041,.023,.011,"black")
                    if j!=8:
                        self.volume((side*.054,0,.09),(.021,.023,.058),"gold")
                    if j==2:
                        self.stroke([(.036*side,-.064,-.054),(.071*side,-.066,-.013)],.009,"white")
                if j!=8:
                    self.volume((0,-.054,-.063),(.048,.031,.115 if j==9 else .038),"ochre")
            elif j==4: # parasol
                self.stroke([(0,0,-.14),(0,0,.139)],.014,"gold")
                self.volume((0,0,.089),(.106,.024,.044),"red")
            elif j==5: # axe
                self.stroke([(-.023,0,-.167),(-.023,0,.17)],.014,"gold")
                self.volume((.035,0,.082),(.066,.02,.063),"silver")
            elif j==6: # bow
                self.arc(lambda t:(-.045+.107*sin(pi*t),0,-.181+.362*t),.011,"gold",16)
                self.stroke([(-.045,0,-.181),(-.045,0,.181)],.004,"white")
            else: # flute
                self.stroke([(-.066,0,-.172),(.066,0,.172)],.019,"gold")
                for k in range(6):
                    self.bead(.014*(k-3),-.018,.0365*(k-3),.006,"black")
            self.transform_group(first,x,-.07,z,1)

    def votive(self,key):
        if key in ("east_shani","shani_maruti"):
            x=.221 if key=="east_shani" else -.221
            first=len(self.vertices)
            self.figure("maruti","red")
            self.transform_group(first,-x,0,.022,.577,.819)
            self.volume((x,0,.647),(.174,.109,.567),"black")
            self.arc(lambda t:(x+.149*cos(pi*t),-.095,.983-.433*sin(pi*t)),.022,"yellow",24)
            self.bead(x,-.116,.832,.031,"red")
        elif key=="niranjan_samadhi":
            self.turned([(.12,.475,.256),(.179,.475,.256),(.193,.439,.237),
                         (.357,.439,.237),(.383,.468,.254),(.449,.464,.253),
                         (.456,.006,.004)],"basalt")
            for side in (-1,1):
                self.volume((side*.103,0,.465),(.062,.154,.026),"gold")
                self.bead(side*.103,-.073,.503,.028,"gold")
        else:
            # The Nagai label alone does not establish a human or serpent form.
            # Provide a flower-and-lamp offering at the bay, without a portrait.
            self.turned([(.10,.24,.19),(.18,.21,.176),(.21,.087,.069),
                         (.671,.045,.045),(.702,.244,.189),(.737,.258,.194),
                         (.74,.006,.004)],"gold")
            for i in range(9):
                self.flower(.217*cos(tau*i/9),.153*sin(tau*i/9),.773,.048,"yellow","red",6)
            for j in range(9):
                self.volume((0,0,.719+.039*j),(.057-.004*j,.057-.004*j,.033),"gold")

    def side_animal(self,role):
        if role=="mahishasuramardini":
            self.volume((-.284,-.043,.28),(.193,.13,.157),"ochre")
            self.volume((-.346,-.107,.411),(.137,.094,.146),"basalt")
            self.volume((-.346,-.166,.408),(.11,.094,.105),"ochre")
            self.volume((-.346,-.247,.37),(.058,.042,.036),"peach")
            for side in (-1,1):
                self.bead(-.346+.046*side,-.251,.428,.013,"black")
                self.bead(-.346+.099*side,-.15,.515,.037,"ochre")
        elif role=="gajalakshmi":
            for side in (-1,1):
                self.volume((side*.511,.03,.983),(.139,.108,.164),"basalt")
                self.volume((side*.611,-.03,.959),(.094,.04,.137),"basalt")
                self.arc(lambda t:(side*(.505-.258*t),-.095,.976+.344*t-.132*sin(tau*t)),
                         .034,"basalt",24)
                self.bead(side*.468,-.087,1.024,.014,"white")


def install_studies():
    palette=CourtImage()
    pairs={"gowri_shankar":("shiva","gauri"),"umashankar":("shiva","uma"),
           "vitthal_rakhmai":("vitthal","rakhmai"),"lakshmi_narayana":("narayana","lakshmi"),
           "kala_bhairava":("bhairava","yogeshwari")}
    clothes={"mahakali":"wine","katyayani":"green","tulja_bhavani":"red","krushna":"yellow",
             "gajalakshmi":"red","mahishasuramardini":"ochre","maruti":"red","jay":"teal",
             "vijay":"teal","bharata":"yellow","shatrughna":"green","gurudev_datta":"ochre",
             "ekamukhi_datta":"white","gajanan_maharaj":"white","shankaracharya":"ochre",
             "swami_samarth":"orange","nagmandir":"basalt","ravalnath":"white","shakambhari":"green"}
    other=("dashavatara","rama_panchayatana","khandoba","east_shani","shani_maruti",
           "nagai","niranjan_samadhi")
    for key in (*clothes,*pairs,*other):
        anchor=bpy.data.objects["Kolhapur_"+key]
        s=CourtImage(palette)
        scale=1.29 if key=="mahakali" else 1.0
        s.turned([(-anchor.location.z/scale if anchor.location.z<.21 else -.02,.46,.26),
                  (.045,.455,.25),(.074,.424,.225),(.115,.447,.239),(.121,.001,.001)],"basalt")
        if key=="dashavatara":
            s.avatars()
        elif key=="rama_panchayatana":
            s.ram_group()
        elif key=="khandoba":
            s.horse()
        elif key in other:
            s.votive(key)
        elif key=="nagmandir":
            for j in range(4):
                s.volume((0,0,.19+j*.085),(.405-j*.032,.211,.08),"basalt")
            for j in range(-2,3):
                z=1.299-.062*abs(j)
                s.arc(lambda t:(.169*j*t,.06*sin(pi*t),.394+(z-.394)*t),.066,"basalt",14)
                s.volume((.169*j,0,z),(.099,.061,.211),"basalt")
                s.volume((.169*j,-.076,z+.033),(.072,.067,.049),"basalt")
                for sign in (-1,1):
                    s.bead(.169*j+.035*sign,-.132,z+.049,.011,"gold")
        elif key in pairs:
            for j,role in enumerate(pairs[key]):
                start=len(s.vertices)
                s.figure(role,"yellow" if j==0 else "red")
                for i in range(start,len(s.vertices)):
                    x,y,z=s.vertices[i]
                    s.vertices[i]=(.674*x+(j-.5)*.506,.87*y,.861*z+.015)
        else:
            s.figure(key,clothes[key])
            s.side_animal(key)
            if key=="gajalakshmi":
                scale=.752
        obj=s.finish("RenderOnly_Kolhapur_Study_"+key,anchor.location,scale)
        obj.rotation_euler.z=anchor.rotation_euler.z
