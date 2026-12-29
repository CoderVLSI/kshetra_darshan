"""Ujjain Harsiddhi precinct, from aerial imagery and documented features."""
import math
import os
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
    anchor("Harsiddhi_"+key,sight)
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



def disc(name,x,y,z,r,material):
    outline=[(x+r*math.cos(i*math.tau/80),y+r*math.sin(i*math.tau/80),z) for i in range(80)]
    return add_mesh(name,outline,[tuple(reversed(range(80)))],material)


def ring(name,x,y,z,r,width,material):
    pts=[(x+r*math.cos(i*math.tau/96),y+r*math.sin(i*math.tau/96),z) for i in range(97)]
    return carving_line(name,pts,width,material)


def taper_tower(name,x,y,z,width,height,m,number_of_spirelets=4):
    profile=((1,0),(.995,.08),(.98,.20),(.93,.37),(.83,.56),(.69,.73),(.47,.87),(.27,.96),(.20,1))
    outline=[(1,-.27),(1,.27),(.88,.27),(.88,.62),(.80,.62),(.80,.80),(.62,.80),(.62,.88),(.27,.88),(.27,1)]
    rim=[(a*math.cos(i*math.pi/2)-b*math.sin(i*math.pi/2),
          a*math.sin(i*math.pi/2)+b*math.cos(i*math.pi/2)) for i in range(4) for a,b in outline]
    verts=[(x+a*width*.5*r,y+b*width*.5*r,z+height*t) for r,t in profile for a,b in rim]
    n=len(rim)
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(profile)-1) for i in range(n)]
    faces.append(tuple(range((len(profile)-1)*n,len(profile)*n)))
    add_mesh(name+"_Curved_Spire",verts,faces,m["red_stone"])
    for side in range(number_of_spirelets):
        a=side*math.tau/number_of_spirelets
        sx=x+width*.395*math.cos(a)
        sy=y+width*.395*math.sin(a)
        for i in range(9):
            t=i/9
            w=width*.28*(1-.78*t**1.6)
            floor(name+"_Attached_Spirelet",sx-w/2,sx+w/2,sy-w/2,sy+w/2,
                  z+height*(.51*t+.058),m["red_stone"],height*.056)
        bulb(name+"_Spirelet_Finial",(sx,sy,z+height*.58),(.15,.15,.29),m["red_stone"])
    for level in (.025,.049,.10):
        w=width*(1.02-level*.20)
        floor(name+"_Banded_Base",x-w/2,x+w/2,y-w/2,y+w/2,z+height*level,
              m["red_stone"],.11)
    bulb(name+"_Ribbed_Crown",(x,y,z+height+.07),(width*.22,width*.22,.26),m["red_stone"])
    for i in range(20):
        a=i*math.tau/20
        bulb(name+"_Crown_Rib",(x+width*.20*math.cos(a),y+width*.20*math.sin(a),z+height+.11),
             (.12,.12,.18),m["red_stone"])
    bulb(name+"_Golden_Kalasha",(x,y,z+height+.48),(.23,.23,.34),m["brass"])
    beam(name+"_Flag_Pole",(x,y,z+height+.68),(x,y,z+height+1.77),.035,m["metal"])
    verts=[(x,y,z+height+1.67),(x-.89,y+.22,z+height+1.56),(x-.44,y+.12,z+height+1.21),(x,y,z+height+1.23)]
    add_mesh("RenderOnly_"+name+"_Flag",verts,[(0,1,2,3),(3,2,1,0)],m["vermilion"])


def deepa_tower(key,x,y,height,m):
    """Oil-blackened tall masonry core and the documented total of 726 cups."""
    stone=m["oil_stone"]
    for i,(w,z) in enumerate(((3.34,.24),(2.91,.44),(2.51,.66),(2.28,.83))):
        floor(key+"_Moulded_Pedestal_"+str(i),x-w/2,x+w/2,y-w/2,y+w/2,z,stone,.24)
    top=height-.82
    count=48
    rings=25
    verts=[]
    for row in range(rings+1):
        t=row/rings
        radius=1.02*(1-.87*t**1.82)
        verts.extend((x+radius*math.cos(i*math.tau/count),y+radius*math.sin(i*math.tau/count),.83+top*t)
                     for i in range(count))
    faces=[(z*count+i,z*count+(i+1)%count,(z+1)*count+(i+1)%count,(z+1)*count+i)
           for z in range(rings) for i in range(count)]
    faces.append(tuple(range(rings*count,len(verts))))
    add_mesh(key+"_Stone_Core",verts,faces,stone)
    tier_counts=[16]*6+[15]*7+[14]*7+[12]*3+[10]*2+[8]
    assert sum(tier_counts)==363
    for tier,lamps in enumerate(tier_counts):
        t=(tier+.7)/(len(tier_counts)+.5)
        base_r=1.02*(1-.87*t**1.82)
        for i in range(lamps):
            a=(i+.40*(tier%2))*math.tau/lamps
            dx,dy=math.cos(a),math.sin(a)
            h=.83+top*t
            lip=base_r+.18*(1-.43*t)
            beam("OrnamentDetail_"+key+"_Stone_Bracket",
                 (x+(base_r-.019)*dx,y+(base_r-.019)*dy,h-.136),
                 (x+lip*dx,y+lip*dy,h),.083*(1-.4*t),stone)
            bulb("OrnamentDetail_"+key+"_Lamp_Cup",(x+lip*dx,y+lip*dy,h+.025),
                 (.103*(1-.42*t),.103*(1-.42*t),.047),m["cup"])
    bulb(key+"_Stone_Crown",(x,y,height-.015),(.20,.20,.24),stone)


