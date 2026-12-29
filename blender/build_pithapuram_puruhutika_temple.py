"""
Build Script for Pithapuram Puruhutika Temple
Shakti Peetha: Pithapuram / Peethikapuram, Andhra Pradesh (Left hand of Sati / Pada Gaya Kshetra)
Architecture: Coastal Andhra Raja Gopuram, Pada Gaya Sarovar (tank), Kukkuteswara complex, 4-armed Puruhutika
"""
import sys
import os
import math
import bpy
from mathutils import Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.append(SCRIPT_DIR)

from common_materials import (
    create_granite_stone, create_colorful_gopuram, create_gold_metal, create_brass_metal,
    create_flame_emission, create_skin, create_white_dhoti,
    create_water, create_white_marble, create_kumkum_red, create_flower_garland,
    create_sandstone
)
from common_geometry import (
    clear_scene, create_pillar, create_platform, create_garbhagriha,
    create_shikhara, create_deepam, create_hanging_bell,
    create_human_figure, create_mandapa, create_tree,
    create_nandi, export_glb
)
from pithapuram_subshrines import build_subshrines
from deity_detail import Sculpture


def export_temple_glb(filepath, apply_modifiers=True):
    """Export scene as GLB compatible with Blender 5.3."""
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        export_apply=apply_modifiers,
        export_yup=True,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
    )
    print(f"Exported: {filepath}")


def create_sub_shrine(name, location, size=(2.2, 2.2, 2.6), mat_stone=None, mat_deity=None, mat_gold=None):
    """Creates a sub-shrine joined into a single mesh object."""
    hw, hd = size[0] / 2, size[1] / 2
    h = size[2]

    # Plinth
    bpy.ops.mesh.primitive_cube_add(size=2, location=(location[0], location[1], location[2] + 0.15))
    plinth = bpy.context.active_object
    plinth.scale = (hw, hd, 0.15)
    bpy.ops.object.transform_apply(scale=True)
    if mat_stone: plinth.data.materials.append(mat_stone)

    # 4 Corner Pillars
    pillars = []
    p_radius = 0.08
    p_height = h - 0.7
    for sx in [-1, 1]:
        for sy in [-1, 1]:
            px = location[0] + sx * (hw - 0.2)
            py = location[1] + sy * (hd - 0.2)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=8, radius=p_radius, depth=p_height,
                location=(px, py, location[2] + 0.3 + p_height / 2)
            )
            p = bpy.context.active_object
            if mat_stone: p.data.materials.append(mat_stone)
            pillars.append(p)

    # Roof slab
    bpy.ops.mesh.primitive_cube_add(
        size=2,
        location=(location[0], location[1], location[2] + 0.3 + p_height + 0.08)
    )
    roof = bpy.context.active_object
    roof.scale = (hw + 0.1, hd + 0.1, 0.08)
    bpy.ops.object.transform_apply(scale=True)
    if mat_stone: roof.data.materials.append(mat_stone)

    # Dravidian stepped vimana tiers
    tiers = 3
    shikhara_objs = []
    for i in range(tiers):
        t = i / tiers
        tw = (hw * 0.8) * (1.0 - t * 0.45)
        th = 0.16
        tz = location[2] + 0.3 + p_height + 0.16 + i * th + th / 2
        bpy.ops.mesh.primitive_cube_add(size=2, location=(location[0], location[1], tz))
        tier = bpy.context.active_object
        tier.scale = (tw, tw, th / 2)
        bpy.ops.object.transform_apply(scale=True)
        if mat_stone: tier.data.materials.append(mat_stone)
        shikhara_objs.append(tier)

    # Kalasha
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.1,
        location=(location[0], location[1], location[2] + 0.3 + p_height + 0.16 + tiers * 0.16 + 0.1)
    )
    kalasha = bpy.context.active_object
    if mat_gold: kalasha.data.materials.append(mat_gold)

    # Deity Murti inside
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=0.2, depth=0.45,
        location=(location[0], location[1], location[2] + 0.3 + 0.25)
    )
    murti = bpy.context.active_object
    if mat_deity: murti.data.materials.append(mat_deity)

    # Join
    all_parts = [plinth] + pillars + [roof] + shikhara_objs + [kalasha, murti]
    bpy.ops.object.select_all(action='DESELECT')
    for part in all_parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = plinth
    bpy.ops.object.join()
    plinth.name = name
    return plinth


