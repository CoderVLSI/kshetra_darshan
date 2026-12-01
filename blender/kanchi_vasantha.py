"""Kamakshi temple's Vasantha (Amai) Mandapam and its documented reliefs."""
import math

import bpy
from mathutils import Matrix

from deity_detail import Sculpture
from kanchi_precinct import cube, pillar, point
from present_day_sites import anchor


def build_vasantha(stone, paving, coping):
    # The HUDCO plan distinguishes the raised terrace from the smaller roof
    # and shows the inner dais, pillars, and stair flights as separate outlines.
    x, y = point(1224, 1070)
    before = set(bpy.context.scene.objects)
    terrace_height = .64
    dais_height = 1.16
    cube('Vasantha_Terrace', (-5.1, 0, .32), (27.0, 21.6, .64), paving, .04)
    for sign in [-1, 1]:
        for step in range(5):
            elevation = terrace_height * (step + 1) / 5
            cube('Vasantha_Terrace_Stair',
                 (0, sign * (12.33 - step * .34), elevation / 2),
                 (5.5, .37, elevation), stone, .024)
    cube('Vasantha_Raised_Dais', (0, 0, .9), (9.65, 9.25, .52), stone, .04)
    for sign in [-1, 1]:
        for step in range(4):
            rise = (dais_height - terrace_height) * (step + 1) / 4
            distance = 5.91 - step * .38
            cube('Vasantha_Dais_Stair', (0, sign * distance, terrace_height + rise / 2),
                 (3.16, .40, rise), stone, .018)
    for step in range(4):
        rise = (dais_height - terrace_height) * (step + 1) / 4
        cube('Vasantha_Dais_Side_Stair', (-6.12 + step * .38, 0, terrace_height + rise / 2),
             (.40, 3.16, rise), stone, .018)

    for column in [-6.82, -4.13, -2.03, 2.03, 4.13, 6.82]:
        for row in [-6.63, 6.63]:
            carved_pillar(column, row, terrace_height, 4.5, stone)
    for column in [-6.82, 6.82]:
        for row in [-4.19, -2.07, 2.07, 4.19]:
            carved_pillar(column, row, terrace_height, 4.5, stone)
    for column in [-1.92, 1.92]:
        for row in [-1.76, 1.76]:
            carved_pillar(column, row, dais_height, 3.98, stone)

    for height, overhang, depth in [(5.20, 0, .32), (5.43, .28, .20),
                                     (5.62, .56, .24), (5.83, .85, .16),
                                     (5.96, .65, .10)]:
        cube('Vasantha_Roof_Cornice', (0, 0, height),
             (15.4 + overhang, 15.1 + overhang, depth), coping, .037)
    for index in range(27):
        for sign in [-1, 1]:
            cube('Vasantha_Cornice_Dentil', ((index-13)*.55, sign*7.65, 5.47),
                 (.32, .13, .14), coping, .019)

    # The archive describes a small inner platform carried by a stone tortoise.
    sculpture = Sculpture()
    shell = sculpture.material('Amai_Granite', (.24, .211, .17), 0, .86)
    sculpture.ellipsoid((0, 0, .19), (.57, .72, .26), shell, 36, 18)
    sculpture.ellipsoid((0, -.68, .13), (.15, .25, .13), shell, 24, 12)
    for sign in [-1, 1]:
        for fore in [-1, 1]:
            sculpture.ellipsoid((sign*.45, fore*.39, .09), (.19, .16, .10), shell)
    sculpture.finish('Vasantha_Amai_Tortoise', (0, 0, dais_height))
    cube('Vasantha_Amai_Platform', (0, 0, 1.71), (2.43, 2.17, .25), stone, .05)

    # Page 101 photographs the forms, without giving pillar numbers. Group
    # the small panels on representative shafts and the frieze on the dais.
    for name, column, kind in [('Standing', -4.13, 'standing'),
                               ('Group', -2.03, 'group'),
                               ('Seated', 2.03, 'seated')]:
        build_relief('Vasantha_Ramayana_' + name, (column, -6.92, 1.38), kind, stone)
    build_relief('Vasantha_Ramayana_Frieze', (3.30, -4.65, .70), 'frieze', stone)
    anchor('Vasantha_Mandapam_Reference', (0, -3.1, 1.46))
    anchor('Vasantha_Mandapam_Landing', (0, -13.76, .04))
    anchor('Vasantha_Ramayana_Reference', (-2.03, -6.92, 1.83))
    anchor('Vasantha_Ramayana_Landing', (-2.03, -8.80, .69))

    bpy.context.view_layer.update()
    transform = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(4.7), 4, 'Z')
    for obj in set(bpy.context.scene.objects) - before:
        obj.matrix_world = transform @ obj.matrix_world


