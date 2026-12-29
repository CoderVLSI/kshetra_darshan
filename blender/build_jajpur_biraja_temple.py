"""Present-day Biraja precinct, from the aerial footprint and IGNCA survey."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy
from mathutils import Matrix, Vector

import common_geometry as geom
import common_materials as mats


round_meshes = {}


def add_mesh(name, vertices, faces, material, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if smooth:
        for face in mesh.polygons:
            face.use_smooth = True
    return obj


def box(name, center, dim, material, edge=0):
    x, y, z = (v/2 for v in dim)
    obj = add_mesh(name, [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
                          (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                   [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], material)
    obj.location = center
    if edge:
        bevel = obj.modifiers.new("Dressed edges", "BEVEL")
        bevel.width = edge
        bevel.segments = 2
    return obj


def bulb(name, center, radii, material):
    if material.name not in round_meshes:
        rounded = bmesh.new()
        bmesh.ops.create_uvsphere(rounded, u_segments=16, v_segments=10, radius=1)
        mesh = bpy.data.meshes.new(material.name + "_Sphere")
        rounded.to_mesh(mesh)
        rounded.free()
        mesh.materials.append(material)
        for face in mesh.polygons:
            face.use_smooth = True
        round_meshes[material.name] = mesh
    obj = bpy.data.objects.new(name, round_meshes[material.name])
    bpy.context.collection.objects.link(obj)
    obj.location, obj.scale = center, radii
    return obj


def beam(name, a, b, radius, material):
    delta = Vector(b)-Vector(a)
    obj = bulb(name, (Vector(a)+Vector(b))*.5, (radius,radius,delta.length*.5+radius*.3), material)
    obj.rotation_euler = delta.to_track_quat("Z","Y").to_euler()
    return obj


def carving_line(name, points, size, material):
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=size
    curve.bevel_resolution=2
    spline=curve.splines.new("POLY")
    spline.points.add(len(points)-1)
    for point,coords in zip(spline.points,points):
        point.co=(*coords,1)
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def anchor(name, coords, turns=0):
    obj=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(obj)
    obj.location=coords
    obj.rotation_euler.z=turns
    return obj


def landmark(key, sight, approach):
    anchor("Biraja_"+key,sight)
    if approach is not None:
        anchor("Landing_"+key,approach)


def floor(name,x0,x1,y0,y1,z,m,depth=.18):
    return box(name,((x1+x0)/2,(y1+y0)/2,z-depth/2),(x1-x0,y1-y0,depth),m)


def steps(name,outer,y,z,height,count,tread,width,m):
    for i in range(count):
        rise=height*(i+1)/count
        box(name+str(i+1),(outer-(i+.5)*tread,y,z+rise*.5),(tread,width,rise),m)


def pass_wall(name,x,y,breadth,depth,z,height,door,m):
    side=(breadth-door)/2
    for sign in (-1,1):
        box(name+"_Jamb",(x,y+sign*(door+side)/2,z+height/2),(depth,side,height),m,.02)
    lintel=min(.68,height*.24)
    box(name+"_Lintel",(x,y,z+height-lintel*.5),(depth,door,lintel),m,.018)


def chamber(name,x,y,width,depth,z,height,door,m,back=True,floor_at=None):
    if floor_at is not None:
        floor(name+"_Floor",x-width/2,x+width/2,y-depth/2,y+depth/2,floor_at,m)
    side_y=depth/2-.19
    for side in (-1,1):
        box(name+"_Lateral",(x,y+side_y*side,z+height/2),(width,.38,height),m)
    if back:
        box(name+"_Rear",(x-width/2+.19,y,z+height/2),(.38,depth,height),m)
    pass_wall(name+"_Entry",x+width/2-.20,y,depth,.4,z,height,door,m)


def pillar(name,x,y,z,height,span,m,trim):
    for i,(h,w) in enumerate(((.17,1.65),(.16,1.24),(height-.64,1),(.16,1.26),(.15,1.64))):
        box(f"{name}_{i}",(x,y,z+h/2),(span*w,span*w,h),trim if i in (0,4) else m,.022)
        z+=h


def pavilion(name,x,y,width,depth,z,height,m,rows=3):
    floor(name+"_Plinth",x-width/2,x+width/2,y-depth/2,y+depth/2,z,m["paving"])
    for i in range(rows):
        xx=x+(i/(rows-1)-.5)*(width-.8)
        for sign in (-1,1):
            pillar(name+"_Post",xx,y+sign*(depth/2-.6),z,height,.39,m["plaster"],m["trim"])
    floor(name+"_Roof",x-width/2-.21,x+width/2+.21,y-depth/2-.22,y+depth/2+.22,z+height+.21,m["plaster"],.24)
    floor(name+"_Painted_Fascia",x-width/2-.33,x+width/2+.33,y-depth/2-.30,y+depth/2+.30,
          z+height+.285,m["blue"],.10)


def band_tower(name,x,y,z,width,height,m,tiers=6,painted=False):
    section=height/(tiers+.7)
    for i in range(tiers):
        w=width*(1-i*.085)
        floor(name+"_Pidha",x-w/2,x+w/2,y-w/2,y+w/2,z+section*(i+1),m["plaster"],section)
        ledge=w+.14
        floor(name+"_Moulded_Eave",x-ledge/2,x+ledge/2,y-ledge/2,y+ledge/2,
              z+section*(i+1)+.065,m["green"] if painted and i%2 else m["trim"],.11)
        if painted:
            for side in (-1,1):
                for j in (-1.0,0,1.0):
                    bulb("OrnamentDetail_Bagalamukhi_Stucco", (x+side*w*.5,y+j*w*.26,z+section*(i+.49)),
                         (.055,.17,.22),m["ochre"] if i%2 else m["red"])
    bulb(name+"_Finial",(x,y,z+height-.22),(.22,.22,.40),m["green"])


def rekha_deula(x,y,z,m):
    # Pancharatha: corner, intermediate and axial offsets on each face.
    quadrant=[(1.02,0),(1.02,.19),(.91,.19),(.91,.44),(.81,.44),(.81,.81),(.44,.81),(.44,.91),(.19,.91),(.19,1.02)]
    outline=[(a*math.cos(i*math.pi/2)-b*math.sin(i*math.pi/2),
              a*math.sin(i*math.pi/2)+b*math.cos(i*math.pi/2)) for i in range(4) for a,b in quadrant]
    n=len(outline)
    vertices=[]
    for row in range(27):
        t=row/26
        span=4.10*(1-.61*t**2.52)
        vertices.extend((x+span*a,y+span*b,z+t*13.65) for a,b in outline)
    faces=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(26) for i in range(n)]
    faces.append(tuple(range(26*n,27*n)))
    add_mesh("Biraja_Curved_Pancharatha_Gandi",vertices,faces,m["plaster"])
    for side in (-1,1):
        for i in range(4):
            scale=4.19*(1-.61*(.21+i*.14)**2.52)
            h=z+2.65+i*1.98
            for a,b in ((side,0),(0,side)):
                bulb("Biraja_Raha_Projecting_Lion",(x+a*scale,y+b*scale,h),(.38,.38,.26),m["trim"])
                bulb("Biraja_Raha_Projecting_Lion_Head",(x+a*(scale+.30),y+b*(scale+.30),h+.1),(.16,.16,.18),m["trim"])
    bulb("Biraja_Beki",(x,y,z+13.72),(1.25,1.25,.54),m["plaster"])
    bulb("Biraja_Amalaka",(x,y,z+14.37),(1.86,1.86,.45),m["green"])
    for i in range(36):
        a=i*math.tau/36
        bulb("Biraja_Amalaka_Fluting",(x+1.70*math.cos(a),y+1.70*math.sin(a),z+14.43),
             (.16,.16,.34),m["trim"] if i%3==0 else m["green"])
    bulb("Biraja_Kalasha",(x,y,z+14.94),(.54,.54,.50),m["ochre"])
    box("Biraja_Dhvaja_Shaft",(x,y,z+15.44),(.09,.09,1.15),m["metal"])
    add_mesh("RenderOnly_Biraja_Flag",[(x,y,z+15.92),(x-.93,y+.14,z+15.70),(x,y,z+15.43)],
             [(0,1,2),(2,1,0)],m["red"])


def linga(name,x,y,z,material,r=.27,h=.48,carvings=False):
    bulb(name+"_Yoni",(x,y,z+.13),(r*2.3,r*1.83,.155),material)
    box(name+"_Spout",(x,y+r*1.75,z+.18),(.48*r,1.72*r,.16),material)
    bulb(name+"_Linga",(x,y,z+.18+h*.47),(r,r,h*.52),material)
    if carvings:
        for layer in range(3):
            for j in range(8):
                a=j*math.tau/8
                bulb("OrnamentDetail_Sahasralinga_Miniatures",(x+r*.96*math.cos(a),y+r*.96*math.sin(a),
                     z+.23+layer*h*.17),(.023,.023,.047),material)


def lion(name,x,y,z,m,scale=1):
    bulb(name+"_Haunch",(x-.20*scale,y,z+.24*scale),(.45*scale,.27*scale,.27*scale),m["ochre"])
    bulb(name+"_Chest",(x+.11*scale,y,z+.38*scale),(.32*scale,.28*scale,.34*scale),m["ochre"])
    bulb(name+"_Mane",(x+.20*scale,y,z+.67*scale),(.28*scale,.29*scale,.29*scale),m["dark"])
    bulb(name+"_Face",(x+.37*scale,y,z+.68*scale),(.20*scale,.20*scale,.23*scale),m["ochre"])
    bulb(name+"_Muzzle",(x+.50*scale,y,z+.625*scale),(.13*scale,.15*scale,.09*scale),m["trim"])
    for side in (-1,1):
        beam(name+"_Foreleg",(x+.23*scale,y+side*.17*scale,z+.48*scale),
             (x+.38*scale,y+side*.18*scale,z+.08*scale),.092*scale,m["ochre"])
        bulb(name+"_Eye",(x+.49*scale,y+side*.08*scale,z+.73*scale),(.027*scale,.026*scale,.025*scale),m["dark"])
        bulb(name+"_Paw",(x+.42*scale,y+side*.18*scale,z+.06*scale),(.15*scale,.09*scale,.07*scale),m["ochre"])


def biraja_murti(x,y,z,m):
    """Study of the Trust's published iconographic model and stated attributes."""
    c=m["idol"]
    def p(depth,lateral,height):
        return x+depth,y+lateral,z+height
    bulb("Deity_Biraja",p(0,0,.15),(.44,.96,.15),c)
    bulb("Mahisha_Buffalo_Body",p(.08,.20,.49),(.26,.69,.31),c)
    bulb("Mahisha_Lowered_Neck",p(.15,-.27,.32),(.24,.39,.16),c)
    bulb("Mahisha_Lowered_Head",p(.21,-.57,.26),(.24,.30,.19),c)
    bulb("Mahisha_Muzzle",p(.31,-.72,.18),(.22,.19,.09),c)
    for s in (-1,1):
        carving_line("Mahisha_Horn",[p(.25+.12*s,-.55,.32),p(.31+.13*s,-.61,.46),p(.39+.14*s,-.66,.48)],.035,c)
        beam("Mahisha_Folded_Leg",p(.02+s*.16,.26,.43),p(.11+s*.13,.39,.19),.089,c)
        bulb("Mahisha_Hoof",p(.13+s*.15,.48,.20),(.08,.13,.07),c)
    # Local south is the deity's anatomical right when facing east.
    # The weapon is in the raised right hand, opposite the tail-lifting left hand.
    arm_r=[p(.02,-.15,1.47),p(.11,-.39,1.57),p(.11,-.38,1.93)]
    arm_l=[p(.02,.15,1.45),p(.11,.33,1.22),p(.17,.61,1.31)]
    legs=[([p(0,-.08,1.05),p(.03,-.23,.70),p(.07,-.38,.27)],.112),
          ([p(0,.08,1.05),p(.07,.28,.80),p(.14,.12,.70)],.12)]
    for points,r in [(arm_r,.069),(arm_l,.070)]+legs:
        for a,b in zip(points,points[1:]):
            beam("Biraja_Figure_Limb",a,b,r,c)
        bulb("Biraja_Hand_Or_Foot",points[-1],(r*.77,r*.76,r*.79),c)
    bulb("Biraja_Hip",p(0,-.015,1.04),(.18,.246,.225),c)
    bulb("Biraja_Torso",p(0,0,1.32),(.15,.228,.26),c)
    bulb("Biraja_Neck",p(.012,0,1.59),(.095,.082,.111),c)
    bulb("Biraja_Oval_Face",p(.017,0,1.75),(.118,.126,.166),c)
    bulb("Biraja_Nose",p(.134,0,1.738),(.044,.023,.053),c)
    for side in (-1,1):
        bulb("Biraja_Lid",p(.121,side*.056,1.77),(.018,.038,.011),c)
        bulb("Biraja_Ear",p(.03,side*.135,1.735),(.04,.03,.06),c)
        bulb("Biraja_Earring",p(.063,side*.136,1.68),(.022,.037,.043),m["brass"])
    carving_line("Biraja_Closed_Lips",[p(.120,-.028,1.685),p(.143,0,1.69),p(.122,.029,1.684)],.008,c)
    bulb("Biraja_Tilak",p(.135,0,1.818),(.012,.021,.027),m["red"])
    for i in range(4):
        bulb("Biraja_Crown",p(-.008,0,1.88+i*.077),(.115-i*.014,.144-i*.024,.063),c)
    # Preserve the small crown motifs as sculpted studies.
    bulb("Biraja_Crown_Ganapati",p(.095,0,1.98),(.027,.041,.049),c)
    beam("Biraja_Crown_Ganapati_Trunk",p(.125,0,1.97),p(.131,.018,1.92),.012,c)
    bulb("Biraja_Crown_Yoni",p(.092,-.079,1.90),(.026,.041,.013),c)
    bulb("Biraja_Crown_Linga",p(.111,-.077,1.921),(.018,.016,.033),c)
    carving_line("Biraja_Crown_Crescent",[p(.096,.052,1.92),p(.109,.082,1.903),p(.103,.109,1.923)],.010,c)
    carving_line("Biraja_Crown_Serpent",[p(.057,-.082,2.04),p(.046,-.051,2.09),p(.047,.012,2.10),p(.062,.083,2.066)],.012,c)
    for row in range(3):
        for j in range(19):
            a=j*math.pi/18
            bulb("Biraja_Carved_Hara",p(.094+.042*math.sin(a),(.10+.026*row)*math.cos(a),1.58-.023*row-(.062+.045*row)*math.sin(a)),
                 (.012,.012,.012),m["brass"] if row==0 else c)
    for i in range(8):
        lateral=(i-3.5)*.04
        carving_line("Biraja_Garment_Ridges",
                     [p(.12,lateral-.10,1.48),p(.162,lateral+.055,1.28),p(.139,lateral+.075,1.09),
                      p(.126,lateral+.015,.92),p(.123,lateral-.029,.73),p(.106,lateral+.047,.46)],.013,c)
    carving_line("Mahisha_Raised_Tail",[p(.12,.66,.55),p(.14,.72,.83),p(.16,.76,1.04),p(.18,.72,1.21),
                                      p(.17,.61,1.31)],.030,c)
    beam("Biraja_Trident_Shaft",p(.19,-.51,2.19),p(.23,-.29,.38),.019,m["brass"])
    for j in (-1,0,1):
        carving_line("Biraja_Trident_Prong",[p(.23,-.29,.42),p(.23,-.36+j*.072,.42),
                                          p(.25,-.40+j*.076,.30)],.011,m["brass"])
    for i in range(31):
        a=math.pi*i/30
        bulb("Biraja_Aureole_Bead",p(-.106,.37*math.cos(a),1.63+.54*math.sin(a)),(.029,.030,.034),c)


