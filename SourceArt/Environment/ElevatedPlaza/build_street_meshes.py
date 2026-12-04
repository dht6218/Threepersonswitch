"""Run inside the Unreal Editor to create missing Elevated Plaza street meshes."""
import math
import unreal as ue


ROOT = "/Game/Environment/ElevatedPlaza"
PRIMITIVES = ue.GeometryScript_Primitives
OPTIONS = ue.GeometryScriptPrimitiveOptions()


def transform(x=0, y=0, z=0, roll=0):
    result = ue.Transform()
    result.translation = ue.Vector(x, y, z)
    result.rotation = ue.Rotator(roll=roll).quaternion()
    return result


class Model:
    """Author in centimeters, with a horizontal X axis and the facade facing -Y."""

    def __init__(self):
        self.parts = {}

    def part(self, material):
        if material not in self.parts:
            self.parts[material] = ue.DynamicMesh()
        return self.parts[material]

    def box(self, material, x, y, base, width, depth, height):
        PRIMITIVES.append_box(self.part(material), OPTIONS, transform(x, y, base),
                              width, depth, height)

    def profile(self, material, outline, y, depth):
        area = sum(x * zz - xx * z for (x, z), (xx, zz) in
                   zip(outline, outline[1:] + outline[:1]))
        if area < 0:
            outline = outline[::-1]
        points = [ue.Vector2D(x, z) for x, z in outline]
        PRIMITIVES.append_simple_extrude_polygon(
            self.part(material), OPTIONS, transform(y=y + depth / 2, roll=-90),
            points, height=depth)

    def disc(self, material, x, y, z, rx, rz, depth, segments=32):
        points = [(x + rx * math.cos(i * math.tau / segments),
                   z + rz * math.sin(i * math.tau / segments)) for i in range(segments)]
        self.profile(material, points, y, depth)

    def save(self, asset):
        mesh = ue.DynamicMesh()
        materials = []
        for index, (name, part) in enumerate(self.parts.items()):
            ue.GeometryScript_Materials.clear_material_i_ds(part, index)
            ue.GeometryScript_MeshEdits.append_mesh(mesh, part, ue.Transform())
            material = ue.load_asset(f"{ROOT}/Materials/MI_Hav_{name}")
            if not material:
                raise RuntimeError(name)
            materials.append(ue.StaticMaterial(material_interface=material, material_slot_name=name))
        options = ue.GeometryScriptCreateNewStaticMeshAssetOptions()
        options.enable_collision = True
        options.collision_mode = ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        result, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
            mesh, asset, options)
        if not result:
            raise RuntimeError(f"{asset}: {outcome}")
        result.set_editor_property("static_materials", materials)
        if not ue.EditorAssetLibrary.save_loaded_asset(result, False):
            raise RuntimeError(f"Could not save {asset}")


def arc(radius, rise, z, start=0, end=180, segments=36):
    angles = [math.radians(start + (end-start)*i/segments) for i in range(segments+1)]
    return [(radius * math.cos(a), z + rise * math.sin(a)) for a in angles]


def arch(school):
    model = Model()
    wall = "StuccoYellow" if school else "Limestone"
    rim = "StuccoCoral" if school else "PlazaSandstone"
    radius, rise, spring, pier, depth = (325, 201, 281, 90, 120) if school else (333, 258, 325, 130, 174)
    shoulder = radius + pier
    top = spring + rise
    for side in (-1, 1):
        x = side * (radius + pier/2)
        model.box(wall, x, 0, 0, pier, depth, spring+6)
        for z, h, overhang in [(0, 40, 24), (40, 13, 14), (spring-27, 13, 12), (spring-14, 22, 28)]:
            model.box(rim, x, 0, z, pier+overhang, depth+overhang, h)
    outer = arc(radius, rise, spring)
    if school:
        model.profile(wall, outer + [(-shoulder, spring), (-shoulder, spring+76),
            (-304, spring+79), (-227, spring+144), (-146, top+48),
            (0, top+65), (146, top+48), (227, spring+144),
            (304, spring+79), (shoulder, spring+76), (shoulder, spring)], 0, depth)
    else:
        model.profile(wall, outer + [(-shoulder,spring),(-shoulder,top+67),
                      (shoulder,top+67),(shoulder,spring)], 0, depth)
        for z, w, h in [(top+64, 24, 18), (top+82, 54, 21), (top+103, 34, 13)]:
            model.box("Limestone", 0, 0, z, 2*shoulder+w, depth+w, h)
    for i in range(17):
        a, b = 180*i/17+0.24, 180*(i+1)/17-0.24
        lip = 49 if i==8 else 34
        band = arc(radius-4, rise-4, spring, a, b, 4) + arc(radius+lip, rise+lip, spring, b, a, 4)
        model.profile("Limestone" if i==8 and school else rim, band, 0, depth+22)
    if school:
        base = top+39
        crown = [(-87,base),(-114,base+109),(-62,base+73),(-48,base+125),
                 (-18,base+91),(0,base+151),(27,base+90),(57,base+124),
                 (68,base+73),(115,base+109),(86,base)]
        model.profile("Gold3D", crown, 0, 60)
        model.box("BrassTank", 0, 0, base+8, 183, 69, 13)
        for side in [-1, 1]:
            model.disc("CarTurquoise",0,side*33,base+51,15,19,8,12)
    else:
        z = top+39
        for side in [-1,1]:
            y = side*(depth/2+13)
            outline = [(-69,z+60),(0,z+84),(69,z+60),(65,z+2),
                       (48,z-42),(0,z-83),(-48,z-42),(-65,z+2)]
            model.profile("Gold3D",outline,y,27)
            model.profile("TealTank",[(x*.78,z+(zz-z)*.78) for x,zz in outline],y+side*15,10)
            model.profile("Gold3D",[(0,z+43),(13,z+8),(33,z),(12,z-10),
                                    (0,z-43),(-12,z-10),(-33,z),(-13,z+8)],y+side*22,7)
    return model


