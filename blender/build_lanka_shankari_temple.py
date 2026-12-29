"""Present-day Koneswaram compound and the Shankari tradition at Swami Rock."""

import math
import random

import bpy
from mathutils import Vector

from common_geometry import clear_scene, create_deepam, create_hanging_bell, create_pillar
from common_materials import (
    create_brass_metal, create_flame_emission, create_granite_stone,
    create_green_foliage, create_sandstone, create_tree_bark,
)
from deity_detail import Sculpture, palette
from koneswaram_bronzes import nayanmar_gallery, vasantha_mandapam
from koneswaram_circuit import secondary_circuit
from koneswaram_cliff import lookout
from koneswaram_rear_court import rear_court
from koneswaram_sanctuary import sanctuary
from present_day_sites import anchor, box, cylinder, finish, linga, material


def swami_rock(stone, surface, ocean, leaves, bark):
    # Trace the coast visible from above. Height changes use the oblique
    # headland photographs as reference, with playable cliff-top elevations.
    outline = [
        (-82,-126), (45,-126), (28,-94), (24,-79), (3,-61), (29,-56), (35,-42), (32,-34), (22,-33), (22,-23), (33,-23),
        (47,-16), (47,4), (39,22), (31,36), (18,51), (6,63),
        (-12,68), (-27,62), (-39,48), (-49,31), (-55,12), (-67,-10),
    ]
    rng = random.Random(19)
    fractured_outline = []
    for edge, ((ax, ay), (bx, by)) in enumerate(zip(outline, outline[1:] + outline[:1])):
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        divisions = max(1, math.ceil(length / 5))
        for step in range(divisions):
            t = step / divisions
            # Keep the carved ledge cut clear of the playable stair flight.
            variation = rng.uniform(-1.0, 1.0) if step and edge not in (6, 7, 8, 9) else 0
            fractured_outline.append((ax + dx*t + dy/length*variation,
                                      ay + dy*t - dx/length*variation))
    outline = fractured_outline
    count = len(outline)
    vertices = [(x,y,0) for x,y in outline]
    for scale, height in [(1.045,-4), (1.08,-16), (1.13,-32)]:
        vertices.extend((x * scale + rng.uniform(-1.2,1.2),
                         y * scale + rng.uniform(-1.2,1.2),
                         height + rng.uniform(-1.6,1.6)) for x,y in outline)
    faces = [tuple(range(count))]
    for ring in range(3):
        for i in range(count):
            j = (i + 1) % count
            faces.append((ring*count+i, (ring+1)*count+i,
                          (ring+1)*count+j, ring*count+j))
    mesh = bpy.data.meshes.new("Swami_Rock_Contours")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    cliff = bpy.data.objects.new("Swami_Rock", mesh)
    bpy.context.collection.objects.link(cliff)
    for mat in [stone, surface, material("Swami_Rock_Ochre_Seams",(.28,.21,.15))]:
        mesh.materials.append(mat)
    mesh.polygons[0].material_index = 1
    for face in mesh.polygons[1:]:
        column = (face.index - 1) % count
        face.material_index = 2 if column % 9 in (1,2,3) else 0
    box("Indian_Ocean_Surface", (50,5,-31.8), (330,330,.08), ocean)

    for index, (x,y,z,w,d,h) in enumerate([(46,76,-29,12,14,5),(56,68,-30,8,10,4),
                                          (50,64,-31,6,9,4),(60,60,-31,5,7,4)]):
        rock = box("Offshore_Rock_" + str(index + 1), (x,y,z), (w,d,h), stone, .45)
        rock.rotation_euler.z = math.radians(index * 21)
    bpy.context.view_layer.update()
    headland_groves(cliff,leaves,bark)


def headland_groves(cliff,leaves,bark):
    """The satellite view shows a wooded western flank and a clear cliff walk."""
    rng=random.Random(825)
    grove=Sculpture()
    grove.materials.extend([bark,leaves])
    for i,c in enumerate([(.049,.105,.035),(.096,.161,.045),(.141,.223,.052),
                          (.065,.178,.069),(.181,.262,.069)]):
        grove.material('Headland_Foliage_'+str(i),c,0,.91)
    roots=[]
    for i in range(830):
        x,y=rng.uniform(-58,40),rng.uniform(-77,60)
        # Keep the southwest pilgrim path and the rear votive court clear.
        if (-26<x<26 and -36<y<28) or (x>20 and y<18):
            continue
        if y<-30 and abs(x+19-.577*(y+54))<6.3:
            continue
        if any((x-a)**2+(y-b)**2<23 for a,b in roots):
            continue
        hit,loc,n,_=cliff.ray_cast(Vector((x,y,8)),Vector((0,0,-1)))
        if not hit or n.z<.75:
            continue
        roots.append((x,y))
        h=rng.uniform(4.6,9.6)
        r=rng.uniform(2.9,4.5)
        fork=(x+rng.uniform(-.42,.42),y+.18,h*.48)
        grove.tube([(x,y,-.12),(x+.16,y-.11,h*.21),fork],.207,0,8)
        for j in range(7):
            a=j*math.tau/7+rng.uniform(-.31,.31)
            d=rng.uniform(.32,.78)*r
            u,v=x+math.cos(a)*d,y+math.sin(a)*d
            z=h-rng.uniform(.16,.74)*d
            grove.tube([fork,((u+x)/2,(v+y)/2,z*.79),(u,v,z)],.084,0,6)
            shade=rng.choice([1,2,3,4,5,6])
            for step in range(3):
                width=r*rng.uniform(.31,.56)
                grove.ellipsoid((u+rng.uniform(-.76,.76),v+rng.uniform(-.89,.89),z+step*.32),
                                (width,width*.89,width*.78),shade if step<2 else rng.choice([3,4,5,6]),7,5)
    grove.finish('Swami_Rock_Shore_Groves-renderonly')