def yantra_mural(x,y,z,m):
    """Painted interlaced geometry, lotus bands and bindu. No guessed lettering."""
    disc("RenderOnly_Yantra_Red_Ochre_Field",x,y,z,1.91,m["mural_clay"])
    disc("RenderOnly_Yantra_Cream_Circle",x,y,z-.002,1.69,m["parchment"])
    for radius,color,width in ((1.84,"ink",.018),(1.75,"mural_gold",.018),(1.49,"mural_red",.017),
                               (1.24,"ink",.014),(1.12,"mural_red",.009)):
        ring("RenderOnly_Yantra_Painted_Rim",x,y,z-.008,radius,width,m[color])
    for n,r0,r1,color in ((16,1.52,1.78,"mural_gold"),(8,1.26,1.48,"mural_red")):
        for i in range(n):
            a=i*math.tau/n
            xy=[(x+(r0+(r1-r0)*math.sin(j*math.pi/22)**.90)*math.cos(a+(j/22-.5)*math.tau/n),
                 y+(r0+(r1-r0)*math.sin(j*math.pi/22)**.90)*math.sin(a+(j/22-.5)*math.tau/n),z-.004)
                for j in range(23)]
            add_mesh("RenderOnly_Yantra_Lotus_Petal",xy,
                     [tuple(range(len(xy))),tuple(reversed(range(len(xy))))],m[color])
    levels=[
        (1.13,-.52,.98), (.89,-.36,.79), (.61,-.23,.60), (.33,-.16,.40),
        (-1.02,.53,1.00),(-.80,.37,.82),(-.60,.26,.62),(-.39,.18,.45),(-.19,.10,.22)
    ]
    for i,(apex,base,half) in enumerate(levels):
        triangle=[(x+apex,y,z-.015-i*.001),(x+base,y+half,z-.015-i*.001),(x+base,y-half,z-.015-i*.001)]
        carving_line("RenderOnly_Yantra_Interlaced_Triangle",triangle+[triangle[0]],.015,
                     m["mural_blue"] if i<4 else m["mural_red"])
        # Color the small caps, preserving the legibility of the interlocking edges.
        tip=triangle[0]
        corners=[Vector(tip).lerp(Vector(t),.24) for t in triangle[1:]]
        add_mesh("RenderOnly_Yantra_Painted_Caps",[tip,*corners],[(0,1,2),(2,1,0)],
                 m["mural_blue"] if i<4 else m["mural_red"])
    disc("RenderOnly_Yantra_Bindu",x,y,z-.03,.041,m["ink"])
    # Surrounding devotional portraits are silhouette studies.
    for side in (-1,1):
        for i in range(6):
            px=x+(i-2.5)*.49
            py=y+side*2.14
            bulb("RenderOnly_Mural_Devotional_Medallion",(px,py,z-.008),(.19,.23,.006),m["ink"])
            bulb("RenderOnly_Mural_Devotional_Figure",(px,py-.024,z-.018),(.10,.132,.004),
                 m["mural_gold"] if i%2 else m["mural_red"])
            bulb("RenderOnly_Mural_Devotional_Face",(px,py+.072,z-.024),(.043,.051,.005),m["parchment"])


def sacred_mask(tag,x,y,z,scale,m,secondary=False):
    def p(d,l,h):
        return x+d*scale,y+l*scale,z+h*scale
    from west_sanctum_relief import harsiddhi_relief
    harsiddhi_relief(tag,(x,y,z),scale)
    face=m["sindoor"] if not secondary else m["sindoor_dark"]
    for name,pos,dims,material in (
        ("Face",p(.02,0,.01),(.22,.43,.49),face),
        ("Lower_Cheek",p(.10,0,-.18),(.19,.35,.28),face),
        ("Nose_Bridge",p(.21,0,-.045),(.095,.064,.11),face),
        ("Nose",p(.27,0,-.12),(.072,.086,.065),face),
        ("Forehead_Tilak",p(.203,0,.248),(.028,.05,.05),m["vermilion"]),
    ):
        bulb(tag+"_"+name,pos,tuple(v*scale for v in dims),material)
    for side in (-1,1):
        yy=side*.185
        bulb(tag+"_Almond_Eye",p(.221,yy,.043),(.054*scale,.135*scale,.055*scale),m["ink"])
        bulb(tag+"_Ear_Ornament",p(.119,side*.468,.013),(.09*scale,.061*scale,.118*scale),m["silver"])
    carving_line(tag+"_Upper_Lip",[p(.263,-.174,-.21),p(.301,-.055,-.202),p(.299,0,-.216),
                                  p(.301,.055,-.201),p(.263,.167,-.207)],.026*scale,m["vermilion"])
    carving_line(tag+"_Lower_Lip",[p(.272,-.139,-.228),p(.308,0,-.258),p(.272,.130,-.231)],.023*scale,m["vermilion"])
    ring_points=[p(.339,-.088+.070*math.cos(j*math.tau/28),-.139+.067*math.sin(j*math.tau/28)) for j in range(29)]
    carving_line(tag+"_Nose_Ring",ring_points,.015*scale,m["brass"])
    for row in range(3):
        for i in range(27):
            a=i*math.pi/26
            bulb(tag+"_Crown_Bead",p(.044-row*.04,(.46+.043*row)*math.cos(a),
                 .122+(.52+.057*row)*math.sin(a)),(.035*scale,.030*scale,.038*scale),m["silver"] if row<2 else m["brass"])
    for i in range(22):
        a=i*math.pi/21
        px,py,pz=p(-.01,.54*math.cos(a),.10+.63*math.sin(a))
        for j in range(5):
            t=j*math.tau/5
            bulb("OrnamentDetail_"+tag+"_Garland", (px+.030*scale,py+.035*scale*math.cos(t),pz+.028*scale*math.sin(t)),
                 (.029*scale,.034*scale,.027*scale),m["flower"] if i%4==0 else m["marigold"])


