"""Reliefs of the main Kamakhya building, IITG TH-2265, figs 83–85 and 91.

Bay coordinates within each documented zone are staging estimates.
"""
from pathlib import Path
import math
from deity_detail import Sculpture


def dedication(name, filename, center, size, facing, m, block, mesh, point, floor):
    # Horizontal inlay spans keep the measured gaps and damaged portions
    # legible without interpreting broken characters as modern type.
    x,y,z=center
    w,h=size
    side=1 if facing else -1
    block(name+'_Stone',center,(w,.155,h),m['rock'],.034)
    lines=(Path(__file__).parent/'references'/filename).read_text(encoding='ascii').splitlines()
    cols,rows=map(int,lines[0].split())
    vertices=[]
    faces=[]
    for j,line in enumerate(lines[1:]):
        if line=='-':
            continue
        edges=list(map(int,line.split()))
        for a,b in zip(edges[::2],edges[1::2]):
            q=len(vertices)
            for u,v in [(a,j+1),(b,j+1),(b,j),(a,j)]:
                vertices.append((x-side*(u/cols-.5)*w*.925,y+side*.080,z+(.5-v/rows)*h*.941))
            faces.append((q,q+1,q+2,q+3))
    mesh(name+'_Epigraphic_Strokes-renderonly',vertices,faces,m['pale'])
    point(name,(x,y+side*.081,z),(x,y+side*1.68,floor+.055))


def study(form,position,angle,scale,m):
    s=Sculpture()
    s.materials.extend(m[k] for k in ['stone','trim','rock','red','pale'])
    tone=3 if form in ('Saraswati_Inner','Sadasiva') else 0
    edge=3 if tone==3 else 1
    broken=form=='Tara_Fragment'
    tara=form.startswith('Tara')
    vina=form.startswith('Saraswati')
    seated=tara or form=='Lakshmi'
    head_x=-.065 if vina else 0
    # A contoured silhouette and asymmetric waist follow the standing poses.
    def shoulder(v):
        v.x+=head_x*v.z*3.4
        v.x*=1+.29*math.sin(v.z*9)
        return v
    s.ellipsoid((0,0,.692),(.175,.091,.283),tone,28,20,shoulder)
    s.ellipsoid((.034 if vina else 0,0,.481),(.187,.111,.144),tone,24,16)
    for side in (-1,1):
        if seated:
            knee=(.324*side,-.026,.317 if side==-1 and tara else .209)
            s.tube([(side*.075,.0,.445),knee],.092,tone,13)
            if not broken:
                s.tube([knee,(side*.157,-.115,.182),(-.02*side,-.131,.148)],.066,tone,14)
                s.ellipsoid((-.05*side,-.142,.139),(.094,.043,.037),tone)
        else:
            knee=(side*.09+.053,-.084,.262)
            foot=(side*.09-.026,-.054,.102+(side==1 and form=='Sadasiva')*.083)
            s.tube([(side*.071+.026,-.003,.45),knee,foot],.066,tone,13)
            s.ellipsoid((foot[0]+side*.034,-.075,foot[2]-.028),(.089,.055,.038),tone)
        # The damaged example deliberately has a fractured stump on each side.
        if broken:
            s.tube([(side*.142,0,.823),(side*.201,-.024,.654)],.059,tone,12)
            continue
        hand=((side*.16,-.184,.696+side*.137) if vina else
              ((-.035,-.144,.785) if tara and side==-1 else (side*.238,-.101,.349)))
        if form=='Lakshmi' and side==-1: hand=(-.104,-.15,.712)
        if form=='Sadasiva': hand=(side*.164,-.164,.645-.102*side)
        s.tube([(side*.142+head_x,0,.816),(side*.241,-.05,.59),hand],.045,tone,12)
        s.ellipsoid(hand,(.045,.035,.058),edge,16,10)
        for finger in range(4):
            x=hand[0]+(finger-1.5)*.013
            s.tube([(x,hand[1]-.026,hand[2]),(x,hand[1]-.022,hand[2]+.059)],.006,tone,7)
        if form=='Sadasiva':
            for i in range(4):
                a=-.58+i*.487
                palm=(side*(.178+.259*math.cos(a)),-.04,.786+.445*math.sin(a))
                s.tube([(side*.122,0,.816),(side*.272,.04,.737+.085*i),palm],.034,tone,10)
                s.ellipsoid(palm,(.044,.035,.051),tone,14,9)
            if side<0:
                s.tube([(-.38-.116*math.sin(i*math.pi/15),-.091,.38+.059*i)
                        for i in range(16)],.016,tone,9)
            else:
                s.tube([(.386,-.084,1.035),(.446,-.084,1.313)],.022,tone,9)
        elif form=='Lakshmi':
            s.tube([(side*.123,.019,.802),(side*.28,0,.706),(side*.275,-.073,.924)],.039,tone,11)
            s.ellipsoid((side*.275,-.073,.971),(.062,.041,.092 if side<0 else .057),edge)
    if broken:
        s.ellipsoid((0,0,.991),(.108,.069,.105),tone,12,7)
    else:
        for offset in ((-.164,.164,0) if form=='Sadasiva' else (0,)):
            x=head_x+offset
            z=1.017-abs(offset)*.25
            s.ellipsoid((x,-.034,z),(.107,.09,.139),tone,26,18)
            for i in range(4):
                s.ellipsoid((x,-.011,z+.107+i*.034),(.122-i*.018,.092-i*.011,.04),edge,18,10)
            for side in (-1,1):
                s.ellipsoid((x+.043*side,-.119,z+.008),(.028,.009,.009),2,13,8)
                s.tube([(x+.014*side,-.123,z+.031),(x+.045*side,-.12,z+.04),
                        (x+.068*side,-.1,z+.033)],.007,edge)
                s.rosette((x+side*.109,-.076,z-.046),.032,edge,tone,6)
            s.ellipsoid((x,-.128,z-.016),(.015,.019,.03),tone,13,9)
            s.ellipsoid((x,-.117,z-.059),(.031,.012,.006),edge,14,8)
    if vina:
        s.tube([(-.262,-.177,.466),(.29,-.177,.96)],.024,edge,12)
        s.ellipsoid((-.156,-.174,.551),(.096,.059,.083),tone,22,14)
        for dx in (0,.013):
            s.tube([(-.227+dx,-.208,.504),(.281+dx,-.208,.957)],.003,1)
        for i in range(4):
            s.ellipsoid((.208+i*.023,-.178,.92+i*.018),(.014,.025,.017),edge,10,6)
    for i in range(3):
        s.tube([(.133*math.cos(t)+head_x*.6,-.101,.858-(.084+.037*i)*math.sin(t))
                for t in [j*math.pi/20 for j in range(21)]],.011,edge,8)
    for i in range(-6,7):
        x=i*.026
        s.ellipsoid((x,-.097,.509+.046*(x/.16)**2),(.015,.013,.023),edge,9,6)
        if not broken or i<3:
            s.ellipsoid((i*.045,-.036,.035),(.035,.057,.043),edge,12,7)
    obj=s.finish('Kamakhya_'+form+'_Carving-renderonly',position,scale)
    obj.rotation_euler.z=angle