def balustrade(name, points, floor, stone, green):
    for index,(a,b) in enumerate(zip(points, points[1:])):
        ax,ay=a
        bx,by=b
        dx,dy=bx-ax,by-ay
        length=math.hypot(dx,dy)
        turn=math.atan2(dy,dx)
        for height, size, mat in [(.11,.22,stone),(.96,.09,green)]:
            bar=box(name+"_Rail",((ax+bx)/2,(ay+by)/2,floor+height),
                    (length,.10,size),mat)
            bar.rotation_euler.z=turn
        posts=max(1,math.ceil(length / 1.15))
        for k in range(posts+1):
            x,y=ax+dx*k/posts,ay+dy*k/posts
            box(name+"_Upright",(x,y,floor+.55),(.065,.065,.91),green)


def gateway_tower(x, y, floor, stucco, indigo, green, red, gold):
    for side in [-1,1]:
        box("Entrance_Base_Jamb",(x+side*1.55,y,floor+1.47),(.69,.82,2.94),indigo,.05)
        for offset in [-.20,.20]:
            box("Entrance_Gold_Pilaster",(x+side*1.55+offset,y-.46,floor+1.42),
                (.13,.15,2.83),gold,.025)
        for height in [.2,1.1,2.39,2.76]:
            box("Entrance_Jamb_Banding",(x+side*1.55,y-.43,floor+height),
                (.84,.27,.095),gold)
    box("Entrance_Lintel",(x,y,floor+3.03),(4.18,1.02,.35),stucco,.04)
    for i, (width, depth, height) in enumerate([(4.8,2.26,3.33),(4.28,1.95,4.15),
                                               (3.6,1.72,4.97),(2.94,1.49,5.79)]):
        box("Gopuram_Sculpted_Tala",(x,y,floor+height+.29),(width,depth,.62),stucco,.075)
        for band, mat in [(0,indigo),(.11,green),(.21,red),(.27,gold)]:
            box("Gopuram_Painted_Cornice",(x,y,floor+height+band),
                (width+.12,depth+.20,.07),mat,.01)
        relief=Sculpture()
        paint=[relief.material("Gopuram_Stucco_Gold",(.62,.43,.19)),
               relief.material("Gopuram_Stucco_Blue",(.22,.34,.45)),
               relief.material("Gopuram_Stucco_Cream",(.68,.60,.47))]
        for bay in range(5):
            local_x=(bay-2)*width/5
            figure=paint[2] if bay%2 else paint[(bay+i)%3]
            for side in (-1,1):
                xx=local_x+side*.19
                relief.tube([(xx,.01,.285),(xx,.01,.612)],.025,paint[2],10)
                relief.tube([(local_x+side*.055,-.015,.491),(xx-side*.055,-.071,.441),
                             (local_x+side*.064,-.087,.389)],.028,figure,9)
            relief.tube([(local_x-.19,.01,.60),(local_x-.139,-.008,.712),
                         (local_x,-.027,.750),(local_x+.139,-.008,.712),(local_x+.19,.01,.60)],.028,paint[2],9)
            relief.ellipsoid((local_x,-.018,.45),(.091,.078,.159),figure)
            relief.ellipsoid((local_x,-.043,.607),(.063,.050,.063),paint[2])
            relief.ellipsoid((local_x,-.027,.668),(.043,.038,.058),paint[0])
            relief.ellipsoid((local_x,-.043,.324),(.138,.083,.052),figure)
            for side in (-1,1):
                relief.ellipsoid((local_x+side*.024,-.091,.617),(.013,.006,.005),paint[1],9,5)
                relief.ellipsoid((local_x+side*.065,-.062,.581),(.012,.017,.021),paint[0],9,6)
                relief.tube([(local_x+side*.17,-.06,.267),(local_x+side*.215,-.086,.326),
                             (local_x+side*.223,-.046,.537),(local_x+side*.191,-.055,.6)],
                            .019,paint[1],7)
            for row in range(3):
                relief.ellipsoid((local_x,-.041,.661+row*.021),
                                 (.066-.011*row,.052-.008*row,.013),paint[0],13,7)
                relief.tube([(local_x+.073*math.cos(a),-.099,.564-(.036+row*.028)*math.sin(a))
                             for a in [math.pi*j/10 for j in range(11)]],.007,paint[0],6)
            relief.rosette((local_x,-.065,.238),.042,paint[1],paint[0],6)
        relief.finish("Gopuram_Tala_Relief_Study",(x,y-depth/2-.026,floor+height))
    barrel=box("Gopuram_Crown",(x,y,floor+6.58),(2.58,1.68,.35),stucco,.15)
    for dx in [-.87,0,.87]:
        cylinder("Gopuram_Finial",(barrel.location.x+dx,y,floor+6.92),.09,.43,gold)


