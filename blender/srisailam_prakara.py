"""Srisailam. Mallik et al., Ancient Asia, 2025, figs. 2–5 and 9.

Relative locations and carving motifs follow the plates. The gate section,
ashlar joints and individual panel offsets are interpretive dimensions.
"""

import math
import random

import bpy

from deity_detail import Sculpture


class Masonry:
    """Batch planar masonry profiles with hard edges and separate materials."""

    def __init__(self, materials):
        self.materials = materials
        self.points = []
        self.faces = []
        self.indices = []

    def course(self, x, y, z, width, depth, sections, mat=0):
        first = len(self.points)
        for dz, w, d in sections:
            for sx, sy in ((-1,-1), (1,-1), (1,1), (-1,1)):
                self.points.append((x + sx*width*w/2, y + sy*depth*d/2, z + dz))
        self.faces.append(tuple(first + i for i in (3,2,1,0)))
        for level in range(len(sections)-1):
            base = first + level*4
            for i in range(4):
                a, b = base+i, base+(i+1)%4
                self.faces.append((a,b,b+4,a+4))
        self.faces.append(tuple(range(len(self.points)-4, len(self.points))))
        self.indices.extend([mat] * (2 + 4*(len(sections)-1)))

    def block(self, x, y, bottom, width, depth, height, mat=0):
        self.course(x, y, bottom, width, depth, [(0,1,1),(height,1,1)], mat)

    def finish(self, name, position, angle=0):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        for material in self.materials:
            mesh.materials.append(material)
        mesh.polygons.foreach_set('material_index', self.indices)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler.z = angle


def east_rajagopura(origin, width, depth, height, levels, materials):
    """Five actual recesses through the tower, stepped bays and barrel ridge."""
    surfaces = [materials[key] for key in ('ochre','gopura_shadow','gold_hi','gold')]
    stone = Masonry(surfaces)
    detail = Sculpture()
    detail.materials.extend(surfaces)
    # Lower storeys are taller. A complete sill and head span each opening.
    steps = [1 - .138*i for i in range(levels)]
    bottom = 0
    for i, weight in enumerate(steps):
        h = height * weight/sum(steps)
        w = width * (1 - .113*i)
        d = depth * (1 - .108*i)
        window = w * .071
        wing = (w*.92-window)/2
        stone.course(0,0,bottom,w,d,[(0,1,1),(.057*h,1.014,1.04),
                                     (.092*h,.948,.98),(.16*h,.94,.96)])
        for sign in (-1,1):
            px = sign*(window+wing)/2
            stone.block(px,0,bottom+.15*h,wing,d*.90,.535*h)
            for side in (-1,1):
                # Two projecting pavilion bays border the central opening,
                # followed by the repeated small columns along the wings.
                for f, span in ((.102,.121),(.372,.135)):
                    bx = sign*w*f
                    by = side*d*.465
                    stone.course(bx,by,bottom+.13*h,w*span,d*.147,
                                 [(0,1,1),(.11*h,.974,.99),(.465*h,.92,.90),
                                  (.50*h,1.12,1.03),(.56*h,.98,.97),(.66*h,.43,.57)])
                    for k in (-1,1):
                        stone.block(bx+k*span*w*.38,side*d*.54,bottom+.175*h,
                                    w*.014,d*.042,.39*h)
                    # The small cusped arch and raised crest stand proud of
                    # the underlying moulded bay on the frontal plate.
                    points = [(bx + .035*w*math.cos(a),side*.54*d,
                               bottom + h*(.44+.13*math.sin(a)))
                              for a in (math.pi*j/12 for j in range(13))]
                    detail.tube(points, .014*h, 1)
                    detail.ellipsoid((bx,side*.55*d,bottom+.572*h),(.015*w,.05,.044*h),0,12,7)
                for j in range(12):
                    dx = sign*w*(.052+j*.036)
                    dy = side*d*.465
                    stone.course(dx,dy,bottom+.125*h,.022*w,.07*d,
                                 [(0,1,1),(.05*h,1.13,1.1),(.085*h,.66,.72),
                                  (.362*h,.66,.72),(.39*h,.92,1),(.415*h,1.27,1.18)])
                for j in range(15):
                    stone.block(sign*w*(.05+.028*j),side*.495*d,
                                bottom+.648*h,w*.016,d*.088,.071*h,1)
        stone.course(0,0,bottom+.665*h,w,d,
                     [(0,.922,.925),(.067*h,1.003,1.06),(.112*h,1.008,1.082),
                      (.155*h,.951,.956),(.184*h,.94,.94),(.234*h,.891,.90),
                      (.335*h,.863,.866)])
        stone.block(0,0,bottom+.783*h,w*.989,d*1.056,.024*h,1)
        # Corner shrines interrupt the parapet on both long elevations.
        for side in (-1,1):
            for sign in (-1,1):
                for f in (.224,.406):
                    stone.course(sign*f*w,side*d*.443,bottom+.822*h,.109*w,.152*d,
                                 [(0,1,1),(.063*h,1,1),(.085*h,1.12,1.05),
                                  (.136*h,.91,.93),(.219*h,.28,.49)])
        bottom += h
    # A projecting cornice supports the curved ridge, with a scroll at each end.
    ridge_w, ridge_d = width*.466, depth*.49
    stone.course(0,0,height,ridge_w,ridge_d,[(0,1,1),(.24,1.07,1.10),(.40,.98,1)])
    stone.course(0,0,height+.40,ridge_w,ridge_d,
                 [(1.45*math.sin(i*1.47/12),.97,math.cos(i*1.47/12)) for i in range(13)])
    for sign in (-1,1):
        for side in (-1,1):
            detail.tube([(sign*ridge_w*.44,side*ridge_d*.32,height+.49),
                         (sign*ridge_w*.50,side*ridge_d*.23,height+1.25),
                         (sign*ridge_w*.47,side*ridge_d*.15,height+2.06),
                         (sign*ridge_w*.399,side*ridge_d*.157,height+2.14),
                         (sign*ridge_w*.407,side*ridge_d*.176,height+1.75)],.17,0,10)
    for i in range(-2,3):
        x = i*ridge_w*.159
        size = 1.18 if i == 0 else 1
        for z, radius, vertical, slot in ((1.85,.28,.13,3),(2.12,.144,.24,3),
                                           (2.37,.305,.255,2),(2.59,.19,.082,3),
                                           (2.74,.122,.172,2),(2.94,.078,.13,3)):
            detail.ellipsoid((x,0,height+1.8+(z-1.8)*size),
                             (radius*size,radius*size,vertical*size),slot,16,10)
    stone.finish('East_Rajagopura_Five_Storeys_renderonly',origin)
    detail.finish('East_Rajagopura_Scrolls_And_Five_Kalashas_renderonly',origin)


