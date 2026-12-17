"""Local frontal studies. X is lateral, -Y points out of the shrine."""
from math import sin, cos, pi, tau, exp, sqrt
from deity_detail import Sculpture, palette


class Relief(Sculpture):
    def __init__(self):
        super().__init__()
        self.p = palette(self)
        self.p["peach"] = self.material("OchrePaste", (.65,.361,.166), 0,.72)
        self.p["wine"] = self.material("MulberryVelvet", (.205,.007,.02), 0,.65)
        self.p["teal"] = self.material("GlazedMalachite", (.009,.068,.065), .13,.34)

    def bead(self,x,y,z,r,c):
        self.ellipsoid((x,y,z),(r,r*.85,r), self.p[c],10,6)

    def flower(self,x,y,z,r,c,heart,n=8):
        for j in range(n):
            a=tau*j/n
            def petal(v):
                v.x,v.z=v.x*cos(a)-v.z*sin(a), v.x*sin(a)+v.z*cos(a)
                return v
            self.ellipsoid((x+r*.57*cos(a),y,z+r*.57*sin(a)),
                           (.48*r,.24*r,.24*r),self.p[c],10,6,petal)
        self.bead(x,y-.21*r,z,.35*r,heart)

    def arc(self,fn,r,c,n=36):
        self.tube([fn(i/n) for i in range(n+1)],r,self.p[c])

    def eye(self,x,y,z,w,h,side):
        def point(t):
            return x+side*w*cos(t),y+.22*h*cos(t)**2,z+h*(sin(t)+.17*cos(t))
        def shape(v):
            u=v.x/w
            v.z=v.z*(1-.58*u*u)+side*.17*h*u
            v.y+=.22*h*u*u
            return v
        self.ellipsoid((x,y,z),(w,.40*h,h),self.p['eye'],36,20,shape)
        self.ellipsoid((x,y-.35*h,z),(.69*h,.24*h,.81*h),self.p['black'],24,16)
        self.bead(x-.21*h,y-.59*h,z+.32*h,.145*h,'white')
        for sign in (-1,1):
            def lid(t):
                u,d,b=point(sign*pi*t)
                return u,d-.15*h,b-.58*h*sin(sign*pi*t)*cos(pi*t)**2
            self.arc(lid,h*(.24 if sign==1 else .135),'black')

    def panel(self,fn,rows,cols,color):
        start=len(self.vertices)
        for j in range(rows+1):
            for i in range(cols+1):
                self.vertices.append(fn(i/cols,j/rows))
                if i and j:
                    k=len(self.vertices)-1
                    self.faces.append((k-cols-2,k-cols-1,k,k-1))
                    self.face_materials.append(self.p[color])

    def install(self,name,origin,scale=1):
        obj=self.finish(name,origin,scale)
        obj.rotation_euler.z=pi/2
        return obj


def ambabai_relief():
    # Decorated Ambabai photograph, contrasting paste, nath and floral strings.
    s=Relief()
    for side in (-1,1):
        s.eye(side*.054,-.154,1.638,.037,.014,side)
        s.flower(.143*side,-.132,1.555,.027,'gold','green')
        for j in range(21):
            t=j/20
            s.flower(side*(.172+.104*sin(t*pi)), -.195-.043*t,
                     1.755-.79*t,.032,'yellow' if j%7<2 else 'white','yellow',6)
        for j in range(14):
            a=j*pi/13
            s.flower(side*(.56+.061*cos(a)),.172,1.54+.083*sin(a),.022,'gold','red')
    for i in range(10):
        a=pi*i/9
        s.bead(.027+.011*sin(a),-.186,1.583-.031*i/9,.005,'gold')
    s.bead(.028,-.191,1.552,.006,'white')
    s.panel(lambda u,v:((2*u-1)*(.127-.019*v),-.147+.034*(2*u-1)**2,1.666+.072*v+.011*(2*u-1)**2),12,44,'peach')
    s.ellipsoid((0,-.155,1.704),(.026,.006,.029),s.p['red'])
    s.panel(lambda u,v:((u-.5)*.045*(1-v),-.159,1.715+.027*v),5,8,'red')
    s.bead(0,-.154,1.673,.007,'red')
    # Brocade falls from the waist in a radiating fan.
    def fan(u,v):
        t=2*u-1
        return t*(.057+.152*v),-.189-.051*v-.013*cos(14*pi*u)+.026*t*t,1.016-.694*v+.03*t*t*v
    s.panel(fan,24,112,'wine')
    for j in range(8):
        s.arc(lambda v:fan(j/7,v),.004,'gold')
    for j in range(4):
        s.arc(lambda u:fan(u,.89+j*.032),.005,'gold',96)
    for j in range(5):
        for i in range(7):
            x,y,z=fan((i+.5)/7,.23+.142*j)
            s.flower(x,y-.012,z,.011,'gold','red',6)
    for j in range(17):
        t=j/8-1
        s.flower(t*.197,-.219+.052*t*t,1.023+.032*t*t,.018,'gold','green' if j%2 else 'red')
    s.flower(0,-.213,1.153,.054,'gold','red',12)
    for i in range(27):
        a=pi*i/26
        s.flower(.655*cos(a),.154,1.19+.891*sin(a),.054,'gold','wine')
    s.finish("Ambabai_Alankara_Brocade")