def entrance_pavilion(x,y,floor,stucco,indigo,green,red,gold):
    # The frontal photo shows a separate, open two-storey pavilion between the
    # gateway and the Shiva mound. Its upper columns are much slimmer.
    box("Entrance_Pavilion_Platform",(x,y,floor+.10),(2.96,2.72,.20),stucco,.028)
    for level,width,depth,height in ((.20,2.08,1.88,2.53),(3.20,1.66,1.46,1.85)):
        for sx in (-1,1):
            for sy in (-1,1):
                xx,yy=x+sx*width/2,y+sy*depth/2
                create_pillar("Entrance_Pavilion_Painted_Column",(xx,yy,floor+level),height=height,
                              radius=.125,mat=indigo,style="square")
                for z in (level+.16,level+height-.21):
                    box("Entrance_Pavilion_Column_Band",(xx,yy,floor+z),(.34,.34,.11),gold,.02)
        roof=floor+level+height
        for offset,thick,pad,mat in ((.04,.12,.47,stucco),(.13,.08,.61,red),(.22,.10,.38,green),
                                     (.30,.11,.25,stucco)):
            box("Entrance_Pavilion_Roof_Band",(x,y,roof+offset),(width+pad,depth+pad,thick),mat,.017)
    for i in range(6):
        radius=.89-i*.104
        cylinder("Entrance_Pavilion_Ribbed_Crown",(x,y,floor+5.41+i*.12),radius,.15,stucco,20)
    cylinder("Entrance_Pavilion_Crown_Finial",(x,y,floor+6.23),.083,.25,gold,16)


def shiva_plinth(x,y,z,blue_rock):
    # The exposed blue-grey rounded stonework wraps an asymmetrical mound.
    rng=random.Random(38)
    segments=38
    rings=[(6.30,3.27,.08),(5.64,2.99,.40),(5.15,2.42,.78),(4.80,2.10,1.16)]
    vertices=[]
    for radius_x,radius_y,height in rings:
        for i in range(segments):
            angle=math.tau*i/segments
            xx=x+radius_x*math.cos(angle)+rng.uniform(-.21,.21)
            yy=y+radius_y*math.sin(angle)+rng.uniform(-.13,.13)
            vertices.append((xx,yy,z+height+rng.uniform(-.055,.055)))
    faces=[]
    for ring in range(len(rings)-1):
        for i in range(segments):
            a=ring*segments+i
            b=ring*segments+(i+1)%segments
            faces.append((a,b,b+segments,a+segments))
    faces.append(tuple(range((len(rings)-1)*segments,len(rings)*segments)))
    mesh=bpy.data.meshes.new("Shiva_Blue_Grey_Mound")
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(blue_rock)
    mesh.update()
    base=bpy.data.objects.new("Shiva_Public_Monument_Rock_Mound",mesh)
    bpy.context.collection.objects.link(base)

    detail=Sculpture()
    mottling=[detail.material("Shiva_Mound_Rubble_"+str(i),color,.05,.8) for i,color in enumerate(
        ((.29,.37,.49),(.36,.43,.52),(.18,.26,.36),(.25,.31,.43),(.43,.47,.54)))]
    for row in range(5):
        t=(row+.50)/5
        rx=6.18-1.37*t
        ry=3.23-1.10*t
        for index in range(73):
            angle=(index+(row%2)*.5)*math.tau/73
            detail.ellipsoid((x+rx*math.cos(angle)+rng.uniform(-.09,.09),
                              y+ry*math.sin(angle)+rng.uniform(-.07,.07),
                              z+.12+1.03*t+rng.uniform(-.065,.065)),
                             (rng.uniform(.18,.31),rng.uniform(.12,.22),rng.uniform(.09,.16)),
                             rng.choice(mottling),12,8)
    detail.finish("RenderOnly_Shiva_Blue_Grey_Rubble")