def biraja_darshan(x,y,z,m):
    """The maroon-and-gold adornment documented in the sanctum photograph."""
    def p(depth,lateral,height):
        return x+depth,y+lateral,z+height

    def ornament(label,points,radius,material):
        carving_line("OrnamentDetail_Biraja_"+label,[p(*point) for point in points],radius,material)

    def cloth(name,rows,columns,surface,material):
        vertices=[p(*surface(row/rows,column/columns)) for row in range(rows+1) for column in range(columns+1)]
        stride=columns+1
        faces=[(i,i+1,i+1+stride,i+stride) for i in range(rows*stride) if (i+1)%stride]
        return add_mesh("Cloth_Biraja_"+name,vertices,faces,material,True)

    from west_sanctum_relief import biraja_relief
    biraja_relief((x,y,z))
    gold=m["brass"]
    silver=m["darshan_silver"]
    black=m["darshan_black"]
    burgundy=m["darshan_wine"]
    orange=m["darshan_orange"]
    floor("Biraja_Darshan_Black_Plinth",x-.68,x+.66,y-1.35,y+1.35,z+.38,black,.38)
    for level,width in ((.09,2.76),(.21,2.69),(.35,2.72)):
        box("Biraja_Darshan_Plinth_Moulding",p(.65,0,level),(.09,width,.046),m["metal"],.012)

    # Two peaked woven wings and a separate centre brocade panel frame the crown.
    for side in (-1,1):
        def fan(row,column):
            width=column*(.20+row*1.03)
            h=2.79-row*(.53+.36*column)
            depth=-.55+row*.16+.035*math.cos(column*math.pi*12)
            return (depth,side*(.17+width),h)
        cloth("Gold_Striped_Fan",24,44,fan,burgundy)
        for band in range(1,9):
            path=[]
            for i in range(39):
                d,w,h=fan(band/9,i/38)
                path.append((d+.024,w,h))
            ornament("Fan_Woven_Band",path,.011,gold)
        for i in range(19):
            d,w,h=fan(.985,i/18)
            ornament("Fan_Gold_Fringe",[(d+.025,w,h),(d+.028,w,h-.058)],.009,gold)

        def sari(row,column):
            w=column*(1.36-row*.23)
            h=1.99-1.55*row+.12*math.sin(math.pi*column)*row
            fold=.047*math.sin(column*math.pi*17+row*.7)*(0.35+row*.65)
            return (-.32+.44*(1-column)+fold,side*w,h)
        cloth("Sari_Wing",36,54,sari,orange)
        for k in range(5):
            path=[]
            for i in range(29):
                d,w,h=sari(i/28,.82+k*.036)
                path.append((d+.019,w,h))
            ornament("Sari_Woven_Border",path,.007,gold)
        for row in range(3,19):
            for column in range(1,15):
                d,w,h=sari(row/20,(column+row%2*.4)/17)
                bulb("OrnamentDetail_Biraja_Sari_Dot",p(d+.006,w,h),(.008,.009,.008),gold)

        def sash(row,column):
            w=side*(1.28-row*1.15+(column-.5)*(.22+.11*row))
            h=1.93-1.42*row-.032*math.sin(column*math.pi*4)
            return (.17+row*.12+.021*math.sin(column*math.pi*7),w,h)
        cloth("Diagonal_Sari_Fold",33,22,sash,burgundy)
        for edge in (.08,.92):
            points=[]
            for i in range(34):
                d,w,h=sash(i/33,edge)
                points.append((d+.013,w,h))
            ornament("Sari_Diagonal_Border",points,.009,gold)

    cloth("Central_Brocade",18,28,
          lambda r,c:(-.31+.018*math.cos(8*math.pi*c),(c-.5)*.59,2.93-r*.92),burgundy)
    for i in range(3):
        mid=2.21+i*.243
        for side in (-1,1):
            ornament("Brocade_Paisley",[(-.276,side*.045,mid-.10),(-.276,side*.17,mid-.023),
                     (-.276,side*.185,mid+.068),(-.276,side*.123,mid+.104),
                     (-.276,side*.067,mid+.057),(-.276,side*.116,mid+.020)],.008,gold)

    # The viewed face and crown are sculptural studies of the visible adornment.
    bulb("Biraja_Darshan_Hair",p(.122,0,1.807),(.183,.37,.347),black)
    for side in (-1,1):
        for i in range(8):
            h=1.55+i*.060
            ornament("Hair_Wave",[(.267,side*.13,h),(.268,side*.245,h+.018),
                     (.198,side*.34,h+.065)],.019,m["metal"])
    bulb("Biraja_Darshan_Face",p(.25,0,1.79),(.149,.155,.184),black)
    bulb("Biraja_Darshan_Nose",p(.393,0,1.777),(.034,.034,.054),black)
    for side in (-1,1):
        bulb("Biraja_Darshan_Face_Eye",p(.377,side*.066,1.842),(.018,.041,.015),m["dola_lime"])
        bulb("Biraja_Darshan_Face_Pupil",p(.391,side*.066,1.844),(.010,.016,.014),black)
        ornament("Ornamented_Eye_Rim",[(.377,side*.028,1.839),(.387,side*.068,1.865),
                 (.361,side*.109,1.839)],.005,gold)
        bulb("Biraja_Darshan_Earring",p(.327,side*.165,1.737),(.025,.026,.057),gold)
    ornament("Nose_Ring",[(.388,.049+.032*math.cos(i*math.tau/28),1.755+.032*math.sin(i*math.tau/28))
                           for i in range(29)],.004,silver)
    ornament("Silver_Mouth_Outline",[(.379,-.058,1.713),(.399,-.031,1.684),(.408,0,1.678),
             (.399,.031,1.684),(.379,.058,1.713)],.006,silver)
    bulb("Biraja_Darshan_Forehead_Jewel",p(.388,0,1.937),(.015,.024,.027),silver)

    crown_outline=[(-.279,1.981),(.279,1.981),(.234,2.077),(.138,2.178),(0,2.406),(-.14,2.178),(-.233,2.077)]
    crown=add_mesh("Biraja_Silver_Crown",[p(d,w,h) for d in (.192,.277) for w,h in crown_outline],
                   [(6,5,4,3,2,1,0),(7,8,9,10,11,12,13),
                    *((i,(i+1)%7,(i+1)%7+7,i+7) for i in range(7))],silver)
    edges=crown.modifiers.new("Rounded repoussé edge","BEVEL")
    edges.width=.011
    edges.segments=3
    for row in range(7):
        height=2.009+row*.049
        width=.253-row*.034
        for i in range(-7+row,8-row):
            w=i*width/(7-row+1)
            if row%2==0:
                path=[(.291,w+.013*math.cos(j*math.tau/12),height+.017*math.sin(j*math.tau/12)) for j in range(13)]
                ornament("Silver_Crown_Rosette",path,.005,silver)
            bulb("OrnamentDetail_Biraja_Crown_Bead",p(.296,w,height),(.011,.011,.011),gold)
    ornament("Silver_Crown_Edge",[(.283,w,h) for w,h in crown_outline+[crown_outline[0]]],.014,silver)

    # Thick, layered U-shaped offerings follow the photographed clusters.
    rng=random.Random(1908)
    flowers=[m["dola_lime"],m["darshan_yellow"],m["darshan_rose"],m["darshan_orange"]]
    for ring,(span,top,drop,count) in enumerate(((.53,1.87,.51,32),(.70,1.91,.66,40),(.91,1.94,.79,49),
                                               (1.01,1.91,1.01,52),(1.11,1.94,1.28,61))):
        points=[]
        for i in range(count):
            a=math.pi*i/(count-1)
            u=span*math.cos(a)
            h=top-drop*math.sin(a)
            depth=.49+.037*ring+.027*math.sin(a)
            points.append((depth,u,h))
            size=.023 if ring==4 else rng.uniform(.029,.052)
            color=flowers[3] if ring==4 else rng.choice(flowers)
            for j in range(3 if ring==4 else 5):
                theta=j*math.tau/(3 if ring==4 else 5)+rng.uniform(-.3,.3)
                bulb("Flower_Biraja_Offering_Petal",p(depth+rng.uniform(-.021,.026),
                     u+size*.70*math.cos(theta),h+size*.67*math.sin(theta)),(size*.38,size*.60,size*.44),color)
        ornament("Garland_Thread",points,.015,m["green"])

    # The sanctuary photograph records a scalloped silver surround.
    def sanctum_arc(radius):
        points=[]
        for i in range(129):
            a=math.pi*i/128
            r=radius-.044*math.sin(8*a)**2
            points.append((r*math.cos(a),2.22+r*.53*math.sin(a)))
        return points

    inner=sanctum_arc(1.445)
    outer=sanctum_arc(1.665)
    add_mesh("OrnamentDetail_Biraja_Silver_Arch_Panel",
             [p(.359,w,h) for w,h in outer+inner],
             [(i,i+1,i+130,i+129) for i in range(128)],silver)
    for side in (-1,1):
        box("Biraja_Silver_Surround_Post",p(.33,side*1.555,1.30),(.146,.228,1.82),silver,.029)
        for i in range(11):
            height=.51+i*.148
            points=[(.416,side*1.55+.043*math.cos(j*math.tau/16),height+.042*math.sin(j*math.tau/16))
                    for j in range(17)]
            ornament("Silver_Jamb_Rosette",points,.007,gold)
        for w,material in ((1.45,silver),(1.53,m["gate_green"]),(1.59,gold)):
            ornament("Sanctuary_Jamb",[(.38,w*side,.39),(.38,w*side,2.22)],.025,material)
    for radius,key in ((1.45,"darshan_silver"),(1.53,"gate_green"),(1.59,"brass")):
        ornament("Sanctuary_Scalloped_Edge",[(.38,w,h) for w,h in sanctum_arc(radius)],.029,m[key])


