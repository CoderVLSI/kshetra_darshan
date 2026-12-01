"""Draksharamam precinct modeled from satellite imagery and Rama Rao's survey."""

import math

import bpy
from mathutils import Matrix, Vector

from common_geometry import clear_scene, create_gopuram, create_mandapa, create_nandi, create_pillar, create_tree
from common_materials import create_gold_metal, create_granite_stone, create_green_foliage, create_tree_bark, create_white_marble
from deity_detail import Sculpture, garland, palette
from present_day_sites import anchor, box, cylinder, finish, linga, material, sphere


def rotate_new_objects(previous, transform):
    bpy.context.view_layer.update()
    for obj in set(bpy.context.scene.objects) - previous:
        if obj.parent is None:
            obj.matrix_world = transform @ obj.matrix_world


def build_gates(stone, white, gold, lawn):
    box("Ground_Outer_Prakara", (0, 0, -.23), (168, 157, .36), lawn)
    for side, x, y, rotation, span in [
        ("West", -69, 0, math.pi / 2, 130), ("East", 69, 0, math.pi / 2, 130),
        ("North", 0, 65, 0, 138), ("South", 0, -65, 0, 138),
    ]:
        previous = set(bpy.context.scene.objects)
        gap = 5.6
        for sign in [-1, 1]:
            section = (span - gap) / 2
            box("Outer_Prakara_" + side, (sign * (gap / 2 + section / 2), 0, 1.8),
                (section, .95, 3.6), stone, .04)
        height = {"West": 13, "East": 8.8, "North": 7, "South": 6.4}[side]
        create_gopuram("Outer_Gopuram_" + side, base_width=8.4, base_depth=5.1,
                       height=height, tiers=5 if side == "West" else 3, mat=white, mat_gold=gold)
        rotate_new_objects(previous, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rotation, 4, 'Z'))

    for x in [-57, 57]:
        for y in [-4.7, 4.7]:
            create_mandapa("Outer_Gate_Verandah", (x, y, 0), width=9.2, depth=5.2,
                           height=3.4, pillar_count_x=3, pillar_count_y=3,
                           mat_stone=stone, mat_floor=stone)
    create_mandapa("Northwest_Pillared_Mandapa", (-38, 30, 0), width=13, depth=26,
                   height=3.5, pillar_count_x=6, pillar_count_y=13, mat_stone=stone, mat_floor=stone)


def build_inner_enclosure(stone, paving):
    box("Inner_Court_Paving", (0, 0, -.085), (56.2, 39.2, .17), paving)
    for name, x, y, length, rotate, has_gate in [
        ("North", 0, 19.5, 56, 0, False), ("South", 0, -19.5, 56, 0, True),
        ("East", 28, 0, 39, math.pi / 2, True), ("West", -28, 0, 39, math.pi / 2, False),
    ]:
        previous = set(bpy.context.scene.objects)
        inward = 1 if name in ("South", "East") else -1
        for floor in [0, 3.35]:
            gate = 4.8 if has_gate and floor == 0 else 0
            segments = [(0, length)] if not gate else [
                (sign * (length + gate) / 4, (length - gate) / 2) for sign in [-1, 1]
            ]
            for middle, width in segments:
                box(name + "_Prakara_Wall", (middle, 0, floor + 1.66), (width, .7, 3.32), stone)
            box(name + "_Gallery_Cornice", (0, inward * 2.25, floor + 3.23),
                (length, 5.2, .27), stone, .025)
            for index in range(math.floor(length / 3.4) + 1):
                along = -length / 2 + 1.35 + index * 3.35
                if abs(along) > length / 2 - .35 or gate and abs(along) < gate / 2 + .33:
                    continue
                create_pillar(name + "_Gallery_Column", (along, inward * 4.15, floor), height=3.12,
                              radius=.25, mat=stone, style="octagonal")
        rotate_new_objects(previous, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rotate, 4, 'Z'))


