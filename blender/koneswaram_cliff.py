"""The photographed lookout and painted Nandi on the side of Ravana's Cleft."""

import math

import bpy

from deity_detail import Sculpture
from present_day_sites import anchor, box, cylinder, material


def lookout(rock, paving):
    red = material("Cleft_Weathered_Red", (.47, .095, .074), .76)
    cream = material("Cleft_Painted_Cream", (.77, .68, .46), .69)
    yellow = material("Cleft_Column_Yellow", (.70, .46, .087), .62)
    blue = material("Cleft_Glazed_Blue_Roof", (.098, .31, .39), .54)
    sage = material("Cleft_Roof_Sage_Tiles", (.21, .43, .42), .58)
    floor = .14
    box("Cleft_Lookout_Retaining_Wall", (22.4, -34.72, -1.35), (8.0, 3.03, 2.87), rock, .07)
    box("Cleft_Lookout_Paving", (22.4, -34.63, .07), (8.0, 3.18, .14), paving, .02)

    # Only the sea-facing sides are fenced. The south side meets the path.
    for start, end, count in [
        ((18.45, -33.12), (26.35, -33.12), 22),
        ((26.35, -33.12), (26.35, -36.17), 9),
    ]:
        dx, dy = end[0] - start[0], end[1] - start[1]
        cx, cy = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        for z, h, width, paint in [(.10, .20, .25, red), (.91, .12, .25, cream)]:
            rail = box("Cleft_Lookout_Rail", (cx, cy, floor + z),
                       (math.hypot(dx, dy), width, h), paint, .018)
            rail.rotation_euler.z = math.atan2(dy, dx)
        for step in range(count + 1):
            x, y = start[0] + dx * step / count, start[1] + dy * step / count
            box("Cleft_Lookout_Baluster", (x, y, floor + .51),
                (.11, .11, .70), cream if step % 2 == 0 else red, .012)

    x, y = 24.67, -34.54
    for dx in (-.86, .86):
        for dy in (-.87, .87):
            px, py = x + dx, y + dy
            box("Cleft_Pavilion_Column", (px, py, floor + 1.16), (.17, .17, 2.32), yellow, .02)
            for z in (.12, 1.95, 2.18):
                box("Cleft_Pavilion_Column_Band", (px, py, floor + z),
                    (.23, .23, .092), blue, .012)
    box("Cleft_Pavilion_Eave", (x, y, floor + 2.29), (2.44, 2.43, .13), cream, .02)

    # Course ends sit on the four planes of the shallow hipped roof.
    roof = Sculpture()
    roof.materials.extend((blue, sage, cream))
    base_z = floor + 2.36
    for side in range(4):
        turn = side * math.pi / 2
        co, si = math.cos(turn), math.sin(turn)
        for row in range(7):
            t = row / 7
            half_width = 1.19 - 1.12 * t
            points = []
            for step in range(11):
                u = (step / 5 - 1) * half_width
                v = -half_width
                points.append((u * co - v * si, u * si + v * co, base_z + t * .67))
            roof.tube(points, .036, (side + row) % 2, 6)
            if row < 6:
                # Solid overlapping course beneath the tile edge.
                inset = 1.12 / 7
                for step in range(11):
                    u = (step / 5 - 1) * (half_width - inset)
                    v = -half_width + inset
                    roof.tube([points[step], (u * co - v * si, u * si + v * co,
                                              base_z + (t + 1 / 7) * .67)],
                              .125, (side + row) % 2, 6)
        edge = 1.19 * co + 1.19 * si, 1.19 * si - 1.19 * co
        roof.tube([(edge[0], edge[1], base_z), (0, 0, base_z + .67)], .044, 2)
    roof.finish("Cleft_Pavilion_Tiled_Roof", (x, y, 0))
    cylinder("Cleft_Pavilion_Finial", (x, y, base_z + .70), .082, .22, yellow, 12)
    anchor("Cleft_Pavilion_Anchor", (x, y, floor + 1.30))
    anchor("Landing_Cleft_Pavilion", (23.18, -34.72, floor))

    painted_nandi((20.32, -34.50, floor), rock)
    anchor("Landing_Cleft_Nandi", (20.35, -35.67, floor))
    anchor("Ravana_Vettu_Anchor", (24.4, -31.95, floor + .64))
    anchor("Landing_Ravana_Vettu", (23.02, -33.84, floor))