def inscribed_courses(name, center, length, axis, m):
    """Staggered stone courses and alternating curved/flat crenellations, fig. 3."""
    rng = random.Random(name+str(center))
    masonry = Masonry([m['wall'],m['granite'],m['trim'],m['redstone']])
    side = 1 if name.startswith(('North','East')) else -1
    if axis == 'y':
        side = -side
    for j in range(7):
        z = .895+.526*j
        cursor = -length/2
        while cursor < length/2-.03:
            span = min(rng.uniform(1.13,2.47),length/2-cursor)
            masonry.block(cursor+span/2,side*.73,z,span-.018,rng.uniform(.091,.114),.512,
                          rng.choice([0,0,0,2,2,1,3]))
            cursor += span
    count = max(1,round(length/.99))
    for step in range(count):
        x = (step+.5)*length/count-length/2
        profile = [(0,1,1),(.38,1,1)]
        if step%2 == 0:
            profile.extend([(.38+.207*math.sin(a),math.cos(a),1)
                            for a in (k*1.53/7 for k in range(1,8))])
        else:
            profile.extend([(.518,1,1),(.54,.91,.95)])
        masonry.course(x,0,5.115,.621,.88,profile,rng.choice([0,0,1,2]))
    masonry.finish(name+'_Ashlar_And_Merlons_renderonly',(*center,0),math.pi/2 if axis=='y' else 0)


def siddha_panels(m, register):
    """Two specific third-register compositions, seen from the outer promenade."""
    for name, position, turn, landing, width in (
        ('North_Siddha_Panel',(-31.8,100.812,1.945),math.pi,(-31.8,102.79,.02),1.43),
        ('East_Siddha_Panel',(75.012,7.45,1.945),math.pi/2,(77.05,7.45,.02),1.85),
    ):
        frame = Masonry([m['granite'],m['trim']])
        frame.block(0,.012,0,width,.079,.528)
        for sign in (-1,1):
            frame.block(sign*(width/2-.026),-.028,0,.052,.094,.528,1)
        for height in (0,.484):
            frame.block(0,-.028,height,width,.094,.044,1)
        frame.finish(name+'_Rebate_renderonly',position,turn)
        s = Sculpture()
        s.materials.extend((m['trim'],m['wall'],m['granite']))
        if name.startswith('North'):
            # Fig. 5. Left attendant, tilted vessel over a narrow-necked
            # cauldron on legs, and the seated figure with radiating locks.
            seated(s,.375,1,True)
            attendant(s,-.374,1)
            vessel(s,-.038,.132,.113)
            vessel(s,-.203,.262,.052)
            for sign in (-1,1):
                s.tube([(-.038+sign*.066,-.056,.129),(-.038+sign*.101,-.057,.049)],.014,0)
        else:
            # Fig. 9. Ascetic at left, staff bearer, a smaller figure with
            # raised hands and three columns of stacked vessels to the right.
            seated(s,-.486,-1,False)
            attendant(s,-.019,-1)
            s.tube([(-.372,-.080,.315),(.04,-.08,.39)],.012,0)
            head(s,.23,.272,-1,.78)
            s.ellipsoid((.249,-.051,.172),(.041,.027,.079),0,13,9)
            for sign in (-1,1):
                s.tube([(.25+sign*.018,-.05,.156),(.25+sign*.029,-.056,.057)],.019,0)
                s.tube([(.24+sign*.022,-.055,.207),(.18,-.073,.198),
                        (.144,-.074,.274)],.015,0)
            vessel(s,-.305,.062,.063)
            for i in range(3):
                for j in range(4):
                    vessel(s,.456+.153*i,.051+.077*j,.069-.007*j)
        obj = s.finish(name+'_Sculpted_Figures_renderonly',position)
        obj.rotation_euler.z = turn
        register(name,(*position[:2],position[2]+.26),landing)


