"""The east-court Sankaranarayana tree precinct at Draksharamam."""
import math
import random

import bpy
from mathutils import Matrix, Vector

from deity_detail import Sculpture
from present_day_sites import anchor, box, cylinder, linga, material


def radial_geometry(name, x, y, profile, mat, opening=0.0):
    n = 96
    start = 4.12 + opening/2 if opening else 0.0
    sweep = math.tau-opening
    stride = n+1 if opening else n
    angles = [start+i*sweep/n for i in range(stride)]
    verts = [(x+r*math.cos(a),y+r*math.sin(a),z)
             for z,r in profile for a in angles]
    faces = [(row*stride+i,row*stride+(i+1)%stride,(row+1)*stride+(i+1)%stride,(row+1)*stride+i)
             for row in range(len(profile)-1) for i in range(n)]
    last_ring = (len(profile)-1)*stride
    top = tuple(last_ring+i for i in range(stride))
    if opening:
        top += (len(verts),)
        verts.append((x,y,profile[-1][0]))
    faces.append(top)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    mesh.update()
    node = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(node)
    return node


def tree_canopy(x,y):
    rng = random.Random(88)
    s = Sculpture()
    gray = s.material('Sankaranarayana_Peepal_Weathered_Bark',(.146,.112,.073),0,.92)
    dark = s.material('Sankaranarayana_Neem_Bark',(.091,.073,.051),0,.90)
    growth = []
    # Broad peepal limbs spread low over the stonework. The darker
    # secondary trunk crosses the lighter trunk near their lower forks.
    for i in range(11):
        angle = i*math.tau/11 + rng.uniform(-.17,.17)
        reach = rng.uniform(3.5,6.1)
        lift = rng.uniform(4.7,8.2)
        branch = [(math.cos(angle)*radius,math.sin(angle)*radius,height)
                  for radius,height in [(.26,1.04),(.54,2.4),(1.18,3.12),
                                        (reach*.57,lift*.78),(reach,lift)]]
        bark = dark if i%3==0 else gray
        for j,radius in enumerate([.47,.28,.16,.075]):
            s.tube(branch[j:j+2],radius,bark,12)
            s.ellipsoid(branch[j],(radius,radius,radius),bark,16,12)
        growth.extend(branch[2:])
        for side in [-1,1]:
            tip = (branch[3][0]+math.cos(angle+side*.72)*2.12,
                   branch[3][1]+math.sin(angle+side*.72)*2.12,lift+.53)
            s.tube([branch[3],tip],.059,bark,10)
            growth.append(tip)
    for i in range(15):
        a = math.tau*i/15
        s.tube([(.69*math.cos(a+.3),.66*math.sin(a+.3),2.87),
                (.82*math.cos(a),.72*math.sin(a),1.96),
                (1.36*math.cos(a),1.30*math.sin(a),1.12),
                (2.54*math.cos(a),2.3*math.sin(a),1.02)],
               rng.uniform(.065,.178),dark if i%4==0 else gray,12)
    s.finish('Sankaranarayana_Intertwined_Trunks',(x,y,0))

    colors = [material('Sankaranarayana_Leaf_'+str(i),color)
              for i,color in enumerate([(.085,.19,.045),(.14,.24,.063),(.216,.306,.067),(.274,.345,.110)])]
    verts,faces,indices = [],[],[]
    for gx,gy,gz in growth:
        for _ in range(103):
            r = rng.uniform(.065,.245)
            a = rng.uniform(0,math.tau)
            c = Vector((x+gx+rng.uniform(-.98,.98),y+gy+rng.uniform(-.89,.89),gz+rng.uniform(-.74,.86)))
            u = Vector((math.sin(a),math.cos(a),rng.uniform(-.44,.44)))
            v = Vector((-math.cos(a),math.sin(a),rng.uniform(-.8,.8)))
            offset = len(verts)
            # Heart-shaped peepal leaves and a thinner neem leaflet mix.
            outline = [(0,.9),(-.53,1.05),(-.94,.52),(-.62,-.24),
                       (0,-1.25),(.62,-.24),(.94,.52),(.53,1.05)]
            if rng.random() < .27:
                u *= .43
            verts.extend(tuple(c+r*(u*dx+v*dy)) for dx,dy in outline)
            verts.append(tuple(c + Vector((0,0,r*.12))))
            shade = rng.randrange(len(colors))
            for i in range(8):
                faces.append((offset+i,offset+(i+1)%8,offset+8))
                indices.append(shade)
    mesh = bpy.data.meshes.new('Sankaranarayana_Leaf_Canopy')
    mesh.from_pydata(verts,[],faces)
    for mat in colors:
        mesh.materials.append(mat)
        mat.use_backface_culling = False
    mesh.update()
    for poly,index in zip(mesh.polygons,indices):
        poly.material_index = index
    node = bpy.data.objects.new('Sankaranarayana_Peepal_Leaves_OrnamentDetail',mesh)
    bpy.context.collection.objects.link(node)