def flat_parapet(key,x0,x1,y0,y1,height,m):
    floor(key+"_Solid_Roof",x0-.21,x1+.22,y0-.22,y1+.22,height,m["red_stone"],.24)
    for edge_y in (y0-.24,y1+.24):
        box(key+"_Parapet",(0.5*(x0+x1),edge_y,height+.37),(x1-x0+.54,.36,.76),m["red_stone"],.04)
        box(key+"_Upper_Fillet",(0.5*(x0+x1),edge_y,height+.77),(x1-x0+.60,.46,.15),m["vermilion"],.026)
        for i in range(int((x1-x0)/.61)):
            xx=x0+.40+i*.61
            bulb("OrnamentDetail_Parapet_Scallop",(xx,edge_y,height+.56),(.21,.205,.18),m["red_stone"])
    for edge_x in (x0-.24,x1+.24):
        box(key+"_End_Parapet",(edge_x,0.5*(y0+y1),height+.37),(.36,y1-y0+.54,.76),m["red_stone"],.04)
        box(key+"_End_Upper_Fillet",(edge_x,0.5*(y0+y1),height+.77),(.46,y1-y0+.60,.15),m["vermilion"],.026)


def frame_window(name,x,y,z,side,m):
    box(name+"_Dark_Backing",(x,y,z),(.96,.09,1.36),m["ink"],.025)
    for xx in (-.57,.57):
        box(name+"_Stone_Architrave",(x+xx,y+side*.07,z),(.17,.22,1.65),m["stone"],.03)
    for zz in (-.78,.78):
        box(name+"_Stone_Architrave",(x,y+side*.07,z+zz),(1.28,.25,.15),m["stone"],.028)
    for i in range(7):
        box(name+"_Iron_Bar",(x-.43+i*.14,y+side*.12,z),(.030,.035,1.34),m["metal"])


def porch_detail(m):
    """Harsiddhi gallery, east and southeast photographs. Leave signage untranscribed."""
    # The red frieze has an upper row of blind scallops over smaller open trefoils.
    for i in range(13):
        y=(i-6)*.626
        bulb("OrnamentDetail_East_Crenel",(15.606,y,5.015),(.057,.303,.193),m["vermilion"])
    for i in range(9):
        y=(i-4)*.914
        for dy,dz in ((-.062,0),(.062,0),(0,.084)):
            bulb("OrnamentDetail_East_Trefoil_Recess",(15.61,y+dy,4.727+dz),
                 (.016,.056,.055),m["ink"])
    for h,w in ((4.487,.10),(4.909,.065)):
        box("OrnamentDetail_East_Stringcourse",(15.631,0,h),(.14,8.49,w),m["vermilion"],.016)
    # Three bronze bells hang from the beam between the central pillars.
    box("OrnamentDetail_Porch_Bell_Beam",(15.03,0,4.146),(.42,3.65,.23),m["stone"],.02)
    for i,y in enumerate((-.47,0,.47)):
        h=3.34 if i==1 else 3.41
        beam("OrnamentDetail_East_Hanger",(15.03,y,4.05),(15.03,y,h+.21),.019,m["metal"])
        bulb("OrnamentDetail_East_Bell",(15.03,y,h+.14),(.114,.114,.157),m["brass"])
        bulb("OrnamentDetail_East_Bell_Lip",(15.03,y,h+.027),(.157,.157,.05),m["brass"])
        bulb("OrnamentDetail_East_Clapper",(15.03,y,h-.025),(.045,.045,.081),m["brass"])
    for side in (-1,1):
        y=2.53*side
        for x,z in ((15.24,.72),(16.93,.142)):
            beam("OrnamentDetail_East_Newel",(x,y,z),(x,y,z+.96),.054,m["silver"])
            bulb("OrnamentDetail_East_Newel_Knob",(x,y,z+.98),(.09,.09,.086),m["silver"])
        for h in (.32,.55,.84):
            beam("OrnamentDetail_East_Handrail",(15.24,y,.72+h),(16.93,y,.142+h),.031,m["silver"])