def shiva_landmark(p):
    # Photograph-based study of the two-armed outdoor monument on Swami Rock.
    s=Sculpture()
    gold=s.material("Shiva_Landmark_Gilded_Paint",(.82,.50,.076),.61,.41)
    shade=s.material("Shiva_Landmark_Shadowed_Gold",(.48,.24,.032),.47,.56)
    raised=s.material("Shiva_Landmark_Bright_Ornaments",(.90,.61,.157),.68,.36)
    eye=s.material("Shiva_Landmark_Eye_Paint",(.60,.42,.14),.24,.60)
    pupil=s.material("Shiva_Landmark_Dark_Details",(.074,.039,.013),.16,.60)
    s.ellipsoid((0,.049,.757),(.315,.218,.480),gold,54,34)
    s.ellipsoid((0,.032,.44),(.335,.210,.192),gold,42,30)
    s.ellipsoid((0,-.017,.255),(.470,.264,.185),gold,46,32)
    s.ellipsoid((0,.008,1.174),(.134,.132,.151),gold,36,26)
    s.ellipsoid((0,-.005,1.408),(.173,.170,.214),gold,80,52,
                lambda v:Vector((v.x*(.83+.17*math.exp(-((v.z-.016)/.10)**2)),
                    v.y-.035*math.exp(-(v.x/.032)**2-((v.z+.016)/.057)**2) if v.y<0 else v.y,v.z)))

    # Raised right palm at the viewer's left. On the other side the forearm
    # comes forward and the fingers descend over the left knee.
    for coords,radius in [([(-.31,.023,1.033),(-.382,-.029,.832),(-.394,-.111,.585)],.092),
                           ([(-.394,-.111,.585),(-.433,-.182,.646),(-.464,-.238,.841)],.075),
                           ([(.311,.023,1.041),(.403,-.007,.855),(.485,-.081,.652)],.096),
                           ([(.485,-.081,.652),(.452,-.206,.624),(.379,-.340,.657)],.080)]:
        s.tube(coords,radius,gold,24)
    s.ellipsoid((-.473,-.245,.920),(.107,.057,.123),gold,36,24)
    for i,length in enumerate((.080,.126,.137,.105)):
        x=-.543+i*.044
        s.tube([(x,-.256,.984),(x-.006,-.264,1.021+length*.54),
                (x-.002,-.263,1.021+length)],.021,gold,14)
        s.ellipsoid((x-.002,-.263,1.021+length),(.020,.018,.019),gold,16,12)
    s.tube([(-.417,-.253,.875),(-.388,-.249,.949),(-.391,-.251,.999)],.026,gold,16)
    for z in (.878,.913,.947):
        s.tube([(-.533,-.296,z),(-.482,-.305,z-.014),(-.436,-.295,z+.008)],.0055,shade,9)
    s.ellipsoid((.380,-.359,.628),(.108,.083,.114),gold,36,24)
    for i,length in enumerate((.121,.159,.149,.113)):
        x=.309+i*.045
        s.tube([(x,-.409,.618),(x+.002,-.423,.566),(x+.006,-.407,.55-length*.60)],.020,gold,14)
        s.ellipsoid((x+.006,-.407,.55-length*.60),(.019,.017,.020),gold,16,12)
    s.tube([(.295,-.382,.667),(.27,-.405,.611),(.28,-.408,.553)],.027,gold,15)

    s.ellipsoid((-.485,-.135,.196),(.493,.282,.183),gold,52,35)
    s.ellipsoid((.523,-.086,.254),(.447,.267,.165),gold,52,35)
    s.ellipsoid((.452,-.273,.324),(.206,.179,.147),gold,43,28)
    s.ellipsoid((.238,-.359,.172),(.203,.083,.070),gold,36,24)
    s.ellipsoid((.390,-.412,.218),(.067,.058,.083),gold,29,20)
    for i in range(5):
        s.ellipsoid((.430,-.449,.265-i*.030),(.025,.026,.018),gold,18,12)
    for side in (-1,1):
        s.ellipsoid((side*.278,.023,1.026),(.140,.150,.152),gold,36,25)
        s.ellipsoid((side*.249,-.034,.347),(.226,.192,.142),gold,36,25)
        s.ellipsoid((side*.181,.021,1.375),(.108,.091,.195),gold,38,27)
        for fold in range(6):
            x=side*(.082+fold*.046)
            s.tube([(x,-.175,.548),(x+side*.022,-.199,.457),(x+side*.053,-.222,.366),
                    (x+side*.085,-.204,.326)],.011,shade,12)
        for strand in range(10):
            x=side*(.111+strand*.015)
            s.tube([(side*.127,.033,1.544),(x+.010*side,-.019,1.467),
                    (x+side*.060,-.011,1.338),(x+side*.075,-.032,1.225)],.012,shade if strand%3==0 else gold,10)
        s.ellipsoid((side*.158,-.034,1.389),(.033,.058,.090),gold,28,20)
        s.ellipsoid((side*.070,-.160,1.458),(.051,.018,.018),eye,28,20)
        s.ellipsoid((side*.067,-.173,1.458),(.018,.009,.014),pupil,23,16)
        s.tube([(side*.021,-.159,1.479),(side*.067,-.175,1.494),
                (side*.117,-.140,1.479)],.009,shade,12)
        s.rosette((side*.178,-.067,1.334),.037,raised,shade,9)
        s.tube([(side*.313,-.077,.967),(side*.356,-.124,.954),(side*.405,-.086,.942)],.013,raised,12)
    s.tube([(-.046,-.153,1.353),(-.025,-.176,1.358),(0,-.183,1.351),
            (.025,-.176,1.358),(.046,-.153,1.353)],.0058,shade,12)
    s.tube([(-.035,-.164,1.340),(0,-.180,1.335),(.035,-.164,1.340)],.0062,raised,12)
    for i in range(3):
        z=1.547+i*.013
        s.tube([(-.083,-.137,z-.008),(0,-.166,z),(.083,-.137,z-.008)],.0042,raised,10)

    s.ellipsoid((0,.013,1.609),(.168,.149,.099),gold,46,29)
    s.ellipsoid((0,.030,1.713),(.116,.104,.098),gold,39,25)
    s.ellipsoid((0,.028,1.813),(.066,.060,.051),raised,32,20)
    for strand in range(13):
        x=(strand-6)*.019
        s.tube([(x,-.119,1.608),(x*.90-.025,-.107,1.659),
                (x*.66-.026,-.064,1.736),(x*.33,-.023,1.782)],.0065,shade,10)
    s.tube([(-.102,-.093,1.675),(-.148,-.088,1.723),(-.152,-.075,1.771),
            (-.125,-.067,1.824),(-.123,-.067,1.775),(-.098,-.085,1.733)],.010,raised,12)

    # Coiled serpent, bead necklaces and the long diagonal cord are prominent
    # across the torso in the frontal photograph.
    s.tube([(-.303,-.012,1.171),(-.211,-.107,1.137),(0,-.127,1.110),
            (.263,-.093,1.116),(.285,-.044,1.152)],.020,raised,18)
    s.ellipsoid((-.305,-.023,1.186),(.045,.021,.067),gold,27,18)
    s.ellipsoid((-.304,-.034,1.225),(.022,.019,.031),raised,21,16)
    for row,(width,drop,count) in enumerate(((.143,.27,42),(.212,.42,56))):
        for i in range(count):
            a=math.pi*i/(count-1)
            s.ellipsoid((width*math.cos(a),-.146-.080*math.sin(a),1.12-drop*math.sin(a)),
                        (.012+row*.003,.014+row*.003,.014+row*.003),shade,10,7)
    s.tube([(.222,-.108,1.154),(.198,-.183,.933),(.091,-.203,.708),
            (-.080,-.198,.543),(-.243,-.140,.475)],.009,raised,13)
    statue=s.finish("Seated_Golden_Shiva_Statue",p,4.75)
    statue["artwork_status"]="Original study of the photographed Swami Rock monument."