def renuka_relief(origin):
    # Nanded district face image. The black outer corners sweep to the temples.
    s=Relief()
    for side in (-1,1):
        s.eye(side*.205,-.318,.824,.086,.04,side)
        s.panel(lambda u,v:(side*(.242+.195*u),-.314+.126*u*u,
                            .821+.045*sin(pi*u)+.05*(1-u)*(v-.55)),8,36,'black')
        for j in range(16):
            s.flower(side*(.657+.027*sin(pi*j/15)),-.156,.29+.054*j,.038,
                     'white' if j%6<4 else 'wine','yellow',6)
        for i in range(3):
            s.arc(lambda t:(side*(.53-.31*t),-.051-.167*t,
                            .66-.47*t-.092*sin(pi*t)-.023*i),.009,'gold')
    def paint(x,z):
        dz=z-.67
        front=.27*sqrt(1-(x/.53)**2-(dz/.59)**2)+.092*exp(-(x/.12)**2-((dz+.09)/.15)**2)
        return x,-front-.019,z
    s.panel(lambda u,v:paint((2*u-1)*.048*(1-abs(2*v-1)),.526+.178*v),20,10,'red')
    for dx,dz in ((0,.037),(-.019,0),(.019,0),(0,-.037)):
        s.bead(*paint(dx,.615+dz),.007,'yellow')
    s.arc(lambda t:(.54*cos(pi*t),-.123,1.21+.25*sin(pi*t)),.021,'gold')
    for j in range(21):
        a=pi*j/20
        s.flower(.54*cos(a),-.159,1.21+.25*sin(a),.031,'gold','red' if j%2 else 'green')
    obj=s.finish('Renuka_Painted_Diamond_Mala',origin)
    obj.scale.z=1.524/1.18
    s=Relief()
    # Repeating four-lobed tile background behind the mask.
    s.panel(lambda u,v:((u-.5)*2.34,4.65,.74+2.41*v),4,4,'teal')
    for j in range(13):
        for i in range(12):
            if 3<=i<=8 and 1<=j<=8:
                continue
            def tile(t):
                r=.079+.017*cos(4*tau*t)
                return .19*(i-5.5)+r*cos(tau*t),4.632,.84+j*.184+r*sin(tau*t)
            s.arc(tile,.006,'silver',24)
            s.bead(.19*(i-5.5),4.624,.84+j*.184,.014,'white')
    for side in (-1,1):
        for i in range(14):
            s.flower(.955*side,1.647,.625+.176*i,.074,'silver','gold')
    for j in range(11):
        s.flower(.184*(j-5),1.642,3.202,.078,'silver','gold')
    s.finish('Renuka_Repousse_Jambs_Tilework')


def harsiddhi_relief(tag,origin,scale):
    # Harsiddhi gallery, low sindoor mukha framed by a steep metal headdress.
    s=Relief()
    for side in (-1,1):
        s.eye(side*.185,-.287,.043,.119,.044,side)
        s.flower(side*.456,-.197,.019,.086,'gold','red',10)
        for j in range(3):
            s.bead(side*(.456+.045*(j-1)),-.198,-.089+.019*abs(j-1),.023,'white')
        for j in range(15):
            s.flower(side*(.492+.049*sin(pi*j/14)),-.095,.39-.052*j,.044,
                     'yellow' if j%6<3 else 'white','red',6)
        s.arc(lambda t:(side*(.061+.27*t),-.246+.065*t*t,.133+.052*sin(pi*t)-.037*t),.018,'black')
    def crown(u,v):
        t=u*2-1
        return (.46-.36*v)*t,-.135+.119*t*t+.025*v,.335+.102*(1-t*t)+.59*v
    s.panel(crown,24,52,'silver')
    for j in range(5):
        s.arc(lambda u:crown(u,.235*j),.016,'gold')
        n=13-2*j
        for i in range(n):
            x,y,z=crown((i+.5)/n,.083+.224*j)
            s.flower(x,y-.019,z,.041,'silver','green' if i%2 else 'red',6)
    s.flower(0,-.195,.652,.134,'gold','red',12)
    s.flower(0,-.117,1.069,.088,'gold','red')
    s.arc(lambda t:(.138*cos(tau*t),-.213,.307+.072*sin(tau*t)),.012,'gold')
    s.bead(0,-.245,.304,.046,'red')
    for i in range(9):
        a=pi*(i+1)/10
        s.bead(-.093+.072*cos(a),-.352,-.136-.068*sin(a),.013,'white')
    s.install(tag+'_Repousse_Mukuta',origin,scale)