def main_temple(m):
    z=.72
    floor("Mandir_Continuous_Raised_Platform",-4.65,15.40,-4.53,4.53,z,m["plinth"],z)
    floor("Mandir_Platform_Edge",-4.73,15.40,-4.59,4.59,z-.065,m["stone"],.08)
    steps("Mandir_Front_Tread",17.05,0,0,z,5,.33,5.31,m["stone"])
    chamber("Harsiddhi_Shared_Sanctum",0,0,7.6,7.20,z,4.50,2.22,m["stone"])
    for s in (-1,1):
        for xx in (-3.62,-2.56,0,2.56,3.61):
            box("Harsiddhi_Sanctum_Buttress",(xx,s*3.62,z+2.17),(.35,.33,4.34),m["red_stone"],.04)
        box("Harsiddhi_Sanctum_Cornice",(0,s*3.64,z+4.38),(7.8,.46,.29),m["red_stone"],.06)
    floor("Harsiddhi_Sanctum_Roof",-3.94,3.94,-3.76,3.76,z+4.51,m["red_stone"])
    taper_tower("Harsiddhi_Red_Shikhara",-.25,0,z+4.52,6.5,7.65,m)
    # The photographs show a closed central hall with three barred bays on
    # each elevation and a separate, open east porch with a red parapet.
    for side in (-1,1):
        sign=side*3.61
        box("Sabha_Plastered_Side",(8.0,sign,2.69),(8.40,.36,3.95),m["plaster"],.027)
        for xx in (4.47,7.01,9.55,12.05):
            pillar("Sabha_Dark_Stone_Bay_Post",xx,sign+side*.27,z,3.94,.43,m["stone"],m["trim"])
        for xx in (5.74,8.28,10.81):
            frame_window("Sabha_Barred_Bay",xx,sign+side*.19,2.58,side,m)
    flat_parapet("Sabha",3.75,11.78,-3.77,3.77,4.80,m)
    # The aerial shows a round cap over the square hall. Its low red profile,
    # finial and short flag are visible above the parapet in the east view.
    dome_x=7.76
    profile=((2.99,4.78),(2.99,4.96),(3.04,5.00),(3.04,5.08),
             (2.88,5.12),(2.81,5.29),(2.52,5.54),(2.15,5.76),
             (1.67,5.93),(1.14,6.05),(.64,6.13),(.42,6.14),(.42,6.24))
    n=64
    verts=[(dome_x+radius*math.cos(i*math.tau/n),radius*math.sin(i*math.tau/n),z)
           for radius,z in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(profile)-1) for i in range(n)]
    faces.append(tuple(range(len(verts)-n,len(verts))))
    add_mesh("RenderOnly_Sabha_Shallow_Dome",verts,faces,m["red_stone"],True)
    bulb("RenderOnly_Sabha_Dome_Kalasha",(dome_x,0,6.36),(.21,.21,.25),m["brass"])
    beam("RenderOnly_Sabha_Dome_Mast",(dome_x,0,6.44),(dome_x,0,7.32),.026,m["metal"])
    add_mesh("RenderOnly_Sabha_Pennant",[(dome_x,0,7.31),(7.31,.04,7.48),
             (7.09,.12,7.71),(dome_x,0,6.93)],[(0,1,2,3),(3,2,1,0)],m["vermilion"])
    for xx in (12.11,15.03):
        for yy in (-3.67,-1.80,1.80,3.67):
            pillar("Harsiddhi_East_Porch_Column",xx,yy,z,3.62,.44,m["stone"],m["trim"])
    flat_parapet("East_Porch",11.64,15.19,-3.92,3.92,4.46,m)
    porch_detail(m)
    # Silver perimeter rails around the raised platform, with central stairs.
    for yy in (-4.33,4.33):
        for zz in (1.01,1.27,1.53):
            beam("Platform_Silver_Rail",(-4.38,yy,zz),(15.09,yy,zz),.026,m["silver"])
        for i in range(12):
            xx=-4.38+i*1.75
            bulb("Platform_Rail_Finial",(xx,yy,1.60),(.068,.067,.08),m["silver"])
            box("Platform_Rail_Upright",(xx,yy,1.18),(.074,.074,.86),m["silver"])
    yantra_mural(6.70,0,4.53,m)
    landmark("sri_yantra",(6.70,0,4.52),(9.07,0,z))
    anchor("Yantra_Ceiling_Lamp_Position",(7.60,0,3.04))
    landmark("mandapa",(9.7,0,2.79),(11.10,0,z))
    # The installed murti is most easily recognized by the low vermilion
    # mukha, silver crown, flowers, and tall decorated frame.
    floor("Sanctum_Ritual_Platform",-2.81,-.78,-1.85,1.85,1.33,m["stone"],.60)
    box("Sanctum_Garlanded_Backcloth",(-2.76,0,2.43),(.055,3.16,3.17),m["silk"])
    for y in (-1.48,1.48):
        pillar("Sanctum_Silver_Arch_Jamb",-2.62,y,1.26,2.62,.19,m["silver"],m["brass"])
        for j in range(25):
            bulb("OrnamentDetail_Sanctum_Outer_Garland",(-2.51,y,1.51+.081*j),(.055,.05,.045),
                 m["marigold"] if j%3 else m["flower"])
    pts=[(-2.52,1.48*math.cos(i*math.pi/40),3.17+.65*math.sin(i*math.pi/40)) for i in range(41)]
    carving_line("Sanctum_Silver_Aureole",pts,.072,m["silver"])
    sacred_mask("Deity_Harsiddhi_Mukha",-1.47,0,1.76,1.12,m)
    for side in (-1,1):
        yy=side*1.13
        bulb("OrnamentDetail_Triad_Draped_Support",(-1.72,yy,1.65),(.17,.28,.375),m["silk"])
        for j in range(5):
            offset=(j-2)*.083
            carving_line("OrnamentDetail_Triad_Cloth_Trim",
                         [(-1.56,yy+offset,1.34),(-1.55,yy+offset*.62,1.61),
                          (-1.57,yy+offset*.38,1.95)],.016,m["brass"])
    sacred_mask("Sanctum_Shared_Triad_North",-1.62,1.13,2.23,.66,m,secondary=True)
    sacred_mask("Sanctum_Shared_Triad_South",-1.62,-1.13,2.23,.66,m,secondary=True)
    for i in range(44):
        yy=-1.71+i*.08
        bulb("OrnamentDetail_Sanctum_Offered_Flowers",(-1.18+math.sin(i*4.8)*.16,yy,1.40+.028*math.sin(i*16)),
             (.078,.058,.042),m[("marigold","flower","blossom","green")[i%4]])
    for yy in (-1.08,1.08):
        lamp(-.33,yy,z,m)
    anchor("Sanctum_Lamp_Position",(.33,-.48,2.74))
    landmark("main",(-1.31,0,1.86),(1.82,0,z))
    landmark("mahalakshmi",(-1.47,1.13,2.24),(1.42,.96,z))
    landmark("mahasaraswati",(-1.47,-1.13,2.24),(1.42,-.96,z))