def biraja_portal(x,y,z,m):
    for side in (-1,1):
        for column in range(10):
            yy=y+side*(1.316+column*.247)
            for row in range(13):
                color=m["sanctum_tile_blue"] if (row+column)%2 else m["dola_lime"]
                box("OrnamentDetail_Biraja_Portal_Tile",(x,yy,z+.55+row*.247),(.034,.240,.240),color,.004)
        box("Biraja_Portal_Stone_Jamb",(x+.031,y+side*1.158,z+1.58),(.225,.245,3.16),m["dark"],.023)
    box("Biraja_Portal_Dark_Lintel",(x+.031,y,z+3.21),(.245,2.55,.185),m["dark"],.02)


def main_complex(m):
    # IGNCA records the east-facing three-part temple at 22.75 × 10.8 m.
    floor("Biraja_Continuous_Padmapitha",-4.7,18.05,-5.40,5.40,.36,m["stone"],.36)
    steps("Chandi_East_Steps",29.28,0,0,.36,3,.31,5.1,m["stone"])
    chamber("Biraja_Garbhagriha",0,0,8.55,8.20,.36,4.65,2.58,m["plaster"])
    biraja_portal(4.282,0,.36,m)
    floor("Biraja_Sanctum_Ceiling",-4.37,4.37,-4.25,4.25,5.16,m["plaster"])
    for x,z in ((-3.85,.84),(-4.0,1.10),(-4.14,1.31)):
        for side in (-1,1):
            floor("Biraja_Pabhaga_Outline",x,4.38,side*4.19-.16,side*4.19+.16,z,m["trim"],.11)
    for side in (-1,1):
        for i,xx in enumerate((-3.51,-2.75,-1.16,0,1.17,2.75,3.51)):
            reach=.30 if i==3 else .18
            box("Biraja_Bada_Ratha",(xx,side*(4.16+reach/2),2.58),(.55,reach,3.50),m["plaster"],.04)
        for z in (1.4,1.65,3.92,4.45,4.63,4.88):
            floor("Biraja_Bada_Horizontal_Moulding",-4.45,4.45,side*4.22-.32,side*4.22+.32,
                  z,m["trim"],.095)
    rekha_deula(0,0,5.16,m)
    chamber("Biraja_Antarala",5.63,0,2.72,4.00,.36,3.79,2.45,m["plaster"],back=False)
    floor("Antarala_Roof",4.04,7.24,-2.21,2.21,4.29,m["plaster"])
    chamber("Biraja_Jagamohana",12.58,0,10.86,10.38,.36,4.0,4.0,m["plaster"],back=False)
    for xx in (8.64,12.55,16.46):
        for yy in (-2.85,2.85):
            pillar("Jagamohana_Red_Pillar",xx,yy,.36,4.04,.42,m["brick"],m["trim"])
    floor("Jagamohana_Ceiling",6.99,18.14,-5.32,5.32,4.67,m["plaster"])
    band_tower("Jagamohana",12.55,0,4.62,10.4,4.76,m,tiers=7)
    pavilion("Chandi_Mandapa",23.20,0,10.30,11.15,.36,3.80,m)
    for i in range(3):
        y0=-4.7+i*3.12
        ripple=[]
        for j in range(21):
            a=j*math.pi/20
            ripple.append((28.45,y0+.02+1.4*j/10,3.17+.48*math.sin(a)+.065*math.sin(a*9)))
        carving_line("Chandi_Cusped_Arch",ripple,.076,m["trim"])
    biraja_murti(-1.0,0,.36,m)
    biraja_darshan(-.30,0,.36,m)
    anchor("Sanctum_Lamp_Position",(1.36,-.52,2.79))
    for yy in (-1.24,1.24):
        lamp(-.21,yy,.36,m)
    landmark("main",(.18,0,1.98),(2.35,0,.36))
    landmark("antarala",(5.36,0,1.87),(6.76,0,.36))
    landmark("jagamohana",(12.37,0,2.1),(15.2,0,.36))
    landmark("chandi",(22.5,0,1.96),(26.5,0,.36))


def lamp(x,y,z,m):
    bulb("Lamp_Base",(x,y,z+.033),(.101,.101,.033),m["brass"])
    beam("Lamp_Stem",(x,y,z+.04),(x,y,z+.19),.023,m["brass"])
    bulb("Lamp_Bowl",(x,y,z+.187),(.11,.11,.035),m["brass"])
    bulb("Lamp_Flame",(x,y,z+.235),(.035,.035,.063),m["flame"])