def moulded_vimana(name, x, y, z, width, height, stone, finial):
    """Two talas with a rounded square crown above the upper cornice."""
    for label, base, size, rise in [
        ("Plinth", .00, 1.00, .10), ("LowerTala", .10, .91, .24),
        ("LowerKapota", .34, 1.03, .08), ("UpperTala", .42, .74, .18),
        ("UpperKapota", .60, .82, .08),
    ]:
        box(f"{name}_{label}", (x, y, z + (base + rise / 2) * height),
            (size * width, size * width, height * rise), stone, .013 * width)
    for yaw in range(4):
        previous = set(bpy.context.scene.objects)
        for base, face, offsets, spacing in [
            (.105, .456, [-3, -2, -1, 0, 1, 2, 3], .122),
            (.425, .371, [-1, 1], .172),
        ]:
            for slot in offsets:
                u = slot * spacing * width
                box(f"{name}_Kosta", (u, -face * width, (base + .072) * height),
                    (.088 * width, .039 * width, .14 * height), stone, .006 * width)
                sphere(f"{name}_KostaHood", (u, -(face + .011) * width, (base + .148) * height),
                       (.048 * width, .032 * width, .031 * height), stone, 16)
        rotate_new_objects(previous, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi * yaw / 2, 4, 'Z'))
    rings = [(0, .405), (.048, .348), (.110, .281), (.175, .194), (.218, .103), (.232, .041)]
    segments = 32
    points = []
    for rise, spread in rings:
        for idx in range(segments):
            ang = math.tau * idx / segments
            c, s = math.cos(ang), math.sin(ang)
            points.append((x + spread * width * math.copysign(abs(c) ** .65, c),
                           y + spread * width * math.copysign(abs(s) ** .65, s),
                           z + (.68 + rise) * height))
    faces = [(r * segments + i, r * segments + (i + 1) % segments,
              (r + 1) * segments + (i + 1) % segments, (r + 1) * segments + i)
             for r in range(len(rings) - 1) for i in range(segments)]
    faces.append(tuple(range((len(rings) - 1) * segments, len(points))))
    mesh = bpy.data.meshes.new(f"{name}_RoundedCrown")
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(stone)
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    cylinder(f"{name}_Kalasha_Stem", (x, y, z + height * .955), width * .033, height * .11, finial)
    sphere(f"{name}_Kalasha_Bowl", (x, y, z + height * .991),
           (width * .049, width * .049, height * .055), finial, 20)


def build_linga_shrine(stone, white, gold):
    # The main entrance faces east. Build the two stairs along its north and
    # south sides to leave the ground and upper darshan spaces connected.
    for width, depth, z in [(21, 14.5, .15), (20.2, 13.8, .43)]:
        box("Bhimeswara_Adhisthana", (-5, 0, z), (width, depth, .25), stone, .03)
    for y in [-6.75, 6.75]:
        box("Bhimeswara_Side_Wall", (-5.2, y, 3.55), (19.5, .65, 6.8), stone, .045)
    box("Bhimeswara_West_Wall", (-14.85, 0, 3.55), (.68, 14, 6.8), stone, .045)
    for y in [-4.4, 4.4]:
        box("Bhimeswara_East_Front_Wall", (4.7, y, 3.55), (.62, 4.75, 6.8), stone, .045)
    for z in [3.42, 6.84]:
        box("Bhimeswara_Door_Lintel", (4.72, 0, z), (.73, 4.3, .45), stone)
    for y in [-3.85, 3.85]:
        box("Bhimeswara_Upper_Floor_Side", (-5, y, 3.36), (19.3, 5.8, .24), stone)
    for x in [-12, 1]:
        box("Bhimeswara_Upper_Floor_Axial", (x, 0, 3.36), (6.6, 2.7, .24), stone)
    box("Bhimeswara_Upper_East_Porch", (8.1, 0, 3.35), (7.1, 14, .25), stone, .04)
    for y in [-5.2, -2.65, 2.65, 5.2]:
        for x in [6.7, 10.4]:
            create_pillar("Bhimeswara_Upper_Porch_Column", (x, y, 3.48),
                          height=3.22, radius=.28, mat=stone, style="octagonal")
    for y in [-6.9, 6.9]:
        for k in range(21):
            rise = (k + 1) * 3.48 / 21
            box("Bhimeswara_Upper_Stair_Tread", (18.0 - (k + .5) * .34, y, rise / 2),
                (.35, 2.85, rise), stone, .01)
        box("Bhimeswara_Stair_Landing", (10.55, y, 3.355), (1.05, 2.85, .25), stone)
    for i in range(3):
        rise = .16 * (i + 1)
        box("Bhimeswara_Lower_Door_Step", (5.55 - i * .35, 0, rise / 2),
            (.37, 3.6, rise), stone)
    for y in [-1.07,1.07]:
        box("Linga_Upper_Opening_Balustrade", (-5.5,y,3.84), (6.15,.15,.72), stone)
    box("Bhimeswara_Roof", (-2, 0, 6.94), (27, 15, .38), stone, .055)
    for y in [-6.6, 6.6]:
        for x in range(-14, 6, 2):
            box("Bhimeswara_Upper_Stone_Pilaster", (x, y, 5.3), (.38, .9, 3.05), stone, .035)
    moulded_vimana("Bhimeswara_Whitewashed_Vimana", -7.1, 0, 7.12, 8.4, 3.75, white, gold)
    # A single tall pale shaft passes through the upper-floor opening.
    linga("Bhimeswara_Linga", (-5.65, 0, .52), 3.75, white)
    anchor("Bhimeswara_Upper_Darshan", (-4.5, 0, 4.25))
    build_lower_east_porch(stone)