def lamp(x,y,z,m):
    bulb("Lamp_Base",(x,y,z+.066),(.125,.125,.066),m["brass"])
    beam("Lamp_Stem",(x,y,z+.06),(x,y,z+.41),.036,m["brass"])
    bulb("Lamp_Bowl",(x,y,z+.40),(.12,.12,.040),m["brass"])
    bulb("Lamp_Flame",(x,y,z+.453),(.028,.030,.069),m["flame"])


def linga(x,y,z,m):
    bulb("Karkoteshwar_Lower_Yoni",(x,y,z+.115),(.52,.52,.13),m["oil_stone"])
    box("Karkoteshwar_Yoni_Channel",(x+.51,y,z+.152),(.44,.14,.09),m["oil_stone"],.027)
    # Sixteen flat surfaces suggest the recorded faceted Shiva form.
    n=16
    profile=[(.219,.05),(.224,.39),(.177,.51),(.097,.567),(.016,.584)]
    verts=[(x+radius*math.cos(i*math.tau/n),y+radius*math.sin(i*math.tau/n),z+h+.141)
           for radius,h in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(profile)-1) for i in range(n)]
    faces.append(tuple(range((len(profile)-1)*n,len(verts))))
    add_mesh("Karkoteshwar_Faceted_Shiva_Linga",verts,faces,m["oil_stone"])


def karkoteshwar(m):
    x,y=.45,14.92
    f=.51
    floor("Karkoteshwar_Raised_Pitha",x-2.60,x+4.09,y-2.51,y+2.51,f,m["plinth"],f)
    steps("Karkoteshwar_Approach_Step",x+5.41,y,0,f,5,.264,3.55,m["stone"])
    chamber("Karkoteshwar_Single_Cell",x-.1,y,4.64,4.43,f,3.26,1.82,m["plaster"])
    floor("Karkoteshwar_Sanctum_Roof",x-2.56,x+2.36,y-2.31,y+2.31,3.82,m["red_stone"])
    taper_tower("Karkoteshwar_Curved_Tower",x-.21,y,3.75,4.02,4.82,m)
    for yy in (y-1.77,y+1.77):
        pillar("Karkoteshwar_Outer_Porch_Post",x+3.71,yy,f,2.69,.28,m["stone"],m["trim"])
    flat_parapet("Karkoteshwar_Porch",x+2.18,x+4.04,y-2.16,y+2.16,3.29,m)
    linga(x-1.07,y,f,m)
    # The seated bull faces the linga across the little approach.
    bulb("Karkoteshwar_Nandi_Seated_Body",(x+1.92,y+.57,.84),(.51,.23,.32),m["oil_stone"])
    bulb("Karkoteshwar_Nandi_Head",(x+1.55,y+.57,1.09),(.208,.182,.22),m["oil_stone"])
    for side in (-1,1):
        bulb("Karkoteshwar_Nandi_Folded_Leg",(x+1.86,y+.57+side*.16,.65),(.41,.106,.12),m["oil_stone"])
        beam("Karkoteshwar_Nandi_Horn",(x+1.52,y+.57+side*.095,1.24),
             (x+1.49,y+.57+side*.148,1.37),.031,m["trim"])
    landmark("karkoteshwar",(x-1.07,y,1.10),(x+1.11,y-.15,f))
    landmark("nandi",(x+1.82,y+.57,.96),(x+3.15,y-.53,f))


