"""Portable glTF PBR approximation from evaluated copies; source objects untouched."""
import hashlib
import json
import math
import bpy


def _reviewed_images(material):
    """Accept only the existing source-owned, hash-marked UV PBR graph."""
    if not material.use_nodes or not material.get('reviewed_texture_id'):
        raise ValueError('Image material requires a reviewed source identity')
    tree=material.node_tree
    allowed={'ShaderNodeBsdfPrincipled','ShaderNodeOutputMaterial','ShaderNodeTexCoord','ShaderNodeTexImage','ShaderNodeNormalMap'}
    if any(node.bl_idname not in allowed for node in tree.nodes):
        raise ValueError('Unsupported image material graph')
    bs=[node for node in tree.nodes if node.type=='BSDF_PRINCIPLED']
    if len(bs)!=1:raise ValueError('One source Principled material required')
    def upstream(socket,kind):
        if len(socket.links)!=1 or socket.links[0].from_node.type!=kind:
            raise ValueError('Unsupported image PBR connection')
        return socket.links[0].from_node
    bs=bs[0];normal=upstream(bs.inputs['Normal'],'NORMAL_MAP')
    if normal.space!='TANGENT':raise ValueError('Tangent normal map required')
    roles={'baseColor':upstream(bs.inputs['Base Color'],'TEX_IMAGE'),
           'roughness':upstream(bs.inputs['Roughness'],'TEX_IMAGE'),
           'normal':upstream(normal.inputs['Color'],'TEX_IMAGE')}
    images=[]
    for role,node in roles.items():
        uv=upstream(node.inputs['Vector'],'TEX_COORD')
        if node.inputs['Vector'].links[0].from_socket.name!='UV' or node.projection!='FLAT' or node.extension!='REPEAT':
            raise ValueError('Reviewed images require repeating authored UVs')
        image=node.image
        expected=image.get('reviewed_map_sha256') if image else None
        if not image or not image.packed_file or not isinstance(expected,str):
            raise ValueError('Hash-qualified packed reviewed image required')
        raw=bytes(image.packed_file.data)
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Reviewed packed image changed')
        if image.colorspace_settings.name!=('sRGB' if role=='baseColor' else 'Non-Color'):
            raise ValueError('Image colour/data space differs from reviewed role')
        images.append({'role':role,'sha256':expected,'bytes':len(raw),'size':list(image.size)})
    linked={socket.name for socket in bs.inputs if socket.is_linked}
    if linked!={'Base Color','Roughness','Normal'}:raise ValueError('Unrepresented material inputs')
    outputs=[node for node in tree.nodes if node.type=='OUTPUT_MATERIAL' and node.is_active_output]
    if len(outputs)!=1 or upstream(outputs[0].inputs['Surface'],'BSDF_PRINCIPLED')!=bs:
        raise ValueError('Reviewed material output differs')
    if outputs[0].inputs['Displacement'].is_linked or outputs[0].inputs['Volume'].is_linked:
        raise ValueError('Displacement and volume need separate qualification')
    return {'sourceName':material.name,'textureId':material['reviewed_texture_id'],
            'normalStrength':normal.inputs['Strength'].default_value,'images':images}