def carved_pillar(x, y, base, height, stone):
    pillar('Vasantha_Carved_Pillar', x, y, base, height, stone, .56)
    for side in [-1, 1]:
        cube('Vasantha_Attached_Colonnette', (x+side*.31, y-.17, base+height*.46),
             (.18, .26, height*.66), stone, .043)
        cube('Vasantha_Attached_Colonnette_Cap', (x+side*.31, y-.17, base+height*.77),
             (.26, .33, .17), stone, .026)
    for index in range(3):
        cube('Vasantha_Pillar_Bracket', (x, y, base+height*(.852+index*.025)),
             (.64+index*.19, .68+index*.17, .17), stone, .029)


def build_relief(name, position, kind, stone):
    s = Sculpture()
    # The figures are cut from the same block as their backing.
    s.materials.append(stone)
    granite = 0
    width = 2.44 if kind == 'frieze' else .56
    height = .38 if kind == 'frieze' else 1.01
    x, y, z = position
    cube(name+'_Stone_Panel', (x, y, z+height/2), (width, .066, height), stone, .016)

    def mass(u, v, w, h, depth=.065):
        s.ellipsoid((u*width, -.038, v*height), (w*width, depth, h*height), granite, 20, 12)

    def line(points, radius):
        s.tube([(u*width, -.084, v*height) for u,v in points], radius, granite)

    def figure(u, scale, pose):
        v = .08
        if pose == 'seated':
            mass(u, v+.14*scale, .19*scale, .08*scale)
            v -= .13*scale
        else:
            for side in [-1, 1]:
                line([(u+side*.055*scale, v+.37*scale),
                      (u+side*.058*scale, v+.19*scale),
                      (u+side*.086*scale, v)], .032*scale)
                mass(u+side*.08*scale, v, .066*scale, .022*scale)
        mass(u, v+.41*scale, .124*scale, .083*scale)
        mass(u, v+.55*scale, .149*scale, .139*scale)
        mass(u, v+.73*scale, .099*scale, .085*scale)
        mass(u, v+.85*scale, .084*scale, .110*scale, .045)
        for side in [-1, 1]:
            hand = .69 if pose == 'raised' else .44
            line([(u+side*.105*scale, v+.61*scale),
                  (u+side*.208*scale, v+.50*scale),
                  (u+side*.224*scale, v+hand*scale)], .028*scale)
            mass(u+side*.224*scale, v+hand*scale, .046*scale, .035*scale, .043)
            mass(u+side*.096*scale, v+.705*scale, .032*scale, .049*scale, .047)
        for layer in range(3):
            line([(u-.115*scale, v+(.60-layer*.045)*scale),
                  (u, v+(.54-layer*.045)*scale),
                  (u+.115*scale, v+(.60-layer*.045)*scale)], .010*scale)
        for band in range(3):
            mass(u, v+(.79+band*.05)*scale, (.105-band*.019)*scale, .016*scale, .067)

    if kind == 'standing':
        figure(0, .92, 'raised')
        figure(-.33, .33, 'standing')
        figure(.34, .43, 'standing')
        line([(-.36,.92),(-.35,.71),(-.37,.38)], .016)
    elif kind == 'group':
        for u, scale in [(-.28,.73), (0,.87), (.29,.71)]:
            figure(u, scale, 'standing')
    elif kind == 'seated':
        figure(.13, .88, 'seated')
        figure(-.25, .59, 'raised')
        for band in [0, .05, .10]:
            line([(-.28,band+.09),(.38,band+.09)], .018)
    else:
        for u, scale in [(-.37,.65), (-.24,.79), (-.09,.88), (.075,.86), (.27,.59)]:
            # Compress figure breadth so the procession reads across the long panel.
            start = len(s.vertices)
            figure(u, scale, 'raised')
            for index in range(start, len(s.vertices)):
                vx, vy, vz = s.vertices[index]
                s.vertices[index] = (u*width + (vx-u*width)*.33, -.045+(vy+.045)*.56, vz)
        mass(.35, .34, .12, .19, .025)
        mass(.43, .54, .067, .13, .030)
        for u in [.29, .39]:
            line([(u,.34),(u-.008,.11)], .017)
    for v in [.035,.966]:
        line([(-.49,v),(.49,v)], .014 if kind != 'frieze' else .009)
    s.vertices = [(vx, -.033 + (vy + .033) * .54, vz) for vx,vy,vz in s.vertices]
    s.finish(name+'_Carving', position)