def reference_point(name, location):
    point = bpy.data.objects.new(name, None)
    point.location = location
    bpy.context.collection.objects.link(point)


def create_pada_gaya_gateway(x, y, stone, trim, gilding):
    """Use the photographed blue-grey five-bay tower and gold reliefs."""
    gate = "Pada_Gaya_Raja_Gopuram"

    def relief(px, py, z, scale, facing):
        for label, dx, dz, rx, rz, pitch in (
            ("Body", 0, .54, .23, .24, 0),
            ("Drapery", 0, .28, .17, .19, 0),
            ("Crown", 0, .92, .105, .11, 0),
            ("Head", 0, .78, .106, .12, 0),
            ("Leg", -.079, .114, .062, .12, -.05),
            ("Leg", .079, .114, .062, .12, .05),
            ("Arm", -.24, .61, .054, .175, -.52),
            ("Arm", .24, .61, .054, .175, .52),
        ):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8,
                location=(px + dx * scale, py, z + dz * scale))
            model = bpy.context.object
            model.name = f"{gate}_OrnamentDetail_{label}"
            model.scale = (rx * scale, .095 * scale, rz * scale)
            model.rotation_euler.y = pitch * facing
            model.data.materials.append(gilding)

    for side in (-1, 1):
        create_platform(f"{gate}_Jamb", (x + side * 2.36, y, 0), (2.08, 3.58, 3.2), stone)
        for end in (-1, 1):
            create_platform(f"{gate}_JambTrim", (x + side * 1.43, y + end * 1.84, 0),
                            (.28, .31, 3.2), trim)
            relief(x + side * 2.28, y + end * 1.84, 1.24, 1.24, end)
    create_platform(f"{gate}_Lintel", (x, y, 3.2), (7.24, 3.78, .47), trim)
    z = 3.67
    for level in range(5):
        ratio = 1.0 - .117 * level
        half_width, half_depth, gap = 3.4 * ratio, 1.80 * ratio, .42 * ratio
        tier_height = 1.35 - .11 * level
        for side in (-1, 1):
            create_platform(f"{gate}_Tier", (x + side * (half_width + gap) / 2, y, z),
                            (half_width - gap, 2 * half_depth, tier_height - .2), stone)
            for end in (-1, 1):
                front_y = y + end * half_depth
                for offset in (.9, 2.45):
                    relief(x + side * offset * ratio, front_y + end * .06, z + .10, .94 * ratio, end)
                create_platform(f"{gate}_BayFrame", (x + side * gap, front_y, z),
                                (.13, .15, tier_height - .18), trim)
        for edge, band in enumerate((.08, tier_height - .23, tier_height - .1)):
            create_platform(f"{gate}_Cornice", (x, y, z + band),
                            (2 * half_width + .16 + edge * .06, 2 * half_depth + .16, .1), trim)
        z += tier_height
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.80, depth=3.27, location=(x, y, z + .24))
    crown = bpy.context.object
    crown.name = f"{gate}_BarrelCrest"
    crown.rotation_euler.y = math.pi / 2
    crown.scale.x = .55
    crown.data.materials.append(stone)
    for idx in range(-2, 3):
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=.115, radius2=.034,
                                       depth=.38, location=(x + idx * .59, y, z + .83))
        bpy.context.object.name = f"{gate}_Kalasha"
        bpy.context.object.data.materials.append(gilding)
    reference_point("PadaGaya_Raja_Gopuram", (x, y, 4.2))
    reference_point("Landing_PadaGaya_Raja_Gopuram", (x, y + 4.0, 0))


