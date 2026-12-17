"""Original devotional studies. Proportions and ornament are interpretive.
See research/2026-11-16/deity_assets for the three photographed adornments
and the Jogulamba Gadwal district description for the fierce form.
"""
from math import sin, cos, pi, tau, sqrt, exp
from random import Random


def fabric(s, rows, columns, point, color):
    """A continuous panel with color changes at woven borders."""
    first = len(s.vertices)
    for j in range(rows+1):
        for i in range(columns+1):
            s.vertices.append(point(i/columns, j/rows))
            if i and j:
                k = first+j*(columns+1)+i
                s.faces.append((k-columns-2,k-columns-1,k,k-1))
                s.face_materials.append(color(i, j))


def pleats(s, width, depth, hem, waist, silk, border, accent):
    def panel(u,v):
        a = (u-.5)*3.67
        r = 1-.54*v*v + .055*cos(24*a+.75*v) + .019*cos(48*a+v)
        return (width*r*sin(a), -.032-depth*r*cos(a),
                hem+(waist-hem)*v+.051*sin(a)**2-.009*cos(24*a)*(1-v))
    fabric(s,32,216,panel,lambda i,j: border if j in (1,3,4,7,30,32)
           or (j in (5,6) and i%6==0) else accent if j<=6 else silk)


def portrait(s,p,z0,y0,w,h,depth,style):
    fierce = style=='jogu'
    g = p['gold']
    stone = s.material('Chamundi_ChasedGold',(.83,.46,.135),.62,.34) if style=='chamu' else p['black']
    inlay = s.material('Kajal',(.004,.003,.005),0,.28)
    lip = s.material('Lac',(.31,.009,.009),.18,.35)
    def shape(v):
        return 1-.26*max(0,-v)**1.35
    def relief(x,z):
        def lobe(cx,cz,rx,rz):
            return exp(-((abs(x)-cx)/rx)**2-((z-cz)/rz)**2)
        return (.19*lobe(0,.02,.132,.38)+.289*lobe(0,-.184,.15,.12)
                +.124*lobe(.15,-.197,.079,.069)+.098*lobe(.475,-.176,.249,.25)
                +.092*lobe(.403,.305,.33,.11)-.081*lobe(.39,.112,.252,.135)
                +.103*lobe(0,-.425,.33,.203)+.158*lobe(0,-.709,.31,.175))
    def carve(v):
        x,z = v.x/w,v.z/h
        v.x *= shape(z)
        if v.y<0:
            v.y -= depth*relief(v.x/w,z)*min(1,-v.y/depth*4)
        return v
    s.ellipsoid((0,y0,z0),(w,depth,h),stone,128,90,carve)
    def pt(x,z,b=0):
        return (w*x,y0-depth*(sqrt(max(0,1-(x/shape(z))**2-z*z))+relief(x,z)+b),z0+h*z)
    def gem(x,z,r,c,b=.032):
        s.ellipsoid(pt(x,z,b),(r*w,.51*r*w,r*w),c,18,10)
    for sign in (-1,1):
        def lid(t,f):
            x = .412+.295*t
            z = .116+.042*t+f*(.166 if fierce else .109)*(1-t*t)**(.55 if fierce else .85)
            return pt(sign*x,z,.019+.13*(1-t*t)*(1-f*f))
        fabric(s,16,36,lambda u,v:lid(2*u-1,2*v-1),lambda i,j:p['silver'] if fierce else p['eye'])
        for f in (-1,1):
            line = [lid(i/24,f) for i in range(-24,25)]
            s.tube(line,w*.035,g if style!='chamu' else inlay)
            s.tube([(x,y-w*.026,z) for x,y,z in line],w*.014,inlay)
        gem(sign*.408,.115,.119 if fierce else .093,inlay,.165)
        gem(sign*.382,.14,.026,p['eye'],.225)
        for layer in range(2 if style=='mani' else 1):
            s.tube([pt(sign*(.406+.319*t),.269+.104*(1-t*t)+.034*t+.053*layer,.029)
                    for t in [i/16 for i in range(-16,17)]],w*.026,
                   p['white'] if layer else inlay if style=='chamu' else g)
        gem(sign*.123,-.236,.032,inlay)
        s.rosette((sign*w*1.045,y0-depth*.49,z0-.253*h),.21*w,g,p['red'])
        for j in range(5):
            a = pi*j/4
            s.ellipsoid((sign*w*(1.045+.157*cos(a)),y0-depth*.52,z0-h*(.42+.1*sin(a))),
                        (w*.052,w*.048,w*.078),p['white'],10,6)
    for top in (-1,1):
        def mouth(u,v):
            x=2*u-1
            line=-.426+.049*x*x
            thick=(.046+.028*sin(pi*abs(x))) if top==1 else .081
            return pt(.306*x,line+top*v*thick*(1-x*x),.026+.07*sin(pi*v)*(1-x*x))
        fabric(s,8,36,mouth,lambda i,j:lip if j>1 else inlay)
    gem(0,.434,.125 if fierce else .088,p['yellow'] if fierce else g)
    gem(0,.434,.081 if fierce else .059,p['red'],.081)
    if fierce:
        fabric(s,24,20,lambda u,v:((2*u-1)*w*.176*(1-.23*v),
               y0-depth*(1.12-.22*v+.046*cos((2*u-1)*5)),
               z0-h*(.433+.355*v-.073*(2*u-1)**2)),lambda i,j:lip if i in (10,11) else p['red'])
    s.tube([(.202*w+.134*w*cos(tau*i/32),y0-depth*1.35,z0+h*(-.277+.111*sin(tau*i/32)))
            for i in range(33)],.018*w,g)
    s.rosette((.239*w,y0-depth*1.39,z0-.352*h),.077*w,g,p['red'],6)