def shiva_companions(p):
    s=Sculpture()
    gold=s.material("Shiva_Base_Companion_Gold",(.73,.46,.068),.55,.54)
    dark=s.material("Shiva_Base_Carving_Shadow",(.31,.19,.038),.43,.57)
    s.ellipsoid((-.80,-.308,.089),(.273,.141,.152),gold,32,22)
    s.ellipsoid((-.688,-.314,.169),(.123,.121,.164),gold,34,24)
    s.ellipsoid((-.587,-.315,.229),(.109,.098,.117),gold,29,20)
    s.ellipsoid((-.518,-.358,.199),(.081,.077,.058),gold,27,18)
    for side in [-1,1]:
        yy=-.315+side*.054
        s.tube([(-.615,yy,.296),(-.621,yy+side*.012,.342),(-.636,yy+side*.016,.368)],.014,gold,12)
        s.ellipsoid((-.624,yy+side*.018,.288),(.050,.035,.015),gold)
        s.ellipsoid((-.563,yy+side*.026,.260),(.011,.009,.013),dark)
    s.tube([(-.639,-.414,.179),(-.686,-.366,.151),(-.698,-.297,.167),(-.663,-.241,.186)],.014,dark,12)
    s.ellipsoid((.930,-.351,.181),(.117,.083,.128),gold,30,20)
    s.ellipsoid((.889,-.392,.344),(.054,.057,.062),gold,24,17)
    s.ellipsoid((.887,-.386,.406),(.034,.032,.025),gold,20,14)
    s.tube([(.897,-.385,.286),(.844,-.422,.247),(.818,-.431,.291)],.020,gold,12)
    s.tube([(.954,-.371,.282),(.891,-.437,.250),(.830,-.430,.291)],.019,gold,12)
    s.tube([(.988,-.345,.146),(1.029,-.327,.079),(1.034,-.381,.031)],.035,gold,15)
    s.tube([(.911,-.366,.144),(.870,-.410,.070),(.870,-.435,.029)],.031,gold,13)
    s.finish("Shiva_Plinth_Nandi_And_Joined_Hands_Figure",p,4.75)


def ravana_landmark(p):
    s=Sculpture()
    m=palette(s)
    skin=s.material("Ravana_Warm_Painted_Stone",(.52,.30,.226),.06,.69)
    scarf=s.material("Ravana_Faded_Indigo_Scarf",(.061,.143,.205),.07,.74)
    cloth=s.material("Ravana_Ochre_Dhoti",(.68,.28,.062),.14,.66)
    gold=s.material("Ravana_Eroded_Gold_Paint",(.63,.37,.103),.49,.59)
    black=m["black"]
    s.ellipsoid((0,.013,.80),(.172,.109,.231),skin,40,28)
    s.ellipsoid((0,.023,.510),(.183,.117,.150),cloth,38,26)
    s.ellipsoid((0,.006,1.038),(.078,.080,.081),skin,30,24)

    def face_shape(v):
        v.x*=.84+.21*math.exp(-((v.z-.016)/.055)**2)
        if v.y<0:
            v.y-=.026*math.exp(-(v.x/.026)**2-((v.z+.018)/.035)**2)
        return v

    s.ellipsoid((0,-.012,1.163),(.106,.087,.118),skin,64,44,face_shape)
    s.ellipsoid((0,.056,1.178),(.128,.096,.113),black,32,22)
    s.tube([(-.044,-.098,1.112),(-.021,-.111,1.123),(0,-.113,1.120),
            (.021,-.111,1.123),(.044,-.098,1.112)],.010,black,12)
    s.tube([(-.023,-.106,1.095),(0,-.115,1.092),(.023,-.106,1.095)],.005,m["red"],10)
    s.ellipsoid((0,-.109,1.212),(.010,.006,.012),m["red"],14,8)
    for side in (-1,1):
        s.ellipsoid((side*.045,-.089,1.183),(.026,.012,.012),m["eye"],18,12)
        s.ellipsoid((side*.044,-.101,1.184),(.008,.004,.008),black,14,10)
        s.tube([(side*.023,-.089,1.201),(side*.045,-.096,1.210),
                (side*.070,-.081,1.196)],.006,black,9)
        s.ellipsoid((side*.100,-.008,1.157),(.028,.029,.049),skin)
        s.rosette((side*.108,-.027,1.125),.022,gold,petals=7)
        for lock in range(5):
            s.tube([(side*.095,.020,1.257),(side*(.113+.013*lock),.022,1.233-lock*.014),
                    (side*(.108+.013*lock),-.029,1.202-lock*.014),
                    (side*.107,-.037,1.182-lock*.011)],.012,black,9)

        # Elbows sit to either side of the joined palms. The photographed
        # indigo lappets hang from the forearms down past the knee.
        s.ellipsoid((side*.129,-.022,.94),(.063,.074,.084),skin,32,24)
        s.tube([(side*.138,-.025,.957),(side*.167,-.063,.879),
                (side*.161,-.096,.824),(side*.066,-.154,.827),
                (side*.023,-.164,.864)],.043,skin,16)
        s.ellipsoid((side*.016,-.164,.913),(.022,.027,.058),skin,22,16)
        for digit in range(4):
            s.tube([(side*(.009+.007*digit),-.171,.932),
                    (side*(.008+.006*digit),-.172,.962-digit*.006)],.007,skin,10)
        s.rosette((side*.153,-.087,.899),.041,gold,m["green"],8)
        for loop in range(3):
            points=[(side*(.039+loop*.010)+.010*math.sin(a*math.tau/20),
                     -.158+.043*math.sin(a*math.tau/20),.845+.029*math.cos(a*math.tau/20))
                    for a in range(21)]
            s.tube(points,.0044,gold,9)
        for stripe in range(4):
            x=side*(.148+stripe*.013)
            s.tube([(x,-.060,.835),(x+side*.019,-.106,.677),
                    (x+side*.044,-.069,.431),(x+side*.042,-.038,.197)],
                   .013,scarf if stripe in (1,2) else gold,10)

        s.ellipsoid((side*.075,.000,.297),(.088,.105,.255),cloth,26,24)
        s.ellipsoid((side*.069,-.054,.031),(.052,.092,.029),skin,22,18)
        for row in range(10):
            z=.575-row*.043
            s.tube([(side*.147,-.060,z+.019),(side*.113,-.103,z-.017),
                    (side*.072,-.119,z-.037),(side*.019,-.125,z-.036)],.0075,gold,12)
    for row in range(3):
        span=.084+row*.025
        s.tube([(-span,-.065,1.015),(-span*.68,-.107,.962-row*.028),
                (0,-.127,.942-row*.035),(span*.69,-.107,.962-row*.028),
                (span,-.065,1.015)],.0075,gold,12)
    s.rosette((0,-.194,.835),.026,gold,m["green"])
    s.tube([(-.149,-.061,.601),(0,-.126,.591),(.149,-.061,.601)],.016,gold,14)
    s.rosette((0,-.135,.585),.032,gold,m["green"],10)

    # The tall tiered crown has a flared red lower band, gold fluting and finial.
    for z,w,h,mat in ((1.276,.116,.040,m["red"]),(1.333,.099,.080,gold),
                      (1.414,.071,.066,gold),(1.487,.071,.021,gold),
                      (1.522,.049,.030,gold),(1.556,.022,.027,gold)):
        s.ellipsoid((0,.007,z),(w,w*.85,h),mat,32,22)
    for flute in range(17):
        a=math.tau*flute/17
        s.tube([(.094*math.cos(a),.007+.083*math.sin(a),1.298),
                (.089*math.cos(a),.007+.077*math.sin(a),1.337),
                (.047*math.cos(a),.007+.038*math.sin(a),1.466)],.0052,gold,9)
    s.rosette((0,-.101,1.296),.049,gold,m["green"],10)
    statue=s.finish("Ravana_Prayer_Statue_Study",p,1.61)
    statue.rotation_euler.z=-math.pi/2


