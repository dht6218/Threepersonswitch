"""Bake the Blender entrance into the existing level mesh, preserving its asset path."""
from pathlib import Path
import gzip
import json
import unreal as u

ROOT='/Game/Environment/ElevatedPlaza'
MESH=ROOT+'/Meshes/SM_EstateVehicleGate'
SHADER=ROOT+'/Materials/M_EstatePortal'
HERE=Path(__file__).resolve().parent
def portal_material():
    lib=u.EditorAssetLibrary
    ed=u.MaterialEditingLibrary
    if lib.does_asset_exist(SHADER):
        mat=lib.load_asset(SHADER)
        masks=[ed.get_material_property_input_node(mat,p) for p in (u.MaterialProperty.MP_ROUGHNESS,u.MaterialProperty.MP_METALLIC)]
        if all(node and any(ed.get_inputs_for_material_expression(mat,node)) for node in masks):
            return mat
        ed.delete_all_material_expressions(mat)
    else:
        mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_EstatePortal',ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    color=ed.create_material_expression(mat,u.MaterialExpressionVertexColor,-380,-140)
    assert ed.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
    packed=ed.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-620,90)
    packed.coordinate_index=1
    for i,prop in enumerate([u.MaterialProperty.MP_ROUGHNESS,u.MaterialProperty.MP_METALLIC]):
        mask=ed.create_material_expression(mat,u.MaterialExpressionComponentMask,-370,70+i*125)
        for channel in 'rgba': mask.set_editor_property(channel,channel=='rg'[i])
        assert ed.connect_material_expressions(packed,'',mask,'')
        assert ed.connect_material_property(mask,'',prop)
    ed.recompile_material(mat)
    assert lib.save_loaded_asset(mat,False)
    return mat

def booth_glass():
    path=ROOT+'/Materials/M_EstateBoothGlass'
    lib=u.EditorAssetLibrary
    if lib.does_asset_exist(path):
        return lib.load_asset(path)
    mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_EstateBoothGlass',ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE)
    ed=u.MaterialEditingLibrary
    tint=ed.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-250,-80)
    tint.constant=u.LinearColor(.13,.30,.31,1)
    assert ed.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
    for i,(prop,value) in enumerate([(u.MaterialProperty.MP_OPACITY,.22),(u.MaterialProperty.MP_ROUGHNESS,.16)]):
        node=ed.create_material_expression(mat,u.MaterialExpressionConstant,-250,60+i*100)
        node.r=value
        assert ed.connect_material_property(node,'',prop)
    ed.recompile_material(mat)
    assert lib.save_loaded_asset(mat,False)
    return mat

def build(archive='estate_portal',target=MESH):
    with gzip.open(HERE/(archive+'.mesh.json.gz'),'rt',encoding='utf-8') as f: data=json.load(f)
    palette=data['palette']
    vertices=data['vertices']
    glass_indices={i for i,(name,_,_) in enumerate(palette) if name=='Safety glass'}
    sections=[[] for _ in range(2 if glass_indices else 1)]
    for face in data['triangles']:
        sections[int(vertices[face[0]][6] in glass_indices)].append(face)
    tints=[u.LinearColor(*rgb,1) for _,rgb,_ in palette]
    parameters=[u.Vector2D(*pair) for _,_,pair in palette]
    dyn=u.DynamicMesh()
    for section,faces in enumerate(sections):
        used=sorted({idx for face in faces for idx in face});local={idx:i for i,idx in enumerate(used)}
        xyz=[];norms=[];uv=[];pbr=[];colors=[]
        for idx in used:
            x,y,z,nx,ny,nz,slot=vertices[idx]
            xyz.append(u.Vector(x,y,z));norms.append(u.Vector(nx,ny,nz))
            if abs(nz)>.7:coord=(x,y)
            elif abs(nx)>abs(ny):coord=(y,z)
            else:coord=(x,z)
            uv.append(u.Vector2D(coord[0]/100,coord[1]/100))
            pbr.append(parameters[slot]);colors.append(tints[slot])
        buf=u.GeometryScriptSimpleMeshBuffers(vertices=xyz,normals=norms,uv0=uv,uv1=pbr,vertex_colors=colors,
                triangles=[u.IntVector(*(local[i] for i in f)) for f in faces])
        u.GeometryScript_MeshEdits.append_buffers_to_mesh(dyn,buf,material_id=section)
    assert dyn.get_triangle_count()>=len(data['triangles'])*.97
    mats=[portal_material()]
    names=['Portal finish']
    if glass_indices:
        mats.append(booth_glass());names.append('Safety glass')
    lib=u.EditorAssetLibrary
    if lib.does_asset_exist(target):
        mesh=lib.load_asset(target)
    else:
        first=u.GeometryScriptCreateNewStaticMeshAssetOptions()
        first.enable_collision=True;first.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,target,first)
        assert result==u.GeometryScriptOutcomePins.SUCCESS,result
    opts=u.GeometryScriptCopyMeshToAssetOptions()
    opts.replace_materials=True;opts.new_materials=mats;opts.new_material_slot_names=names
    opts.generate_lightmap_u_vs=u.GeometryScriptGenerateLightmapUVOptions.DO_NOT_GENERATE_LIGHTMAP_U_VS
    _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dyn,mesh,opts,u.GeometryScriptMeshWriteLOD(),False)
    assert result==u.GeometryScriptOutcomePins.SUCCESS,result
    mesh.set_editor_property('static_materials',[u.StaticMaterial(material_interface=m,material_slot_name=n) for m,n in zip(mats,names)])
    mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert lib.save_loaded_asset(mesh,False)
    return mesh
if __name__=='__main__':build()