def head(s,x,z,sign,scale=1):
    s.ellipsoid((x,-.061,z),(.053*scale,.035,.063*scale),0,16,10)
    s.ellipsoid((x+sign*.042*scale,-.088,z),(.015,.013,.019),0,10,6)
    s.ellipsoid((x+sign*.022*scale,-.096,z+.013),(.009,.005,.004),2,10,6)
    s.ellipsoid((x-sign*.047*scale,-.087,z-.012),(.015,.010,.022),0,10,7)
    s.tube([(x-sign*.012,-.096,z-.023),(x+sign*.028,-.091,z-.024)],.003,1,6)


def vessel(s,x,z,radius):
    s.ellipsoid((x,-.054,z+radius*.42),(radius,.036,radius*.66),0,14,9)
    s.ellipsoid((x,-.060,z+radius*1.01),(radius*.59,.032,radius*.145),1,14,7)
    s.ellipsoid((x,-.064,z+radius*1.155),(radius*.68,.029,radius*.10),0,14,6)


def seated(s,x,side,radiating):
    head(s,x,.368,-side)
    for i in range(13 if radiating else 5):
        if radiating:
            a = -1.12+i*.247
            dx,dz = math.cos(a),math.sin(a)
            points = [(x+dx*r,-.048,.367+dz*r*.916) for r in (.043,.068,.112)]
        else:
            points = [(x-.031,-.056,.396-i*.011),(x-.113,-.047,.400-i*.018),
                      (x-.192,-.048,.348-i*.021),(x-.228,-.043,.297-i*.02)]
        s.tube(points,.009,0,7)
    s.ellipsoid((x,-.054,.253),(.080,.042,.11),0,16,12)
    for sign in (-1,1):
        s.ellipsoid((x+sign*.082,-.065,.131),(.126,.036,.045),0,16,10)
        s.tube([(x+sign*.176,-.076,.137),(x+sign*.074,-.105,.098),
                (x-sign*.081,-.098,.137)],.020,0,8)
        for offset in (0,.020):
            s.tube([(x+sign*.057,-.079,.31-offset),(x+sign*.031,-.098,.278-offset),
                    (x,-.099,.267-offset)],.005,1,7)
    s.tube([(x-side*.052,-.058,.304),(x-side*.125,-.074,.217),
            (x-side*.239,-.065,.252)],.023,0,9)
    s.tube([(x+side*.057,-.051,.305),(x+side*.112,-.064,.219),
            (x+side*.17,-.062,.172)],.022,0,9)
    s.ellipsoid((x-side*.239,-.065,.252),(.033,.019,.020),0,12,8)


def attendant(s,x,side):
    head(s,x,.367,side)
    s.ellipsoid((x-side*.066,-.062,.369),(.031,.023,.034),0,12,8)
    s.ellipsoid((x-side*.023,-.057,.262),(.051,.037,.092),0,16,10)
    s.ellipsoid((x-side*.032,-.052,.19),(.067,.037,.042),0,16,9)
    for sign in (-1,1):
        s.tube([(x+sign*.029,-.055,.195),(x+sign*.066,-.056,.137),
                (x+sign*.098,-.057,.057)],.025,0,9)
        s.ellipsoid((x+sign*.098+side*.014,-.056,.057),(.036,.023,.011),0,12,8)
        s.tube([(x+sign*.041,-.065,.299),(x+side*.056,-.084,.303+sign*.044),
                (x+side*.153,-.077,.292+sign*.042)],.02,0,8)
        s.ellipsoid((x+side*.155,-.077,.292+sign*.042),(.024,.021,.018),0,12,7)