def install(m,floor,block,mesh,point):
    # West entry, southern shelter, mandapa exterior and bhogamandapa.
    # Each carving faces its visitor landing, clear of the axial passage.
    for name,x,y,z,facing,size in [
        ('Tara_Gate',-61.88,5.55,.52,math.pi/2,1.02),
        ('Tara_Fragment',-41.6,-14.81,.44,math.pi,.91),
        ('Lakshmi',-25.25,-5.38,.84,0,.75),
        ('Saraswati_Outer',-23.3,-5.38,.69,0,.89),
        ('Saraswati_Inner',-19.95,4.68,floor+.41,0,1.27),
        ('Sadasiva',-23.08,4.68,floor+.21,0,1.42)]:
        u,v=math.sin(facing),-math.cos(facing)
        w=(1.11 if name=='Sadasiva' else .865)*size
        middle=z+.64*size
        stone=block(name+'_Carved_Slab',(x,y,middle),(w,.19,1.42*size),
                    m['pale' if name in ('Saraswati_Inner','Sadasiva') else 'rock'],.034)
        stone.rotation_euler.z=facing
        if name=='Tara_Fragment':
            block('Tara_Shelter_Platform',(x,y,.342),(1.12,.55,.24),m['stone'],.032)
        study(name,(x+.106*u,y+.106*v,z),facing,size,m)
        base=floor if name in ('Saraswati_Inner','Sadasiva') else .32 if name=='Tara_Fragment' else .046
        point(name,(x+.19*u,y+.19*v,middle),(x+1.64*u,y+1.64*v,base+.053))
    dedication('Koch_Reconstruction','kamakhya_koch_edition.spans',
               (-10.92,-4.53,1.72),(1.20,1.25),True,m,block,mesh,point,floor)
    dedication('Ahom_Dedication','kamakhya_ahom_trace.spans',
               (-30,3.79,1.55),(.91,1.47),False,m,block,mesh,point,floor)