def build_lower_east_porch(stone):
    """Two documented subsidiary lingas beside the east doorway, on opposite sides."""
    for name, y in [("North_Porch_Linga", 5.45), ("South_Porch_Sahasralinga", -5.45)]:
        box(f"{name}_Niche_Sill", (5.25, y, .31), (.54, 1.42, .16), stone, .018)
        for side in [-1, 1]:
            box(f"{name}_Niche_Jamb", (5.16, y + side * .66, 1.04), (.27, .13, 1.38), stone, .022)
        box(f"{name}_Niche_Hood", (5.22, y, 1.76), (.42, 1.46, .26), stone, .026)
        anchor(f"{name}_View", (5.42, y, .91))
        anchor(f"{name}_Landing", (7.03, y, .02))
    linga("North_Porch_Linga_Shaft", (5.42, 5.45, .4), .91, stone)
    linga("South_Porch_Sahasralinga_Shaft", (5.42, -5.45, .4), .83, stone)
    study = Sculpture()
    basalt = study.material("Sahasralinga_Relief_Stone", (.234, .199, .152), 0, .81)
    for row in range(7):
        for index in range(20):
            angle = math.tau * index / 20
            x, y, z = .174 * math.cos(angle), .174 * math.sin(angle), .19 + row * .065
            study.ellipsoid((x, y, z), (.015, .015, .022), basalt, 10, 7)
    study.finish("Sahasralinga_Miniature_Forms_OrnamentDetail", (5.42, -5.45, .4))


def shrine_bay(name, xyz, yaw, stone, wide=2.65):
    """Build a shrine on the inner gallery wall, open toward the courtyard."""
    previous = set(bpy.context.scene.objects)
    for x in [-wide / 2, wide / 2]:
        box(name + "_Door_Jamb", (x, -.8, 1.22), (.22, .53, 2.44), stone, .03)
    box(name + "_Lintel", (0, -.8, 2.51), (wide + .22, .55, .36), stone, .025)
    box(name + "_Pedestal", (0, .4, .24), (wide * .72, .83, .48), stone, .05)
    anchor(name + "_Anchor", (0, .18, .42))
    transform = Matrix.Translation(xyz) @ Matrix.Rotation(yaw, 4, 'Z')
    rotate_new_objects(previous, transform)