def gate_leaf():
    m = Model()
    m.box("WroughtIron", 179, 0, 10, 358, 11, 10)
    m.box("WroughtIron", 179, 0, 49, 358, 10, 8)
    for i in range(13):
        x = 6 + i * 29
        top = 141 + 30 * math.cos(i * math.pi / 12)
        m.box("WroughtIron", x, 0, 10, 6, 6, top-10)
        m.profile("BrassTank", [(x-6,top),(x,top+14),(x+6,top),(x,top-3)],0,7)
        if i < 12:
            next_top = 141 + 30*math.cos((i+1)*math.pi/12)
            m.profile("WroughtIron", [(x,top-19),(x+29,next_top-19),
                                      (x+29,next_top-12),(x,top-12)],0,9)
    for x in [4, 354]:
        m.box("WroughtIron", x, 0, 4, 10, 12, 137)
    return m


def window():
    m = Model()
    outline = [(-68,0),(68,0)] + arc(68,48,134)
    m.profile("Limestone",outline,0,15)
    m.profile("WindowGlass",[(-54,15),(54,15)] + arc(54,34,132),-10,10)
    m.box("StuccoCream",0,-16,12,5,6,151)
    m.box("StuccoCream",0,-16,106,110,6,5)
    m.box("Limestone",0,-5,0,151,29,12)
    return m


def motor_trim():
    m = Model()
    # Shared coachwork around the existing 4.3 m chassis. X is the nose.
    for side in [-1,1]:
        for x in [-130,130]:
            m.disc("WroughtIron",x,side*93,37,36,36,21,20)
            m.disc("Limestone",x,side*105,37,22,22,6,20)
            m.disc("DarkSteel",x,side*109,37,13,13,5,16)
        for x in [-55,38]:
            m.profile("WindowGlass",[(x-40,101),(x+39,101),(x+32,140),(x-33,140)],
                      side*82.5,4)
        m.box("Limestone",0,side*97,68,394,5,4)
    for x in [-213,213]:
        m.box("Limestone",x,0,37,12,178,13)
    # The cabin sits 15 cm behind chassis center and is 220 cm long.
    for x in [-125,95]:
        m.box("WindowGlass",x,2,102,5,139,37)
        m.box("StuccoCream",x,2,101,7,4,39)
    m.box("DarkSteel",215,0,57,7,84,22)
    for side in [-1,1]:
        m.box("Limestone",215,side*64,67,9,33,15)
        m.box("CarRed",-215,side*66,66,7,24,14)
    return m


def stair_parapet():
    m = Model()
    m.profile("PlazaSandstone", [(0,0),(840,0),(840,470),(0,86)], 0, 48)
    m.profile("Limestone", [(-8,84),(848,475),(848,491),(-8,100)], 0, 64)
    return m


def foliage():
    m = Model()
    for x, y, z, radius, mat in [
        (-19,7,-2,32,"Foliage"), (12,-12,-4,36,"Foliage"), (12,16,8,32,"Foliage"),
        (-10,-9,14,30,"FoliageBright"), (7,4,24,25,"FoliageBright")
    ]:
        PRIMITIVES.append_sphere_box(m.part(mat), OPTIONS, transform(x,y,z), radius, 3, 3, 3)
    for part in m.parts.values():
        ue.GeometryScript_Normals.set_per_face_normals(part)
    return m


def build():
    for name, create in [
        ("SM_EstateStoneArch",lambda:arch(False)), ("SM_KindergartenCrownArch",lambda:arch(True)),
        ("SM_IronGateLeaf",gate_leaf), ("SM_ArchedWindow",window), ("SM_RetroCarTrim",motor_trim),
        ("SM_StairParapet",stair_parapet), ("SM_TreeCrown",foliage)
    ]:
        asset = f"{ROOT}/Meshes/{name}"
        if not ue.EditorAssetLibrary.does_asset_exist(asset):
            create().save(asset)


if __name__ == "__main__":
    build()
