"""Rebuild the present Jogulamba compound from aerial and ground photographs."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common_geometry import clear_scene, create_deepam, create_pillar, create_tree
from common_materials import create_brass_metal, create_flame_emission, create_sandstone, create_water
from deity_detail import Sculpture, garland, palette
from south_resident_images import alampur_residents
from present_day_sites import anchor, box, cylinder, finish, material, sphere


def beam(name, begin, end, radius, mat):
    start, stop = Vector(begin), Vector(end)
    direction = stop - start
    rod = cylinder(name, (start + stop) / 2, radius, direction.length, mat)
    rod.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()


def roof(name, x, y, z, width, depth, rise, mat):
    """The projecting, shallow hipped sandstone eave over the pillared hall."""
    rings = [(-.14, 1), (0, 1), (rise, .85), (rise + .12, .86)]
    verts = [(x + sx * width * scale / 2, y + sy * depth * scale / 2, z + level)
             for level, scale in rings for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    faces = [(3, 2, 1, 0), (12, 13, 14, 15)]
    faces += [(i + 4 * row, (i + 1) % 4 + 4 * row,
               (i + 1) % 4 + 4 * (row + 1), i + 4 * (row + 1))
              for row in range(3) for i in range(4)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)


def jogulamba_study(position):
    """Show the photographed adornment over the documented fierce seated form."""
    s = Sculpture()
    p = palette(s)
    dark, gold, silver = p['black'], p['gold'], p['silver']
    blue = s.material('Jogulamba_BlueSilk', (.018, .21, .42), .14, .39)
    indigo = s.material('Jogulamba_IndigoBackdrop', (.025, .035, .16), 0, .68)
    crest = s.material('Jogulamba_Headdress_PatinatedMetal', (.42, .32, .17), .68, .53)
    relief = s.material('Jogulamba_Headdress_Highlight', (.62, .51, .29), .56, .47)

    # Recumbent support under the draped seated goddess. The fashioning of
    # the concealed sculpture remains a study of the documented seat.
    s.ellipsoid((0, .03, .105), (.61, .31, .095), dark, 36, 17)
    s.ellipsoid((-.44, -.11, .147), (.112, .105, .081), dark, 24, 14)
    s.ellipsoid((.04, -.10, .119), (.41, .11, .074), dark, 32, 15)
    s.ellipsoid((0, .037, .435), (.56, .25, .305), blue, 52, 28)
    from south_alankara import pleats, portrait, necklace, mala, strand
    pleats(s,.574,.272,.153,.669,blue,silver,p['red'])
    s.ellipsoid((0, .02, .72), (.29, .175, .27), p['red'], 40, 24)
    sash = [(-.34, -.139, .51), (-.12, -.168, .64), (.14, -.164, .78), (.35, -.107, .923)]
    s.tube(sash, .056, p['yellow'], 15)
    s.tube([(x, y - .041, z + .017) for x, y, z in sash], .025, gold, 11)

    portrait(s,p,1.044,-.052,.149,.174,.116,'jogu')
    for side in (-1,1):
        for k in range(4):
            line = [(side*(.153+.032*k+.044*math.sin(t*math.pi)),
                     -.152+.008*k,1.131+.377*t+.015*k) for t in [i/24 for i in range(25)]]
            s.tube(line,.011,relief,8)
            for v in line[::4]:
                s.ellipsoid(v,(.016,.017,.017),crest,10,6)
    for i in range(-10,11):
        t=i/10
        s.ellipsoid((.176*t,-.132+.011*t*t,1.217-.059*t*t),(.012,.012,.016),relief,12,7)
    # A wide fan of hair and metalwork wraps the forehead and both sides.
    def fan(v):
        v.x *= .73 + .27 * min(1, max(0, (v.z + .28) / .45))
        return v

    s.ellipsoid((0, .009, 1.395), (.382, .127, .278), crest, 56, 30, fan)
    for i in range(-5, 6):
        line = []
        for step in range(17):
            dz = -.15 + .36 * step / 16
            scale = .73 + .27 * min(1, max(0, (dz + .28) / .45))
            x = i * .052 * scale * (1 - .28 * abs(dz) / .278)
            surface = .009 - .127 * math.sqrt(max(0, 1 - (x / (.382 * scale)) ** 2 - (dz / .278) ** 2))
            line.append((x, surface - .009, 1.395 + dz))
        s.tube(line, .007, dark, 8)
    for side in (-1, 1):
        s.ellipsoid((side * .215, -.020, 1.225), (.107, .110, .212), crest, 31, 18)
        s.tube([(side * .27, -.089, 1.455), (side * .263, -.113, 1.294),
                (side * .224, -.113, 1.129)], .008, relief, 9)

    # Distinct head ornaments from the official descriptions and frontal view.
    s.ellipsoid((-.073, -.121, 1.474), (.030, .012, .042), relief, 22, 13)
    s.ellipsoid((-.073, -.122, 1.512), (.027, .013, .018), relief, 20, 12)
    for side in (-1, 1):
        s.tube([(-.073, -.132, 1.485), (-.073 + side * .046, -.137, 1.47),
                (-.073 + side * .063, -.135, 1.488)], .008, relief, 7)
        s.tube([(-.073 + side * .01, -.130, 1.450), (-.073 + side * .051, -.134, 1.418),
                (-.073 + side * .079, -.133, 1.436)], .009, relief, 7)
    s.ellipsoid((.117, -.122, 1.506), (.024, .015, .042), relief, 20, 13)
    s.tube([(.123, -.127, 1.530), (.158, -.125, 1.577),
            (.159, -.117, 1.603), (.135, -.107, 1.610)], .008, relief, 8)
    for side in (-1, 1):
        for i in range(3):
            z = 1.483 + i * .016
            s.tube([(.117, -.133, z), (.117 + side * .046, -.135, z - .013)], .005, relief, 6)
        s.tube([(.117, -.133, 1.480), (.117 + side * .034, -.143, 1.456),
                (.117 + side * .055, -.142, 1.474)], .007, relief, 7)
    s.tube([(-.14, -.124, 1.357), (-.12, -.137, 1.393), (-.143, -.129, 1.438)],
           .012, relief, 8)
    for side in (-1, 1):
        s.tube([(-.128, -.132, 1.38), (-.128 + side * .034, -.135, 1.369)],
               .007, relief, 6)
    s.ellipsoid((.028, -.126, 1.391), (.033, .013, .032), relief, 22, 12)
    for x in (.018, .041):
        s.ellipsoid((x, -.138, 1.393), (.008, .004, .009), dark, 14, 8)
    s.ellipsoid((.03, -.139, 1.376), (.011, .003, .004), dark, 12, 8)

    s.ellipsoid((0, .193, .96), (.57, .035, .81), indigo, 46, 28)
    for spread, rise, thickness in ((.59, .65, .028), (.647, .70, .032), (.692, .742, .032)):
        rim = [(spread * math.cos(math.pi * i / 72), .11, 1.0 + rise * math.sin(math.pi * i / 72))
               for i in range(73)]
        s.tube([(spread, .11, .17)] + rim + [(-spread, .11, .17)], thickness, silver, 12)
    for i in range(39):
        a = math.pi * (i + 1) / 40
        s.rosette((.651 * math.cos(a), .086, 1.0 + .704 * math.sin(a)), .030, silver, petals=6)
    s.ellipsoid((0, .052, 1.716), (.102, .035, .056), silver, 30, 16)
    for side in (-1, 1):
        s.ellipsoid((side * .045, .026, 1.738), (.026, .023, .024), silver, 20, 12)
        s.ellipsoid((side * .65, .068, .998), (.055, .051, .11), silver, 24, 16)
    for i in range(3):
        necklace(s,p,.155+i*.041,.897,.762-.096*i,-.216-.041*i,gold)
    for side in (-1,1):
        for k in range(9):
            s.rosette((side*.65,.062,.235+k*.08),.039,silver,None,7)
        strand(s,lambda t:(side*(.348+.091*t),-.149-.156*t,1.337-.385*t),.046,12,
               [p['red'],p['white'],p['yellow']],33)
    mala(s,.395,1.094,.393,-.361,.049,[p['yellow'],p['white'],p['white'],p['red']],23)
    mala(s,.498,1.162,.271,-.353,.06,[p['white'],p['white'],p['red'],p['yellow']],12)
    idol = s.finish('Deity_Jogulamba', position, 1.12)
    idol.rotation_euler.z = math.pi / 2


def build_resident_studies():
    """Historical forms separately recorded by the Mahbubnagar census."""
    s = Sculpture()
    stone = s.material('Alampur_Secondary_Basalt', (.12,.096,.073), 0, .83)
    accent = s.material('Alampur_Worn_Incised_Stone', (.17,.138,.101), 0, .88)
    for i in range(7):
        x = (i - 3) * .32
        s.ellipsoid((x, 0, .082), (.132,.105,.077), stone)
        s.ellipsoid((x, .014, .218), (.093,.076,.119), stone)
        s.ellipsoid((x, -.011, .361), (.071 if i != 4 else .082,.061,.084), stone)
        s.ellipsoid((x, .014, .434), (.073,.054,.052), accent)
        for sign in (-1,1):
            s.tube([(x+sign*.068, .008, .274), (x+sign*.114, -.035, .186),
                    (x+sign*.071, -.069, .133)], .021, stone, 9)
        if i == 4:
            # Varahi’s projecting boar snout distinguishes her within the group.
            s.ellipsoid((x, -.071, .354), (.059,.046,.037), stone)
        if i == 0:
            for sign in (-1,1):
                s.ellipsoid((x+sign*.062, .015, .360), (.047,.049,.066), stone)
        s.rosette((x,-.060,.271),.028,accent,petals=6)
    s.finish('Saptamatrikas_Seven_Stone_OrnamentDetail', (-18.14,4.025,.947))

    s = Sculpture()
    stone = s.material('Alampur_Veerabhadra_Stone', (.133,.107,.085),0,.82)
    trim = s.material('Alampur_Veerabhadra_Relief', (.189,.155,.115),0,.83)
    s.ellipsoid((0,.026,.362), (.158,.091,.248),stone)
    s.ellipsoid((0,.018,.682), (.095,.079,.107),stone)
    s.ellipsoid((0,.027,.792), (.083,.072,.092),trim)
    for side in (-1,1):
        s.tube([(side*.068, .024,.248),(side*.075,.016,.127),(side*.092,-.035,.043)],.048,stone,10)
        s.tube([(side*.122,.014,.528),(side*.239,-.010,.422),(side*.166,-.116,.398)],.035,stone,10)
        s.tube([(side*.114,.037,.560),(side*.267,.019,.581),(side*.199,-.052,.635)],.032,stone,10)
    s.ellipsoid((-.217,-.128,.337), (.089,.055,.088),trim)
    s.tube([(-.233,-.119,.335),(-.026,-.135,.401),(.266,-.133,.478)],.024,trim,10)
    s.ellipsoid((.273,-.132,.478), (.045,.028,.040),trim)
    for offset in (-.008, 0, .008):
        s.tube([(-.224,-.146,.352+offset),(.261,-.152,.487+offset)],.0026,stone,5)
    figure = s.finish('Veenapani_Four_Armed_OrnamentDetail', (-16.70,-4.06,.947),.95)
    figure.rotation_euler.z = math.pi


def build_temple(stone, roof_stone, trim, brass, flame):
    # Raised, continuous east approach. Four shallow risers are walkable.
    box('Temple_Island', (-24, 0, .29), (23.6, 15.4, .58), trim, .047)
    box('Temple_Island_Patta', (-24, 0, .595), (23.85, 15.6, .15), stone, .035)
    box('Temple_Hall_Floor', (-19.2, 0, .696), (14.90, 13.1, .056), stone)
    for step in range(4):
        top = (step + 1) * .168
        box('Temple_Approach_Step', (-10.16 - step * .60, 0, top / 2),
            (.62, 4.0, top), trim, .012)
    for x in (-29.55, -26.0, -22.45, -18.90, -15.35, -12.0):
        for y in (-5.55, 5.55):
            create_pillar('Jogulamba_Mandapa_Pillar', (x, y, .67), height=3.55, radius=.30,
                          mat=stone, style='square')
    for y in (-1.8, 1.8):
        create_pillar('Jogulamba_East_Porch_Pillar', (-12.02, y * 1.24, .67),
                      height=3.89, radius=.32, mat=stone, style='square')
    roof('Mandapa_Roof', -21.2, 0, 4.24, 20.6, 13.2, .63, roof_stone)
    roof('East_Porch_Roof', -12.06, 0, 4.58, 3.94, 6.8, .47, roof_stone)

    for y in (-2.77, 2.77):
        box('Sanctum_Side', (-29.87, y, 2.339), (6.62, .48, 3.33), stone, .047)
    box('Sanctum_West', (-32.95, 0, 2.34), (.62, 5.28, 3.34), stone, .04)
    for y in (-1.80, 1.80):
        box('Sanctum_East_Return', (-26.54, y, 2.37), (.60, 1.70, 3.40), stone, .04)
    box('Sanctum_Lintel', (-26.48, 0, 3.69), (.73, 5.58, .55), trim, .04)
    box('Sanctum_Sill', (-26.34, 0, .70), (.88, 1.88, .076), stone, .014)
    box('Sanctum_Stone_Ceiling', (-29.84, 0, 4.056), (7.07, 6.04, .25), stone, .025)
    for level in range(8):
        scale = 1 - .070 * level - .0045 * level ** 2
        d = 5.25 * scale
        z = 4.92 + level * .46
        box('Rekha_Vimana_Tala', (-29.74, 0, z), (d, d, .51), roof_stone, .11)
        for dx, dy, sx, sy in [(d/2, 0, .22, .83*scale), (-d/2, 0, .22, .83*scale),
                               (0, d/2, .83*scale, .22), (0, -d/2, .83*scale, .22)]:
            box('Rekha_Vimana_Ratha', (-29.74 + dx, dy, z + .014), (sx, sy, .44), roof_stone, .078)
    sphere('Rekha_Amalaka', (-29.74, 0, 8.61), (1.06, 1.06, .48), roof_stone, 40)
    # The court photograph shows vertical fluting under the metal finial.
    for i in range(24):
        a=math.tau*i/24
        rib=sphere('Rekha_Amalaka_Rib',(-29.74+.915*math.cos(a),.915*math.sin(a),8.615),
                   (.208,.137,.47),roof_stone,14)
        rib.rotation_euler.z=a
    sphere('Rekha_Kalasha', (-29.74, 0, 9.16), (.143, .143, .31), brass, 24)
    box('Jogulamba_Stone_Seat', (-30.95, 0, .87), (1.45, 1.69, .42), trim, .045)
    jogulamba_study((-30.74, 0, 1.08))
    for y in (-.9, .9):
        create_deepam('Jogulamba_Sanctum_Lamp', (-29.72, y, .77), mat_brass=brass, mat_flame=flame)
    anchor('Deity_Jogulamba_View', (-30.48, 0, 2.54))
    anchor('Landing_Jogulamba', (-27.68, 0, .67))
    anchor('Sanctum_Lamp_Position', (-29.28, -.32, 2.64))

    # The temple authority confirms the five resident images, while the
    # exact alcoves remain approximate. Each has a named approach.
    for name, x, y in [
        ('Chandi', -24.82, 3.92), ('Mundi', -24.82, -3.92),
        ('Saptamatrikas', -18.14, 4.05), ('Vighneswara', -20.71, -4.08),
        ('Veenapani_Veerabhadra', -16.70, -4.08),
    ]:
        sign = 1 if y > 0 else -1
        width = 2.55 if name == 'Saptamatrikas' else 1.25
        box(name + '_Stone_Bay', (x, y + sign * .35, 1.34), (width, .21, 1.30), stone, .027)
        box(name + '_Sill', (x, y, .80), (width + .20, .78, .27), trim, .028)
        target = anchor(name + '_Hall_Anchor', (x, y, .947))
        if name in ('Chandi','Mundi','Veenapani_Veerabhadra','Saptamatrikas'):
            target.location.z += .34 if name == 'Saptamatrikas' else .53
        if name == 'Vighneswara':
            target.rotation_euler.z = math.pi if sign < 0 else 0
        anchor(name + '_Landing', (x, y - sign * 1.84, .72))
    build_resident_studies()
    alampur_residents()


def build_pool(stone, paving, rail, water):
    west, east, south, north = -39.6, -9.7, -12.6, 12.6
    for label, x1, x2, y1, y2 in [
        ('West', -44, west, -22, 22), ('East', east, 59, -22, 22),
        ('South', west, east, -22, south), ('North', west, east, north, 22),
    ]:
        box('Courtyard_' + label, ((x1 + x2) / 2, (y1 + y2) / 2, -.17),
            (x2-x1, y2-y1, .34), paving)
    box('Pool_Basin', ((west + east) / 2, 0, -.78), (east-west, north-south, .22), stone)
    box('Pool_Water', ((west + east) / 2, 0, -.36), (east-west-.11, north-south-.11, .035), water)
    box('Pool_East_Causeway', (-11.18, 0, -.105), (3.1, 4.68, .21), paving, .024)

    segments = [
        ((west, south), (east, south)), ((west, north), (east, north)),
        ((west, south), (west, north)), ((east, south), (east, -2.31)),
        ((east, 2.31), (east, north)),
    ]
    for start, end in segments:
        x0, y0 = start
        x1, y1 = end
        box('Pool_Stone_Curb', ((x0+x1)/2, (y0+y1)/2, -.034),
            (abs(x1-x0)+.21, abs(y1-y0)+.21, .29), stone, .025)
        pieces = math.ceil(math.hypot(x1-x0, y1-y0) / 2.15)
        for index in range(pieces + 1):
            f = index / pieces
            cylinder('Pool_Rail_Post', (x0+(x1-x0)*f, y0+(y1-y0)*f, .565), .026, .98, rail)
        for z in (.38, .66, .99):
            beam('Pool_Steel_Railing', (x0, y0, z), (x1, y1, z), .021, rail)
    anchor('Jogulamba_Pool_View', (-14.3, -7.75, .34))
    anchor('Landing_Jogulamba_Pool', (-8.4, -7.75, 0))


def build_gateway(stone, colors, brass):
    x, y = 49.8, -.72
    for side in (-1, 1):
        box('East_Gopuram_Stone_Jamb', (x, y + side * 2.86, 1.78), (4.7, 2.25, 3.56), stone, .08)
        for face in (-1, 1):
            box('East_Gopuram_Stone_Frame', (x+face*2.35, y + side*1.73, 1.83),
                (.25, .32, 3.66), stone, .04)
    box('East_Gopuram_Lintel', (x, y, 3.64), (4.91, 8.35, .48), stone, .064)
    red=material('East_Gopuram_Red_Enamel',(.253,.044,.025))
    box('East_Gopuram_Red_Fascia',(x+2.5,y,3.675),(.14,8.49,.56),red,.022)
    # Om and trident from the close frontal photograph. The flanking
    # Telugu inscriptions need a clearer record before transcription.
    for i in range(12):
        box('East_Gopuram_Emblem_Crest',(x+2.50,y,3.977+i*.055),
            (.14,1.47-i*.107,.063),red,.009)
    emblem=Sculpture()
    ivory=emblem.material('Alampur_White_Enamel',(.89,.85,.73),0,.55)
    def stroke(points,r=.034):
        emblem.tube([(x+2.589,y+u,v) for u,v in points],r,ivory,10)
    stroke([(-.385,3.844),(-.305,3.926),(-.209,3.95),(-.112,3.911),
            (-.09,3.828),(-.134,3.757),(-.226,3.726),(-.117,3.69),
            (-.082,3.596),(-.147,3.512),(-.264,3.518),(-.361,3.59),(-.404,3.67)],.049)
    stroke([(-.185,3.708),(-.042,3.717),(.041,3.803),(.126,3.879),
            (.246,3.881),(.314,3.776),(.322,3.632),(.268,3.551),(.164,3.546),
            (.087,3.624),(.071,3.709)],.045)
    stroke([(-.169,4.012),(-.095,4.053),(.02,4.061),(.143,4.037),(.205,3.994)],.021)
    stroke([(0,3.47),(0,4.493)],.019)
    for side in (-1,1):
        stroke([(0,4.285),(side*.149,4.287),(side*.188,4.34),
                (side*.131,4.472)],.024)
        stroke([(0,4.157),(side*.202,4.092),(side*.202,4.222),(0,4.157)],.02)
    emblem.ellipsoid((x+2.59,y,4.466),(.034,.045,.083),ivory)
    emblem.finish('East_Gopuram_Om_Trident_OrnamentDetail')
    decor = Sculpture()
    niche_colors = [decor.material('Gopuram_Detail_Muted_'+str(i), color, 0, .76)
                    for i, color in enumerate(((.24,.40,.46),(.38,.44,.28),(.51,.30,.33),(.52,.41,.22)))]
    for level in range(5):
        ratio = 1.0 - level * .11
        w, d = 7.9 * ratio, 4.55 * ratio
        sz = 1.38 - level * .10
        z = 4.0 + 1.41 * level - .05 * level * (level-1)
        gap = 1.12 * ratio
        for side in (-1, 1):
            center = side * (w + gap) / 4
            box('East_Gopuram_Tala', (x, y+center, z+sz*.46),
                (d, (w-gap)/2, sz*.93), colors[level % 4], .052)
            # A projecting central pavilion flanks each dark axial opening.
            proj_y=y+side*(gap/2+.41*ratio)
            box('East_Gopuram_Projected_Bay',(x+d/2+.105,proj_y,z+.49*sz),
                (.22,.83*ratio,.86*sz),colors[(level+2)%4],.015)
            for j in range(3):
                box('East_Gopuram_Stepped_Cap',(x+d/2+.115,proj_y,z+sz*(.76+j*.053)),
                    (.36+.048*j,(.87+j*.125)*ratio,.067),colors[(level+3)%4],.009)
            for j in range(6):
                decor.tube([(x+d/2+.238,proj_y+.28*ratio*math.sin(math.pi*k/12),
                             z+sz*(.16+.088*j+.09*math.cos(math.pi*k/12)))
                            for k in range(13)],.018,niche_colors[(level+2)%4])
            for face in (-1, 1):
                end_x = x + face * (d/2+.025)
                for n, fraction in enumerate((.24,.47,.77)):
                    py = y + side*w*fraction*.5
                    box('East_Gopuram_Niche_Post', (end_x, py, z+sz*.44),
                        (.14, .12*ratio, sz*.68), colors[(n+level+1) % 4], .014)
                    # Front/back medallions in the photographed coloured bays.
                    rad = .17 * ratio
                    for i in range(9):
                        angle = i * math.tau/9
                        decor.ellipsoid((end_x+face*.095, py+.58*rad*math.sin(angle),
                                         z+sz*.52+.70*rad*math.cos(angle)),
                                        (.025, rad*.26, rad*.31), niche_colors[(n+level+2)%4], 10, 6)
        for idx,(height,extension) in enumerate(((.03,.17),(.85,.30),(.96,.18))):
            box('East_Gopuram_Cornice', (x,y,z+sz*height), (d+extension,w+extension,.11),
                colors[(idx+level+1)%4], .024)
    decor.finish('East_Gopuram_OrnamentDetail')
    crown = cylinder('East_Gopuram_Barrel_Crest', (x,y,10.12), 1.13, 4.94, colors[2])
    crown.rotation_euler.x = math.pi/2
    crown.scale.x = .66
    for i in range(-2, 3):
        sphere('East_Gopuram_Kalasha', (x,y+i*.81,11.34), (.12,.13,.24), brass, 18)
    anchor('Jogulamba_East_Gopuram_View', (x + 2.2,y,6.10))
    anchor('Landing_Jogulamba_East_Gopuram', (57.15,y,0))


def build_outer_court(stone, paving, trim, brass):
    for name, x, y, width, depth in [
        ('North', 7.4, 20.94, 103.8, .55), ('South', 7.4, -20.94, 103.8, .55),
        ('West', -43.94, 0, .55, 42.05), ('EastNorth', 49.8, 11.05, .65, 20.20),
        ('EastSouth', 49.8, -12.15, .65, 17.65),
    ]:
        box('Outer_Prakara_'+name, (x,y,1.16), (width,depth,2.32), stone, .039)
    box('Main_Court_Axial_Paving', (19.2, 0, .025), (58.0, 7.0, .05), paving, .02)
    blue = material('Court_Queue_Blue_Roof', (.055,.14,.256), .74)
    red = material('Court_Service_Red_Roof', (.225,.104,.068), .83)
    for name, x, y, width, depth, paint in [
        ('North_Queue', 7.0, 14.75, 22, 5.25, blue),
        ('North_Pavilion', 24.0, 13.25, 8.0, 7.35, blue),
        ('South_Queue', 10.8, -15.37, 32.4, 6.0, red),
        ('South_East_Queue', 31.4, -14.95, 10, 6.85, blue),
    ]:
        box(name+'_Floor', (x,y,.078), (width,depth,.155), paving, .016)
        for i in range(5):
            px = x + (i/4-.5)*(width-.65)
            for sign in (-1, 1):
                cylinder(name+'_Post', (px,y+sign*(depth/2-.26),1.67), .071, 3.18, stone)
        roof(name+'_Sheet_Roof',x,y,3.29,width+.5,depth+.5,.38,paint)
    # Bronze-clad flagstaff on the approach. Open space on either side.
    box('Dhwaja_Stone_Base', (-6.05, 0, .26), (1.43,1.43,.52), trim, .055)
    cylinder('Dhwaja_Stambha_Shaft', (-6.05,0,5.18), .129,9.4,brass)
    for i in range(14):
        cylinder('Dhwaja_Stambha_Collar', (-6.05,0,.65 + i*.683), .175 if i < 3 else .155,.105,brass)
    sphere('Dhwaja_Stambha_Crest', (-6.05,0,10.04), (.167,.167,.284),brass,24)
    anchor('Jogulamba_Dhwaja_View', (-6.05,0,2.21))
    anchor('Landing_Jogulamba_Dhwaja', (-2.0, -.4,.05))
    bark = material('Alampur_Tree_Bark', (.082,.053,.033))
    leaf = material('Alampur_Tree_Leaves', (.055,.106,.027))
    for i,(tx,ty,h) in enumerate([(-35,16.5,6.7),(-26,18.1,7.1),(-33,-16.6,6.3),
                                 (-21,-17.4,6.6),(39,15.7,5.7)]):
        create_tree('Alampur_Courtyard_Tree_'+str(i), (tx,ty,0), h, bark, leaf)


def build_alampur_jogulamba():
    clear_scene()
    stone = create_sandstone('Jogulamba_Red_Hall_Stone', (.27,.133,.084,1), .84)
    roof_stone = create_sandstone('Jogulamba_Red_Roof', (.21,.087,.051,1), .87)
    trim = create_sandstone('Jogulamba_Platform_Stone', (.171,.098,.069,1), .86)
    paving = create_sandstone('Jogulamba_Court_Paving', (.295,.26,.213,1), .92)
    steel = material('Pool_Polished_Steel', (.43,.47,.50), .32, .74)
    brass = create_brass_metal('Jogulamba_Brass')
    flame = create_flame_emission('Jogulamba_Flame')
    water = create_water('Jogulamba_Pool_Water', (.042,.095,.071,.85))
    gate_stone = create_sandstone('Jogulamba_Gopuram_Base', (.19,.245,.247,1), .85)
    gate_colors = [material('Gopuram_Pastel_'+str(idx), color, .83)
                   for idx,color in enumerate(((.095,.18,.20),(.17,.22,.095),(.24,.13,.14),(.27,.20,.075)))]

    build_pool(trim, paving, steel, water)
    build_temple(stone, roof_stone, trim, brass, flame)
    build_outer_court(stone, paving, roof_stone, brass)
    build_gateway(gate_stone, gate_colors, brass)
    anchor('Spawn_Point', (43.4, 0, .06))
    anchor('Arrival_Facing', (-16.0, .0, 1.0))
    if not globals().get('DEFER_GLB_EXPORT',False):
        finish('alampur_jogulamba')


if __name__ == '__main__':
    build_alampur_jogulamba()