def manikyamba_study(position):
    """Model Rama Rao's attributes and the photographed darshan adornment."""
    study = Sculpture()
    colors = palette(study)
    dark, gold, silver = colors["black"], colors["gold"], colors["silver"]
    silk = study.material("Manikyamba_DeepGreenSilk", (.015, .069, .043), 0, .54)
    canopy = study.material("Manikyamba_IndigoSilk", (.024, .061, .22), 0, .65)
    lotus = study.material("Manikyamba_UtpalaBlue", (.11, .17, .40), 0, .82)
    lamp = study.material("Manikyamba_OilLamp_Brass", (.42, .25, .07), .66, .48)

    def stone_face(vertex):
        if vertex.y < 0:
            vertex.y -= .022 * math.exp(-(vertex.x / .025) ** 2 - ((vertex.z + .009) / .053) ** 2)
        return vertex

    study.ellipsoid((0, 0, .095), (.55, .32, .105), silver)
    study.ellipsoid((0, .035, .39), (.43, .22, .28), silk, 36, 24)
    for index in range(-7, 8):
        angle = index * .17
        study.ellipsoid((.41 * math.sin(angle), -.18 * math.cos(angle), .33),
                       (.037, .075, .183), silk, 18, 12)
    study.ellipsoid((0, -.025, .69), (.22, .15, .26), colors["red"])
    study.ellipsoid((0, -.042, 1.00), (.131, .109, .148), dark, 72, 48, stone_face)
    for side in [-1, 1]:
        x = side * .056
        study.ellipsoid((side * .131, -.10, .98), (.030, .022, .053), gold, 24, 14)
        study.ellipsoid((x, -.144, 1.028), (.044, .015, .020), gold, 36, 18)
        study.ellipsoid((x, -.154, 1.026), (.030, .009, .013), colors["eye"], 30, 16)
        study.ellipsoid((x, -.160, 1.026), (.012, .006, .011), dark, 24, 12)
        study.tube([(x + t * .042, -.148, 1.055 + .019 * (1 - t * t))
                    for t in (-1, -.67, -.33, 0, .33, .67, 1)], .008, colors["white"], 10)
    study.ellipsoid((0, -.158, 1.064), (.009, .005, .012), colors["red"], 18, 12)
    study.ellipsoid((0, -.147, .963), (.026, .012, .007), colors["red"], 24, 12)
    study.ellipsoid((0, -.162, .986), (.012, .010, .013), gold, 20, 12)
    for row, width in enumerate((.136, .129, .121, .104, .082, .058, .033)):
        z = 1.13 + row * .039
        study.ellipsoid((0, -.026, z), (width, width * .76, .038), gold, 32, 16)
        for j in range(-3, 4):
            study.rosette((width * .256 * j, -.118 + abs(j) * .006, z),
                          .013, gold, colors["red"] if j == row - 3 else None, 5)
    study.rosette((0, -.144, 1.21), .037, gold, colors["red"], 9)

    # Two hands in the field survey. Her right is at the viewer's left.
    study.tube([(-.177, -.04, .82), (-.277, -.09, .59), (-.348, -.211, .76)], .048, dark, 16)
    study.ellipsoid((-.343, -.22, .761), (.04, .035, .064), dark, 24, 16)
    study.tube([(-.34, -.231, .71), (-.347, -.236, .86), (-.351, -.241, .96)],
               .011, colors["green"], 10)
    study.rosette((-.351, -.245, .966), .067, lotus, gold, 10)
    study.tube([(.18, -.05, .82), (.282, -.073, .58), (.324, -.145, .38)], .047, dark, 16)
    study.ellipsoid((.324, -.155, .37), (.034, .027, .065), dark, 24, 16)
    for width, low in [(.14, .74), (.17, .64), (.205, .56)]:
        study.tube([(-width, -.182, .884), (0, -.211, low), (width, -.182, .884)], .014, gold, 12)
        study.rosette((0, -.229, low), .035, gold, colors["red"], 9)

    for width, top, thickness in ((.50, .54, .019), (.55, .59, .025), (.59, .63, .029)):
        curve = [(width * math.cos(math.pi * idx / 64), .139,
                  .89 + top * math.sin(math.pi * idx / 64)) for idx in range(65)]
        study.tube([(width, .139, .11)] + curve + [(-width, .139, .11)], thickness, silver, 12)
    for idx in range(27):
        angle = math.pi * (idx + 1) / 28
        study.rosette((.558 * math.cos(angle), .114, .89 + .585 * math.sin(angle)), .031, silver, petals=6)
    for side in [-1, 1]:
        points = [(0, .02, 1.43), (side * .23, .005, 1.34),
                  (side * .51, -.062, 1.17), (side * .57, -.084, .94)]
        study.tube(points, .052, canopy, 12)
        study.tube([(x, y - .043, z - .028) for x, y, z in points], .017, colors["green"], 9)
        study.ellipsoid((side * .685, -.11, .77), (.072, .068, .024), lamp, 26, 12)
        study.tube([(side * .685, -.11, .79), (side * .685, -.11, 1.53)], .005, lamp, 8)
    garland(study, colors, .25, .985, .48, -.220, 65)
    garland(study, colors, .381, .99, .61, -.182, 77)
    garland(study, colors, .475, 1.02, .68, -.133, 86)
    return study.finish("Manikyamba_Two_Armed_Sculpture_Study", position, 1.18)