def create_pada_gaya_tank(paving, stone, water, colors):
    """Lay out the sunken east tank and its raised Gayasura pavilion."""
    west, east, south, north = .5, 30.5, -21.0, 15.0
    pink, yellow, blue, green, red, cream, gold = colors
    for side, x1, x2, y1, y2 in (
        ("West", -38, west, -29, 30),
        ("East", east, 36, -29, 30),
        ("South", west, east, -29, south),
        ("North", west, east, north, 30),
    ):
        create_platform(f"Ground_{side}", ((x1 + x2) / 2, (y1 + y2) / 2, -.3),
                        (x2 - x1, y2 - y1, .3), paving)
    center_x, center_y = (west + east) / 2, (south + north) / 2
    width, length = east - west, north - south
    create_platform("Pada_Gaya_Basin", (center_x, center_y, -1.88), (width, length, .22), stone)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(center_x, center_y, -.79))
    surface = bpy.context.object
    surface.name = "Pada_Gaya_Water"
    surface.scale = (width / 2, length / 2, 1)
    bpy.ops.object.transform_apply(scale=True)
    surface.data.materials.append(water)
    for step in range(6):
        inset = step * .38
        top = -step * .21
        for side, coords, dimensions in (
            ("West", (west + inset + .19, center_y), (.38, length - 2 * inset)),
            ("East", (east - inset - .19, center_y), (.38, length - 2 * inset)),
            ("North", (center_x, north - inset - .19), (width - 2 * (inset + .38), .38)),
            ("South", (center_x, south + inset + .19), (width - 2 * (inset + .38), .38)),
        ):
            create_platform(f"Pada_Gaya_{side}_Ghat_{step}", (*coords, -1.66),
                            (*dimensions, top + 1.66), paving if step == 0 else stone)

    # The aerial shows this pavilion near the temple-side bank. The sculpture
    # reads along its long side from the ghat, above the blue moulded pedestal.
    x, y = 4.25, 8.0
    for name, z, sx, sy, h, material in (
        ("Support", -1.66, 2.8, 5.6, 2.18, blue),
        ("LowerCornice", -.4, 2.97, 5.77, .14, blue),
        ("UpperCornice", .31, 3.14, 5.95, .22, blue),
        ("SculpturePlinth", .53, 2.98, 5.8, .17, red),
        ("Ceiling", 2.87, 3.11, 6.03, .14, cream),
        ("Fascia", 3.01, 3.28, 6.2, .22, yellow),
        ("Eave", 3.23, 3.43, 6.34, .10, green),
        ("Roof", 3.33, 3.05, 5.97, .20, red),
    ):
        create_platform(f"Gayasura_{name}", (x, y, z), (sx, sy, h), material)
    for column_x in (-1.27, 1.27):
        for column_y in (-2.63, 2.63):
            for name, z, w, h, material in (
                ("Foot", .70, .47, .16, cream), ("Socle", .86, .35, .27, pink),
                ("Shaft", 1.13, .24, 1.30, blue), ("Band", 2.43, .33, .13, green),
                ("Capital", 2.56, .44, .31, pink),
            ):
                create_platform(f"Gayasura_Column_{name}", (x + column_x, y + column_y, z),
                                (w, w, h), material)
            for stripe in range(3):
                create_platform("Gayasura_Column_GiltFillet",
                                (x + column_x - .123, y + column_y + (stripe - 1) * .052, 1.21),
                                (.016, .018, 1.13), yellow)

    def oval(name, offset, scale, material, pitch=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12,
                                            location=(x + offset[0], y + offset[1], offset[2]))
        obj = bpy.context.object
        obj.name = f"Gayasura_OrnamentDetail_{name}"
        obj.scale = scale
        obj.rotation_euler.x = pitch
        obj.data.materials.append(material)
        for face in obj.data.polygons:
            face.use_smooth = True

    oval("Torso", (0, .82, 1.02), (.49, 1.17, .32), gold)
    oval("YellowDrapery", (0, -1.16, .98), (.46, 1.43, .27), yellow)
    oval("GreenSash", (0, -.06, 1.04), (.49, .34, .26), green, .23)
    for fold in range(7):
        oval("HemFold", (0, -.46 - fold * .27, .995), (.453 - fold * .008, .086, .27), gold, -.22)
    oval("Hair", (0, 1.97, .96), (.45, .49, .22), stone)
    oval("Face", (-.09, 1.98, 1.18), (.37, .40, .29), gold, -.14)
    oval("Crown", (0, 2.27, 1.07), (.41, .19, .25), yellow, -.35)
    oval("Nose", (-.21, 1.95, 1.41), (.085, .074, .068), gold)
    oval("Moustache", (-.16, 1.80, 1.37), (.22, .055, .028), stone, -.15)
    oval("ChestNecklace", (-.23, 1.26, 1.21), (.30, .063, .08), yellow, -.21)
    oval("CrownJewel", (-.287, 2.28, 1.21), (.065, .089, .045), green)
    for side in (-1, 1):
        oval("Eye", (-.10 + side * .16, 2.04, 1.397), (.067, .033, .02), cream)
        oval("Pupil", (-.10 + side * .16, 2.035, 1.412), (.026, .023, .013), stone)
        oval("Earring", (side * .36, 1.95, 1.09), (.085, .086, .105), yellow)
        oval("Arm", (side * .49, .68, .96), (.125, .78, .14), gold)
        oval("Armlet", (side * .49, 1.15, .97), (.135, .082, .153), yellow)
        oval("ArmletJewel", (side * .594, 1.15, 1.02), (.052, .055, .041), green)
        oval("Bangle", (side * .49, .12, .96), (.137, .08, .15), yellow)
        oval("Hand", (side * .46, -.08, .94), (.12, .26, .108), gold)
        oval("Foot", (side * .19, -2.5, .93), (.145, .21, .17), gold)
    for offset_y, material in ((1.62, blue), (.28, gold), (-1.86, cream)):
        oval("AttendantDrapery", (.77, offset_y, 1.30), (.13, .17, .36), yellow)
        oval("AttendantTorso", (.77, offset_y, 1.77), (.14, .185, .28), material)
        oval("AttendantSash", (.655, offset_y, 1.70), (.058, .15, .17), green)
        oval("AttendantFace", (.73, offset_y, 2.11), (.11, .104, .138), material)
        oval("AttendantCrown", (.76, offset_y, 2.24), (.113, .106, .15), yellow)
        for side in (-1, 1):
            oval("AttendantForearm", (.72, offset_y + side * .22, 1.86), (.08, .066, .19), material)
            oval("AttendantBangle", (.71, offset_y + side * .23, 1.94), (.083, .077, .033), yellow)
    for yaw in (-1, 1):
        oval("BrahmaSideHead", (.78, .28 + yaw * .14, 2.11), (.10, .095, .128), gold)
    # The ghat photograph has a broad dark plaque flanked by two much
    # smaller plates, just under the lip of the pedestal. Leave text blank.
    for offset,width,z,height in ((.45,1.00,-.285,.595),(1.27,.33,.041,.202),(-.34,.33,.041,.202)):
        create_platform("Gayasura_InscribedPlaqueStone", (x - 1.418,y+offset,z),
                        (.05,width,height),stone)
    detail=Sculpture()
    detail.materials.extend([pink,yellow,blue,green,red,cream,gold,stone])
    def strip(points,r,m):
        detail.tube(points,r,m,8)
    def bead(a,b,z,r,m):
        detail.ellipsoid((a,b,z),(r,r,r),m,12,7)
    # Visible hand resting on the yellow cloth, with red fingertips.
    for i in range(5):
        z=.855+.055*i
        end=-.637+.046*abs(i-2)
        strip([(-.521,-.113,z),(-.538,-.31,z+.008),(-.495,end,z-.008)],.029,6)
        bead(-.496,end,z-.008,.031,4)
        bead(-.533,-.328,z,.032,3)
    # Three rear figures. Their faces and dress are schematic. The
    # photograph resolves a long trident on the viewer's right.
    for offset in (1.62,.28,-1.86):
        for side in (-1,1):
            bead(.628,offset+side*.042,2.132,.012,7)
            bead(.711,offset+side*.113,2.084,.026,1)
            strip([(.77,offset+side*.125,1.883),(.72,offset+side*.211,1.719),
                   (.65,offset+side*.241,2.048)],.036,6)
            bead(.65,offset+side*.241,2.048,.048,6)
        for k in range(3):
            r=.126-.027*k
            detail.ellipsoid((.761,offset,2.282+.054*k),(r,r,.043),6,15,8)
        for k in range(2):
            strip([(.616,offset+.146*math.cos(i*math.pi/16),
                    1.896-(.116+.049*k)*math.sin(i*math.pi/16)) for i in range(17)],.012,1)
    strip([(.619,-1.61,1.302),(.619,-1.61,2.611)],.013,6)
    for side in (-1,1):
        strip([(.619,-1.61,2.385),(.619,-1.61+side*.104,2.456),
               (.619,-1.61+side*.086,2.566)],.013,6)
    # Pink scallop band and painted foliage on both west-facing pillars.
    for j in range(13):
        cy=(j-6)*.448
        strip([(-1.65,cy+.218*math.cos(i*math.pi/20),
                3.223-.144*math.sin(i*math.pi/20)) for i in range(21)],.029,0)
        bead(-1.655,cy,3.162,.046,6)
    for cy in (-2.63,2.63):
        for j in range(5):
            for side in (-1,1):
                strip([(-1.408,cy+side*.091*math.sin(math.pi*i/12),
                        1.154+.243*j+.019*i) for i in range(13)],.011,3)
            bead(-1.423,cy,1.256+.243*j,.025,1)
        for j in range(8):
            a=math.tau*j/8
            bead(-1.501,cy+.116*math.cos(a),2.718+.116*math.sin(a),.054,1)
        bead(-1.508,cy,2.718,.074,4)
    detail.finish("Gayasura_Pavilion_OrnamentDetail",(x,y,0))
    reference_point("PadaGaya_Ghat", (1.8, -.1, -.3))
    reference_point("Landing_PadaGaya_Ghat", (-1.0, -.1, 0))
    reference_point("Gayasura_Pavilion", (x, y, 1.24))
    reference_point("Landing_Gayasura_Pavilion", (-.7, y, 0))


