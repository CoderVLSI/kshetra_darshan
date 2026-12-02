"""Reference-led subsidiary shrines for the Pada Gaya compound."""
import math

import bpy
from mathutils import Matrix

from deity_detail import Sculpture, crown_band, garland, palette
from present_day_sites import anchor, box, cylinder, material


def build_subshrines(stone, gold):
    cream = material('Pada_Gaya_Warm_Plaster', (.59,.46,.32))
    ochre = material('Pada_Gaya_Datta_Pillar_Ochre', (.49,.23,.084))
    brown = material('Pada_Gaya_Datta_Lintel_Wood', (.20,.085,.042))
    red = material('Pada_Gaya_Datta_Nameboard_Red', (.53,.044,.03))

    def begin():
        return set(bpy.context.scene.objects)

    def place(objects, x, y):
        # All local entrances open along -Y before turning toward the courtyard.
        bpy.context.view_layer.update()
        transform = Matrix.Translation((x,y,0)) @ Matrix.Rotation(math.pi/2,4,'Z')
        for obj in set(bpy.context.scene.objects)-objects:
            obj.matrix_world = transform @ obj.matrix_world

    objects = begin()
    box('Datta_Shrine_Floor',(0,-.47,.09),(6.7,7.6,.18),stone,.03)
    box('Datta_Shrine_Rear_Wall',(0,3.10,1.68),(6.7,.28,3.0),cream,.03)
    for side in [-1,1]:
        x = side*3.20
        box('Datta_Shrine_Return',(x,1.04,1.68),(.28,4.35,3.0),cream,.04)
        for y in [-3.06,-.83]:
            box('Datta_Veranda_Column_Base',(x,y,.33),(.68,.68,.30),stone,.025)
            for z,r,h,m in [(1.44,.202,1.96,ochre),(2.42,.30,.22,gold),
                            (2.60,.39,.22,ochre),(2.79,.28,.21,ochre),(2.92,.34,.088,gold)]:
                cylinder('Datta_Veranda_Pot_Column',(x,y,z),r,h,m)
    box('Datta_Veranda_Fascia',(0,-3.06,3.11),(6.78,.39,.37),cream,.045)
    box('Datta_Veranda_Roof',(0,-.35,3.33),(7.0,7.35,.26),cream,.048)
    box('Datta_Mulasthan_Portal_Header',(0,1.10,2.51),(3.20,.44,.47),brown,.043)
    box('Datta_Mulasthan_Sign_Fascia',(0,.845,2.78),(3.16,.073,.36),red,.022)
    nameboard = bpy.data.curves.new('Datta_Mulasthan_Nameboard', 'FONT')
    nameboard.body = 'SWAYAMBHU SRIPADA SRIVALLABHA\nSRIGURUDATTATREYA SWAMI'
    nameboard.align_x = 'CENTER'
    nameboard.size = .112
    nameboard.materials.append(cream)
    letters = bpy.data.objects.new('Datta_Mulasthan_Lettering_OrnamentDetail',nameboard)
    bpy.context.collection.objects.link(letters)
    letters.location = (0,.803,2.82)
    letters.rotation_euler.x = math.pi/2
    bpy.context.view_layer.update()
    letter_mesh = bpy.data.meshes.new_from_object(letters.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    letter_transform = letters.matrix_world.copy()
    bpy.data.objects.remove(letters,do_unlink=True)
    carved_letters = bpy.data.objects.new('Datta_Mulasthan_Lettering_OrnamentDetail',letter_mesh)
    bpy.context.collection.objects.link(carved_letters)
    carved_letters.matrix_world = letter_transform
    for side in [-1,1]:
        box('Datta_Mulasthan_Portal_Jamb',(side*1.435,1.10,1.34),(.26,.44,2.32),brown,.035)
    box('Datta_Mulasthan_Threshold',(0,.99,.27),(2.62,.43,.18),stone,.034)
    box('Datta_Sripada_Granite_Seat',(-1.91,.37,.34),(1.36,1.02,.32),stone,.045)
    sri_pada_image((-1.91,.38,.50))
    # The entrance photograph documents the public threshold. The shrine image
    # is a separate devotional study from the visible local Datta imagery.
    box('Datta_Murti_Seat',(0,2.33,.43),(1.78,1.19,.50),stone,.05)
    datta_image((0,2.26,.70))
    anchor('Pada_Gaya_Datta_Darshan',(0,1.42,1.54))
    anchor('Pada_Gaya_Datta_Landing',(0,-1.14,.21))
    anchor('Pada_Gaya_Sripada_Study',(-1.91,.23,1.02))
    anchor('Pada_Gaya_Sripada_Landing',(-1.91,-1.58,.21))
    place(objects,-28.2,-16.0)

    objects = begin()
    box('Rajarajeshwari_Shrine_Floor',(0,-.19,.09),(3.82,4.72,.18),stone,.027)
    box('Rajarajeshwari_Shrine_Back',(0,2.02,1.51),(3.82,.28,2.68),stone,.044)
    for side in [-1,1]:
        box('Rajarajeshwari_Shrine_Return',(side*1.78,-.05,1.51),(.26,4.36,2.68),stone,.034)
        cylinder('Rajarajeshwari_Canopy_Column',(side*1.22,-.18,1.49),.077,2.52,gold)
        cylinder('Rajarajeshwari_Canopy_Column_Base',(side*1.22,-.18,.36),.14,.22,gold)
    box('Rajarajeshwari_Shrine_Roof',(0,-.05,2.96),(4.09,4.58,.25),stone,.04)
    box('Rajarajeshwari_Gold_Canopy',(0,.42,2.74),(2.58,1.27,.12),gold,.026)
    box('Rajarajeshwari_Altar',(0,.96,.38),(2.64,1.34,.40),stone,.04)
    rajarajeshwari_image((0,.86,.58))
    anchor('Pada_Gaya_Rajarajeshwari_Darshan',(0,.63,1.49))
    anchor('Pada_Gaya_Rajarajeshwari_Landing',(0,-2.96,.04))
    place(objects,-21.15,-12.225)


def crown_and_face(s,p,x,y,z,r,face):
    s.ellipsoid((x,y,z),(r,r*.77,r*1.25),face,40,26)
    s.ellipsoid((x,y-.66*r,z-.09*r),(.23*r,.24*r,.40*r),face,16,12)
    for side in [-1,1]:
        s.ellipsoid((x+side*.39*r,y-.66*r,z+.13*r),(.20*r,.115*r,.118*r),p['eye'],22,14)
        s.ellipsoid((x+side*.40*r,y-.769*r,z+.13*r),(.072*r,.023*r,.087*r),p['black'],16,12)
    for row in range(4):
        s.ellipsoid((x,y,z+r*(1.03+row*.30)),(r*(.96-row*.144),r*(.57-row*.07),r*.23),p['gold'])
    s.rosette((x,y-.61*r,z+1.20*r),.34*r,p['gold'],p['red'])
    s.ellipsoid((x,y-.765*r,z+.49*r),(.087*r,.03*r,.146*r),p['red'],18,12)


def drape(s,p,color,hem,top,base,width):
    # Panels of silk fall around the form, following the photographed silhouette.
    for index in range(25):
        t = (index-12)/12
        edge = width*t
        s.tube([(edge*.25,-.048,top),(edge*.67,-.16,base+(top-base)*.58),
                (edge*.93,-.22,base+(top-base)*.20),(edge,-.17,base)],.032,color,10)
    s.tube([(-width+2*width*i/40,-.192-.032*math.sin(math.pi*i/40),base)
            for i in range(41)],.026,hem,10)


def darshan_arch(s,p,width,base,height):
    for inset in [0,.033,.075,.12]:
        points=[((width-inset)*math.cos(math.pi*i/72),.16,
                 base+(height-inset)*math.sin(math.pi*i/72)) for i in range(73)]
        s.tube(points,.019,p['gold'],8)
    for i in range(29):
        a = math.pi*i/28
        s.rosette(((width-.078)*math.cos(a),.137,base+(height-.078)*math.sin(a)),.039,p['gold'],p['red'] if i%4==0 else None)
    for side in [-1,1]:
        s.tube([(side*width,.16,.05),(side*width,.16,base)],.034,p['gold'],9)


def datta_image(location):
    s = Sculpture(); p = palette(s)
    cloth = s.material('Pada_Gaya_Datta_Orange_Brocade',(.67,.256,.046),0,.49)
    face = s.material('Pada_Gaya_Datta_Ornamental_Face',(.53,.38,.22),.16,.43)
    darshan_arch(s,p,.71,.65,.94)
    s.ellipsoid((0,.01,.82),(.225,.109,.30),cloth,32,18)
    drape(s,p,cloth,p['gold'],.80,.12,.44)
    for side in [-1,1]:
        for z, x in [(.69,.29),(.95,.35)]:
            s.tube([(side*.17,.02,.89),(side*x,-.028,z),(side*(x-.036),-.128,z+.08)],.049,face,12)
            s.ellipsoid((side*(x-.036),-.142,z+.08),(.050,.035,.058),face,20,12)
    for index in [-1,0,1]:
        crown_and_face(s,p,index*.172,-(.037 if index else .111),
                       1.16+(0 if index else .046),.106,face)
    for row in range(2):
        garland(s,p,.218+row*.056,.76,.30+row*.07,-.171-row*.018,55)
    s.finish('Pada_Gaya_Dattatreya_Devotional_Study',location)


def sri_pada_image(location):
    s = Sculpture(); p = palette(s)
    clay = s.material('Pada_Gaya_Sripada_Painted_Face',(.45,.25,.15),0,.47)
    ochre = s.material('Pada_Gaya_Sripada_Red_Robes',(.38,.067,.041),0,.54)
    s.ellipsoid((0,.04,.53),(.24,.14,.249),ochre,42,26)
    for side in [-1,1]:
        s.ellipsoid((side*.184,-.04,.19),(.24,.18,.092),ochre,42,24)
        hand = (side*.17,-.194,.29 if side>0 else .40)
        s.tube([(side*.177,.005,.65),(side*.294,-.050,.472),hand],.060,clay,16)
        s.ellipsoid(hand,(.060,.047,.044),clay,28,18)
    s.ellipsoid((0,-.026,.85),(.123,.112,.156),clay,48,30)
    s.ellipsoid((0,.018,.989),(.130,.095,.061),p['black'],36,20)
    s.ellipsoid((0,.014,1.057),(.060,.060,.073),p['black'],24,16)
    s.rosette((0,-.05,1.088),.047,p['yellow'],p['red'])
    for side in [-1,1]:
        s.ellipsoid((side*.046,-.126,.869),(.026,.013,.014),p['eye'],18,12)
        s.ellipsoid((side*.046,-.139,.869),(.010,.004,.010),p['black'],18,12)
    s.ellipsoid((0,-.140,.837),(.028,.026,.033),clay,20,16)
    s.tube([(-.047,-.133,.791),(0,-.144,.785),(.047,-.133,.791)],.009,p['black'])
    for i in range(3):
        s.tube([(-.048+i*.024,-.132,.905),(-.048+i*.024,-.131,.942)],.008,p['red'])
    garland(s,p,.165,.56,.33,-.184,65)
    s.finish('Pada_Gaya_Sripada_Seated_Study',location)


def rajarajeshwari_image(location):
    s = Sculpture(); p = palette(s)
    pink = s.material('Rajarajeshwari_Dasara_Pink_Silk',(.49,.033,.126),0,.50)
    copper = s.material('Rajarajeshwari_Dasara_Copper_Silk',(.55,.191,.061),0,.47)
    darshan_arch(s,p,.98,.69,1.21)
    drape(s,p,pink,p['gold'],1.02,.13,.63)
    for side in [-1,1]:
        for i in range(7):
            t = (i+1)/7
            s.tube([(side*.11*t,-.185,.94),(side*.38*t,-.24,.52),(side*.54*t,-.198,.165)],.018,copper,9)
    s.ellipsoid((0,.004,1.05),(.219,.12,.25),pink,40,24)
    crown_and_face(s,p,0,-.082,1.425,.142,p['black'])
    for side in [-1,1]:
        y = 1.11 if side<0 else .91
        s.ellipsoid((side*.33,-.20,y),(.077,.043,.10),p['gold'],24,16)
        s.rosette((side*.33,-.251,y),.027,p['red'])
    for i in range(3):
        garland(s,p,.25+i*.124,1.02,.34+i*.105,-.245-i*.018,72)
    for idx in range(36):
        a = math.pi+math.pi*idx/35
        s.ellipsoid((.45*math.cos(a),-.31,1.00+.59*math.sin(a)),(.032,.027,.032),p['green'],16,10)
    # Lion and trident are visible in the published eighth-day adornment.
    s.ellipsoid((-.65,.07,.39),(.22,.28,.33),p['gold'],32,20)
    s.ellipsoid((-.65,-.052,.66),(.224,.135,.221),p['orange'],36,22)
    s.ellipsoid((-.65,-.172,.629),(.133,.075,.117),p['gold'],32,22)
    for side in [-1,1]:
        s.ellipsoid((-.65+side*.065,-.222,.655),(.026,.016,.026),p['black'],16,10)
        s.ellipsoid((-.65+side*.107,-.172,.13),(.064,.079,.116),p['gold'],24,14)
    s.tube([(.84,-.14,.26),(.84,-.14,1.66),(.84,-.14,1.91)],.018,p['silver'],10)
    for side in [-1,1]:
        s.tube([(.84,-.14,1.69),(.84+side*.093,-.14,1.76),
                (.84+side*.11,-.14,1.90)],.014,p['silver'],8)
    s.finish('Pada_Gaya_Rajarajeshwari_Dasara_Study',location)