def build_manikyamba_gallery(stone):
    """Restore the north cell and pierced upper balustrade shown in plate 30."""
    x = 1.3
    shrine_bay("Manikyamba", (x, 18.1, 0), 0, stone, 4.0)
    for side in [-1, 1]:
        box("Manikyamba_Cell_Return", (x + side * 1.86, 18.46, 1.53),
            (.30, 1.57, 3.06), stone, .018)
    tile_blue = material("Manikyamba_Sanctum_Blue_Tile", (.085, .215, .31), .28)
    tile_white = material("Manikyamba_Sanctum_Pale_Tile", (.48, .56, .59), .31)
    box("Manikyamba_Tile_Mortar", (x, 19.15, 1.51), (3.48, .105, 2.97), stone)
    for row in range(10):
        for col in range(12):
            box("Manikyamba_Back_Tile", (x + (col - 5.5) * .28, 19.08, .15 + row * .28),
                (.268, .034, .269), tile_blue if row in (0, 1, 5, 9) else tile_white, .008)
    manikyamba_study((x, 18.45, .475))
    anchor("Manikyamba_Landing", (x, 15.96, .02))
    anchor("Manikyamba_Adornment_View", (x, 18.32, 1.57))

    lattice = Sculpture()
    pale = lattice.material("North_Gallery_Lattice_Stone", (.44, .38, .31), 0, .82)
    for offset in [-3.35, 0, 3.35]:
        middle = x + offset - 1.15
        for side in [-1, 1]:
            box("Manikyamba_Screen_Post", (middle + side * 1.56, 15.31, 3.95),
                (.15, .19, 1.18), stone, .02)
        for height in [3.46, 4.43]:
            box("Manikyamba_Screen_Frame", (middle, 15.31, height), (3.2, .20, .104), stone, .012)
        for col in range(6):
            center = middle + (col - 2.5) * .435
            for row in range(2):
                z = 3.72 + row * .44
                points = [(center + dx, 15.29, z + dz)
                          for dx, dz in [(0, .218), (.2175, 0), (0, -.218), (-.2175, 0), (0, .218)]]
                lattice.tube(points, .026, pale, 7)
                lattice.rosette((center, 15.277, z), .073, pale, petals=6)
        for z in [3.52, 4.37]:
            lattice.tube([(middle - 1.50, 15.3, z), (middle + 1.50, 15.3, z)], .022, pale, 8)
    lattice.finish("Manikyamba_Pierced_Stone_OrnamentDetail")


def build_miniature_shrine(stone):
    """The in-court stone replica with paired guardians and a worn dome in plate 29."""
    x, y = -21.7, -12.3
    for level, width, depth, z, height in [
        ("Platform", 2.95, 2.58, .15, .30), ("Upana", 1.81, 1.57, .36, .12),
        ("Gala", 1.60, 1.39, .50, .16), ("Patta", 1.79, 1.55, .64, .12),
        ("Back", 1.54, .34, 1.05, .78), ("Lintel", 1.63, 1.40, 1.46, .16),
    ]:
        box(f"Miniature_Bhimeswara_{level}", (x, y + (.53 if level == "Back" else 0), z),
            (width, depth, height), stone, .025)
    for side in [-1, 1]:
        box("Miniature_Bhimeswara_Return", (x + side * .632, y, 1.055), (.285, 1.40, .83), stone, .026)
    moulded_vimana("Miniature_Bhimeswara_Vimana", x, y, 1.54, 1.62, 1.10, stone, stone)
    relief = Sculpture()
    surface = relief.material("Miniature_Weathered_Relief_Stone", (.236, .193, .153), 0, .93)
    for side in [-1, 1]:
        u = side * .57
        relief.ellipsoid((u, -.72, 1.15), (.10, .040, .18), surface)
        relief.ellipsoid((u, -.73, 1.32), (.063, .032, .073), surface)
        relief.tube([(u, -.745, 1.11), (u - side * .083, -.747, .94),
                     (u - side * .072, -.742, .79)], .036, surface)
    relief.ellipsoid((0, -.74, 1.82), (.21, .038, .088), surface)
    relief.ellipsoid((0, -.74, 1.945), (.099, .043, .145), surface)
    relief.ellipsoid((0, -.76, 2.076), (.069, .035, .076), surface)
    relief.finish("Miniature_Bhimeswara_Front_OrnamentDetail", (x, y, 0))
    anchor("Miniature_Bhimeswara_View", (x, y - .73, 1.28))
    anchor("Miniature_Bhimeswara_Landing", (x, y - 2.55, 0))


