"""Koneswaram's narrow rear court and votive cradles."""

import math
import random

from mathutils import Euler, Vector

from deity_detail import Sculpture
from present_day_sites import anchor, box, cylinder


def rear_court(floor, paving, cream, red):
    x, y = 11.4, 23.6
    box("Koneswaram_Rear_Court_Paving", (2.8, 22.16, floor-.13),
        (40.4, 5.18, .26), paving, .025)
    box("Koneswaram_Rear_Court_East_Approach", (21.90, 19.26, floor-.13),
        (3.1, 1.72, .26), paving, .025)
    box("Koneswaram_Rear_Court_Plinth", (2.8, 24.67, floor-1.08),
        (40.4, .25, 2.36), red)
    for index in range(38):
        px = -16.3 + index * 1.055
        box("Koneswaram_Rear_Court_Sea_Wall_Post", (px, 24.64, floor+.57),
            (.19, .22, 1.14), cream, .018)
    box("Koneswaram_Rear_Court_Sea_Wall_Cap", (2.8, 24.64, floor+1.09),
        (40.4, .22, .12), cream, .018)
    for side in (-1, 1):
        box("Koneswaram_Rear_Court_Sea_Wall_Return", (2.8+side*20.03, 23.64, floor+.49),
            (.19, 2.1, .98), cream, .018)
    cradle_tree((x, y, floor))
    anchor("Koneswaram_Cradle_Offerings_Anchor", (x-.44, y-.16, floor+1.35))
    anchor("Landing_Koneswaram_Cradle_Offerings", (x-.47, y-2.38, floor))


def cradle_tree(origin):
    rng = random.Random(175)
    mesh = Sculpture()
    bark = mesh.material("Koneswaram_Cradle_Tree_Bark", (.18, .124, .075), 0, .94)
    leaves = [mesh.material("Koneswaram_Rear_Court_Foliage_"+str(i), color, 0, .87)
              for i, color in enumerate([(.076,.154,.049),(.11,.217,.064),
                                         (.165,.277,.086),(.207,.301,.105)])]
    wood = [mesh.material("Koneswaram_Cradle_Wood_"+str(i), color, 0, .84)
            for i, color in enumerate([(.51,.359,.207),(.66,.49,.305),(.33,.224,.128)])]
    ropes = [mesh.material("Koneswaram_Cradle_Cord_"+str(i), color, 0, .83)
             for i, color in enumerate([(.34,.071,.038),(.68,.43,.092),(.49,.465,.366)])]
    stem = [(0,0,0),(.086,.03,.74),(.013,.085,1.18),(-.19,.18,2.26),(.06,.48,3.18)]
    cylinder("Koneswaram_Cradle_Tree_Core", (origin[0], origin[1], origin[2]+.54),
             .15, 1.08, mesh.materials[bark], 9)
    for index, radius in enumerate((.27,.23,.179,.115)):
        mesh.tube(stem[index:index+2], radius, bark, 10)
    for sign in (-1, 1):
        for high in (False, True):
            branch = ([stem[4],(sign*.52,.28,3.34),(sign*1.18,.05,3.61),
                       (sign*1.8,.12,3.98),(sign*2.41,.34,4.18)] if high else
                      [stem[2],(sign*.75,.155,1.67),(sign*1.49,.28,2.22),
                       (sign*2.35,.74,2.71),(sign*3.12,1.25,3.01)])
            for index, radius in enumerate((.133,.095,.067,.038)):
                a, b = Vector(branch[index]), Vector(branch[index+1])
                mesh.tube([a,b], radius, bark, 9)
                mesh.ellipsoid(b,(radius,)*3,bark,10,6)
                for number in range(5):
                    base = a.lerp(b, (number+rng.random())/5)
                    tip = base + Vector((sign*rng.uniform(.09,.46),rng.uniform(-.55,.64),
                                         rng.uniform(.32,.91)))
                    mesh.tube([base, tip], .023, bark, 6)
                    for j in range(4):
                        fork = tip.lerp(base, .17*j)
                        offset = Vector((rng.uniform(-.44,.44),rng.uniform(-.42,.42),rng.uniform(.08,.36)))
                        mesh.tube([fork, fork+offset], .009, bark, 5)
                        for step in range(4):
                            leaf = fork + offset * (.4+.20*step)
                            angle = rng.uniform(-math.pi,math.pi)
                            tilt = Euler((rng.uniform(-.7,.7),rng.uniform(-.5,.5),angle)).to_matrix()
                            mesh.ellipsoid(leaf,(.145,.068,.021),rng.choice(leaves),7,4,
                                           sculpt=lambda v: tilt @ v)
                    if not high or index < 2:
                        cradle(mesh, rng, base, wood, ropes)

    # The rear railing carries additional votive cradles in field photographs.
    for i in range(39):
        x = -6.1 + i * .31
        cradle(mesh, rng, (x, 1.02, 1.11), wood, ropes, hanging=.17, scale=.76)
    mesh.finish("RenderOnly_Koneswaram_Cradle_Offerings", origin)


def cradle(mesh, rng, suspended_from, wood, ropes, hanging=.47, scale=1.0):
    finish = rng.choice(wood)
    cord = rng.choice(ropes)
    width = rng.uniform(.28,.43)*scale
    depth = rng.uniform(.18,.26)*scale
    height = rng.uniform(.14,.22)*scale
    bearing = Vector(suspended_from)
    center = bearing + Vector((rng.uniform(-.15,.15),rng.uniform(-.36,-.13),
                               -hanging*rng.uniform(.66,1.55)))
    turn = Euler((rng.uniform(-.29,.32),rng.uniform(-.29,.32),rng.uniform(-math.pi,math.pi))).to_matrix()

    def beam(p, q, radius=.012):
        mesh.tube([center+turn@Vector(p),center+turn@Vector(q)], radius*scale, finish, 4)

    a, b = width/2, depth/2
    for x in (-a, a):
        for y in (-b, b):
            beam((x,y,0),(x,y,height))
            if x*y > 0:
                mesh.tube([bearing,center+turn@Vector((x,y,height))],.0045,cord,5)
        for z in (0,height*.53,height):
            beam((x,-b,z),(x,b,z))
    for y in (-b,b):
        for z in (0,height*.45,height):
            beam((-a,y,z),(a,y,z))
        for x in (-width*.26,0,width*.26):
            beam((x,y,0),(x,y,height),radius=.009)
    for x in (-width*.32,0,width*.32):
        beam((x,-b,0),(x,b,0),radius=.014)
