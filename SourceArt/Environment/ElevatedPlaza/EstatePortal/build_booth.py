"""A staffed, three-sided gatehouse with a sliding service window facing the drive."""
from pathlib import Path
import sys, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_parts import box,cyl,rod,group,finish,materials,save_model

finish('Patina enamel','284842',.43,.27)
finish('Safety glass','a0ccd0',.12)
finish('Counter oak','a47b50',.50)
finish('Desk equipment','283038',.49,.24)
finish('Screen blue','355562',.32,.12)
finish('Seat leather','704733',.64)
glass=materials['Safety glass'][0]
bs=glass.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=.94
bs.inputs['IOR'].default_value=1.46

group('01 / Plinth and clad walls')
box('Rebated base',(0,0,.075),(2.55,2.83,.15),'Honed granite',.035)
box('Floor',(0,0,.154),(2.48,2.76,.05),'Limestone',.014)
for x in (-1.19,1.19):
    box('Side panel backing',(x,0,.628),(.1,2.69,.91),'Shadow joint')
    for j in range(4):
        box('Honed side panel',(x+math.copysign(.051,x),-.996+j*.664,.64),(.045,.657,.855),
            'Limestone' if j%3 else 'Fossil limestone',.007)
    box('Bronze side sill',(x,0,1.091),(.17,2.73,.065),'Roof bronze')
box('Front apron bed',(0,-1.29,.626),(2.44,.115,.9),'Shadow joint')
for j in range(4):
    box('Front apron tile',((j-1.5)*.605,-1.36,.638),(.598,.05,.86),
        'Cloud limestone' if j%3 else 'Limestone')
box('Front sill',(0,-1.33,1.09),(2.47,.19,.066),'Roof bronze',.012)
for x in (-1.177,1.177):
    for y in (-1.27,1.27):
        box('Continuous structural frame',(x,y,1.51),(.115,.115,2.71),'Patina enamel')
for y in (-1.272,1.272):
    box('Transom rail',(0,y,2.573),(2.45,.09,.084),'Patina enamel')
# Rear staff entrance, fitted within the back wall rather than the traffic lane.
box('Rear equipment wall',(-.477,1.29,1.44),(1.425,.12,2.53),'Fossil limestone')
box('Door jamb',(1.145,1.285,1.43),(.08,.125,2.54),'Patina enamel')
box('Door frame head',(.674,1.285,2.49),(.94,.125,.35),'Limestone')
box('Door frame',(.665,1.29,1.255),(.89,.126,2.16),'Patina enamel')
box('Insulated staff door',(.665,1.37,1.255),(.80,.036,2.07),'Warm soffit')
box('Door vision light',(.665,1.397,1.79),(.53,.018,.68),'Iron')
box('Vision glass',(.665,1.41,1.79),(.47,.01,.62),'Screen blue')
box('Exterior lever',(.946,1.424,1.12),(.13,.032,.026),'Pale brass')
box('Interior rear lining',(.68,1.21,1.27),(.79,.025,2.06),'Warm soffit')

group('02 / Glazing and service ledges')
# From the front, a recessed open hatch reveals the real desk, chair and rear wall.
for x in (-.91,-.10,.80):
    box('Front sliding track stroller',(x,-1.28,1.825),(.039,.043,1.41),'Patina enamel')
for start,end,y in [(-1.105,-.92,-1.272),(-.89,-.12,-1.23),(.82,1.11,-1.27)]:
    box('Front safety glazing',((start+end)*.5,y,1.828),(end-start,.009,1.4),'Safety glass',.001)
box('Serving ledge',(0,-1.405,1.072),(2.25,.30,.052),'Counter oak',.022)
for x in (-1.181,1.181):
    box('Side header',(x,0,2.58),(.095,2.55,.095),'Patina enamel')
    for y in (-.4,.405):
        box('Mullion',(x,y,1.834),(.055,.049,1.436),'Patina enamel')
    for k,y in enumerate((-.824,0,.834)):
        # Lower half of the lane-side central pane is the second serving hatch.
        lo=1.67 if x<0 and k==1 else 1.13
        box('Side pane',(x,y,(lo+2.534)/2),(.009,.785,2.534-lo),'Safety glass',.001)
    box('Vent sash',(x,0,2.325),(.059,2.45,.034),'Patina enamel')