def strand(s, path, r, count, colors, seed):
    """Irregular double rows of lobed blossoms on a binding thread."""
    rng = Random(seed)
    s.tube([path(i/count) for i in range(count+1)],r*.59,colors[0],8)
    for i in range(count):
        x,y,z = path(i/(count-1))
        a,b,c = path((i+.1)/(count-1))
        length = max(.00001, sqrt((a-x)**2+(c-z)**2))
        for side in (-1,1):
            t = side*r*rng.uniform(.29,.56)/length
            cx,cy,cz = x+t*(c-z),y-r*rng.uniform(.22,.6),z-t*(a-x)
            phase = rng.random()*tau
            radius = r*rng.uniform(.61,.86)
            def flower(u,v):
                angle = tau*u+phase
                k = radius*sin(pi*v)*(.87+.19*cos(5*angle))
                return (cx+k*cos(angle), cy+radius*(.75*cos(pi*v)+.16*sin(angle*5)*sin(pi*v)),
                        cz+k*sin(angle))
            fabric(s,5,15,flower,lambda j,k: colors[(i//5)%len(colors)])


def mala(s,width,top,low,y,r,colors,seed):
    def path(t):
        x=2*t-1
        return (x*width*(1.33-.33*x*x),y+.084*x*x,low+(top-low)*abs(x)**1.65)
    strand(s,path,r,int(2.45*((top-low)**2+width**2)**.5/r),colors,seed)


def necklace(s,p,width,top,low,y,metal):
    def chain(t):
        return (width*t,y+.073*t*t,low+(top-low)*t*t)
    s.tube([chain(i/32) for i in range(-32,33)],.009,metal)
    for i in range(-14,15):
        x,b,z=chain(i/14)
        s.ellipsoid((x,b-.006,z),(.012,.012,.014),metal,10,6)
    s.rosette((0,y-.018,low),.047,metal,p['red'],10)
    for i in range(-3,4):
        s.ellipsoid((i*.011,y-.02,low-.055+.0021*i*i),(.006,.006,.011),p['white'],8,5)


def crown(s,p,base,width,height,metal):
    def profile(v):
        return width*(1-.78*v**1.5+.039*cos(12*pi*v))
    def shell(u,v):
        a=tau*u
        r=profile(v)*(1+.028*cos(28*a))
        return (r*sin(a),-.038-.78*r*cos(a),base+height*v)
    fabric(s,48,112,shell,lambda i,j: metal)
    for j in range(7):
        t=j/6
        r=profile(t)
        s.tube([shell(i/72,t) for i in range(73)],.006,metal)
        n=int(12*r/width)
        for k in range(-n,n+1):
            a=k*1.47/n
            s.ellipsoid((r*sin(a),-.044-.78*r*cos(a),base+t*height),
                        (.008,.007,.009),p['red'] if k%4==0 else metal,10,5)
    s.rosette((0,-.053-.78*profile(.33),base+.33*height),width*.254,metal,p['red'],9)
    s.ellipsoid((0,-.038,base+height+.018),(.021,.021,.036),metal)