def create_puruhutika_deity(name, location, stone, gold, red):
    """Build the documented four attributes and a photographed alankaram study."""
    silver = create_colorful_gopuram("Puruhutika_Silverwork", (.69, .68, .62, 1))
    silk = create_colorful_gopuram("Puruhutika_VioletSilk", (.22, .07, .32, 1))
    jasmine = create_colorful_gopuram("Puruhutika_Jasmine", (.82, .78, .57, 1))
    pink = create_colorful_gopuram("Puruhutika_LotusPink", (.71, .25, .42, 1))
    x, y, z = location
    parts = []

    def oval(label, px, py, pz, sx, sy, sz, material, tilt=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12,
                                            location=(x + px, y + py, z + pz))
        part = bpy.context.object
        part.name = label
        part.scale = (sx, sy, sz)
        part.rotation_euler.y = tilt
        part.data.materials.append(material)
        for polygon in part.data.polygons:
            polygon.use_smooth = True
        parts.append(part)
        return part

    def limb(label, start, end, width, material):
        direction = Vector(end) - Vector(start)
        center = (Vector(start) + Vector(end)) / 2
        part = oval(label, *center, width, width * .86, direction.length / 2 + width * .25, material)
        part.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()

    def bead_arc(label, center, rx, rz, material, radius, count, start, end):
        cx, cy, cz = center
        for i in range(count):
            angle = start + (end - start) * i / (count - 1)
            oval(label, cx + rx * math.cos(angle), cy, cz + rz * math.sin(angle),
                 radius, radius * .73, radius, material)

    base = create_platform("Puruhutika_Plinth", (x, y, z), (.99, .68, .13), stone)
    parts.append(base)
    oval("CrossedKnees", 0, -.016, .36, .48, .29, .21, silk)
    oval("Waist", 0, 0, .59, .24, .17, .22, silk)
    oval("Shoulders", 0, .008, .85, .27, .169, .22, stone)
    oval("SilkBodice", 0, -.082, .76, .237, .118, .24, red)
    from deity_detail import Sculpture, palette
    from south_alankara import pleats, portrait, crown, necklace, mala, strand, fabric
    figure = Sculpture()
    p = palette(figure)
    violet = figure.material('Puruhutika_VioletBrocade',(.21,.044,.291),.17,.49)
    rose = figure.material('Puruhutika_Rose',(.78,.145,.31),0,.64)
    pearl = figure.material('Puruhutika_Pearl',(.81,.76,.61),.33,.31)
    pleats(figure,.501,.314,.099,.602,violet,p['gold'],rose)
    oval("Hair",0,.02,1.145,.155,.123,.183,stone)
    portrait(figure,p,1.13,-.062,.132,.148,.114,'puru')
    crown(figure,p,1.222,.15,.24,p['silver'])
    for i in range(4):
        necklace(figure,p,.17+i*.021,.992,.893-.092*i,-.217-.022*i,pearl if i%2 else p['gold'])
    for side in (-1,1):
        def shawl(u,v):
            return (side*(.439+.137*v+.043*u),-.034-.028*math.cos(v*17)+.1*(1-u),
                    1.469-.913*u-.05*v+.026*math.cos(12*v)*u)
        fabric(figure,36,28,shawl,lambda i,j: p['gold'] if j in (2,4,31,33,35) or i%7==0
               else violet if j>30 else rose)
        for i in range(2):
            strand(figure,lambda t:(side*(.062+.35*t),.015,
                   1.458-.105*i-.155*math.sin(t*math.pi*.82)),.017,37,[pearl],3)
    mala(figure,.264,1.078,.515,-.309,.044,[p['white'],pearl],11)
    mala(figure,.365,1.146,.412,-.381,.048,[rose,p['red'],p['white'],p['white']],76)
    for k in range(4):
        mala(figure,.433,.507+.038*k,.171+.063*k,-.417+.015*k,.043,
             [p['yellow'] if k==3 else p['white']],k+8)
    for band in range(3):
        rx=.525+.018*band
        rz=.697+.018*band
        rim=[(rx*math.cos(math.pi*i/80),.205,.83+rz*math.sin(math.pi*i/80)) for i in range(81)]
        figure.tube([(rx,.205,.156)]+rim+[(-rx,.205,.156)],.018,p['gold'],10)
        if band==1:
            for x1,y1,z1 in rim[::4]:
                figure.rosette((x1,y1-.023,z1),.042,p['gold'],None,7)
    parts.append(figure.finish('Puruhutika_Festival_Alankara',location))

    # The image faces south. Its right side is at negative X in the front view.
    for side in (-1, 1):
        shoulder = (side * .195, .014, .88)
        for upper in (False, True):
            elbow = (side * (.38 if upper else .30), .006 if upper else -.116, .80 if upper else .66)
            hand = (side * (.43 if upper else .31), -.055 if upper else -.245, 1.03 if upper else .59)
            limb("UpperArm", shoulder, elbow, .065, stone)
            limb("Forearm", elbow, hand, .054, stone)
            oval("Hand", *hand, .055, .044, .075, stone, side * .13)
            oval("Bangle", hand[0], hand[1] + .02, hand[2] - .052, .069, .060, .018, silver)

    oval("BeejaPouch", -.32, -.278, .62, .064, .051, .079, gold)
    oval("BeejaPouchTie", -.32, -.278, .682, .025, .025, .024, gold)
    limb("ParashuHandle", (-.43, -.067, .98), (-.443, -.066, 1.23), .014, gold)
    oval("ParashuBlade", -.49, -.066, 1.18, .076, .018, .048, silver, -.26)
    limb("KamalaStem", (.43, -.067, 1.0), (.45, -.067, 1.195), .011, gold)
    bead_arc("KamalaPetals", (.45, -.089, 1.193), .066, .042, pink, .025, 9, 0, math.pi)
    oval("KamalaCenter", .45, -.109, 1.203, .024, .015, .026, gold)
    oval("MadhuPatraBase", .32, -.268, .636, .071, .049, .020, gold)
    oval("MadhuPatraDish", .32, -.268, .652, .078, .056, .015, silver)

    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    base.name = name
    return base