box('Lane window counter',(-1.27,-.01,1.076),(.27,1.64,.045),'Counter oak',.012)
# The narrow front pilaster holds the call station beside the open hatch.
box('Entry service panel',(.987,-1.322,1.827),(.27,.068,1.41),'Limestone')
box('Intercom surround',(.988,-1.366,1.55),(.162,.039,.325),'Roof bronze',.012)
for i in range(6):
    box('Speaker slot',(.988,-1.39,1.646-i*.012),(.095,.006,.004),'Iron',.001)
cyl('Call button',(.988,-1.393,1.47),.022,.013,'Pale brass','Y',24)

group('03 / Desk and staff fittings')
box('Front desk',(0,-.94,1.009),(2.28,.545,.054),'Counter oak',.016)
for x in (-.92,.92):
    box('Desk pedestal',(x,-.92,.585),(.201,.447,.81),'Patina enamel')
box('Monitor stand',(-.57,-.89,1.06),(.30,.18,.023),'Desk equipment')
box('Monitor arm',(-.57,-.89,1.17),(.054,.045,.23),'Iron')
monitor=box('CCTV monitor',(-.57,-.851,1.35),(.53,.044,.303),'Desk equipment',.014)
box('Screen',(-.57,-.825,1.35),(.493,.01,.26),'Screen blue')
for x in (-.72,-.53,-.35):
    box('Monitor vents',(x,-.878,1.405),(.082,.008,.014),'Iron',.002)
box('Desk logbook',(.49,-.942,1.046),(.277,.203,.024),'Mineral blue')
box('Ivory paper',(.49,-.94,1.06),(.256,.188,.008),'Porcelain')
box('Desk radio',(.78,-.98,1.10),(.101,.075,.14),'Iron',.009)
rod('Radio aerial',(.804,-.99,1.17),(.82,-.99,1.30),.006,'Iron')
cyl('Chair base',(.16,.12,.24),.255,.055,'Roof bronze')
cyl('Chair stem',(.16,.12,.40),.04,.30,'Iron')
box('Task chair',(.16,.12,.594),(.48,.46,.12),'Seat leather',.052)
box('Seat back',(.16,.33,.834),(.445,.08,.47),'Seat leather',.038)
# Clock, shallow timber shelf and document binders read through the glass.
cyl('Clock case',(-.51,1.20,2.053),.192,.054,'Patina enamel','Y',48)
cyl('Clock dial',(-.51,1.168,2.053),.170,.011,'Porcelain','Y',48)
for i in range(12):
    a=i*math.tau/12
    tick=box('Dial index',(-.51+.146*math.sin(a),1.157,2.053+.146*math.cos(a)),(.008,.006,.024),'Roof bronze',.001)
    tick.rotation_euler.y=a
rod('Hour hand',(-.51,1.151,2.053),(-.562,1.151,2.103),.007,'Roof bronze')
rod('Minute hand',(-.51,1.148,2.053),(-.414,1.148,2.126),.005,'Roof bronze')
box('Document shelf',(-.45,1.085,1.285),(1.03,.255,.044),'Counter oak',.008)
for i in range(5):
    box('Duty binder',(-.79+i*.077,1.09,1.42),(.064,.174,.232),'Patina enamel' if i%3 else 'Mineral blue')
    box('Spine label',(-.79+i*.077,.999,1.45),(.033,.005,.053),'Porcelain',.001)

group('04 / Cornice and signage')
box('Canopy soffit',(0,-.056,2.662),(2.99,3.15,.105),'Warm soffit',.024)
box('Patinated fascia',(0,-.054,2.824),(2.97,3.135,.243),'Patina enamel',.023)
box('Brass arris',(0,-.055,2.96),(3.015,3.18,.041),'Pale brass',.008)
box('Roof cap',(0,-.055,3.035),(3.065,3.23,.113),'Roof bronze',.034)
for x in (-.90,.90):
    cyl('Entry downlight',(x,-1.48,2.602),.055,.011,'Warm light')
# Exterior side ventilation grill on the solid apron below the window.
box('Lower air intake',(1.273,.61,.52),(.023,.65,.31),'Shadow joint',.01)
for i in range(7):
    box('Louvre blade',(1.292,.61,.396+i*.042),(.031,.62,.02),'Oxidized flashing',.002)
save_model('区区小区_保安亭','estate_booth',1.5,5.8)