def export_glb(path,objects,world_to_asset=None,cameras=(),image_materials=()):
    """Bake modifiers/curves to temporary copies; preserve shared meshes when possible.

    Procedural texture graphs are intentionally reduced to constant PBR factors.
    This is a geometry preview; faithful surfaces need a separate texture bake.
    """
    objects=tuple(objects);image_materials=tuple(image_materials)
    if any(not isinstance(name,str) for name in image_materials):raise ValueError('Image material names must be strings')
    if len(set(image_materials))!=len(image_materials):raise ValueError('Duplicate image material selection')
    used={slot.material.name for obj in objects for slot in obj.material_slots if slot.material}
    if any(name not in used for name in image_materials):raise ValueError('Image material not used by selected objects')
    image_records={name:_reviewed_images(bpy.data.materials[name]) for name in image_materials}
    cameras=tuple(cameras)
    if any(getattr(c,'type',None)!='CAMERA' for c in cameras):
        raise ValueError('Camera selections must contain authored cameras')
    if len({c.name for c in cameras})!=len(cameras):
        raise ValueError('Camera selections must be unique')
    for camera in cameras:
        if camera.type!='CAMERA' or camera.data.type!='PERSP':
            raise ValueError('Only authored perspective cameras are supported')
        if abs(camera.data.shift_x)>1e-8 or abs(camera.data.shift_y)>1e-8:
            raise ValueError('Off-axis camera shifts cannot be represented by this glTF handoff')
        name='PORTABLE_CAMERA_'+camera.name
        if name in bpy.data.objects or name in bpy.data.cameras:
            raise ValueError('Portable camera name already exists: '+name)
    if cameras and world_to_asset is not None:
        basis=world_to_asset.to_3x3();gram=basis.transposed()@basis
        if max(abs(gram[i][j]-(1 if i==j else 0)) for i in range(3) for j in range(3))>1e-6 or abs(basis.determinant()-1)>1e-6:
            raise ValueError('Authored cameras require a rigid, non-mirrored export transform')
    camera_data=[];camera_records=[]
    temp=bpy.data.collections.new('SK_TEMP_EXPORT')
    bpy.context.scene.collection.children.link(temp)
    deps=bpy.context.evaluated_depsgraph_get();copies=[];meshes={};materials={}
    selected=list(bpy.context.selected_objects)
    active=bpy.context.view_layer.objects.active
    try:
        for src in objects:
            if src.type not in ['MESH','CURVE','FONT','SURFACE']:continue
            # Object material overrides can differ even when the base mesh is shared.
            # Modified/shape-key meshes may depend on object-specific evaluation.
            slots=tuple(s.material for s in src.material_slots)
            key=(src.data.name,tuple(m.name if m else None for m in slots),
                 src.name if src.modifiers or getattr(src.data,'shape_keys',None) else None)
            if key not in meshes:
                mesh=bpy.data.meshes.new_from_object(src.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
                meshes[key]=mesh  # Cleanup must also own failures during UV/material validation.
                for i,source_mat in enumerate(slots):
                    if not source_mat:continue
                    if source_mat.name in image_records:
                        if not mesh.uv_layers.active:raise ValueError('Reviewed image material user lacks authored UVs: '+src.name)
                        uv=mesh.uv_layers.active.data
                        faces=[face for face in mesh.polygons if face.material_index==i]
                        for face in faces:
                            points=[uv[index].uv for index in face.loop_indices]
                            if any(not math.isfinite(value) for point in points for value in point):raise ValueError('Nonfinite reviewed UVs')
                            area=abs(sum(points[j].x*points[(j+1)%len(points)].y-points[(j+1)%len(points)].x*points[j].y for j in range(len(points))))/2
                            if area<1e-12:raise ValueError('Collapsed reviewed UV face: '+src.name)
                        if source_mat.name not in materials:
                            mat=source_mat.copy();mat.name='WEB_'+source_mat.name
                            mat['material_status']='reviewed UV image PBR handoff; source appearance acceptance remains separate'
                            materials[source_mat.name]=mat
                        mesh.materials[i]=materials[source_mat.name]
                        continue
                    if source_mat.name not in materials:
                        mat=bpy.data.materials.new('WEB_'+source_mat.name);mat.use_nodes=True
                        mat.diffuse_color=source_mat.diffuse_color
                        bs=mat.node_tree.nodes.get('Principled BSDF')
                        bs.inputs['Base Color'].default_value=source_mat.diffuse_color
                        bs.inputs['Roughness'].default_value=source_mat.roughness
                        bs.inputs['Metallic'].default_value=source_mat.metallic
                        if source_mat.use_nodes:
                            source_bs=source_mat.node_tree.nodes.get('Principled BSDF')
                            if source_bs:
                                for attr in ['Base Color','Roughness','Metallic','Transmission Weight','Coat Weight','Coat Roughness','IOR']:
                                    if not source_bs.inputs[attr].is_linked:bs.inputs[attr].default_value=source_bs.inputs[attr].default_value
                        mat['material_status']='constant PBR approximation; procedural textures not baked'
                        materials[source_mat.name]=mat
                    mesh.materials[i]=materials[source_mat.name]
                if image_records:
                    # Blender exports tangents globally. Omit unused UVs only on
                    # temporary constant-only meshes, preventing invalid tangents
                    # from degenerate UVs unrelated to the reviewed normal maps.
                    uses_images=any(m in [materials[name] for name in image_records if name in materials] for m in mesh.materials)
                    if not uses_images:
                        while mesh.uv_layers:mesh.uv_layers.remove(mesh.uv_layers[0])
                    else:
                        uv=mesh.uv_layers.active.data
                        for face in mesh.polygons:
                            points=[uv[index].uv for index in face.loop_indices]
                            area=abs(sum(points[j].x*points[(j+1)%len(points)].y-points[(j+1)%len(points)].x*points[j].y for j in range(len(points))))/2
                            if any(not math.isfinite(v) for point in points for v in point) or area<1e-12:
                                raise ValueError('All faces of an image-mapped mesh need finite, noncollapsed UVs')
                meshes[key]=mesh
            obj=bpy.data.objects.new(src.name,meshes[key]);temp.objects.link(obj)
            obj.matrix_world=(world_to_asset@src.matrix_world if world_to_asset is not None else src.matrix_world.copy())
            for k in src.keys():obj[k]=src[k]
            obj['source_object_name']=src.name
            copies.append(obj)
        for source_camera in cameras:
            name='PORTABLE_CAMERA_'+source_camera.name
            data=source_camera.data.copy();data.name=name;camera_data.append(data)
            obj=bpy.data.objects.new(name,data);temp.objects.link(obj)
            obj.matrix_world=(world_to_asset@source_camera.matrix_world if world_to_asset is not None else source_camera.matrix_world.copy())
            obj['source_camera_name']=source_camera.name
            obj['camera_status']='authored source pose and lens; depth of field is not reproduced'
            copies.append(obj)
            camera_records.append({'source_name':source_camera.name,'portable_name':obj.name,
                'lens_mm':data.lens,'sensor_width_mm':data.sensor_width,'sensor_height_mm':data.sensor_height,
                'sensor_fit':data.sensor_fit,'clip_start_m':data.clip_start,'clip_end_m':data.clip_end,
                'source_matrix_world':[list(row) for row in source_camera.matrix_world],
                'export_matrix_world':[list(row) for row in obj.matrix_world]})
        bpy.ops.object.select_all(action='DESELECT')
        for obj in copies:obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,use_active_scene=True,
                                  export_apply=False,export_cameras=bool(cameras),export_lights=False,
                                  export_animations=False,export_extras=True,export_tangents=bool(image_materials))
        return {'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'status':'PBR_APPROXIMATION_NOT_CYCLES_EQUIVALENT','nodes':len(copies),'unique_meshes':len(meshes),
                'curve_policy':'evaluated mesh copies','shared_meshes_preserved':True,'cameras':camera_records,
                'reviewed_image_materials':list(image_records.values()),'material_policy':'reviewed-image-PBR plus constant approximations' if image_records else 'constant PBR approximation',
                'uv_policy':'Retain reviewed-map UVs; omit unused UVs on temporary constant-only meshes' if image_records else 'legacy UV export'}
    finally:
        # Only new transient datablocks made in this function are removed.
        for obj in copies:bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(temp)
        for data in camera_data:
            if data.users==0:bpy.data.cameras.remove(data)
        for mesh in meshes.values():
            if mesh.users==0:bpy.data.meshes.remove(mesh)
        for mat in materials.values():
            if mat.users==0:bpy.data.materials.remove(mat)
        for obj in selected:
            if obj.name in bpy.context.view_layer.objects:obj.select_set(True)
        if active and active.name in bpy.context.view_layer.objects:
            bpy.context.view_layer.objects.active=active