def roofed_linga_hall(key,x,y,w,d,count,dense,facing,m,votives=0):
    # The survey records GI sheet roofs, open fronts and varied stone forms.
    floor(key+"_Floor",x-w/2,x+w/2,y-d/2,y+d/2,.15,m["paving"])
    for yside in (-1,1):
        box(key+"_Side",(x,y+yside*(d/2-.10),1.27),(w,.2,2.54),m["plaster"])
    box(key+"_Back",(x-facing*(w/2-.12),y,1.29),(.24,d,2.58),m["plaster"])
    for dy in (-d/2+.20,0,d/2-.20):
        pillar(key+"_Iron_Column",x+facing*(w/2-.13),y+dy,.15,2.74,.18,m["metal"],m["stone"])
    for i in range(21):
        yrow=y+(i/20-.5)*(d+.35)
        z=3.43-abs(yrow-y)*.096
        rib=box(key+"_Corrugated_GI",(x,yrow,z),(w+.44,d/20+.08,.12),m["metal"],.013)
        rib.rotation_euler.x=-math.copysign(.096,yrow-y)
    positions=[]
    for i in range(count):
        rx=(i%8-3.5)*(w-1.24)/8
        ry=(i//8-(math.ceil(count/8)-1)/2)*(d-1.24)/math.ceil(count/8)
        r=.105+((i*13)%7)*.011
        h=.26+((i*17)%8)*.018
        positions.append((x+rx,y+ry,r,h))
    for i,(px,py,r,h) in enumerate(positions):
        linga(key+"_Linga_%02d"%i,px,py,.15,m["dark"],r,h,carvings=i<dense)
    for i in range(votives):
        offset=(i-(votives-1)/2)*.76
        floor(key+"_Votive_Base",x-.27,x+.27,y+offset-.26,y+offset+.26,.53,m["stone"],.30)
        band_tower(key+"_Votive_Pidha",x,y+offset,.55,.53,.62,m,tiers=3)
    landmark(key,(x+facing*(w/2-.5),y,1.52),(x+facing*(w/2+2.02),y,0))


def pidha_shrine(key,x,y,width,z,m,form=True,total=6.9):
    if z > 0:
        floor(key+"_Platform",x-width/2-.24,x+width/2+.24,y-width/2-.25,y+width/2+.25,z,m["stone"],z)
        steps(key+"_Approach",x+width/2+.24+.92,y,0,z,4,.23,min(width-.3,3.15),m["stone"])
    chamber(key,x,y,width,width,z,3.0,min(1.72,width*.50),m["plaster"])
    band_tower(key,x,y,z+3.0,width+.18,total-z-3.0,m)
    if form:
        linga(key,x-.31,y,z,m["dark"])
    landmark(key,(x-.30,y,z+.64),(x+width/2+1.67,y,0))


def isanesvara(x,y,m):
    # The archaeological inventory records a 7.5 × 5.75 m block, an open
    # east-facing mandapa, and the linga one metre below the courtyard.
    chamber("Isanesvara",x,y,4.15,4.20,-.94,4.22,1.65,m["plaster"])
    band_tower("Isanesvara",x,y,3.16,4.39,4.84,m)
    floor("Isanesvara_Open_Mandapa",x+2.07,x+5.46,y-2.87,y+2.87,.12,m["paving"])
    for xx in (x+2.65,x+5.10):
        for yy in (y-2.42,y+2.42):
            pillar("Isanesvara_Mandapa_Post",xx,yy,.12,2.98,.32,m["plaster"],m["trim"])
    floor("Isanesvara_Mandapa_Flat_Roof",x+2.03,x+5.61,y-2.88,y+2.88,3.23,m["plaster"])
    floor("Isanesvara_Lower_Stone_Floor",x-2.07,x+2.07,y-2.10,y+2.10,-.94,m["stone"])
    linga("Isanesvara_Circular_Base",x,y,-.94,m["dark"],.23,.49)
    for i in range(6):
        z=-.94+(i+1)*.94/6
        floor("Isanesvara_Descent_Tread",x+.36+i*.315,x+.675+i*.315,y-.72,y+.72,z,m["stone"],.18)
    landmark("isanesvara",(x,y,-.44),(x+3.5,y,.12))


def bagalamukhi(x,y,m):
    from west_sanctum_relief import bagala_panel
    top=.69
    floor("Bagalamukhi_Stair_Platform",x-2.68,x+3.52,y-2.70,y+2.70,top,m["dark"],top)
    steps("Bagalamukhi_Treads",x+4.89,y,0,top,5,.274,3.45,m["stone"])
    chamber("Bagalamukhi",x-.18,y,4.46,4.48,top,3.06,1.50,m["plaster"])
    for yy in (y-2.24,y+2.24):
        pillar("Bagalamukhi_Porch_Post",x+3.10,yy,top,2.55,.38,m["plaster"],m["stone"])
        floor("Bagalamukhi_Lion_Platform",x+3.24,x+4.25,yy-.43,yy+.43,.99,m["dark"])
        lion("Bagalamukhi_Entry_Lion",x+3.64,yy,.98,m,.67)
    floor("Bagalamukhi_Flat_Porch_Roof",x-.62,x+3.86,y-2.82,y+2.82,3.51,m["plaster"],.39)
    for side in (-1,1):
        for i in range(4):
            yy=y+side*(2.54-i*.39)
            box("Bagalamukhi_Painted_Porch_Trim",(x+3.88,yy,3.22+i*.075),(.07,.41,.065),m["green"])
    band_tower("Bagalamukhi_Painted_Tower",x-.47,y,3.76,3.74,4.14,m,tiers=5,painted=True)
    # The documented ten panels are represented, with the route itself open.
    for side in (-1,1):
        for panel in range(5):
            yy=y+side*.89
            z=top+.31+panel*.40
            box("Mahavidya_Carved_Door_Panel",(x+2.23,yy,z),(.12,.31,.33),m["wood"],.016)
            bagala_panel((x+2.261,yy,z-.123),"Mahavidya_Panel_Figure",panel+(5 if side>0 else 0),True)
    landmark("bagalamukhi",(x+2.72,y,2.46),(x+8.45,y,0))
    landmark("mahavidya_door",(x+2.30,y+.91,2.08),(x+3.15,y,.69))
    # The installed mūrti is concealed in the visit photographs. Leave that
    # identity distinct from the adjacent documented relief studies.
    for offset,key in ((-2.02,"mahamaya"),(-.73,"mahakali"),(1.31,"kapalabhairava")):
        name="Bagalamukhi_Wall_"+key
        box(name+"_Stone",(x-2.52,y+offset,1.30),(.18,.76,.95),m["dark"],.046)
        bagala_panel((x-2.52,y+offset,.94),name+"_Carved",("mahamaya","mahakali","kapalabhairava").index(key))
        landmark(key,(x-2.68,y+offset,1.46),(x-3.86,y+offset,0))


def relief(name,x,y,z,stone,m,shape="standing",face=1):
    # The stone form is a stylised relief study, never a fabricated facsimile.
    box(name+"_Stone",(x,y,z+.36),(.18,.76,.95),stone,.057)
    surface=x+face*.108
    bulb(name+"_Head",(surface,y,z+.65),(.062,.091,.105),stone)
    bulb(name+"_Torso",(surface,y,z+.425),(.078,.151,.184),stone)
    for side in (-1,1):
        beam(name+"_Arm",(surface,y+side*.10,z+.52),(surface,y+side*.216,z+.32),.042,stone)
    feet=(-.2,.2) if shape=="seated" else ((0,) if shape=="one_leg" else (-.081,.081))
    for yy in feet:
        beam(name+"_Leg",(surface,y+.035,z+.37),(surface,y+yy,z+.085),.062,stone)
    if shape in ("one_leg","seated"):
        bulb(name+"_Sindoor",(surface+face*.062,y,z+.66),(.028,.056,.067),m["red"])


def nabhi_gaya(x,y,m):
    # Tiled well chamber and the circular wrought ritual enclosure.
    width,depth=6.3,6.7
    chamber("Nabhi_Gaya_Wellhouse",x,y,width,depth,0,3.31,2.12,m["plaster"])
    floor("Nabhi_Gaya_Floor",x-width/2,x+width/2,y-depth/2,y+depth/2,.075,m["paving"])
    floor("Nabhi_Gaya_Roof",x-width/2-.18,x+width/2+.18,y-depth/2-.15,y+depth/2+.15,3.53,m["metal"])
    palette=("tile_blue","tile_green","tile_yellow","trim")
    for i in range(16):
        for j in range(9):
            yy=y-depth/2+.27+i*.41
            box("Nabhi_Gaya_Glazed_Wall_Tile",(x-width/2+.394,yy,.235+j*.34),
                (.028,.405,.335),m[palette[(i*7+j*5+i*j)%4]])
    bulb("Nabhi_Gaya_Rim",(x-.37,y,.405),(1.08,1.08,.385),m["stone"])
    bulb("Nabhi_Gaya_Offerings_Leaf_Bed",(x-.37,y,.696),(.88,.88,.050),m["green"])
    for i in range(32):
        a=i*2.399963
        r=.86*math.sqrt(i/32)
        px=x-.37+r*math.cos(a)
        py=y+r*math.sin(a)
        leaf=bulb("OrnamentDetail_Nabhi_Offering_Leaf",(px,py,.731+.036*math.sin(i*7)),
                  (.127,.059,.016),m["leafshade"] if i%3 else m["green"])
        leaf.rotation_euler.z=a
        if i%3==0:
            bulb("OrnamentDetail_Nabhi_Offering_Flower",(px,py,.759),(.044,.043,.032),
                 m["ochre"] if i%2 else m["red"])
    for z in (.37,.88,1.27,1.61):
        pts=[(x-.37+1.09*math.cos(i*math.tau/64),y+1.09*math.sin(i*math.tau/64),z) for i in range(65)]
        carving_line("Nabhi_Gaya_Silver_Grille_Hoop",pts,.021,m["metal"])
    for i in range(30):
        a=i*math.tau/30
        px=x-.37+1.09*math.cos(a)
        py=y+1.09*math.sin(a)
        box("Nabhi_Gaya_Grille_Bar",(px,py,.937),(.029,.029,1.36),m["metal"])
    landmark("nabhigaya",(x-.37,y,1.10),(x+1.82,y,.075))


def boundary(m):
    # North and south limits are off the main axis and all four paths begin at
    # different offsets. Footprint fits the present satellite image.
    west,east,south,north=-31.4,56.8,-34.0,44.8
    for key,x,y,span,axis in (
        ("west_gate",west,-1.9,3.70,"x"),("simhadwara",east,0,5.1,"x"),
        ("north_gate",21.8,north,3.40,"y"),("south_gate",15.9,south,3.55,"y"),
    ):
        if axis=="x":
            for lo,hi in ((south,y-span/2),(y+span/2,north)):
                floor("Prakara_"+key,x-.38,x+.38,lo,hi,2.96,m["plaster"],2.96)
                floor("Prakara_Coping",x-.55,x+.55,lo,hi,3.16,m["trim"],.20)
        else:
            for lo,hi in ((west,x-span/2),(x+span/2,east)):
                floor("Prakara_"+key,lo,hi,y-.38,y+.38,2.96,m["plaster"],2.96)
                floor("Prakara_Coping",lo,hi,y-.55,y+.55,3.16,m["trim"],.20)
        if key=="simhadwara":
            simhadwara(x,y,m)
        else:
            for sign in (-1,1):
                xx=x if axis=="x" else x+sign*(span/2+.31)
                yy=y+sign*(span/2+.31) if axis=="x" else y
                box(key+"_Stone_Post",(xx,yy,1.55),(.69,.69,3.10),m["stone"],.06)
            roof=(1.2,span+1.8,.26) if axis=="x" else (span+1.8,1.2,.26)
            box(key+"_Gate_Lintel",(x,y,3.17),roof,m["trim"],.025)
            dx,dy=(2.6,0) if key=="west_gate" else (0,-2.5 if key=="north_gate" else 2.5)
            landmark(key,(x,y,2.06),(x+dx,y+dy,0))
    # Model the ground around the sunken Isanesvara chamber as four slabs.
    hole=(3.82,7.40,29.70,33.66)
    floor("Ground_Main_South",-42,68,-43,hole[2],0,m["paving"],1.20)
    floor("Ground_Main_North",-42,68,hole[3],54,0,m["paving"],1.20)
    floor("Ground_Main_West",-42,hole[0],hole[2],hole[3],0,m["paving"],1.20)
    floor("Ground_Main_East",hole[1],68,hole[2],hole[3],0,m["paving"],1.20)
    anchor("Spawn_Point",(48,0,.0))
    anchor("Arrival_Facing",(25,0,.0))


def gate_guardian(x,y,side,m):
    elephant=m["gate_elephant"]
    gold=m["ochre"]
    mane=m["gate_mane"]
    ivory=m["dola_lime"]
    red=m["sindoor"]
    black=m["dark"]
    name="Simhadwara_Gajasimha_"
    box(name+"Base",(x,y,.091),(1.06,.86,.182),m["green"],.028)
    bulb(name+"Elephant_Body",(x-.15,y,.49),(.47,.336,.32),elephant)
    bulb(name+"Elephant_Forehead",(x+.19,y,.61),(.31,.26,.29),elephant)
    carving_line(name+"Elephant_Trunk",[(x+.34,y,.55),(x+.45,y,.39),(x+.54,y,.23),
                 (x+.61,y+side*.12,.22),(x+.63,y+side*.21,.32)],.076,elephant)
    bulb(name+"Elephant_Tilaka",(x+.496,y,.675),(.014,.033,.083),red)
    for sign in (-1,1):
        yy=y+sign*.185
        bulb(name+"Elephant_Ear",(x+.12,y+sign*.252,.58),(.175,.075,.20),elephant)
        bulb(name+"Elephant_Inner_Ear",(x+.246,y+sign*.254,.582),(.048,.052,.115),red)
        bulb(name+"Elephant_Eye",(x+.473,y+sign*.113,.657),(.027,.050,.022),ivory)
        bulb(name+"Elephant_Pupil",(x+.495,y+sign*.113,.659),(.012,.019,.013),black)
        carving_line("OrnamentDetail_"+name+"Elephant_Brow",[(x+.478,y+sign*.063,.690),
                     (x+.477,y+sign*.107,.704),(x+.451,y+sign*.161,.687)],.006,black)
        beam(name+"Elephant_Tusk",(x+.374,y+sign*.179,.51),(x+.574,y+sign*.165,.375),.029,ivory)
        bulb(name+"Elephant_Foot",(x+.18,yy,.23),(.22,.101,.092),elephant)
        for i in range(3):
            bulb(name+"Elephant_Toenail",(x+.376,yy+(i-1)*.05,.21),(.021,.022,.025),ivory)

    bulb(name+"Lion_Haunch",(x-.145,y,1.04),(.26,.263,.20),gold)
    bulb(name+"Lion_Torso",(x-.01,y,1.24),(.25,.26,.37),gold)
    bulb(name+"Lion_Mane",(x+.032,y,1.57),(.281,.30,.38),mane)
    bulb(name+"Lion_Head",(x+.168,y,1.82),(.235,.234,.228),gold)
    bulb(name+"Lion_Mouth",(x+.361,y,1.758),(.064,.144,.055),black)
    bulb(name+"Lion_Tongue",(x+.407,y,1.71),(.026,.041,.059),red)
    bulb(name+"Lion_Muzzle",(x+.387,y,1.80),(.064,.125,.04),gold)
    bulb(name+"Lion_Nose",(x+.441,y,1.827),(.037,.059,.029),black)
    for sign in (-1,1):
        yy=y+sign*.169
        bulb(name+"Lion_Ear",(x+.09,y+sign*.198,1.953),(.055,.043,.071),gold)
        bulb(name+"Lion_Eye",(x+.334,y+sign*.104,1.891),(.028,.053,.045),ivory)
        bulb(name+"Lion_Pupil",(x+.357,y+sign*.103,1.895),(.013,.020,.026),black)
        carving_line(name+"Lion_Brow",[(x+.326,y+sign*.068,1.93),(x+.318,y+sign*.116,1.966),
                     (x+.274,y+sign*.168,1.94)],.018,mane)
        bulb(name+"Lion_Teeth",(x+.406,y+sign*.085,1.77),(.015,.030,.010),ivory)
        paw=(x+.266,yy,.885) if sign==side else (x+.423,yy,1.47)
        beam(name+"Lion_Foreleg",(x+.143,yy,1.37),paw,.077,gold)
        bulb(name+"Lion_Paw",paw,(.092,.075,.061),gold)
        for i in range(3):
            bulb(name+"Lion_Claw",(paw[0]+.079,paw[1]+(i-1)*.043,paw[2]+.009),(.021,.019,.021),ivory)
    for i in range(-4,5):
        yy=y+i*.059
        carving_line("OrnamentDetail_"+name+"Mane_Curl",[(x+.257,yy,1.741),
                     (x+.289-abs(i)*.018,yy+.025,1.62),(x+.268-abs(i)*.017,yy+.004,1.47)],.008,m["wood"])


def bhikari_lintel(face,y,m):
    name="Bhikari_Das_Inscription_"
    dark=m["dark"]
    pale=m["gate_etch"]
    box(name+"Stone",(face,y,2.76),(.205,2.24,.29),dark,.012)
    for height,span in ((2.91,2.25),(2.615,2.20)):
        box(name+"Stone_Entry_Band",(face+.07,y,height),(.10,span,.035),m["stone"],.008)
    for sign in (-1,1):
        yy=y+sign*.985
        box(name+"End_Panel",(face+.109,yy,2.666),(.043,.25,.10),m["stone"],.012)
        for offset in (-.064,0,.064):
            box(name+"End_Panel_Detail",(face+.133,yy+offset,2.666),(.013,.022,.070),dark,.007)

    # Visible groups traced from the Trust’s front photograph, in photo pixel
    # coordinates. Worn and obscured gaps remain visible between the groups.
    paths=[
        [(9,72),(13,70),(20,71),(20,75)],[(24,77),(24,72),(28,71),(30,74),(29,77),(25,78)],
        [(36,77),(38,72),(44,71),(44,78),(49,78)],[(50,74),(55,70),(57,73),(56,76),(52,76)],
        [(53,76),(58,78),(61,83)],[(68,73),(72,70),(74,73),(70,76),(76,80)],
        [(81,75),(87,73),(89,77),(87,79),(83,79)],[(91,79),(93,75),(95,76),(98,78)],
        [(105,77),(110,77),(112,80),(111,84)],[(121,76),(125,74),(129,76),(126,79)],
        [(134,75),(138,73),(141,75),(143,79),(139,80),(135,78)],
        [(148,74),(154,74),(152,78),(152,82)],[(157,77),(161,75),(165,75),(168,80)],
        [(166,73),(171,72),(173,75),(170,77)],[(174,76),(177,74),(181,74),(182,78),(179,80)],
        [(185,77),(189,73),(193,75),(195,79),(191,81)],[(198,76),(204,75),(206,77),(207,81)],
        [(211,76),(215,73),(220,75),(220,79),(216,81),(213,78)],
        [(226,80),(226,76),(231,74),(235,76),(235,80)],[(239,74),(242,75),(244,79),(240,81)],
        [(248,75),(253,75),(256,78),(254,81),(251,80)],[(260,77),(265,74),(267,78),(269,81)],
        [(49,93),(55,91),(59,94),(57,98)],[(62,94),(67,91),(71,93),(72,97),(68,98)],
        [(74,94),(78,91),(82,92),(84,95),(81,99)],[(90,94),(94,91),(97,93),(96,97),(91,97)],
        [(101,94),(105,91),(109,94),(107,98),(104,99)],[(111,94),(117,91),(119,94),(118,98),(114,98)],
        [(122,94),(126,92),(130,94),(129,97),(124,99)],[(133,94),(138,91),(141,94),(139,97),(136,97)],
        [(145,93),(149,91),(153,94),(152,98),(149,99),(146,97)],
        [(157,93),(163,93),(165,96),(162,99)],[(167,94),(171,91),(175,93),(176,98),(173,99),(170,97)],
        [(181,96),(183,92),(188,92),(190,95),(189,99)],[(192,96),(196,92),(200,95),(198,98)],
        [(202,94),(206,94),(211,95),(212,98)],[(214,96),(218,92),(222,94),(221,98),(217,99)],
        [(224,94),(227,93),(232,94),(232,98),(228,99),(226,97)],
        [(15,56),(18,52),(24,53),(26,57),(21,60)],[(33,60),(38,57),(41,58),(43,62)],
        [(45,61),(49,57),(53,59),(55,63)],[(57,58),(62,57),(67,60),(65,64)],
        [(72,58),(77,55),(79,57),(80,62)],[(85,57),(89,56),(94,58),(94,61)],
        [(136,58),(140,56),(145,57),(146,62)],[(151,57),(155,55),(160,57),(161,61)],
        [(168,57),(171,54),(176,54),(180,56),(181,60)],[(185,57),(189,56),(194,57),(195,61)],
        [(200,57),(204,56),(207,58),(209,62)],[(214,58),(217,55),(221,55),(223,59)],
        [(228,55),(233,55),(237,60),(235,63)],[(241,57),(246,55),(250,59),(250,63)],
    ]
    for path in paths:
        carving_line("OrnamentDetail_"+name+"Odia_Stroke",
                     [(face+.104,y+(u-150)*.0071,2.765+(72-v)*.00295) for u,v in path],.00215,pale)


def simhadwara(x,y,m):
    # District and field photographs show a covered, painted vestibule with a
    # view straight through the western opening into the courtyard.
    height=4.54
    arch_x=x+1.88
    for side in (-1,1):
        yy=y+side*2.60
        box("Simhadwara_Passage_Wall",(x,yy,2.07),(4.60,.38,4.14),m["brick"],.025)
        floor("Simhadwara_Dressed_Dado",x-2.30,x+2.42,yy-.23,yy+.23,.48,m["trim"],.48)
        box("Simhadwara_Entrance_Bay",(arch_x,y+side*1.87,2.065),(.38,1.37,4.13),m["brick"],.028)
        pillar("Simhadwara_Painted_Post",arch_x+.15,y+side*1.23,.13,2.44,.206,m["gate_red"],m["gate_green"])
        gate_guardian(arch_x+.52,y+side*1.985,side,m)
        for i in range(7):
            box("Simhadwara_Façade_Brick_Band",(arch_x+.20,y+side*1.86,.67+i*.48),
                (.10,1.20,.088),m["gate_mane"],.014)

    # The door opening remains straight through; the visible upper spandrel
    # carries the purple field, scalloped green border, and stacked eave bands.
    for side in (-1,1):
        yy=y+side*1.04
        box("Simhadwara_Black_Carved_Jamb",(arch_x+.236,yy,1.34),(.164,.215,2.49),m["dark"],.015)
        for line in (-.073,.073):
            box("OrnamentDetail_Simhadwara_Jamb_Band",(arch_x+.329,yy+line,1.35),
                (.028,.027,2.47),m["stone"],.006)
        for i in range(30):
            v=.22+i*.077
            carving_line("OrnamentDetail_Simhadwara_Jamb_Leaf",[(arch_x+.344,yy-.024,v),
                         (arch_x+.344,yy+.018,v+.029),(arch_x+.344,yy+.041,v+.016)],.005,m["gate_etch"])

    def arc(span,rise,spring,scalloped=False):
        points=[]
        for i in range(109):
            angle=math.pi*i/108
            lobes=1-.051*math.sin(7*angle)**2 if scalloped else 1
            points.append((arch_x+.226,y+span*lobes*math.cos(angle),spring+rise*lobes*math.sin(angle)))
        return points

    def spandrel(name,upper,lower,material):
        n=len(upper)
        front=[(arch_x+.212,yy,zz) for _,yy,zz in upper+lower]
        back=[(arch_x+.103,yy,zz) for _,yy,zz in upper+lower]
        faces=[]
        for i in range(n-1):
            quad=(i,i+1,i+n+1,i+n)
            faces.extend((quad,tuple(index+2*n for index in reversed(quad)),
                          (i,i+2*n,i+1+2*n,i+1), (i+n,i+n+1,i+1+3*n,i+3*n)))
        faces.extend(((0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)))
        add_mesh("Simhadwara_"+name,front+back,faces,material)

    inner=arc(1.185,.88,2.59,True)
    lower=[(xx,yy,min(zz-.009,2.875 if abs(yy-y)<1.07 else 2.59)) for xx,yy,zz in inner]
    spandrel("Green_Spandrel",inner,lower,m["gate_green"])
    spandrel("Purple_Spandrel",arc(1.785,.86,3.35),inner,m["gate_purple"])
    for span,rise,spring,radius,key in ((1.185,.88,2.59,.035,"gate_green"),(1.217,.909,2.614,.016,"gate_gold"),
                                        (1.62,.79,3.26,.041,"gate_red"),(1.69,.83,3.30,.043,"dark"),
                                        (1.77,.86,3.35,.050,"dola_lime"),(1.79,.864,3.38,.027,"gate_gold")):
        carving_line("OrnamentDetail_Simhadwara_Painted_Arch",arc(span,rise,spring,span<1.30),radius,m[key])

    floor("Simhadwara_Vestibule_Roof",x-2.65,x+3.01,y-2.97,y+2.97,height,m["plaster"],.30)
    for j in range(13):
        box("Simhadwara_Roof_Frieze",(x+2.32,y+(j-6)*.429,4.24),(.44,.155,.19),m["trim"],.014)
    band_tower("Simhadwara_Gate_Pidha",x-.21,y,height,4.88,2.35,m,tiers=5)
    floor("Simhadwara_Threshold",arch_x-.44,arch_x+.64,y-1.06,y+1.06,.09,m["stone"],.09)
    bhikari_lintel(arch_x+.249,y,m)
    landmark("simhadwara",(arch_x+.33,y,2.25),(x+7.02,y,0))
    landmark("bhikari_das_lintel",(arch_x+.354,y,2.78),(x+4.29,y,0))
    plaque("East_Gate_Wall_Fragment",x-.45,y-7.14,1.21,m["stone"])
    landmark("gate_wall_fragment",(x-.55,y-7.14,1.38),(x-2.97,y-7.14,0))


def plaque(name,x,y,z,m,turn=0,width=.85,height=.55):
    obj=box(name,(x,y,z),(.115,width,height),m,.031)
    obj.rotation_euler.z=turn


def dola_mandapa(x,y,m):
    white=m["dola_lime"]
    floor("Dola_Raised_Pitha",x-2.49,x+2.49,y-2.16,y+2.16,.59,white,.59)
    floor("Dola_Cornice",x-2.55,x+2.55,y-2.22,y+2.22,.62,white,.12)
    steps("Dola_Mandapa_Steps",x+3.51,y,0,.62,4,.255,2.52,white)
    for yy in (y-2.17,y+2.17):
        for i in range(11):
            box("OrnamentDetail_Dola_Frieze_Bracket",(x-2.24+i*.448,yy,.44),
                (.144,.115,.18),white,.018)
    arch_x=x-.52
    for sign in (-1,1):
        yy=y+sign*1.08
        pillar("Dola_Arch_Post",arch_x,yy,.62,1.62,.36,white,white)
        box("Dola_Arch_Post_Band",(arch_x,yy,1.67),(.46,.48,.13),white,.019)
        box("Dola_Impost",(arch_x,yy,2.16),(.50,.56,.20),white,.025)
        lion("Dola_Outer_Lion",x+2.08,y+sign*1.93,.62,m,.63)
        # Two upright stone figures flank the stair mouth inside the lions.
        guard_y=y+sign*1.30
        box("Dola_Stair_Figure_Back",(x+2.18,guard_y,.94),(.17,.31,.64),white,.051)
        bulb("Dola_Stair_Figure_Head",(x+2.29,guard_y,1.14),(.081,.086,.097),m["trim"])
        bulb("Dola_Stair_Figure_Body",(x+2.29,guard_y,.97),(.103,.12,.145),m["trim"])
        beam("Dola_Stair_Figure_Arm",(x+2.33,guard_y-sign*.084,1.02),
             (x+2.37,guard_y+sign*.044,.94),.048,m["trim"])
        beam("Dola_Stair_Figure_Leg",(x+2.32,guard_y,.93),
             (x+2.39,guard_y-sign*.063,.69),.055,m["trim"])

    # The field photograph shows a broad, solid arch with a scalloped opening.
    vertices=[]
    faces=[]
    segments=72
    for j in range(segments+1):
        angle=math.pi*j/segments
        cusp=1-.115*abs(math.sin(5*angle))**.72
        for depth in (-.21,.21):
            vertices.extend(((arch_x+depth,y+.91*cusp*math.cos(angle),2.20+1.04*cusp*math.sin(angle)),
                             (arch_x+depth,y+1.29*math.cos(angle),2.20+1.39*math.sin(angle))))
        if j:
            a=4*(j-1)
            b=4*j
            faces.extend(((a,b,b+1,a+1),(a+2,a+3,b+3,b+2),
                          (a,a+2,b+2,b),(a+1,b+1,b+3,a+3)))
    faces.extend(((0,1,3,2),(4*segments,4*segments+2,4*segments+3,4*segments+1)))
    arch=add_mesh("Dola_White_Cusped_Arch",vertices,faces,white)
    bevel=arch.modifiers.new("Worn stone edges","BEVEL")
    bevel.width=.013
    bevel.segments=2
    landmark("dola",(x-.35,y,2.62),(x+4.45,y-.55,0))


def paired_reliefs(x,y,m):
    stone=m["relief_stone"]
    red=m["sindoor"]
    floor("Bhairavi_Kali_Platform",x-.72,x+.47,y-1.04,y+1.04,.38,stone,.38)
    box("Bhairavi_Kali_Alcove_Back",(x-.30,y,1.36),(.30,2.38,2.56),m["dola_lime"])
    left=y-.50
    right=y+.46
    box("Ekapaada_Bhairavi_Tall_Rectangular_Stele",(x-.08,left,1.12),(.23,1.01,1.48),stone,.073)
    box("Dvipada_Kali_Low_Stele",(x-.05,right,.82),(.235,.84,.87),stone,.085)
    bulb("Dvipada_Kali_Rounded_Stele_Head",(x-.052,right,1.20),(.117,.412,.353),stone)
    for name,yy,head,spread in (("Ekapaada_Bhairavi",left,1.54,1),
                                ("Dvipada_Kali",right,1.33,.83)):
        bulb(name+"_Head",(x+.125,yy,head),(.106,.124*spread,.177),stone)
        bulb(name+"_Torso",(x+.107,yy,head-.36),(.112,.198*spread,.257),stone)
        bulb(name+"_Sindoor_Face",(x+.212,yy,head-.013),(.044,.101*spread,.149),red)
        beam(name+"_Sindoor_Torso",(x+.215,yy,head-.24),(x+.211,yy,head-.61),.018,red)
        for sign in (-1,1):
            elbow=(x+.128,yy+sign*.278*spread,head-.40)
            beam(name+"_Upper_Arm",(x+.125,yy+sign*.132*spread,head-.235),elbow,.081,stone)
            beam(name+"_Forearm",elbow,(x+.153,yy+sign*.307*spread,head-.171),.069,stone)
            bulb(name+"_Upper_Corner_Detail",(x+.067,yy+sign*.332*spread,head+.14),
                 (.074,.091,.131),stone)

    beam("Ekapaada_Bhairavi_Single_Leg",(x+.13,left,1.23),(x+.167,left,.55),.096,stone)
    bulb("Ekapaada_Bhairavi_Foot",(x+.205,left,.54),(.104,.106,.072),stone)
    for sign in (-1,1):
        attendant_y=left+sign*.343
        bulb("Ekapaada_Bhairavi_Lower_Relief_Head",(x+.093,attendant_y,.89),(.064,.064,.078),stone)
        beam("Ekapaada_Bhairavi_Lower_Relief_Body",(x+.098,attendant_y,.83),
             (x+.116,attendant_y+sign*.039,.56),.076,stone)
        knee=(x+.184,right+sign*.267,.71)
        beam("Dvipada_Kali_Bent_Thigh",(x+.14,right+sign*.074,.87),knee,.113,stone)
        beam("Dvipada_Kali_Bent_Leg",knee,(x+.205,right+sign*.133,.51),.087,stone)
        bulb("Dvipada_Kali_Foot",(x+.22,right+sign*.137,.48),(.10,.095,.068),stone)
    # Blend each stele and its carving into one weathered stone surface.
    for prefix,stele in (("Ekapaada_Bhairavi","Tall_Rectangular_Stele"),
                         ("Dvipada_Kali","Low_Stele")):
        bpy.ops.object.select_all(action="DESELECT")
        backing=bpy.data.objects[prefix+"_"+stele]
        bpy.context.view_layer.objects.active=backing
        for obj in bpy.context.scene.objects:
            if obj.name.startswith(prefix+"_") and obj.data.materials[0]==stone:
                obj.select_set(True)
        bpy.ops.object.join()
        remesh=backing.modifiers.new("Continuous carved stone","REMESH")
        remesh.mode="VOXEL"
        remesh.voxel_size=.009
        remesh.use_smooth_shade=True
        bpy.ops.object.modifier_apply(modifier=remesh.name)
        smooth=backing.modifiers.new("Weathered relief transitions","SMOOTH")
        smooth.factor=.65
        smooth.iterations=9
    # IndiTales photograph of the paired stones. Both have short yellow flower
    # offerings above the red faces. The right image has one red raised hand.
    from west_sanctum_relief import Relief
    offerings=Relief()
    for yy,head in ((left,1.54),(right,1.33)):
        for j in range(3):
            offerings.flower(yy+.037*(j-1),-.211,head+.151+.021*(j%2),
                             .044,"orange" if j==0 else "yellow","yellow",7)
        for side in (-1,1):
            offerings.arc(lambda t:(yy+side*(.018+.074*t),-.224+.018*t,
                                    head-.271+.067*t*t),.012,"red",12)
        for j in range(9):
            offerings.bead(yy+.109*math.cos(math.pi*j/8),-.214,
                           head-.19-.054*math.sin(math.pi*j/8),.018,"black")
    offerings.ellipsoid((right-.254,-.219,1.19),(.039,.021,.102),offerings.p["red"])
    for j in range(5):
        offerings.arc(lambda t:(right-.254+(j-2)*(.013+.007*t),-.22,
                                1.25+.072*t-.008*abs(j-2)),.009,"red",9)
    # The shared plinth carries one white flower and a long green stem.
    offerings.flower(-.031,-.314,.476,.082,"white","yellow",6)
    offerings.arc(lambda t:(-.031+.316*t,-.314-.054*t,.47-.064*t),.009,"green")
    offerings.install("RenderOnly_Paired_Stele_Offerings",(x,y,0))
    landmark("ekapada_bhairavi",(x+.24,left,1.28),(x+2.4,y-.54,0))
    landmark("dvipad_kali",(x+.24,right,1.10),(x+2.4,y+.59,0))


def courtyard_paving(m):
    # Narrow joints and weathered blocks visible in the paved approach photos.
    paving=m["paving"]
    warm=mats.create_sandstone("Biraja_Paving_Warm_Blocks",(.36,.275,.201,1),roughness=.97)
    worn=mats.create_sandstone("Biraja_Paving_Worn_Blocks",(.29,.245,.202,1),roughness=.98)
    materials=(paving,paving,paving,warm,worn)
    for row in range(9):
        y=(row-4)*1.37
        for column in range(30):
            x=16.6+column*1.32 + .62*(row%2)
            # Lower continuous collision surface; the thin slabs are visual.
            z=.012
            floor("RenderOnly_Approach_Paving_Block",x-.644,x+.644,y-.66,y+.66,z,
                  materials[(column*7+row*13+column*row)%len(materials)],.017)


def perimeter_features(m):
    # Present-day roof footprints visible in the aerial. Anonymous buildings
    # are retained as architecture without assigning them shrine identities.
    for name,x,y,w,d,h in (
        ("Northwest_Sheet_Roof", -25,28.1,10.75,11.2,3.6),
        ("North_Perimeter_Rooms", 20.3,40.0,16.5,5.7,3.38),
        ("East_Row_Enclosure", 50.3,19,5.1,10.3,3.23),
        ("Southwest_Roof", -10.4,-24.6,11.5,10,3.12),
        ("South_Row_Late_Roof", 28.2,-27.2,23.4,10.2,3.26),
        ("South_East_Service_Room", 48.0,-27.6,7.1,6.5,3.10),
    ):
        floor(name+"_Foundation",x-w/2,x+w/2,y-d/2,y+d/2,.12,m["stone"])
        box(name+"_Walls",(x,y,h/2),(w,d,h),m["plaster"])
        floor(name+"_Ribbed_Roof",x-w/2-.20,x+w/2+.20,y-d/2-.2,y+d/2+.2,h+.24,m["metal"],.32)
    for x,y,r in ((-8.7,15.0,3.3),(25.3,31.1,4.4),(38.0,-24.8,3.4),(-9.0,36.2,3.4)):
        # Branched rounded crown, with split-trunk stone-platform tree toward Dola.
        beam("Courtyard_Tree_Trunk",(x,y,.0),(x,y,4.53),r*.13,m["wood"])
        for i in range(9):
            a=i*math.tau/9
            dx=r*.62*math.cos(a)
            dy=r*.64*math.sin(a)
            hz=4.42+.55*math.sin(i*3.4)
            beam("Courtyard_Tree_Branch",(x,y,2.50),(x+dx,y+dy,hz),r*.034,m["wood"])
            for j in range(5):
                t=j*2.399963+a
                radius=r*(.29+j*.012)
                bulb("Tree_Canopy_Cluster",(x+dx+radius*.83*math.cos(t),
                     y+dy+radius*.76*math.sin(t),hz+.35+.43*math.cos(i+j*1.37)),
                     (radius,radius*.85,radius*.68),m["leafshade"] if (i+j)%3 else m["green"])
    x,y=25.3,31.1
    bulb("Sacred_Tree_Stone_Pitha",(x,y,.24),(1.75,1.77,.25),m["stone"])
    for j in range(20):
        a=j*math.tau/20
        tx=x+1.5*math.cos(a)
        ty=y+1.23*math.sin(a)
        beam("OrnamentDetail_Sacred_Tree_Vow_Cloth",(tx,ty,2.56),(tx+.12,ty,2.04),.033,
             m["red"] if j%3 else m["ochre"])
    landmark("sacred_tree",(x,y,1.62),(x,y-2.8,0))


def jagamohana_hero_stone(x,y,z,m):
    # Mishra and Acharya, figs. 12–13. Use the photographed silhouette and
    # register proportions, scaled to the published 3 ft 6 in by 2 ft 5 in.
    stone=m["hero_stone"]
    name="Jagamohana_Hero_Stone"

    def point(u,v,depth=0):
        return (x+depth,y+(u-290)*.737/540,z+(1060-v)*1.067/1050)

    def stroke(label,points,radius,depth=.005,material=stone):
        carving_line("OrnamentDetail_"+name+"_"+label,[point(u,v,depth) for u,v in points],radius,material)

    def oval(label,u,v,width,height,depth=.015,thick=.022):
        bulb("OrnamentDetail_"+name+"_"+label,point(u,v,depth),(thick,width*.737/540,height*1.067/1050),stone)

    def figure(label,head,body,arms,legs,scale):
        u,v=head
        oval(label+"_Head",u,v,12*scale,16*scale)
        oval(label+"_Body",*body,17*scale,25*scale)
        for limb in (*arms,*legs):
            stroke(label+"_Limb",limb,.009*scale)

    outline=[(510,1060),(552,834),(553,351),(543,222),(512,133),(457,77),
             (377,42),(287,10),(199,42),(118,84),(61,146),(26,221),
             (11,318),(17,592),(36,801),(91,1060)]
    n=len(outline)
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    faces.extend((i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n))
    slab=add_mesh(name,[point(u,v,d) for d in (0,-.145) for u,v in outline],faces,stone)
    bevel=slab.modifiers.new("Worn slab edges","BEVEL")
    bevel.width=.014
    bevel.segments=3
    stroke("Tapered_Frame",[(508,902),(534,647),(528,343),(512,209),(474,139),(415,91),
                          (287,29),(164,81),(94,136),(50,222),(33,327),(45,628),(76,896)],.017)
    for height,left,right in ((321,45,525),(532,61,530),(896,102,497)):
        stroke("Register_Moulding",[(left,height+3),(224,height-2),(371,height-2),(right,height+3)],.014)

    # Upper register: a pidha shrine, seated pair and attendants with elephant.
    for v,half in ((58,39),(90,86),(117,125)):
        stroke("Pidha_Eave",[(285-half,v+3),(285,v-3),(285+half,v+3)],.014)
    for u in (166,405):
        stroke("Pidha_Jamb",[(u,124),(u,302)],.014)
    figure("Crowned_Left",(219,151),(222,220),[[(220,181),(193,222),(208,252)],[(238,192),(269,192),(278,167)]],
           [[(217,236),(204,271),(199,295)],[(231,234),(276,264),(251,292)]],1.35)
    figure("Crowned_Right",(347,178),(347,241),[[(356,199),(377,234),(369,258)]],
           [[(350,254),(370,284),(335,293)],[(344,254),(306,270),(309,294)]],1.25)
    stroke("Left_Crown",[(204,148),(211,126),(219,130),(233,152)],.009)
    stroke("Right_Crown",[(333,172),(337,157),(350,155),(363,168)],.007)
    stroke("Seat_Platform",[(179,293),(232,285),(265,293),(290,305),(392,300)],.008)
    figure("Standing_Attendant",(458,169),(457,227),[[(444,207),(419,226),(414,190)]],
           [[(447,244),(439,295)],[(471,241),(469,297)]],1.05)
    oval("Elephant_Body",89,265,37,22)
    oval("Elephant_Head",131,253,15,15)
    stroke("Elephant_Trunk",[(137,259),(147,274),(141,294),(130,298)],.006)
    for u in (66,92,111):
        stroke("Elephant_Leg",[(u,274),(u-3,303)],.007)

    # Middle register: the palanquin and musicians, beneath the carved bows.
    for u,width in ((84,25),(343,31),(444,36)):
        stroke("Bow",[(u-width,345),(u-width*.7,367),(u+width*.7,369),(u+width,348)],.01)
    stroke("Palanquin_Canopy",[(169,417),(169,345),(218,337),(279,345),(283,414)],.013)
    stroke("Palanquin_Pole",[(62,426),(187,429),(314,429),(400,417)],.011)
    figure("Palanquin_Seat",(211,370),(216,396),[],[[(216,398),(242,403),(244,417)]],.80)
    for u,v,step in ((79,404,13),(141,409,20),(223,454,17),(313,416,25),(403,415,19),(477,411,17)):
        figure("Procession",(u,v),(u+4,v+43),[[(u,v+26),(u+22,v+32),(u+30,v+14)]],
               [[(u,v+55),(u-8,v+77),(u+7,min(522,v+105))],
                [(u+11,v+56),(u+step,v+81),(u+step+8,min(521,v+106))]],.84)

    # Lower register: the hero in a long stride, opposed by kneeling figures.
    figure("Hero",(235,640),(203,719),[[(191,691),(139,652),(120,603)],[(226,696),(280,746),(352,749)]],
           [[(187,743),(148,773),(125,857)],[(204,747),(225,797),(274,867)]],2.35)
    oval("Hero_Topknot",241,605,18,20,depth=.018,thick=.026)
    oval("Hero_Ear_Pendant",205,655,8,17,depth=.027,thick=.015)
    stroke("Hero_Collar",[(204,669),(214,682),(235,682),(248,670)],.006,depth=.028)
    stroke("Hero_Lower_Garment",[(174,730),(197,748),(221,749),(246,770),(263,804)],.008,depth=.018)
    stroke("Hero_Upraised_Blade",[(117,599),(191,570),(279,557),(341,546)],.013)
    stroke("Chhatra",[(91,571),(130,554),(184,547),(232,558),(265,571)],.009)
    for u,v in ((433,604),(429,782)):
        figure("Kneeling_Figure",(u,v),(u-6,v+35),[[(u-18,v+28),(u-48,v+12),(u-37,v-31)]],
               [[(u-4,v+49),(u-36,v+58),(u+21,v+65)],[(u+2,v+45),(u+14,v+76),(u-24,v+79)]],1.19)
    stroke("Lifted_Shield",[(376,558),(402,541),(469,549),(496,574),(475,595)],.012)
    stroke("Lower_Shield_Rim",[(373,744),(399,720),(465,704),(490,720),(476,736)],.009)

    # Trace only discernible incisions in the Trust close-up. The two published
    # readings are in the viewer, leaving uncertain stroke joins unresolved.
    visible_strokes=[[(31,130),(50,124),(65,128),(71,143),(52,143)],[(79,126),(97,126),(110,138),(105,153),(87,160)],
                     [(112,114),(124,103),(150,103),(157,122),(146,133)],[(142,133),(157,133),(166,148),(149,158)],
                     [(171,113),(195,113),(206,124),(204,142)],[(204,144),(214,131),(230,131),(242,149)],
                     [(245,119),(269,118),(280,131),(280,150)],[(282,141),(301,138),(318,145),(324,157)],
                     [(333,106),(349,99),(373,100)],[(352,102),(351,123),(368,145)],
                     [(72,185),(104,182),(127,181),(145,184)],[(113,185),(112,205),(107,218),(93,220)],
                     [(142,187),(160,182),(177,187),(182,200),(174,215),(158,210)],
                     [(192,188),(225,188),(246,190)],[(222,190),(214,205),(233,215),(230,232)],
                     [(243,188),(265,183),(277,191),(271,207)],[(298,186),(311,175),(334,177),(346,192)],
                     [(335,188),(354,199),(351,220),(337,235)],[(357,196),(381,188),(399,191),(412,204)]]
    for path in visible_strokes:
        stroke("Surviving_Incision",[(101+u*.76,909+(v-95)*.62) for u,v in path],.0023,
               depth=.0004,material=m["hero_incisions"])
    landmark("hero_stone",(x+.045,y,z+.56),(x+1.75,y+.66,.36))


def epigraphy(m):
    # Trust locations for all five surviving records. The fragmented text on
    # three pieces is undeciphered. Do not carve invented letters into them.
    plaque("Chodaganga_Lamp_Grant_Stone",8.30,-5.29,1.57,m["stone"],math.pi/2)
    landmark("chodaganga_record",(8.30,-5.42,1.57),(8.30,-7.42,0))
    jagamohana_hero_stone(18.4,-4.06,.36,m)
    plaque("Southwest_Wall_Inscribed_Fragment",-23.73,-33.57,1.37,m["stone"],math.pi/2,width=.96,height=.48)
    landmark("southwest_fragment",(-23.73,-33.50,1.39),(-23.73,-30.87,0))
    # The IGNCA records early fragments in the temple walls. Their positions
    # in the current photo mosaic are uncertain, so use one attributed study
    # grouping rather than attaching a new identity to an unconfirmed niche.
    for i,key in enumerate(("Ardhanarisvara","Lakulisa","Uma_Mahesvara","Matrikas")):
        x=8.6+i*2.32
        y=5.45
        relief("OrnamentDetail_Study_"+key,x,y,.46,m["stone"],m,
                    shape="seated" if i>1 else "standing",face=1)
    landmark("carved_fragments",(12.1,5.56,1.61),(12.15,7.57,0))


def build():
    geom.clear_scene()
    round_meshes.clear()
    m={
        "plaster":mats.create_sandstone("Biraja_Weathered_Limewash",(.43,.39,.46,1),roughness=.93),
        "trim":mats.create_sandstone("Biraja_Offwhite_Moulding",(.59,.55,.54,1),roughness=.90),
        "paving":mats.create_sandstone("Biraja_Worn_Courtyard",(.32,.245,.176,1),roughness=.97),
        "stone":mats.create_sandstone("Biraja_Khondalite_Dressed",(.22,.188,.15,1),roughness=.92),
        "dark":mats.create_black_stone("Biraja_Dark_Relief",(.071,.059,.049,1),roughness=.88),
        "relief_stone":mats.create_black_stone("Biraja_Paired_Relief_Stone",(.098,.089,.081,1),roughness=.92),
        "sindoor":mats.create_terracotta("Biraja_Relief_Sindoor",(.57,.052,.058,1)),
        "dola_lime":mats.create_sandstone("Biraja_Dola_Whitewash",(.73,.70,.66,1),roughness=.96),
        "hero_stone":mats.create_sandstone("Biraja_Hero_Khondalite",(.34,.30,.246,1),roughness=.95),
        "hero_incisions":mats.create_black_stone("Biraja_Hero_Incision_Shadow",(.19,.16,.127,1),roughness=.97),
        "gate_elephant":mats.create_black_stone("Biraja_Gate_Elephant_Bluegrey",(.245,.32,.39,1),roughness=.87),
        "gate_mane":mats.create_black_stone("Biraja_Gate_Mane_Oxide",(.18,.092,.075,1),roughness=.87),
        "gate_red":mats.create_black_stone("Biraja_Gate_Red_Paint",(.47,.069,.124,1),roughness=.85),
        "gate_gold":mats.create_black_stone("Biraja_Gate_Yellow_Paint",(.74,.47,.087,1),roughness=.85),
        "gate_green":mats.create_black_stone("Biraja_Gate_Green_Paint",(.081,.32,.116,1),roughness=.85),
        "gate_purple":mats.create_black_stone("Biraja_Gate_Purple_Paint",(.23,.13,.32,1),roughness=.85),
        "gate_etch":mats.create_black_stone("Biraja_Gate_Worn_Edges",(.234,.205,.165,1),roughness=.95),
        "darshan_black":mats.create_black_stone("Biraja_Darshan_Dark_Stone",(.052,.040,.037,1),roughness=.46),
        "darshan_silver":mats.create_brass_metal("Biraja_Darshan_Silverwork",(.75,.73,.691,1)),
        "darshan_wine":mats.create_red_silk("Biraja_Darshan_Maroon_Brocade",(.29,.046,.081,1)),
        "darshan_orange":mats.create_red_silk("Biraja_Darshan_Saffron_Silk",(.64,.19,.027,1)),
        "darshan_yellow":mats.create_terracotta("Biraja_Darshan_Yellow_Petals",(.85,.55,.047,1)),
        "darshan_rose":mats.create_terracotta("Biraja_Darshan_Rose_Petals",(.66,.123,.219,1)),
        "sanctum_tile_blue":mats.create_white_marble("Biraja_Sanctum_Blue_Tiles",(.17,.308,.453,1),roughness=.35),
        "idol":mats.create_sandstone("Biraja_Iconographic_Study_Stone",(.32,.22,.115,1),roughness=.76),
        "metal":mats.create_black_stone("Biraja_Corrugated_GI",(.15,.16,.17,1),roughness=.81),
        "wood":mats.create_wood("Biraja_Door_Grain",(.16,.077,.039,1)),
        "brick":mats.create_terracotta("Biraja_Red_Pillar",(.31,.071,.046,1)),
        "red":mats.create_red_silk("Biraja_Red_Seva_Cloth",(.39,.042,.023,1)),
        "ochre":mats.create_red_silk("Biraja_Ochre_Paint",(.53,.238,.046,1)),
        "green":mats.create_black_stone("Biraja_Olive_Green",(.126,.228,.085,1),roughness=.91),
        "leafshade":mats.create_black_stone("Biraja_Tree_Shade",(.065,.122,.036,1),roughness=.97),
        "blue":mats.create_black_stone("Biraja_Fascia_Blue",(.072,.135,.255,1),roughness=.92),
        "tile_blue":mats.create_white_marble("Nabhi_Tile_Blue",(.20,.40,.51,1)),
        "tile_green":mats.create_white_marble("Nabhi_Tile_Green",(.28,.41,.26,1)),
        "tile_yellow":mats.create_white_marble("Nabhi_Tile_Ochre",(.49,.43,.22,1)),
        "brass":mats.create_brass_metal("Biraja_Votive_Brass",(.65,.40,.12,1)),
        "flame":mats.create_flame_emission("Biraja_Deepa_Flame",strength=3.0),
    }
    boundary(m)
    courtyard_paving(m)
    main_complex(m)
    # The medical deity temple and both Deva Sabha halls occupy the north/east courts.
    pidha_shrine("baidyanatha",39.9,10.4,4.10,.18,m,total=7.0)
    roofed_linga_hall("sahasralinga_i",50.2,36.1,6,10.5,53,24,-1,m,votives=1)
    roofed_linga_hall("sahasralinga_ii",38.4,38.8,5.80,10.20,37,0,1,m,votives=5)
    isanesvara(5.2,31.2,m)
    pidha_shrine("bhushandesvara",-23.7,-27.0,3.50,.18,m,total=5.5)
    bagalamukhi(-16.2,-8.45,m)
    paired_reliefs(-17.2,6.60,m)
    nabhi_gaya(5.30,8.20,m)
    dola_mandapa(-1.20,-17.65,m)
    perimeter_features(m)
    epigraphy(m)
    pillar("Simha_Stambha_Main",34.1,0,0,3.12,.41,m["stone"],m["trim"])
    lion("Simha_Stambha_Lion",34.1,0,3.12,m,.83)
    landmark("simha_stambha",(34.1,0,3.19),(37.3,2.1,0))
    bpy.context.view_layer.update()
    true_north=Matrix.Rotation(math.radians(-19),4,"Z")
    for obj in bpy.context.scene.objects:
        if obj.parent is None:
            obj.matrix_world=true_north @ obj.matrix_world
    path=os.path.join(os.path.dirname(os.path.dirname(__file__)),"godot","assets","models",
                      "jajpur_biraja_kshetra_full.glb")
    if globals().get('DEFER_GLB_EXPORT'):
        return
    from surface_detail import prepare_scene
    bpy.context.view_layer.update()
    prepare_scene()
    bpy.ops.export_scene.gltf(filepath=path,export_format="GLB",export_apply=True,
                              export_yup=True,export_materials="EXPORT",
                              export_cameras=False,export_lights=False)
    print("Exported Biraja precinct:",path,flush=True)


if __name__=="__main__":
    build()