def ravana_enclosure(x,y,z,stone,metal):
    name="Ravana_Screened_Platform"
    tile=material("Ravana_Maroon_Floor_Tiles",(.19,.108,.119),.75,.08)
    pale=material("Ravana_Maroon_Tile_Joints",(.29,.244,.218),.87)
    box(name+"_Base",(x,y,z+.042),(2.41,2.16,.084),stone,.026)
    box("OrnamentDetail_"+name+"_Joint_Bed",(x,y,z+.085),(2.34,2.10,.016),pale)
    for row in range(8):
        for col in range(8):
            box("OrnamentDetail_"+name+"_Tile",(x+(col-3.5)*.288,y+(row-3.5)*.258,z+.098),
                (.280,.250,.012),tile)
    for xx in (x-1.16,x+1.16):
        for yy in (y-1.04,y+1.04):
            box(name+"_Metal_Post",(xx,yy,z+.48),(.051,.051,.79),metal,.005)
        for height in (.15,.87):
            box(name+"_Steel_Rail",(xx,y,z+height),(.047,2.12,.041),metal,.003)
    for yy in (y-1.04,y+1.04):
        for height in (.15,.87):
            box(name+"_Steel_Rail",(x,yy,z+height),(2.34,.047,.041),metal,.003)
    screen=Sculpture()
    wire=screen.material("Ravana_Green_Protective_Mesh",(.064,.254,.156),.13,.73)
    for offset in (-1.16,1.16):
        for strand in range(52):
            yy=-1.03+strand*.0404
            screen.tube([(offset,yy,.15),(offset,yy,.865)],.0028,wire,5)
    for offset in (-1.04,1.04):
        for strand in range(58):
            xx=-1.15+strand*.0404
            screen.tube([(xx,offset,.15),(xx,offset,.865)],.0028,wire,5)
    for row in range(18):
        height=.168+row*.0385
        for xx in (-1.16,1.16):
            screen.tube([(xx,-1.04,height),(xx,1.04,height)],.0026,wire,5)
        for yy in (-1.04,1.04):
            screen.tube([(-1.16,yy,height),(1.16,yy,height)],.0026,wire,5)
    screen.finish("RenderOnly_Ravana_Green_Protective_Screen",(x,y,z))
    coins=Sculpture()
    copper=coins.material("Ravana_Offerings_Copper",(.33,.21,.109),.65,.74)
    nickel=coins.material("Ravana_Offerings_Nickel",(.51,.49,.42),.59,.66)
    rng=random.Random(48)
    for i in range(207):
        xx=rng.uniform(-1.07,1.07)
        yy=rng.uniform(-.95,.95)
        if abs(xx)<.30 and abs(yy)<.22:
            continue
        radius=rng.uniform(.010,.022)
        coins.ellipsoid((xx,yy,.108+rng.uniform(0,.004)),(radius,radius,.0023),
                        copper if i%3==0 else nickel,8,4)
    coins.finish("RenderOnly_Ravana_Coin_Offerings",(x,y,z))