def painted_nandi(p, rock):
    x, y, z = p
    plum = material("Cleft_Nandi_Violet_Plinth", (.18, .11, .27), .71)
    box("Cleft_Nandi_Plinth", (x, y, z + .07), (1.60, .91, .14), rock, .045)
    box("Cleft_Nandi_Painted_Base", (x, y, z + .19), (1.40, .76, .11), plum, .048)
    sculpt = Sculpture()
    stone = sculpt.material("Cleft_Nandi_Painted_White", (.72, .72, .66), 0, .72)
    worn = sculpt.material("Cleft_Nandi_Ear_And_Hoof", (.25, .265, .26), 0, .70)
    gold = sculpt.material("Cleft_Nandi_Offering_Amber", (.83, .47, .034), .03, .82)
    jade = sculpt.material("Cleft_Nandi_Green_Cloth", (.044, .40, .32), 0, .66)
    scarlet = sculpt.material("Cleft_Nandi_Red_Collar", (.27, .048, .03), 0, .63)
    eye = sculpt.material("Cleft_Nandi_Eyes", (.024, .023, .020), 0, .50)
    sculpt.ellipsoid((-.20, 0, .34), (.48, .278, .315), stone)
    sculpt.ellipsoid((.09, 0, .55), (.235, .212, .216), stone)
    sculpt.ellipsoid((.27, 0, .52), (.198, .186, .324), stone)
    sculpt.ellipsoid((.43, 0, .79), (.23, .165, .206), stone)
    sculpt.ellipsoid((.57, 0, .73), (.132, .135, .10), worn)
    for sign in (-1, 1):
        sculpt.ellipsoid((-.32, sign * .179, .19), (.267, .153, .16), stone)
        sculpt.ellipsoid((.27, sign * .142, .14), (.231, .104, .091), stone)
        sculpt.ellipsoid((.46, sign * .148, .15), (.069, .080, .065), worn)
        sculpt.ellipsoid((.317, sign * .161, .820), (.105, .108, .043), stone)
        sculpt.ellipsoid((.325, sign * .218, .823), (.069, .044, .018), worn)
        sculpt.ellipsoid((.445, sign * .144, .825), (.044, .016, .024), eye)
        sculpt.tube([(.37, sign * .091, .930), (.354, sign * .103, 1.007),
                     (.327, sign * .117, 1.056)], .031, worn, 9)
        sculpt.ellipsoid((.325, sign * .119, 1.056), (.021, .020, .021), worn)
    sculpt.tube([(-.63, -.029, .32), (-.60, -.162, .18), (-.46, -.235, .118),
                 (-.30, -.266, .111)], .029, stone)
    # The field photograph shows a turquoise saddle cloth and fresh marigolds.
    for degrees in range(-70, 71, 5):
        a = math.radians(degrees)
        sculpt.tube([(-.334, math.sin(a) * .295, .35 + math.cos(a) * .326),
                     (-.106, math.sin(a) * .307, .37 + math.cos(a) * .34),
                     (.046, math.sin(a) * .268, .425 + math.cos(a) * .332)],
                    .019, jade, 7)
    collar = [(.296 + .05 * math.cos(a), .191 * math.cos(a), .65 + .13 * math.sin(a))
              for a in (i * math.tau / 24 for i in range(25))]
    sculpt.tube(collar, .026, scarlet)
    for i in range(21):
        a = i * math.tau / 20
        sculpt.ellipsoid((.351 + .024 * math.cos(a), .214 * math.sin(a),
                          .50 + .271 * math.cos(a)), (.038, .039, .035), gold, 8, 5)
    bull = sculpt.finish("Cleft_Nandi_Painted_Sculpture", (x, y, z + .245))
    bull.rotation_euler.z = -.48
    anchor("Cleft_Nandi_Anchor", (x, y, z + .94))