def biraja_relief(origin):
    # The district's dark-faced dressing, with shoulder-spanning pleated cloth.
    s=Relief()
    for side in (-1,1):
        s.eye(.066*side,-.406,1.842,.043,.021,side)
        s.arc(lambda t:(side*(.014+.106*t),-.406+.041*t*t,1.873+.027*sin(pi*t)-.006*t),.008,'black')
        s.flower(side*.168,-.357,1.754,.043,'gold','red')
        for i in range(3):
            s.bead(side*(.17+.021*(i-1)),-.363,1.694+.01*abs(i-1),.012,'white')
        for i in range(9):
            a=i*pi/8
            s.flower(side*(.196+.18*sin(a)),-.336,1.793+.207*cos(a),
                     .046,'white' if i%3 else 'wine','yellow',6)
        # Circular embroidered medallions on the two raised wings.
        s.flower(side*.633,.327,2.402,.108,'gold','wine',12)
        for i in range(22):
            a=tau*i/22
            s.bead(side*.633+.122*cos(a),.321,2.402+.122*sin(a),.013,'white')
        for j in range(10):
            t=j/9
            s.flower(side*(1.28-1.15*t),-.326,1.93-1.42*t,.037,'gold','red',6)
    s.flower(0,-.399,1.931,.036,'gold','red')
    s.flower(0,-.33,2.091,.061,'gold','red',10)
    for i in range(11):
        a=pi*i/10
        s.bead(.05+.035*cos(a),-.427,1.755-.033*sin(a),.006,'gold')
    s.arc(lambda t:(.048+.034*cos(tau*t),-.425,1.755+.034*sin(tau*t)),.004,'silver')
    s.arc(lambda t:(.105*(t-.5),-.413+.026*(2*t-1)**2,1.704+.011*sin(tau*t)**2),.008,'red')
    s.arc(lambda t:(.099*(t-.5),-.412+.026*(2*t-1)**2,1.704-.013*sin(pi*t)),.009,'red')
    for row in range(3):
        s.arc(lambda t:(.217*cos(pi*t),-.39-.039*sin(pi*t),1.6-(.052+.047*row)*sin(pi*t)),.009,'gold')
    s.flower(0,-.461,1.463,.052,'gold','green',10)
    for i in range(23):
        a=pi*(i+.5)/23
        s.flower(1.553*cos(a),-.398,2.2+.809*sin(a)-.044*sin(8*a)**2,.051,'gold','wine',6)
    s.install('Biraja_Darshan_Jeweled_Brocade',origin)