def ravana_veena(location):
    s=Sculpture()
    wood=s.material("Ravana_Veena_Weathered_Wood",(.41,.31,.204),0,.91)
    gold=s.material("Ravana_Veena_Brass",(.62,.37,.104),.58,.63)
    string=s.material("Ravana_Veena_Strings",(.47,.43,.34),.72,.64)
    s.ellipsoid((0,0,.128),(.144,.258,.093),wood,30,22)
    s.ellipsoid((0,.055,.187),(.131,.226,.034),wood,28,20)
    s.tube([(0,.131,.191),(0,.405,.39),(0,.724,.641),(0,.893,.734)],.045,wood,12)
    s.ellipsoid((0,.894,.735),(.031,.071,.035),gold,22,14)
    s.ellipsoid((0,.651,.49),(.11,.132,.111),gold,24,18)
    for i in range(13):
        y=.28+i*.041
        z=.23+y*.58
        s.tube([(-.048,y,z),(.048,y,z)],.0041,gold,8)
    for i in range(6):
        x=(i-2.5)*.011
        s.tube([(x,.012,.218),(x,.191,.235),(x,.843,.74)],.0017,string,6)
    instrument=s.finish("Ravana_Platform_Veena",location,1.32)
    instrument.rotation_euler.z=-math.pi/2


def altar_bay(name, x, y, floor, stone, trim):
    box(name+"_Backing",(x,y+.83,floor+1.45),(3.14,.28,2.90),stone)
    for side in [-1,1]:
        box(name+"_Jamb",(x+side*1.47,y-.45,floor+1.37),(.26,1.94,2.74),trim,.04)
    box(name+"_Lintel",(x,y-.47,floor+2.79),(3.10,1.95,.23),trim,.04)
    box(name+"_Altar",(x,y+.07,floor+.22),(2.37,1.56,.44),stone,.035)
    return anchor(name+"_Anchor",(x,y+.05,floor+.44))