def naga_stones(x,y):
    rng = random.Random(118)
    s = Sculpture()
    stones = [s.material('Naga_Weathered_Grey_'+str(i),color,0,.93)
              for i,color in enumerate([(.143,.134,.112),(.198,.185,.153),(.252,.229,.181)])]
    ochre = s.material('Naga_Votive_Turmeric',(.35,.19,.027),0,.82)
    vermilion = s.material('Naga_Votive_Vermilion',(.41,.063,.031),0,.82)
    backing = [material('Naga_Slab_Granite_'+str(i),rgb)
               for i,rgb in enumerate([(.155,.145,.118),(.216,.199,.157),(.19,.174,.142)])]
    for tier,(count,rr,base) in enumerate([(34,3.38,1.06),(27,2.87,1.55),(20,2.29,2.00)]):
        for i in range(count):
            a = (i+.33*tier)*math.tau/count
            if tier < 2 and abs(math.remainder(a-4.12,math.tau)) < .29:
                continue
            w = rng.uniform(.28,.49)
            h = rng.uniform(.42,.69)
            pitch = rng.uniform(-.13,.13)
            stone_id = rng.randrange(len(stones))
            c = (x+rr*math.cos(a),y+rr*math.sin(a),base+h*.43)
            slab = box('Sankaranarayana_Naga_Slab', c, (w,.19,h),backing[stone_id],.047)
            slab.rotation_euler = (pitch,0,a+math.pi/2)
            transform = Matrix.Translation(c) @ Matrix.Rotation(a+math.pi/2,4,'Z')
            # A worn raised hood and sinuous tails on each standing tablet.
            color = ochre if rng.random()<.22 else stones[stone_id]
            s.ellipsoid(tuple(transform@Vector((0,-.093,h*.24))),(w*.27,.024,h*.159),color,16,9)
            for tail in [-1,1] if i%5==0 else [1]:
                points = [transform@Vector((tail*w*.195*math.sin(math.tau*t/12),-.11,h*(.28-.054*t)))
                          for t in range(14)]
                s.tube(points,.018,color,7)
            if i%7 == 0:
                s.ellipsoid(transform@Vector((0,-.121,h*.23)),(.039,.011,.022),vermilion,12,8)
    s.finish('Sankaranarayana_Naga_Reliefs_OrnamentDetail')


def vishnu_study(x,y,z):
    s = Sculpture()
    m = s.material('Sankaranarayana_Vishnu_Dark_Granite',(.102,.091,.070),0,.74)
    brass = s.material('Sankaranarayana_Vishnu_Brass',(.53,.35,.117),.61,.48)
    s.ellipsoid((0,0,.58),(.142,.082,.209),m,34,22)
    s.ellipsoid((0,-.024,.847),(.087,.070,.11),m,32,22)
    for i in range(4):
        s.ellipsoid((0,.006,.94+i*.037),(.102-i*.014,.068-i*.009,.029),m,24,12)
    for sign in [-1,1]:
        s.tube([(sign*.081,0,.46),(sign*.079,-.015,.23),(sign*.069,-.048,.10)],.049,m,12)
        s.ellipsoid((sign*.071,-.058,.075),(.052,.074,.037),m)
        for hand_y, hand_z in [(-.085,.56),(-.021,.78)]:
            s.tube([(sign*.118,.002,.673),(sign*.192,.031,hand_z-.033),
                    (sign*.181,hand_y,hand_z)],.035,m,11)
        s.rosette((sign*.189,-.043,.81),.043,brass)
    s.tube([(-.12,-.085,.72),(0,-.103,.61),(.12,-.085,.72)],.012,brass,7)
    s.finish('Sankaranarayana_Vishnu_Study',(x,y,z))


def build_sankaranarayana(stone,paving):
    x, y = 51.0, -2.7
    dark = material('Sankaranarayana_Dark_Plinth_Granite',(.121,.116,.105))
    weathered = material('Sankaranarayana_Plinth_Weathered_Coping',(.302,.227,.175))
    radial_geometry('Sankaranarayana_Pradakshina_Paving',x,y,[(-.05,5.18),(.035,5.18)],paving)
    radial_geometry('Sankaranarayana_Stone_Platform',x,y,
                    [(.037,3.71),(.76,3.65),(.81,3.63),(1.02,3.38),(1.10,3.36)],dark)
    radial_geometry('Sankaranarayana_Sloping_Coping',x,y,
                    [(.74,3.68),(.82,3.70),(1.035,3.41),(1.07,3.39)],weathered)
    radial_geometry('Sankaranarayana_Lower_Votive_Terrace',x,y,
                    [(1.06,3.10),(1.22,3.10),(1.54,2.98),(1.56,2.98)],stone,opening=.76)
    radial_geometry('Sankaranarayana_Upper_Votive_Terrace',x,y,
                    [(1.53,2.57),(1.80,2.52),(2.00,2.43)],stone,opening=.76)
    for row in range(3):
        radius = 3.70-row*.025
        for i in range(37):
            a = (i+(row%2)*.5)*math.tau/37
            wall = box('Sankaranarayana_Radial_Masonry',
                       (x+radius*math.cos(a),y+radius*math.sin(a),.165+row*.225),
                       (.598,.16,.219),stone,.023)
            wall.rotation_euler.z = a+math.pi/2
    tree_canopy(x,y)
    naga_stones(x,y)
    linga('Sankaranarayana_Shiva_Linga',(x-2.19,y-2.00,1.063),.58,dark)
    vishnu_study(x-1.22,y-2.56,1.06)
    anchor('Sankaranarayana_View',(x-2.12,y-2.26,1.49))
    anchor('Sankaranarayana_Landing',(x-3.55,y-3.24,.086))
