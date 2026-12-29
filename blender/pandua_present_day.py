"""The surviving Pandua monuments, based on the Kolkata Circle plates and survey."""
import math
import random

from mathutils import Matrix
import bpy

from common_geometry import clear_scene
from common_materials import create_granite_stone, create_sandstone
from deity_detail import Sculpture
from present_day_sites import anchor, box, cylinder, material
from surface_detail import add_stone_detail

MOSQUE_X = -20.0
TOWER_X, TOWER_Y = 46.22, 23.47
LENGTH, WIDTH = 70.41, 12.80
PITCH = (LENGTH - 1.14) / 21
FLOOR = .17
EAST = MOSQUE_X + WIDTH / 2 - .44
WEST = MOSQUE_X - WIDTH / 2 + .47


def solid(name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def tower_surface(name, levels, flutes, mat, entry=False):
    # Continuous shallow fluting on the shafts, with circular masonry bands.
    count = 288
    verts = []
    for z, radius in levels:
        for i in range(count):
            a = math.tau * i / count
            radius_at_angle = radius + flutes * math.cos(a * 48)
            verts.append((TOWER_X + radius_at_angle * math.cos(a),
                          TOWER_Y + radius_at_angle * math.sin(a), z))
    faces = []
    for row in range(len(levels) - 1):
        for i in range(count):
            angle = math.tau * (i + .5) / count
            if entry and levels[row+1][0] < 2.35 and abs(angle - math.pi) < .091:
                continue
            j = (i+1) % count
            faces.append((row*count+i, row*count+j, (row+1)*count+j, (row+1)*count+i))
    faces.append(tuple((len(levels)-1)*count+i for i in range(count)))
    obj = solid(name, verts, faces, mat)
    for poly in obj.data.polygons[:-1]:
        poly.use_smooth = True
    return obj


def tower(brick, surki, dark):
    # 1879–80 diameters and the present 127-foot height, adjusted against the
    # Kolkata Circle photograph of the repaired crown and broad battered base.
    tower_surface('Pandua_Minar_Base', [(0,9.15),(1.72,9.11),(2.24,9.09),
                                        (3.15,8.87),(6.01,7.37),(6.30,7.28)], 0, surki, True)
    tower_surface('Pandua_Minar_Exposed_Battered_Brick',
                  [(2.24,9.10),(3.15,8.90),(6.02,7.40)], 0, brick)
    bands = [(6.30,7.35,7.20,12.48), (13.06,5.74,5.31,24.64),
             (25.10,3.98,3.64,30.71), (31.14,2.31,2.01,36.19)]
    for i,(start,bottom,top,end) in enumerate(bands):
        if i:
            previous=bands[i-1]
            # Close the gap between the ledge and the next setback.
            tower_surface('Pandua_Minar_Shoulder',[(previous[3]+.41,previous[2]-.02),
                          (start+.015,bottom+.075)],0,surki)
        tower_surface(f'Pandua_Minar_Shaft_{i+1}', [(start,bottom),(end,top)],
                      (.065,.06,.047,.012)[i], surki)
        tower_surface(f'Pandua_Minar_Cornice_{i+1}',
                      [(end-.22,top+.02),(end-.12,top+.17),(end+.03,top+.23),
                       (end+.17,top+.23),(end+.18,top+.10),(end+.37,top+.09),
                       (end+.45,top-.01)], 0, surki)
    # Short overlapping patches of exposed coursing on the battered skirt.
    # Follow its change in slope and leave sections of visible underlayer.
    clay=material('Pandua_Spalled_Fired_Brick',(.41,.18,.105))
    mortar=material('Pandua_Weathered_Lime_Joint',(.34,.229,.155))
    rng=random.Random(401)
    verts,faces,colors=[],[],[]
    for row in range(23):
        n=round(2*math.pi*(8.99-.061*row)/.53)
        for k in range(n):
            angle=math.tau*(k+.5*(row%2))/n
            if math.sin(angle*9+row*.21)+.72*math.cos(13*angle-row*.32)<-.18:
                continue
            idx=len(verts)
            offset=rng.uniform(.013,.049)
            for thickness in (-.044,offset):
                for u,v in [(0,0),(.967,0),(.967,.91),(0,.91)]:
                    z=2.25+(row+v)*.163
                    a=angle+u*math.tau/n
                    r=(9.10-(z-2.24)*.22 if z<=3.15 else 8.90-(z-3.15)*.523)+thickness
                    verts.append((TOWER_X+r*math.cos(a),TOWER_Y+r*math.sin(a),z))
            tint=rng.choice([0,0,1,1,2])
            for indices in [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                faces.append(tuple(idx+j for j in indices))
                colors.append(tint)
    skirt=solid('Pandua_Minar_Weathered_Skirt-renderonly',verts,faces,brick)
    skirt.data.materials.append(clay)
    skirt.data.materials.append(mortar)
    for face,index in zip(skirt.data.polygons,colors):
        face.material_index=index
    tower_surface('Pandua_Minar_Restored_Crown',
                  [(36.47,1.82),(36.81,1.74),(37.04,1.42),(37.21,1.16),
                   (37.40,1.09),(37.75,.82),(37.98,.52),(38.33,.36),(38.71,.25)],0,surki)
    box('Pandua_Minar_West_Entry_Shadow',(TOWER_X-8.80,TOWER_Y,1.13),(.12,1.61,2.30),dark,.06)
    box('Pandua_Minar_West_Threshold',(TOWER_X-9.16,TOWER_Y,.10),(.90,1.93,.20),surki,.025)
    for x,z in [(TOWER_X-5.56,20.4),(TOWER_X-2.26,35.46)]:
        box('Pandua_Minar_Slit_OrnamentDetail',(x,TOWER_Y,.0+z),(.12,.32,.86),dark,.035)
    anchor('Pandua_Minar',(TOWER_X,TOWER_Y,11.3))
    anchor('Pandua_Minar_Landing',(TOWER_X-15.9,TOWER_Y-.15,.045))


def arch(name, x, y, width, depth, spring, rise, crowns, mat, base=FLOOR):
    # An extruded masonry bay above an open pointed profile. The surveyed
    # wall width and irregular surviving crest are represented independently.
    verts = []
    n = 32
    for i in range(n+1):
        t = 2*i/n-1
        level = spring + rise * (max(0, 1-abs(t)**1.32)**.66)
        cap = crowns[0] + (crowns[1]-crowns[0])*(t+1)/2
        for side in [-1,1]:
            verts.extend([(x+side*depth/2,y+t*width/2,level),
                          (x+side*depth/2,y+t*width/2,cap)])
    faces = []
    for i in range(n):
        a = 4*i
        faces.extend([(a,a+1,a+5,a+4),(a+2,a+6,a+7,a+3),
                      (a,a+4,a+6,a+2),(a+1,a+3,a+7,a+5)])
    faces.extend([(0,2,3,1),(4*n,4*n+1,4*n+3,4*n+2)])
    solid(name,verts,faces,mat)
    if spring > base:
        for sign in [-1,1]:
            box(name+'_PierReturn',(x,y+sign*width/2,(spring+base)/2),
                (depth,.12,spring-base),mat)


def arch_ribbon(s, center, width, spring, rise, depth, material_id, lobes=0):
    x, y = center
    points = []
    for i in range(89):
        t = 2*i/88-1
        z = spring + rise*(max(0,1-abs(t)**1.28)**.65)
        if lobes:
            z -= .085*math.sin(lobes*math.pi*i/88)**2
        points.append((x,y+t*width/2,z))
    s.tube(points,depth,material_id,8)


def niche_details(brick, highlighted):
    s = Sculpture()
    s.materials.append(brick)
    s.materials.append(highlighted)
    for i in range(21):
        y = (i-10)*PITCH
        width = 1.76 if i == 10 else 1.25
        spring = 1.84 if i == 10 else 1.37
        rise = .82 if i == 10 else .55
        for ring in range(3):
            arch_ribbon(s,(WEST+.56,y),width+.15*ring,spring,rise+.095*ring,.035,ring%2,
                        5 if i == 10 else 4)
        for sign in [-1,1]:
            edge = y+sign*(width/2+.12)
            for z in [.62,.86,1.10,1.34]:
                s.tube([(WEST+.58,edge-.052,z),(WEST+.58,edge,z+.085),
                        (WEST+.58,edge+.052,z),(WEST+.58,edge,z-.085),
                        (WEST+.58,edge-.052,z)],.012,1,6)
            for petal in range(7):
                a = petal*math.tau/7
                s.ellipsoid((WEST+.56,y+sign*(width/2+.12)+.06*math.cos(a),
                             spring+rise+.23+.06*math.sin(a)),(.029,.035,.035),1,12,8)
    s.finish('Bari_Masjid_Terracotta_Niche_OrnamentDetail')


def mimbar(stone, worn):
    # ASI detail photo: weathered stair, squared black portal with carved
    # rosettes and a trefoil, close to the central prayer niche.
    y = 1.88
    for step in range(8):
        height = .203*(step+1)
        box('Bari_Masjid_Mimbar_Stair',(WEST+3.43-.31*step,y,FLOOR+height/2),
            (.34,1.27,height),worn,.045)
    box('Bari_Masjid_Mimbar_Dais',(WEST+.77,y,1.00),(.99,1.32,1.68),stone,.035)
    for sign in [-1,1]:
        yy = y+sign*.613
        box('Bari_Masjid_Mimbar_Jamb',(WEST+.79,yy,2.62),(.97,.28,1.66),stone,.03)
        box('Bari_Masjid_Mimbar_Jamb_Inset',(WEST+1.32,yy,2.54),(.064,.106,1.19),worn,.024)
    box('Bari_Masjid_Mimbar_Back',(WEST+.31,y,2.61),(.16,1.28,1.67),stone,.024)
    arch('Bari_Masjid_Mimbar_Portal',WEST+.87,y,1.00,.88,2.96,.32,(3.52,3.52),stone,1.84)
    box('Bari_Masjid_Mimbar_Canopy',(WEST+.84,y,3.57),(1.19,1.59,.16),stone,.031)
    box('Bari_Masjid_Mimbar_Cornice',(WEST+.84,y,3.68),(1.27,1.67,.08),worn,.024)
    ornament = Sculpture()
    ornament.materials.extend([stone,worn])
    arch_ribbon(ornament,(WEST+1.36,y),1.07,2.88,.42,.029,1,3)
    for sign in [-1,1]:
        for i in range(9):
            a = math.tau*i/9
            ornament.ellipsoid((WEST+1.355,y+sign*.526+.044*math.cos(a),3.34+.044*math.sin(a)),
                               (.022,.022,.021),1,12,7)
    ornament.finish('Bari_Masjid_Mimbar_OrnamentDetail')
    anchor('Bari_Masjid_Mimbar',(WEST+1.39,y,2.41))
    anchor('Bari_Masjid_Mimbar_Landing',(MOSQUE_X-.40,.07,.22))


def column(x,y,h,stone):
    cylinder('Bari_Masjid_Reused_Basalt_Plinth',(x,y,FLOOR+.075),.29,.15,stone)
    cylinder('Bari_Masjid_Reused_Basalt_Shaft',(x,y,FLOOR+h/2),.22,h,stone,vertices=8)
    if h > 1.0:
        for z,r,d in [(h*.19,.245,.085),(h*.67,.243,.105),(h*.85,.29,.15),(h-.09,.32,.095)]:
            cylinder('Bari_Masjid_Reused_Basalt_Band',(x,y,FLOOR+z),r,d,stone,vertices=12)
        box('Bari_Masjid_Square_Abacus',(x,y,FLOOR+h+.02),(.75,.75,.17),stone,.028)


def broken_springing(brick,weathered):
    # Horizontal, corbelled remnants just above the transverse arches,
    # particularly visible in ASI Kolkata's second and third plates.
    rng=random.Random(121)
    verts,faces,tints=[],[],[]
    for sign in (-1,1):
        for pier in range(4):
            x=MOSQUE_X+(pier-1.5)*3.76
            for course in range(14):
                count=3+course//2
                for j in range(count):
                    if course>9 and rng.random()<.19*(course-9):
                        continue
                    cx=x+(j-(count-1)/2)*.304
                    if abs(cx-MOSQUE_X)>5.93:
                        continue
                    low=3.21+course*.116
                    projection=.41+max(0,course-5)*.04+rng.uniform(.016,.056)
                    base=len(verts)
                    for z in (low,low+.107):
                        for u,d in [(-.148,.27),(.148,.27),(.148,projection),(-.148,projection)]:
                            verts.append((cx+u,3.68+sign*d,z+rng.uniform(-.006,.006)))
                    tint=int(rng.random()<.44)
                    for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                        faces.append(tuple(base+k for k in face[::sign]))
                        tints.append(tint)
    obj=solid('Bari_Masjid_Ragged_Corbels-renderonly',verts,faces,brick)
    obj.data.materials.append(weathered)
    for face,index in zip(obj.data.polygons,tints):
        face.material_index=index


def mosque(brick, light_brick, stone, worn, grass):
    box('Bari_Masjid_Grassed_Floor',(MOSQUE_X,0,FLOOR/2),(WIDTH,LENGTH,FLOOR),grass)
    box('Bari_Masjid_West_Outer_Wall',(WEST-.38,0,1.85),(.42,LENGTH,3.7),brick,.04)
    for i in range(21):
        y = (i-10)*PITCH
        large = i == 10
        width = 1.76 if large else 1.25
        spring = 1.84 if large else 1.37
        rise = .82 if large else .55
        crown = 4.48 if i in [0,9,10,11,20] else (3.68 if i%4 else 4.01)
        arch('Bari_Masjid_West_Mihrab',WEST,y,width,.91,spring,rise,(crown,crown-.13),brick)
        box('Bari_Masjid_West_Mihrab_Jamb',(WEST,y+PITCH*.5-width*.25,crown/2),
            (.91,PITCH-width,crown),brick,.026)
        if i == 0:
            box('Bari_Masjid_West_End_Jamb',(WEST,y-PITCH*.5+width*.25,crown/2),
                (.91,PITCH-width,crown),brick,.026)

    # The elevated ASI photograph gives the principal gaps in the eastern
    # arcade. Numbering runs south to north.
    survivors = {0:2.63,1:2.67,5:4.17,6:4.29,7:4.22,8:4.01,9:3.78,
                 14:3.96,15:4.25,16:4.31,17:4.23,18:4.19,19:3.89,20:3.5}
    front_detail = Sculpture()
    front_detail.materials.append(light_brick)
    # ASI Kolkata's elevated plate shows an uneven broken crest. The
    # individual surviving bricks and arch joints are a masonry study.
    fired=material('Pandua_Fired_Clay',(.36,.103,.054))
    front_detail.materials.extend([brick,fired])
    erosion=random.Random(1308)

    def exposed_brick(profile, tint, thickness, back=-.02):
        first=len(front_detail.vertices)
        for offset in (back,thickness):
            front_detail.vertices.extend([(EAST+.44+offset,py,pz) for py,pz in profile])
        for indices in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
            front_detail.faces.append(tuple(first+j for j in indices))
            front_detail.face_materials.append(tint)

    for i in range(21):
        y = (i-10)*PITCH
        if i in survivors:
            top = survivors[i]
            spring,rise = (1.10, .89) if i < 2 else (1.78, 1.22)
            arch('Bari_Masjid_East_Ruined_Arcade',EAST,y,2.40,.88,spring,rise,(top,top-.12),brick)
            box('Bari_Masjid_East_Arcade_Jamb',(EAST,y+PITCH*.50,top/2),(.88,.91,top),brick,.035)
            arch_ribbon(front_detail,(EAST+.457,y),2.49,spring,rise+.09,.036,0)
            for j in range(26):
                wedge=[]
                for outer,k in [(0,j+.05),(0,j+.95),(1,j+.95),(1,j+.05)]:
                    t=k/13-1
                    wedge.append((y+t*(1.25+.195*outer),
                                  spring+(rise+.105+.19*outer)*(1-abs(t)**1.32)**.66))
                exposed_brick(wedge,erosion.choice([0,1,2,2]),erosion.uniform(.046,.076))
            for j in range(12):
                u=y-PITCH/2+j*PITCH/12
                h=top-.12*j/12
                for row in range(erosion.randrange(4)):
                    b=h+.095*row
                    exposed_brick([(u,b-.02),(u+.26,b-.025),(u+.26,b+.085),(u,b+.09)],
                                  erosion.randrange(3),erosion.uniform(.02,.064),back=-.83)
        elif i in [2,4,10,13]:
            box('Bari_Masjid_East_Broken_Pier',(EAST,y+1.53,.62),(.82,.87,1.24),brick,.094)
        if i in (0,5,14):
            box('Bari_Masjid_East_Arcade_End',(EAST,y-PITCH*.50,survivors[i]/2),
                (.88,.92,survivors[i]),brick,.035)
    arcade=front_detail.finish('Bari_Masjid_East_Arcade_OrnamentDetail')
    for face in arcade.data.polygons:
        face.use_smooth=False
    for sign in [-1,1]:
        y = sign*(LENGTH/2-.42)
        before = set(bpy.context.scene.objects)
        for i in range(3):
            arch('Bari_Masjid_End_Triple_Arcade',0,(i-1)*3.82,2.71,.82,1.96,1.40,
                 (4.30 if sign > 0 else 3.74,4.62 if sign > 0 else 3.68),brick)
        for j in range(4):
            height = 4.24 if sign>0 else 3.62
            box('Bari_Masjid_End_Arcade_Pier',(0,(j-1.5)*3.82,height/2),(.82,1.12,height),brick,.045)
        bpy.context.view_layer.update()
        transform = Matrix.Translation((MOSQUE_X,y,0)) @ Matrix.Rotation(math.pi/2,4,'Z')
        for obj in set(bpy.context.scene.objects)-before:
            obj.matrix_world = transform @ obj.matrix_world

    # The photographed central remains include a surviving transverse wall
    # with three pointed openings and fragments of their dome springing.
    before = set(bpy.context.scene.objects)
    for i in range(3):
        arch('Bari_Masjid_Interior_Transverse_Arch',0,(i-1)*3.76,2.71,.83,2.43,1.27,
             (4.65,4.89 if i != 2 else 4.58),brick)
    for j in range(4):
        box('Bari_Masjid_Interior_Transverse_Pier',(0,(j-1.5)*3.76,2.24),(.83,1.05,4.48),brick,.045)
    bpy.context.view_layer.update()
    transform = Matrix.Translation((MOSQUE_X,3.68,0)) @ Matrix.Rotation(math.pi/2,4,'Z')
    for obj in set(bpy.context.scene.objects)-before:
        obj.matrix_world = transform @ obj.matrix_world

    rng = random.Random(15)
    for row,x in enumerate((MOSQUE_X-2.02,MOSQUE_X+2.02)):
        for i in range(1,21):
            if (row,i) in [(0,4),(0,16),(1,8),(1,12),(1,19)]:
                continue
            y = (i-10.5)*PITCH
            height = rng.choice([.42,.61,1.42,1.79,2.07,2.27,2.36])
            column(x,y,height,stone)
            if height < .75:
                piece = box('Bari_Masjid_Fallen_Basalt',(x+.58,y+.30,FLOOR+.19),
                            (.73,.42,.42),worn,.05)
                piece.rotation_euler.z = rng.uniform(-.8,.8)
    niche_details(brick, light_brick)
    broken_springing(brick,light_brick)
    mimbar(stone, worn)
    anchor('BariMasjid_Ruins',(EAST,0,2.20))
    anchor('BariMasjid_Ruins_Landing',(EAST+7.9,0,.045))
    anchor('Bari_Masjid_Central_Mihrab',(WEST+.60,0,1.58))
    anchor('Bari_Masjid_Central_Mihrab_Landing',(WEST+2.74,.27,.22))
    anchor('Bari_Masjid_Reused_Columns',(MOSQUE_X+2.02,8.25,1.47))
    anchor('Bari_Masjid_Reused_Columns_Landing',(MOSQUE_X+.02,8.25,.22))


def build():
    clear_scene()
    brick = material('Pandua_Red_Brick', (.31,.117,.075))
    add_stone_detail(brick,brick.node_tree.nodes.get('Principled BSDF'),(.31,.117,.075,1),brick_course=True)
    light_brick = create_sandstone('Pandua_Fired_Terracotta', (.36,.146,.098,1))
    surki = create_sandstone('Pandua_Weathered_Surki', (.29,.265,.216,1))
    stone = create_granite_stone('Pandua_Reused_Basalt', (.14,.137,.123,1))
    worn = create_granite_stone('Pandua_Worn_Step_Stone', (.235,.222,.187,1))
    grass = create_sandstone('Pandua_Grass', (.23,.28,.149,1))
    track = create_sandstone('Pandua_Earthen_Walk', (.32,.275,.189,1))
    dark = material('Pandua_Deep_Recess', (.043,.037,.029))
    foliage = material('Pandua_Trimmed_Hedge', (.112,.178,.043))
    painted_iron = material('Pandua_Minar_Fence', (.13,.19,.095))
    box('Ground_Pandua',(9,0,-.23),(132,112,.46),grass)
    box('Bari_Masjid_Visitor_Path',(EAST+3.02,0,.022),(1.96,75,.044),track,.016)
    box('Pandua_Connecting_Path',(17.7,21.55,.018),(46.2,1.83,.036),track,.013).rotation_euler.z = .17
    tower(brick,surki,dark)
    mosque(brick,light_brick,stone,worn,grass)
    for section in [-1,1]:
        box('Bari_Masjid_East_Hedge',(EAST+1.58,section*18.5,.26),
            (.56,32.0,.52),foliage,.18)
    for index in range(24):
        angle = math.tau * index / 24
        x = TOWER_X + 10.1 * math.cos(angle)
        y = TOWER_Y + 10.1 * math.sin(angle)
        box('Pandua_Minar_Fence_Post_OrnamentDetail',(x,y,.59),
            (.063,.063,1.18),painted_iron)
        next_angle = math.tau * (index + 1) / 24
        end_x = TOWER_X + 10.1 * math.cos(next_angle)
        end_y = TOWER_Y + 10.1 * math.sin(next_angle)
        rail = box('Pandua_Minar_Fence_Rail_OrnamentDetail',
                   ((x+end_x)/2,(y+end_y)/2,.86),
                   (math.hypot(end_x-x,end_y-y),.038,.047),painted_iron)
        rail.rotation_euler.z = math.atan2(end_y-y,end_x-x)
    anchor('Pandua_Interpretation_Point',(EAST+2.18,15,1.52))
    anchor('Pandua_Interpretation_Landing',(EAST+9.3,15,.07))
    anchor('Spawn_Point',(EAST+10.7,-25,.05))
    anchor('Arrival_Facing',(EAST+1.65,-15,.05))