def build_koneswaram():
    clear_scene()
    rock=create_granite_stone("Swami_Rock_Banded_Cliff",(.185,.16,.145,1))
    surface=create_sandstone("Swami_Rock_Soil",(.30,.285,.195,1),.97)
    stone=create_sandstone("Koneswaram_Court_Paving",(.54,.44,.32,1))
    red=create_sandstone("Koneswaram_Red_Stair",(.43,.16,.11,1))
    stucco=material("Koneswaram_Cream_Stucco",(.73,.66,.53))
    silver=material("Koneswaram_Warm_Roof",(.57,.54,.465))
    indigo=material("Koneswaram_Facade_Blue",(.21,.34,.48))
    green=material("Koneswaram_Gallery_Green",(.20,.37,.29))
    gold=create_brass_metal("Koneswaram_Architectural_Brass")
    blue_rock=create_granite_stone("Shiva_Painted_Plinth",(.25,.34,.44,1))
    ocean=material("Trincomalee_Sea",(.045,.20,.27),.30,.11)
    leaves=create_green_foliage("Swami_Rock_Canopy",(.15,.28,.079,1))
    bark=create_tree_bark("Swami_Rock_Trunks")
    flame=create_flame_emission("Koneswaram_Lamp_Flame",strength=7)
    swami_rock(rock,surface,ocean,leaves,bark)

    # The southwest approach opens into the south forecourt. Red steps and
    # the central ramp lead to the entrance with the large Shiva to the east.
    road=box("Headland_Approach_Path",(-19,-54,.045),(7,49,.11),stone)
    road.rotation_euler.z=math.radians(-30)
    box("South_Entry_Court",(0,-20,.075),(46,24,.15),stone)
    upper=1.42
    for index in range(8):
        height=(index+1) * upper / 8
        for x,width in [(-13.7,17.8),(13.7,22.8)]:
            box("Koneswaram_Red_Stair",(x,-12.6+index*.54,height/2),
                (width,.55,height),red,.018)
    ramp=box("Koneswaram_Central_Ramp",(.1,-10.71,upper/2-.06),(4.35,4.70,.20),stone)
    ramp.rotation_euler.x=math.atan2(upper,4.45)
    box("Koneswaram_Upper_Plaza",(0,5,upper-.1),(47,27.4,.2),stone)

    # Broad rectangular, sheet-roofed main hall visible in aerial imagery.
    box("Koneswaram_Hall_West_Wall",(-20.0,7.2,upper+1.1),(.58,25,2.2),stucco,.045)
    for limit,edge in ((-5.3,3.25),(7.75,19.70)):
        box("Koneswaram_Hall_East_Wall",(19.0,(limit+edge)/2,upper+1.1),(.58,edge-limit,2.2),stucco,.045)
    for y in (3.24,7.76):
        create_pillar("Koneswaram_East_Entrance_Pillar",(19.28,y,upper),height=3.07,
                      radius=.25,mat=indigo,style="square")
        for z in (.24,1.01,2.72):
            box("Koneswaram_East_Gateway_Pillar_Band",(19.34,y,upper+z),(.61,.59,.12),gold,.018)
    for i,mat in enumerate((stucco,indigo,red,gold,green)):
        box("Koneswaram_East_Gateway_Painted_Lintel",(19.22,5.50,upper+2.96+.106*i),
            (.83,5.24-i*.115,.119),mat,.014)
    anchor("Koneswaram_East_Entrance_Anchor",(19.26,5.5,upper+1.75))
    anchor("Landing_Koneswaram_East_Entrance",(21.79,5.5,upper))
    box("Koneswaram_Hall_North_Wall",(-.5,19.6,upper+1.92),(39.5,.58,3.84),stucco,.041)
    for x in range(-19,20,4):
        for y in [-4.6,7.6,18.7]:
            if x == -7 and y == -4.6:
                continue  # Keep the gateway axis open.
            if -7.6 < x < 4.62 and y == 7.6:
                continue  # The painted paired sanctuary occupies this area.
            create_pillar("Koneswaram_Hall_Column",(x,y,upper),height=3.72,
                          radius=.21,mat=indigo,style="square")
    for y in [1.4,13.7]:
        cover=box("Koneswaram_Main_Sheet_Roof",(-.35,y,upper+3.95),(41.25,12.55,.24),silver)
        cover.rotation_euler.x=.049 if y<8 else -.049
    # Cover the narrow open joint visible between the two long roof pitches.
    box("Koneswaram_Ridge_Cap",(-.35,7.55,upper+4.386),(41.38,.51,.12),silver,.049)
    seams=Sculpture()
    seams.materials.extend([silver,indigo,red])
    for i in range(68):
        x=-20.75+.61*i
        seams.tube([(x,-4.79,upper+3.78),(x,7.55,upper+4.387),
                    (x,19.91,upper+3.78)],.033,0,7)
    for h in (3.41,3.53,3.76):
        seams.tube([(-21,-5.065,upper+h),(20.26,-5.065,upper+h)],.045,1 if h==3.53 else 2,9)
    seams.finish("Koneswaram_Roof_Standing_Seams-renderonly")
    box("Koneswaram_Roof_Fascia",(-.35,-4.91,upper+3.64),(41.4,.23,.33),red)
    for index,offset in enumerate([-19,-12,1,7,12,18]):
        box("Koneswaram_Painted_Facade_Panel",(offset,-4.9,upper+.69),
            (2.2,.15,1.34),indigo if index%2 else stucco,.035)
    gateway_tower(-6.8,-5.15,upper,stucco,indigo,green,red,gold)
    entrance_pavilion(-2.46,-5.02,upper,stucco,indigo,green,red,gold)

    # Golden seated Shiva landmark and his separate trident.
    shiva_plinth(15.4,-9.2,upper,blue_rock)
    shiva_landmark((15.4,-9.2,upper+1.12))
    shiva_companions((15.4,-9.68,upper+1.02))
    create_pillar("Shiva_Public_Trident_Shaft",(9.5,-8.8,upper+1.25),height=7.5,radius=.045,mat=gold)
    trident=Sculpture()
    prong=trident.material("Trident_Brass",(.59,.44,.19),.82)
    for side in [-1,1]:
        trident.tube([(0,0,0),(side*.29,0,.34),(side*.33,0,.76),(side*.27,0,.98)],.053,prong)
    trident.tube([(0,0,0),(0,0,1.15)],.045,prong)
    trident.finish("Shiva_Public_Trident_Head",(9.5,-8.8,upper+8.37))
    anchor("Shiva_Public_Monument_Anchor",(15.4,-10.6,upper+4.8))
    anchor("Landing_Shiva_Public_Monument",(15.4,-22.1,.15))

    sanctuary(upper,rock,gold,flame)
    secondary_circuit(upper,rock)
    nayanmar_gallery(upper,rock)
    vasantha_mandapam(upper,rock)
    # The separate Vinayagar bay precedes the bronze shrines in the recorded
    # sequence. Precise Vinayagar and Murugan coordinates remain provisional.
    altar_bay("Vinayagar",.43,18.01,upper,rock,gold)
    altar_bay("Murugan",10.7,15.9,upper,rock,gold)
    create_hanging_bell("Ghanta",(-6.8,-4.1,upper+2.82),mat_brass=gold,scale=.78)
    anchor("Shankari_Tradition_Anchor",(-10.9,10.4,upper+1.15))
    rear_court(upper, stone, stucco, red)

    # A visitor terrace follows the cleft, with the photographed display of
    # the standing prayer statue in its own screened enclosure.
    low=-1.15
    box("Ravana_Lower_Lookout",(29,-28,low-.13),(8.5,8.1,.26),stone,.045)
    box("Ravana_Ledge_Retaining_Masonry",(29.0,-28.0,low-2.45),(7.9,7.6,4.6),rock,.09)
    for i in range(8):
        z=(i+1) * -low/8
        box("Ravana_Ledge_Stair",(24.2-i*.43,-28.8,low+z/2),( .44,2.7,z),stone,.014)
    balustrade("Ravana_Lookout",[(24.8,-24),(33.1,-24),(33.1,-32),(24.8,-32)],low,stone,green)
    rail=material("Ravana_Screen_Brushed_Steel",(.51,.57,.565),.49,.56)
    ravana_enclosure(30.78,-27.18,low,rock,rail)
    ravana_landmark((30.99,-26.98,low+.16))
    ravana_veena((30.025,-27.77,low+.10))
    linga("Ravana_Ledge_Linga",(27.45,-27.1,low+.13),.60,rock)
    box("Ravana_Statue_Low_Pedestal",(31.03,-26.98,low+.135),(.57,.65,.054),rock,.039)
    anchor("Ravana_Prayer_Anchor",(30.74,-26.98,low+1.40))
    anchor("Landing_Ravana_Prayer",(28.05,-27.91,low))
    lookout(rock, stone)
    balustrade("East_Cliff_Guard",[(32,-22),(40,-14),(44,0),(38,19)],.04,stone,green)

    anchor("Spawn_Point",(-6.8,-25.2,.18))
    finish("lanka_shankari")


build_koneswaram()