def build_kala_bhairava(stone, white):
    x, y = 51, 45
    shrine_bay("Kala_Bhairava", (x, y, 0), 0, stone, 1.8)
    box("Kala_Bhairava_Moulded_Base", (x, y + .58, .16), (4.4, 4.7, .32), stone, .035)
    for side in [-1, 1]:
        box("Kala_Bhairava_Side_Wall", (x + side * 1.55, y + .51, 1.67), (.44, 3.72, 2.7), stone, .028)
        box("Kala_Bhairava_Front_Return", (x + side * 1.37, y - .87, 1.68),
            (.72, .48, 2.7), white, .028)
    box("Kala_Bhairava_Back_Wall", (x, y + 2.20, 1.67), (3.4, .42, 2.7), stone, .025)
    box("Kala_Bhairava_Cornice", (x, y + .58, 3.08), (4.18, 4.45, .32), stone, .045)
    moulded_vimana("Kala_Bhairava_Vimana", x, y + .58, 3.23, 3.37, 2.08, white, white)
    anchor("Kala_Bhairava_Landing", (x, y - 3.15, 0))


def build_draksharama():
    clear_scene()
    stone = create_granite_stone("Draksharamam_Cut_Stone", (.25,.225,.19,1))
    paving = create_granite_stone("Draksharamam_Court_Paving", (.42,.37,.29,1))
    white = create_white_marble("Draksharamam_Whitewashed_Towers", (.84,.80,.70,1), .75)
    gold = create_gold_metal("Draksharamam_Brass")
    lawn = material("Draksharamam_Outer_Court_Grass", (.26,.29,.175))
    water = material("Sapta_Godavari_Water", (.11,.23,.20), .58)
    bark = create_tree_bark("Draksharamam_Peepal_Bark")
    foliage = create_green_foliage("Draksharamam_Peepal")
    build_gates(stone, white, gold, lawn)
    build_inner_enclosure(stone, paving)
    build_linga_shrine(stone, white, gold)

    # Current aerial footprint shows a long south approach between enclosures.
    box("South_Covered_Approach_Paving", (0, -42, -.01), (6.2, 42, .16), paving)
    canopy = material("South_Passage_Blue_Sheet", (.23,.37,.51), .75)
    for y in range(-60, -21, 4):
        for x in [-2.5, 2.5]:
            create_pillar("South_Passage_Post", (x,y,0), height=3.35, radius=.13, mat=stone)
    box("South_Passage_Sheet_Roof", (0,-42,3.45), (6,38,.16), canopy)

    # Named groups in the four inner galleries, in their documented sections.
    build_manikyamba_gallery(stone)
    build_miniature_shrine(stone)
    for name, x in [("Ganapati",-19),("Nakuleswara",-13.5),("Brahma",-8),
                    ("Lakshmi_Narayana",8),("Virupaksha",13.5),("Nataraja",19)]:
        shrine_bay(name, (x,-18.1,0), math.pi, stone)
    linga("Nakuleswara_Study", (-13.5,-18.25,.49), .66, stone)
    linga("Virupaksha_Study", (13.5,-18.25,.49), .66, stone)
    for name, y in [("Virabhadra",10),("Vatuka_Bhairava",5.3),
                    ("Dikpalakas",-6.3),("Navagrahas",-12.2)]:
        shrine_bay(name, (26.5,y,0), -math.pi / 2, stone, 3.6 if name in ("Dikpalakas","Navagrahas") else 2.65)
    for name, y in [("Saptamatrikas",9),("Kumara_Group",1.8),("Mahishasuramardini",-7)]:
        shrine_bay(name, (-26.5,y,0), math.pi / 2, stone, 3.9)
    navagraha = Sculpture()
    basalt = navagraha.material("Navagraha_Stone", (.16,.13,.105))
    # The surveyed eastern hall houses a group. Nine small human figures
    # represent the group while individual attributes require photographs.
    for index in range(9):
        y = (index - 4) * .32
        navagraha.ellipsoid((0,y,.24),(.115,.12,.135),basalt)
        navagraha.ellipsoid((-.015,y,.42),(.065,.061,.073),basalt)
        for offset in [-.07,.07]:
            navagraha.ellipsoid((-.035,y + offset,.105),(.11,.065,.055),basalt)
    navagraha.finish("Navagraha_Group_Study", (26.65,-12.2,.49))

    # The southern inner doorway carries a Gajalakshmi lintel, recorded on
    # p. 20. Model the central seated figure, lotuses and flanking elephants.
    lintel = Sculpture()
    relief = lintel.material("South_Door_Lintel_Stone", (.31,.25,.18))
    lintel.ellipsoid((0,0,.31),(.19,.075,.18),relief)
    lintel.ellipsoid((0,-.05,.54),(.075,.048,.08),relief)
    for side in [-1,1]:
        lintel.ellipsoid((side*.63,0,.25),(.25,.085,.17),relief)
        lintel.ellipsoid((side*.40,-.018,.40),(.14,.071,.13),relief)
        lintel.tube([(side*.36,-.035,.42),(side*.28,-.06,.53),
                      (side*.20,-.064,.62)], .034, relief, 10)
        lintel.rosette((side*.29,-.057,.29), .074, relief, petals=6)
    lintel.finish("Gajalakshmi_South_Gateway_Relief_Study", (0,-19.88,2.76))
    anchor("Gajalakshmi_South_Lintel_Anchor", (0, -20.05, 3.14))
    anchor("Gajalakshmi_South_Lintel_Landing", (0, -22.9, .08))

    # Three shrines in one west-facing hall outside the south inner entrance.
    create_mandapa("Vijayeswara_Triple_Shrine_Hall", (9.4,-25.8,0), width=10, depth=9.5,
                   height=3.5, pillar_count_x=3, pillar_count_y=3, mat_stone=stone, mat_floor=paving)
    for name, pos, yaw in [
        ("Vijayeswara",(13.3,-25.8,0),-math.pi/2),
        ("Annapurna",(9.4,-29.3,0),math.pi),
        ("Dakshinamurti",(9.4,-22.3,0),0),
    ]:
        shrine_bay(name,pos,yaw,stone,2.2)
    linga("Vijayeswara_Linga", (13.5,-25.8,.48), .72, stone)
    build_kala_bhairava(stone, white)
    create_mandapa("East_Nandi_Mandapa", (41,0,0), width=8.7, depth=8,
                   height=3.8, pillar_count_x=3, pillar_count_y=2, mat_stone=stone, mat_floor=paving)
    nandi = create_nandi("Bhimeswara_Nandi", (0,0,0), scale=1.9, mat=stone)
    nandi.rotation_euler.z = math.pi / 2
    nandi.location = (41,0,.11)
    cylinder("Peepal_Platform", (53,1,.27), 3,.55, stone)
    create_tree("East_Courtyard_Peepal", (53,1,.55), height=8, mat_trunk=bark, mat_leaves=foliage)
    box("Sapta_Godavari_Tank", (88,4,-.39), (27,145,.19), water)
    box("East_Tank_Causeway", (87,0,-.10), (38,4,.24), paving)
    box("Bhimeswara_South_Wall_Inscription_Stone", (-11,-7.11,1.3),
        (1.76,.1,.85), stone, .025)
    anchor("Bhimeswara_South_Wall_Inscription", (-11,-7.22,1.25))
    anchor("Spawn_Point", (0,-55,.15))

    # The satellite view places the east axis about 21 degrees north of east.
    rotate_new_objects(set(), Matrix.Rotation(math.radians(21),4,'Z'))
    finish("draksharama_manikyamba")


build_draksharama()