def bagala_panel(origin,key,variant=0,door=False):
    """Interpretive low relief. Inditales identifies the subjects, not their details."""
    s=Relief()
    def tone(name,stone,wood):
        # Warm worn ridges contrast with the deep stone and timber recesses.
        s.p[name]=s.material('Bagala_'+('Timber_' if door else 'Schist_')+name,
                             wood if door else stone,0,.78)
    tone('ground',(.074,.058,.047),(.16,.045,.011))
    tone('ridge',(.202,.162,.119),(.46,.181,.046))
    tone('worn',(.331,.251,.174),(.68,.314,.083))
    tone('cut',(.021,.016,.014),(.066,.014,.003))
    def mass(x,d,h,w,b,r,c='ridge'):
        s.ellipsoid((x,-d,h),(w,b,r),s.p[c],12 if door else 22,8 if door else 14)
    def path(points,r,c='ridge'):
        s.tube([(x,-d,z) for x,d,z in points],r,s.p[c],6 if door else 9)
    def profile(rings):
        # A carved silhouette through shoulders, rib cage, narrow waist and hips.
        count=16 if door else 32
        for i,(h,w,d,b) in enumerate(rings):
            for j in range(count):
                a=tau*j/count
                k=len(s.vertices)
                s.vertices.append((w*cos(a),-d-b*sin(a),h))
                if i:
                    nxt=k+1 if j<count-1 else k+1-count
                    s.faces.append((k-count,nxt-count,nxt,k))
                    s.face_materials.append(s.p['ridge'])
    for side in (-1,1):
        for u,d,r,c in ((.342,.101,.016,'ridge'),(.306,.104,.009,'worn')):
            path([(side*u,d,-.043),(side*u,d,.765),(side*(u-.025),d,.79)],r,c)
        for i in range(5 if door else 9):
            h=.073+i*(.157 if door else .079)
            s.bead(side*.326,-.113,h,.013,'worn')
        for j in range(2):
            s.arc(lambda t:(side*(.264-j*.025)*cos(pi*t/2),-.111,.489+(.257-j*.022)*sin(pi*t/2)),
                  .011,'worn' if j else 'ridge',18)
        if not door:
            s.flower(side*.248,-.11,.717,.047,'ridge','worn',7)
            for j in range(6):
                a=pi*(j+.5)/12
                s.bead(side*.282*cos(a),-.112,.489+.277*sin(a),.011,'worn')
    for h in (-.042,.01,.749,.782):
        path([(-.335,.108,h),(.335,.108,h)],.013 if h<.1 else .008,'ridge')
    for j in range(-4,5):
        mass(j*.058,.135,.046,.029,.026,.036,'worn')
    for h in (.014,.083):
        path([(-.286,.139,h),(.286,.139,h)],.013)
    mass(0,.108,.539,.173,.023,.177,'ground')
    s.arc(lambda t:(.168*cos(tau*t),-.134,.537+.172*sin(tau*t)),.009,'worn',32)
    profile([(.142,.08,.134,.03),(.20,.145,.13,.057),(.27,.128,.136,.056),
             (.316,.088,.133,.047),(.391,.128,.136,.066),(.432,.151,.134,.052),
             (.461,.09,.132,.04),(.473,.042,.141,.036),(.51,.04,.14,.03)])
    profile([(.466,.015,.163,.021),(.476,.042,.161,.041),(.504,.061,.156,.05),
             (.54,.075,.154,.057),(.594,.072,.148,.05),(.62,.05,.145,.041)])
    mass(0,.212,.529,.012,.015,.026,'worn')
    mass(0,.221,.513,.017,.011,.009)
    path([(-.025,.207,.495),(0,.214,.492),(.025,.207,.495)],.005,'cut')
    mass(0,.213,.563,.009,.005,.013,'red' if not door else 'worn')
    for side in (-1,1):
        for h,c,r in ((.54,'cut',.006),(.556,'ridge',.008)):
            path([(side*.012,.214,h),(side*.032,.212,h+.006),(side*.056,.197,h+.002)],r,c)
        mass(.033*side,.214,.538,.012,.005,.004,'worn')
        mass(.081*side,.164,.521,.017,.016,.034)
        mass(.087*side,.184,.488,.016,.012,.022,'worn')
        # Folded legs and separately carved hems.
        mass(side*.129,.155,.154,.114,.054,.067)
        path([(side*.197,.174,.153),(side*.124,.201,.129),(-side*.042,.21,.157)],.032)
        for j in range(3):
            path([(side*(.217-.02*j),.196,.17),(side*(.17-.021*j),.21,.149),
                  (side*(.116-.022*j),.224,.136)],.005,'worn')
        # Hands rest on the knees, with a slight variation on the wooden panels.
        lift=.062 if door and (variant+(side==1))%3==0 else 0
        path([(side*.113,.145,.424),(side*.159,.151,.39),(side*.196,.152,.279),
              (side*.165,.188,.228+lift)],.032)
        mass(side*.151,.201,.22+lift,.032,.019,.023,'worn')
        path([(side*.149,.18,.368),(side*.179,.18,.378)],.009,'worn')
        path([(side*.157,.198,.261+lift*.63),(side*.193,.194,.25+lift*.63)],.008,'worn')
        if not door:
            for i in range(3):
                path([(side*(.144+i*.011),.22,.222),(side*(.135+i*.011),.217,.205)],.003,'ridge')
    for j in range(2 if door else 3):
        s.arc(lambda t:(.098*cos(pi*t),-.18-.034*sin(pi*t),.447-(.045+.032*j)*sin(pi*t)),.007,'worn',18)
    for j in range(4):
        s.arc(lambda t:(.111*cos(pi*t),-.156-.047*sin(pi*t),.296-.02*j-.041*sin(pi*t)),.006,'worn',16)
    # Different crest and hair outlines without imposing unrecorded attributes.
    style=variant%3
    for j in range(4):
        mass(0,.146,.596+j*.027,.089-j*(.012+.005*style),.048,.032)
        path([(-.07+j*.013,.178,.597+j*.027),(0,.202,.589+j*.027),
              (.07-j*.013,.178,.597+j*.027)],.006,'worn')
    for side in (-1,1):
        for j in range(4+style*2):
            mass(side*(.083+.012*style+.008*sin(j*1.3)),.132,.605-.023*j,.023,.023,.029,'ground')
    if not door:
        s.flower(0,-.204,.611,.021,'worn','red')
        s.flower(0,-.214,.336,.019,'worn','ground')
    obj=s.finish(key,origin,.34 if door else 1)
    obj.rotation_euler.z=pi/2 if door else -pi/2