def peeth(m):
    # MP Tourism places the recessed shrine between the main shrine and
    # Karkoteshwar, with three openings through which to look down.
    x,y=17.15,10.25
    for sx in (-1,1):
        floor("Sunken_Peeth_Frame",x+sx*2.13-.20,x+sx*2.13+.20,y-1.60,y+1.60,.80,m["red_stone"],.84)
    for sy in (-1,1):
        floor("Sunken_Peeth_Frame",x-2.15,x+2.15,y+sy*1.44-.19,y+sy*1.44+.19,.80,m["red_stone"],.84)
    floor("Sunken_Peeth_Ritual_Floor",x-2.18,x+2.18,y-1.57,y+1.57,-1.30,m["stone"],.19)
    for i in range(2):
        xmid=x+(i-.5)*1.41
        floor("Sunken_Peeth_Cross_Sill",xmid-.09,xmid+.09,y-1.42,y+1.42,.68,m["red_stone"],.23)
    for i in range(3):
        xmid=x+(i-1)*1.42
        for j in range(5):
            xx=xmid+(j-2)*.219
            box("Sunken_Peeth_View_Grille",(xx,y,.628),(.026,2.76,.036),m["metal"])
    bulb("Sunken_Peeth_Red_Draped_Form",(x,y,-.88),(.62,.42,.41),m["silk"])
    lamp(x+.66,y-.68,-1.3,m)
    landmark("sunken_peeth",(x,y,-.63),(x+.25,y-2.40,0))


def arch(name,x,y,z,rise,span,material,depth=.085,axis="x"):
    points=[]
    for i in range(31):
        a=i*math.pi/30
        lateral=math.cos(a)*span/2
        height=z+rise*math.sin(a)
        points.append((x,y+lateral,height) if axis=="x" else (x+lateral,y,height))
    carving_line(name,points,depth,material)


def stepwell(m):
    x,y=30.7,-9.65
    for side in (-1,1):
        floor("Baoli_Wall",x-2.9,x+2.65,y+side*1.73-.22,y+side*1.73+.22,.73,m["light"],3.10)
        floor("Baoli_Upper_Coping",x-2.96,x+2.73,y+side*1.73-.29,y+side*1.73+.29,.84,m["trim"],.14)
    floor("Baoli_West_Well_Wall",x-3.01,x-2.53,y-1.94,y+1.94,.72,m["light"],3.10)
    floor("Baoli_Water",x-2.61,x-.30,y-1.53,y+1.53,-1.88,m["water"],.06)
    for i in range(13):
        z=-1.89+(i+1)*1.89/13
        xx=x-.52+i*.237
        east=xx+.237 if i < 12 else x+2.69
        floor("Baoli_Lower_Tread",xx,east,y-1.08,y+1.08,z,m["light"],2.12+z)
    for side in (-1,1):
        yy=y+side*1.40
        box("Rose_Grille_Entrance_Jamb",(x+2.69,yy,1.18),(.21,.22,2.35),m["rose_metal"])
        for j in range(8):
            box("Rose_Grille_Side_Lattice",(x+2.69,yy+side*j*.092,1.28),(.035,.042,1.91),m["rose_metal"])
    arch("Baoli_Rose_Entrance_Arch",x+2.69,y,1.61,.74,2.80,m["rose_metal"],.076)
    # The covered baoli has a light iron lattice and a separate old stone pillar.
    for i in range(15):
        xx=x-2.86+i*.381
        beam("Baoli_Grille_Roof_Transverse",(xx,y-1.71,2.48),(xx,y+1.71,2.48),.024,m["rose_metal"])
    for i in range(9):
        yy=y-1.71+i*.425
        beam("Baoli_Grille_Roof_Longitudinal",(x-2.94,yy,2.48),(x+2.56,yy,2.48),.031,m["rose_metal"])
    pillar("Baoli_Carved_Pillar",x-2.77,y+1.78,.63,2.65,.37,m["stone"],m["trim"])
    box("Baoli_Recorded_Inscription_Face",(x-2.51,y+1.78,2.12),(.065,.28,.29),m["stone"],.027)
    landmark("south_well",(x+.73,y,-.40),(x+3.42,y,0))
    landmark("well_pillar",(x-2.51,y+1.78,2.12),(x-.63,y+2.50,0))


def courtyard_floor(m):
    # Intersections of the two ground openings with the courtyard rectangle.
    ground=[(-21,48,-24,31)]
    for cut in [(27.77,33.38,-11.17,-8.13),(15.00,19.31,8.84,11.68)]:
        result=[]
        for x0,x1,y0,y1 in ground:
            a,b=max(x0,cut[0]),min(x1,cut[1])
            c,d=max(y0,cut[2]),min(y1,cut[3])
            if a>=b or c>=d:
                result.append((x0,x1,y0,y1))
            else:
                result.extend([(x0,a,y0,y1),(b,x1,y0,y1),(a,b,y0,c),(a,b,d,y1)])
        ground=result
    for i,(x0,x1,y0,y1) in enumerate(ground):
        if x1>x0 and y1>y0:
            floor("Ground_Main_"+str(i),x0,x1,y0,y1,0,m["paving"],1.54)
    # Mottled broad stone through the east circulation route.
    for row in range(12):
        y=-5.1+row*1.20
        for col in range(20):
            x=15.5+col*1.25+.52*(row%2)
            floor("RenderOnly_Court_Stone_Paving",x-.61,x+.61,y-.58,y+.58,.012,
                  m["pave_warm"] if (7*row+col*9+row*col)%5==0 else m["paving"],.016)