def build_pithapuram_puruhutika():
    clear_scene()

    # Materials
    mat_granite = create_granite_stone("Andhra_Granite", color=(0.26, 0.24, 0.22, 1.0), roughness=0.85)
    mat_gold = create_gold_metal("Temple_Gold")
    mat_brass = create_brass_metal("Temple_Brass")
    mat_flame = create_flame_emission("Deepam_Flame")
    mat_skin = create_skin("Priest_Skin")
    mat_dhoti = create_white_dhoti("Priest_Dhoti")
    mat_water = create_water("Pada_Gaya_Water", color=(.035, .078, .056, .85))
    mat_silk = create_kumkum_red("Puruhutika_Silk")

    # 2. Raised Dravidian Jagati Plinth
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 4.0, 0.3))
    plinth = bpy.context.active_object
    plinth.scale = (4.2, 4.2, 0.3)
    plinth.name = "Pithapuram_Jagati"
    bpy.ops.object.transform_apply(scale=True)
    if mat_granite: plinth.data.materials.append(mat_granite)

    # 3. Garbhagriha
    gb_parts = create_garbhagriha(
        name="Garbhagriha_Structure",
        location=(0, 4.0, 0.6),
        width=4.6, depth=4.6,
        wall_height=4.0, wall_thickness=0.45,
        mat=mat_granite,
        door_width=1.6, door_height=2.6
    )
    bpy.ops.object.select_all(action='DESELECT')
    for p in gb_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = gb_parts[0]
    bpy.ops.object.join()
    garbhagriha = bpy.context.active_object
    garbhagriha.name = "Garbhagriha"

    # Dravidian Vimana atop Garbhagriha
    shikhara_objs = create_shikhara(
        name="Pithapuram_Vimana",
        location=(0, 4.0, 4.6),
        base_width=4.4, height=7.8,
        tiers=5, mat=mat_granite, style="dravidian"
    )
    for so in shikhara_objs:
        if "Kalasha" in so.name:
            so.data.materials.clear()
            so.data.materials.append(mat_gold)

    # 4. Deity: Deity_Puruhutika (4-armed Goddess)
    deity = create_puruhutika_deity(
        name="Deity_Puruhutika",
        location=(0, 4.8, 0.62),
        stone=create_granite_stone("Puruhutika_DarkStone", color=(.042, .036, .034, 1.0)),
        gold=mat_gold,
        red=mat_silk
    )

    # 5. Mandapa: Pillared Hall with carved granite columns
    mandapa_parts = create_mandapa(
        name="Mandapa_Part",
        location=(0, -1.0, 0.0),
        width=8.0, depth=6.0, height=3.6,
        pillar_count_x=4, pillar_count_y=3,
        mat_stone=mat_granite, mat_floor=mat_granite,
        pillar_style="square"
    )
    bpy.ops.object.select_all(action='DESELECT')
    for p in mandapa_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = mandapa_parts[0]
    bpy.ops.object.join()
    mandapa = bpy.context.active_object
    mandapa.name = "Mandapa"

    # 6. Ghanta (Hanging Brass Bell in Mandapa corridor)
    ghanta = create_hanging_bell(
        name="Ghanta",
        location=(0, -1.0, 2.7),
        mat_brass=mat_brass, scale=1.1
    )

    # 7. Deepam_1 and Deepam_2
    deepam_1 = create_deepam(
        name="Deepam_1",
        location=(-1.1, 1.8, 0.6),
        mat_brass=mat_brass, mat_flame=mat_flame
    )
    deepam_2 = create_deepam(
        name="Deepam_2",
        location=(1.1, 1.8, 0.6),
        mat_brass=mat_brass, mat_flame=mat_flame
    )

    # 8. Priest
    priest = create_human_figure(
        name="Priest",
        location=(1.3, 2.5, 0.6),
        height=1.7,
        mat_skin=mat_skin, mat_cloth=mat_dhoti
    )

    # Puruhutika occupies the northeast of the shrine group and opens south.
    bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        if obj.parent is None:
            obj.location += Vector((-6, 7, 0))
    reference_point("Landing_Puruhutika", (-6, 8.15, .60))
    reference_point("Sanctum_Lamp_Position", (-6, 10.14, 2.43))

    # Kukkuteswara occupies its own sanctuary west of the tank. The approach
    # runs eastward from the shrine to the Nandi mandapa.
    shiva = Vector((-21, -6, 0))
    parts = create_garbhagriha(
        "Kukkuteswara_Garbhagriha", width=6.2, depth=6,
        wall_height=4, mat=mat_granite, door_width=2, door_height=2.7,
    )
    turn = Matrix.Translation(shiva) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
    bpy.context.view_layer.update()
    for part in parts:
        part.matrix_world = turn @ part.matrix_world
    create_platform("Kukkuteswara_Roof", (-21, -6, 4),
                    size=(6.4, 6.5, .25), mat=mat_granite)
    create_shikhara("Kukkuteswara_Vimana", (-21, -6, 4.25),
                    base_width=5.8, height=6.2, tiers=5,
                    mat=mat_granite, mat_gold=mat_gold, style="dravidian")
    create_mandapa("Kukkuteswara_Mandapa", (-14.5, -6, 0), width=7, depth=6,
                   height=3.8, mat_stone=mat_granite, mat_floor=mat_granite)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.8, depth=.32, location=(-21, -6, .16))
    pedestal = bpy.context.active_object
    pedestal.name = "Kukkuteswara_Pedestal"
    pedestal.data.materials.append(mat_granite)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=(-21, -6, .68))
    lingam = bpy.context.active_object
    lingam.name = "Kukkuteswara_Lingam_Study"
    lingam.scale = (.32, .32, .51)
    lingam.data.materials.append(mat_granite)
    nandi = create_nandi("Kukkuteswara_Nandi", (0, 0, 0), scale=1.3, mat=mat_granite)
    nandi.rotation_euler.z = math.pi / 2
    nandi.location = (-11.8, -6, .1)

    reference_point("Kukkuteswara_Ekasila_Nandi", (-11.8, -6, 1.02))
    reference_point("Landing_Kukkuteswara_Ekasila_Nandi", (-9.55, -6, 0))
    reference_point("Landing_Kukkuteswara", (-17.1, -6, .11))
    build_subshrines(mat_granite, mat_gold)

    # The visitor photograph shows pink paving and a blue, red and buff pavilion.
    pink = create_colorful_gopuram("Pada_Gaya_Pink", color=(.52, .28, .30, 1))
    yellow = create_colorful_gopuram("Pada_Gaya_Yellow", color=(.81, .63, .16, 1))
    blue = create_colorful_gopuram("Pada_Gaya_Blue", color=(.16, .36, .53, 1))
    green = create_colorful_gopuram("Pada_Gaya_Green", color=(.18, .37, .28, 1))
    cream = create_colorful_gopuram("Pada_Gaya_Cream", color=(.73, .57, .43, 1))
    gold_paint = create_colorful_gopuram("Pada_Gaya_Gold_Paint", color=(.82, .53, .23, 1))
    ghat_paving = create_granite_stone("Pada_Gaya_Pink_Paving", color=(.24, .12, .11, 1))
    create_pada_gaya_tank(ghat_paving, mat_granite, mat_water, (
        pink, yellow, blue, green, mat_silk, cream, gold_paint,
    ))

    gate_stone = create_granite_stone("Pada_Gaya_Tower_Blue_Grey", color=(.074, .132, .147, 1))
    gate_trim = create_granite_stone("Pada_Gaya_Tower_Trim", color=(.17, .232, .22, 1))
    create_pada_gaya_gateway(-6, 19.5, gate_stone, gate_trim, gold_paint)

    bark = create_colorful_gopuram("Pada_Gaya_Tree_Bark", (.112, .068, .038, 1))
    leaf = create_colorful_gopuram("Pada_Gaya_Tree_Leaves", (.07, .141, .052, 1))
    for index, (tx, ty, height) in enumerate(((-14, 16.3, 8.3), (-17.3, 15.4, 6.6), (25, 17, 6.2))):
        create_tree(f"Pada_Gaya_Courtyard_Tree_{index}", (tx, ty, 0),
                    height=height, mat_trunk=bark, mat_leaves=leaf)

    # 12. Prakara Wall with Gateway Opening
    for side, x1, x2, y1, y2 in (
        ("NorthWest", -34, -8.1, 19.225, 19.775),
        ("NorthEast", -3.9, 32, 19.225, 19.775),
        ("WestSouth", -34.275, -33.725, -24.5, -2.0),
        ("WestNorth", -34.275, -33.725, 2.0, 19.5),
        ("East", 31.725, 32.275, -24.5, 19.5),
        ("South", -34, 32, -24.775, -24.225),
    ):
        create_platform(f"Pithapuram_Prakara_{side}",
                        ((x1 + x2) / 2, (y1 + y2) / 2, 0),
                        (x2 - x1, y2 - y1, 3.4), mat_granite)

    # 13. Spawn_Point on the interior festival approach
    spawn = bpy.data.objects.new("Spawn_Point", None)
    spawn.location = (-6, -3.5, 0.0)
    bpy.context.collection.objects.link(spawn)

    # Export GLB
    output_path = os.path.join(os.path.dirname(SCRIPT_DIR), "godot", "assets", "models", "pithapuram_puruhutika_kshetra_full.glb")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if not globals().get('DEFER_GLB_EXPORT',False):
        export_temple_glb(output_path)
    print("Pithapuram Puruhutika build complete!")


if __name__ == "__main__":
    build_pithapuram_puruhutika()