def gate(name,x,y,axis,major,m):
    span=5.1 if major else 3.10
    width=3.36 if major else 2.1
    h=3.7 if major else 2.7
    for side in (-1,1):
        lateral=side*(span/2+.34)
        px=x if axis=="x" else x+lateral
        py=y+lateral if axis=="x" else y
        pillar(name+"_Side_Pier",px,py,0,h,.69 if major else .47,m["plaster"],m["trim"])
    dims=(width,span+1.27,.36) if axis=="x" else (span+1.27,width,.36)
    box(name+"_Gate_Coping",(x,y,h+.12),dims,m["red_stone"],.032)
    arch(name+"_Curved_Lintel",x,y,h-.31,.49,span,m["red_stone"],.105,axis)
    if major or name == "north_gate":
        for i in range(7):
            w=1-i*.106
            dims=(width*w,(span+1.1)*w,.168) if axis=="x" else ((span+1.1)*w,width*w,.168)
            box(name+"_Terracotta_Roof",(x,y,h+.39+i*.152),dims,m["red_stone"],.043)
    inward=(-1,0) if name=="east_gate" else (1,0) if name=="west_gate" else (0,-1) if name=="north_gate" else (0,1)
    landmark(name,(x,y,h-.42),(x+inward[0]*2.64,y+inward[1]*2.64,0))


def enclosure(m):
    # Aerial perimeter, with the north and south openings offset from the
    # east-to-west worship axis.
    west,east,south,north=-13.8,37.8,-13.60,23.46
    gates=(("east_gate",east,4.1,"x",True),("west_gate",west,-2.52,"x",False),
           ("north_gate",11.44,north,"y",False),("south_gate",11.68,south,"y",False))
    for name,x,y,axis,major in gates:
        gap=5.1 if major else 3.10
        slices=((south,y-gap/2),(y+gap/2,north)) if axis=="x" else ((west,x-gap/2),(x+gap/2,east))
        t=.31
        for lo,hi in slices:
            coords=(x-t,x+t,lo,hi) if axis=="x" else (lo,hi,y-t,y+t)
            floor("Harsiddhi_Enclosure_Wall",*coords,2.46,m["plaster"],2.47)
            floor("Harsiddhi_Enclosure_Coping",*coords,2.61,m["red_stone"],.19)
        gate(name,x,y,axis,major,m)
    # The current low auxiliary roofs and covered southern passage.
    for name,x,y,w,d,h in (
        ("South_Covered_Queue",7.0,-7.57,22.1,4.16,2.78),
        ("North_Enclosure_Room",26.82,20.25,9.1,4.24,2.77),
        ("East_Court_Small_Roof",32.13,15.61,6.06,4.61,2.56),
        ("West_Court_Small_Roof",-10.70,-8.35,4.25,5.34,2.62),
        ("South_Edge_Enclosure",-4.45,-10.30,9.4,4.52,2.43),
    ):
        floor(name+"_Paving",x-w/2,x+w/2,y-d/2,y+d/2,.08,m["paving"])
        for xx in (x-w/2+.30,x,x+w/2-.30):
            for yy in (y-d/2+.24,y+d/2-.24):
                pillar(name+"_Post",xx,yy,.08,h,.25,m["stone"],m["trim"])
        roof=m["awning"] if name=="South_Covered_Queue" else m["roof"]
        floor(name+"_Pitched_Resolving_Sheet",x-w/2-.14,x+w/2+.14,y-d/2-.18,y+d/2+.18,h+.15,roof,.15)
    # Bordering roofs in the aerial are context, outside the temple enclosure.
    for x,y,w,d,h in ((-17,10.5,4.7,13,4.2),(6.6,27.6,15.2,5.1,4.0),
                      (28.3,27.8,13.0,5.6,4.2),(-6.5,-18.1,15.3,6.4,4.1)):
        box("Outside_Street_Context",(x,y,h/2),(w,d,h),m["plaster"])
        floor("Outside_Street_Context_Roof",x-w/2-.12,x+w/2+.12,y-d/2-.12,y+d/2+.12,h+.19,
              m["roof"],.23)
    for x,y,r in ((-9.7,6.2,2.9),(11.5,13.2,3.0),(24.2,-8.3,3.70),(31.7,7.2,2.21)):
        beam("Courtyard_Tree_Trunk",(x,y,0),(x,y,4.48),r*.13,m["wood"])
        for i in range(9):
            a=i*math.tau/9
            cx=x+r*.67*math.cos(a)
            cy=y+r*.68*math.sin(a)
            hz=4.49+.50*math.sin(i*3.4)
            beam("Courtyard_Tree_Branch",(x,y,2.5),(cx,cy,hz),r*.035,m["wood"])
            for j in range(4):
                t=j*2.39996+a
                radius=r*(.28+.021*j)
                bulb("RenderOnly_Tree_Canopy",
                     (cx+radius*.90*math.cos(t),cy+radius*.76*math.sin(t),hz+.40+.37*math.cos(i+j*1.37)),
                     (radius,radius*.87,radius*.64),m["green"] if (i+j)%3 else m["green_dark"])


def build():
    geom.clear_scene()
    round_meshes.clear()
    m={
        "red_stone":mats.create_terracotta("Harsiddhi_Coral_Painted_Stone",(.39,.093,.064,1),roughness=.90),
        "plaster":mats.create_sandstone("Harsiddhi_Rose_Buff_Plaster",(.43,.264,.175,1),roughness=.94),
        "stone":mats.create_sandstone("Harsiddhi_Grey_Carved_Masonry",(.155,.140,.119,1),roughness=.93),
        "trim":mats.create_sandstone("Harsiddhi_Pale_Dressed_Trim",(.39,.315,.24,1),roughness=.92),
        "plinth":mats.create_sandstone("Harsiddhi_Pale_Platform",(.54,.47,.385,1),roughness=.90),
        "light":mats.create_white_marble("Harsiddhi_Whitewashed_Well",(.39,.367,.33,1),roughness=.90),
        "oil_stone":mats.create_black_stone("Harsiddhi_Oil_Darkened_Stone",(.058,.050,.042,1),roughness=.94),
        "cup":mats.create_black_stone("Harsiddhi_Diya_Stone",(.080,.069,.054,1),roughness=.91),
        "paving":mats.create_sandstone("Harsiddhi_Neutral_Paving",(.37,.29,.215,1),roughness=.97),
        "pave_warm":mats.create_sandstone("Harsiddhi_Warm_Paving",(.40,.294,.207,1),roughness=.96),
        "roof":mats.create_black_stone("Harsiddhi_Weathered_Sheet",(.31,.295,.267,1),roughness=.90),
        "awning":mats.create_sandstone("Harsiddhi_Gold_Awning",(.49,.312,.11,1),roughness=.88),
        "vermilion":mats.create_kumkum_red("Harsiddhi_Deep_Vermilion",(.43,.041,.020,1)),
        "sindoor":mats.create_kumkum_red("Harsiddhi_Mukha_Sindoor",(.61,.164,.031,1)),
        "sindoor_dark":mats.create_kumkum_red("Harsiddhi_Flanking_Mukha",(.32,.083,.024,1)),
        "silk":mats.create_red_silk("Harsiddhi_Mandir_Cloth",(.30,.046,.034,1)),
        "parchment":mats.create_white_marble("Harsiddhi_Painted_Pale",(.675,.592,.417,1),roughness=.88),
        "mural_gold":mats.create_kumkum_red("Harsiddhi_Mural_Ochre",(.73,.442,.101,1)),
        "mural_clay":mats.create_kumkum_red("Harsiddhi_Mural_Terracotta",(.46,.236,.130,1)),
        "mural_red":mats.create_kumkum_red("Harsiddhi_Mural_Traditional_Red",(.53,.068,.058,1)),
        "mural_blue":mats.create_black_stone("Harsiddhi_Mural_Indigo",(.050,.098,.33,1),roughness=.92),
        "ink":mats.create_black_stone("Harsiddhi_Ink_And_Shadow",(.022,.022,.020,1),roughness=.92),
        "metal":mats.create_black_stone("Harsiddhi_Iron_Rails",(.17,.172,.169,1),roughness=.71),
        "rose_metal":mats.create_black_stone("Harsiddhi_Baoli_Rose_Paint",(.51,.247,.218,1),roughness=.79),
        "silver":mats.create_white_marble("Harsiddhi_Silver_Fittings",(.72,.73,.71,1),roughness=.25),
        "wood":mats.create_wood("Harsiddhi_Tree_Wood",(.23,.114,.049,1)),
        "green":mats.create_black_stone("Harsiddhi_Leaf",(.114,.223,.068,1),roughness=.94),
        "green_dark":mats.create_black_stone("Harsiddhi_Leaf_Shade",(.067,.145,.046,1),roughness=.94),
        "flower":mats.create_white_marble("Harsiddhi_Jasmine",(.70,.66,.48,1),roughness=.86),
        "marigold":mats.create_kumkum_red("Harsiddhi_Marigold",(.87,.381,.053,1)),
        "blossom":mats.create_kumkum_red("Harsiddhi_Crimson_Flower",(.50,.078,.173,1)),
        "brass":mats.create_brass_metal("Harsiddhi_Brass",(.69,.40,.12,1)),
        "flame":mats.create_flame_emission("Harsiddhi_Flame",strength=3.0),
        "water":mats.create_white_marble("Harsiddhi_Baoli_Water",(.069,.138,.104,1),roughness=.59),
    }
    courtyard_floor(m)
    enclosure(m)
    main_temple(m)
    karkoteshwar(m)
    peeth(m)
    stepwell(m)
    for key,y,h in (("north_deepastambha",4.74,14.55),("south_deepastambha",-1.44,13.85)):
        deepa_tower(key,18.53,y,h,m)
        landmark(key,(18.53,y,5.1),(22.01,y,0))
    anchor("Spawn_Point",(33.75,3.72,0))
    anchor("Arrival_Facing",(16.15,1.50,0))
    bpy.context.view_layer.update()
    orientation=Matrix.Rotation(math.radians(-12),4,"Z")
    for obj in bpy.context.scene.objects:
        if obj.parent is None:
            obj.matrix_world=orientation @ obj.matrix_world
    path=os.path.join(os.path.dirname(os.path.dirname(__file__)),"godot","assets","models",
                      "ujjain_mahakali_kshetra_full.glb")
    if globals().get('DEFER_GLB_EXPORT'):
        return
    from surface_detail import prepare_scene
    bpy.context.view_layer.update()
    prepare_scene()
    bpy.ops.export_scene.gltf(filepath=path,export_format="GLB",export_apply=True,export_yup=True,
                              export_materials="EXPORT",export_cameras=False,export_lights=False)
    print("Exported Harsiddhi precinct",path,flush=True)


if __name__=="__main__":
    build()
