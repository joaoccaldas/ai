"""Original furniture-room experiment using existing Gaudí/Scene Kit sources.

Geometry preparation only. No image renderer, external asset fetch or promotion.
"""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'studio/shared/procedural-assets'))
from studio.scene_kit.geometry import MeshBuilder
from studio.scene_kit.materials import surface
from procassets import surface as portable
from procassets.public_realm import community_table, community_table_parts
from procassets.interiors import upholstery_parts

parser = argparse.ArgumentParser()
parser.add_argument('--manifest', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--baseline', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.output.exists() or args.output.suffix != '.blend':
    raise ValueError('Use a fresh derived BLEND path')
started = time.perf_counter()
m = json.loads(args.manifest.read_text())
assert m['id'] == 'furniture-day-study-v1' and m['units'] == 'metres'
W,D,H=m['room']['width'],m['room']['depth'],m['room']['height']
atelier=m.get('architecture')=='atelier'
assert 4<=W<=16 and 4<=D<=16 and 2.5<=H<=5
inputs = {}
source_specs={**m['assets'],**m.get('contextAssets',{})}
for key, item in source_specs.items():
    raw = ROOT/item['path']
    assert not raw.is_symlink() and not any(p.is_symlink() for p in raw.parents if p!=ROOT and ROOT in p.parents)
    path = raw.resolve()
    assert ROOT in path.parents
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
    inputs[key] = path
source_seconds = time.perf_counter()-started
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
collection = bpy.data.collections.new('FurnitureDayStudy')
scene.collection.children.link(collection)

def material(name, color, roughness=.7, metal=0, role=None):
    mat, bs = surface(name,color,roughness,metal)
    if role: mat['finish_role'] = role
    return mat

linen = material('Day_Fabric',(.72,.68,.58),.9,role='fabric')
timber = material('Day_Timber',(.52,.36,.20),.74,role='timber')
paint = material('Day_Paint',(.29,.35,.30),.72,role='paint')
wall = material('Day_Plaster',(.67,.64,.56),.95,role='plaster')
stone = material('Day_Stone',(.59,.56,.49),.88,role='stone')
metal = material('Day_Metal',(.11,.12,.10),.48,.65,role='metal')
piping = material('Day_Piping',(.39,.36,.3),.85,role='piping')
if not args.baseline:
    portable.apply(linen,'woven',seed=19,size=512)
    portable.apply(timber,'oak_quiet_tintable' if atelier else 'oak_quiet',seed=93,size=512)
    for mat, strength in [(linen,.18),(timber,.12)]:
        next(n for n in mat.node_tree.nodes if n.type=='NORMAL_MAP').inputs['Strength'].default_value=strength
    # Wall normal only; avoid the earlier room's over-strong stone bump.
    portable.apply(wall,'stone',seed=12,size=256)
    bs = wall.node_tree.nodes['Principled BSDF']
    for link in list(bs.inputs['Base Color'].links):wall.node_tree.links.remove(link)
    next(n for n in wall.node_tree.nodes if n.type=='NORMAL_MAP').inputs['Strength'].default_value=.045
surface_seconds = time.perf_counter()-started-source_seconds

def boxes(name,parts,mats,bevel=0):
    builder=MeshBuilder()
    for point,size,slot in parts:builder.box(point,size,slot)
    obj=builder.object(name,collection,mats,smooth=False)
    if bevel and not args.baseline:
        mod=obj.modifiers.new('Edge highlights','BEVEL');mod.width=bevel;mod.segments=3
    return obj

floor=boxes('Day_Floor',[((0,0,-.055),(W+.1,D+.1,.11),0)],[timber])
floor['furniture_day_study']=1
floor['study_id']=m['id']
floor['study_recipe']=json.dumps(m,separators=(',',':'))
floor['recipe_sha256']=hashlib.sha256(args.manifest.read_bytes()).hexdigest()
floor['representation']='independent-original-furniture-study'
# Room is deliberately cut away at the front. The east side is mostly window.
boxes('Day_Walls',[((-W/2-.06,0,H/2),(.12,D+.1,H),0),((0,D/2+.06,H/2),(W+.24,.12,H),0)],[wall])
boxes('Day_Window',[((W/2+.03,0,.15),(.06,D+.1,.3),0),((W/2+.03,0,H-.09),(.06,D+.1,.18),0)]+[((W/2+.03,y,H/2),(.045,.045,H-.3),0) for y in [-D/2,.7,D/2]],[paint],.004)
window_seat=boxes('Day_WindowSeat',[((W/2-.3,.6,.39),(.56,2.6,.12),0),((W/2-.3,-.55,.18),(.5,.09,.36),0),((W/2-.3,1.75,.18),(.5,.09,.36),0)],[stone],.012)
boxes('Day_Skirting',[((-W/2+.025,0,.055),(.035,D,.11),0),((0,D/2-.025,.055),(W,.035,.11),0)],[paint],.002)
if atelier:
    # The large room has an architectural rhythm and a real secondary use zone.
    # One batched louvre mesh provides depth and daylight shadows, not more lights.
    boxes('Day_CeilingRaft',[((0,D/2-.55,H-.08),(W,1.1,.16),0),((-W/2+.45,0,H-.08),(.9,D,.16),0)],[wall],.012)
    boxes('Day_TimberScreen',[((-W/2+.075,-1.2+i*.14,1.55),(.065,.035,2.5),0) for i in range(26)],[timber],.004)
    boxes('Day_Terrace',[((W/2+.9,0,-.09),(1.7,D,.14),0)],[stone],.012)
    boxes('Day_ExteriorFins',[((W/2+1.65,y,H/2),(.08,.055,H),0) for y in [-3.3,-2.2,-1.1,0,1.1,2.2,3.3]],[timber],.005)
    boxes('Day_ExteriorEave',[((W/2+.9,0,H+.05),(1.8,D+.2,.12),0)],[paint],.008)
    boxes('Day_EntryThreshold',[((0,-D/2-1.1,-.055),(W,2.2,.11),0)],[timber])
    ceiling=boxes('Day_InteriorCeiling',[((0,0,H+.025),(W,D,.05),0)],[wall])
    ceiling['inspection_ceiling']=1
    ceiling['inspection_no_shadow']=1 # Artistic fill, not a daylight simulation.
    boxes('Day_LoungeTable',[((-2.6,.7,.33),(1.1,.65,.06),0),((-2.6,.7,.15),(.42,.38,.3),1)],[stone,timber],.015)
    boxes('Day_DisplayConsole',[((2.65,3.24,.84),(2.6,.5,.06),0),((1.5,3.24,.405),(.06,.44,.81),1),((3.8,3.24,.405),(.06,.44,.81),1)],[stone,metal],.008)
    for key,at in [('display_vase',(2.25,3.24,.87)),('display_lantern',(3.15,3.24,.87))]:
        if key not in inputs:continue
        before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(inputs[key]));imported=set(bpy.data.objects)-before
        parent=bpy.data.objects.new('DayContext_'+key,None);collection.objects.link(parent)
        for obj in imported:
            if obj.parent not in imported:obj.parent=parent
            if obj.type=='MESH':
                for slot in obj.material_slots:
                    if slot.material and 'timber' in slot.material.name.lower():slot.material=timber
        parent.location=at;parent['reuse_source_sha256']=source_specs[key]['sha256'];parent['representation']='reused-context-study'
groups={}
for key in ['sofa','chair','lamp','planter']:
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(inputs[key]))
    imported=set(bpy.data.objects)-before
    roots=[o for o in imported if o.parent not in imported]
    parent=bpy.data.objects.new('DayItem_'+key,None);collection.objects.link(parent)
    for obj in roots:obj.parent=parent
    parent['source_sha256']=m['assets'][key]['sha256']
    parent['furniture_item']=key
    parent['reuse_decision']=m['assets'][key]['decision']
    for obj in imported:
        if obj.type!='MESH':continue
        for slot in obj.material_slots:
            name=slot.material.name.lower() if slot.material else ''
            if 'fabric' in name:slot.material=linen
            elif 'timber' in name:slot.material=timber
            elif 'shade' in name:slot.material=paint
            elif 'steel' in name:slot.material=metal
    if key in ('sofa','chair') and not args.baseline:
        # Retain the old imported version in the preserved baseline, not inside
        # the refined candidate. Original source files are never saved/changed.
        for obj in list(parent.children_recursive):bpy.data.objects.remove(obj,do_unlink=True)
        for name,bm,slot in upholstery_parts('sofa' if key=='sofa' else 'chair',sofa_width=m.get('upholstery',{}).get('sofaWidth',1.8),detailed=m.get('upholstery',{}).get('detailed',False)):
            mesh=bpy.data.meshes.new('Day_'+key+'_'+name);bm.to_mesh(mesh);bm.free()
            obj=bpy.data.objects.new('Day_'+key+'_'+name,mesh);collection.objects.link(obj);obj.parent=parent
            mesh.materials.append(linen if slot==0 else piping if slot==2 else timber)
            obj['furniture_part']=name
        parent['reuse_decision']='ADAPT_SOURCE_DESIGN'
    groups[key]=parent
# Existing chair geometry is linked, not copied into another mesh datablock.
parent=bpy.data.objects.new('DayItem_guest_chair',None);collection.objects.link(parent)
copies={o:o.copy() for o in groups['chair'].children_recursive}
for old,obj in copies.items():
    collection.objects.link(obj);obj.parent=copies.get(old.parent,parent)
parent['source_sha256']=m['assets']['chair']['sha256'];parent['furniture_item']='guest_chair';parent['reuse_decision']='LINKED_INSTANCE'
groups['guest_chair']=parent
# Adapt the owning table generator to the study size, without scaling a product.
bm=community_table(**m['adaptations']['table']['params'])
mesh=bpy.data.meshes.new('Day_TableMesh');bm.to_mesh(mesh);bm.free()
table=bpy.data.objects.new('Day_TableSurface',mesh);collection.objects.link(table)
mesh.materials.append(timber);mesh.materials.append(metal)
mod=table.modifiers.new('Table edge','BEVEL');mod.width=.004 if not args.baseline else 0;mod.segments=3
parent=bpy.data.objects.new('DayItem_table',None);collection.objects.link(parent);table.parent=parent
parent['source_sha256']=m['assets']['table']['sha256'];parent['furniture_item']='table';parent['reuse_decision']='ADAPT_EXISTING_GENERATOR'
groups['table']=parent
if m.get('partsStudy'):
    bpy.data.objects.remove(table,do_unlink=True)
    for name,bm,slot in community_table_parts(**m['adaptations']['table']['params']):
        mesh=bpy.data.meshes.new('Day_Table_'+name);bm.to_mesh(mesh);bm.free()
        obj=bpy.data.objects.new('Day_Table_'+name,mesh);collection.objects.link(obj);obj.parent=parent
        mesh.materials.append(timber if slot==0 else metal);obj['furniture_part']=name
# New generic shelf uses the existing Scene Kit box composition, not a new library.
shelf=boxes('Day_ShelfPanels',[((x,0,.825),(.018,.34,1.65),0) for x in [-.891,-.3,.3,.891]]+[ ((0,0,z),(1.8,.34,.018),0) for z in [.009,.55,1.1,1.641] ],[paint],.003)
parent=bpy.data.objects.new('DayItem_shelf',None);collection.objects.link(parent);shelf.parent=parent
parent['furniture_item']='shelf';parent['reuse_decision']='NEW_SCENE_KIT_COMPOSITION'
groups['shelf']=parent
if m.get('partsStudy'):
    bpy.data.objects.remove(shelf,do_unlink=True)
    for i,x in enumerate([-.891,-.3,.3,.891]):
        obj=boxes('Day_Shelf_upright_'+str(i),[((x,0,.825),(.018,.34,1.65),0)],[paint],.003);obj.parent=parent;obj['furniture_part']='upright_'+str(i)
    for i,z in enumerate([.009,.55,1.1,1.641]):
        obj=boxes('Day_Shelf_board_'+str(i),[((0,0,z),(1.8,.34,.018),0)],[paint],.003);obj.parent=parent;obj['furniture_part']='board_'+str(i)
# A few original books provide scale; they remain contextual geometry.
bookmats=[material('Day_Book_'+str(i),c,.9) for i,c in enumerate([(.36,.16,.08),(.55,.52,.42),(.12,.21,.19)])]
book=boxes('Day_ContextBooks',[((-.75+i*.07,0,.69),(.045,.22,.25+(i%3)*.025),i%3) for i in range(5)]+[((.42,.02,.59),(.3,.21,.045),1)],[*bookmats],.001)
book.parent=parent
if m.get('partsStudy'):book['furniture_part']='context_books'
# Original wall art, no external image or third-party content.
art=boxes('Day_Art', [((-.15,2.285,2.16),(1.1,.025,.65),0),((-.37,2.265,2.08),(.28,.018,.38),1),((.05,2.264,2.3),(.44,.018,.15),2)],[stone,*bookmats[:2]],.003)
art['style_legacy_art']=1
# Source-authored scene ingredients, not six copied rooms. All furniture and its
# checked footprints stay unchanged. Low rugs are below the chair sweep; vessels
# sit on the shelf; wall pieces are above it. None implies a whole-room fit check.
style_mats=[material('Day_Style_'+role,(.5,.4,.3),.9,role=role) for role in ['rug','accent','art']]
for style_id,profile in m.get('styles',{}).items():
    kit=bpy.data.objects.new('DayStyle_'+style_id,None);collection.objects.link(kit)
    kit['furniture_style']=style_id
    rug=MeshBuilder();rug.box((-.65,-.15,.007),(2.8,2.5,.012),0)
    pattern=profile['decoration']
    if pattern in ('grid','sun','blocks'):
        for i in range(7):
            rug.box((-.65,-1.18+i*.34,.014),(2.65,.035 if pattern!='blocks' else .085,.002),1)
    elif pattern=='slats':
        for x in [-1.9,.6]:rug.box((x,-.15,.014),(.045,2.4,.002),1)
    else:
        for i in range(3):rug.box((-.65,-1.1+i*.95,.014),(2.65,.018,.002),1)
    obj=rug.object('DayStyle_'+style_id+'_rug',collection,style_mats,smooth=False);obj.parent=kit
    if atelier:obj.location=(-1.7,.8,0)
    relief=MeshBuilder()
    relief.box((-.1,2.285,2.18),(1.3,.025,.78),0)
    if pattern=='slats':
        for i in range(11):relief.box((-.65+i*.11,2.255,2.18),(.028,.035,.64),1)
    elif pattern=='grid':
        for i in range(5):relief.box((-.65+i*.27,2.25,2.18),(.018,.04,.68),2)
        for z in [1.9,2.18,2.46]:relief.box((-.1,2.25,z),(1.14,.04,.018),2)
    elif pattern in ('arc','sun'):
        pts=[(-.1+.43*math.cos(i*math.pi/48),2.25,2.04+.43*math.sin(i*math.pi/48)) for i in range(49)]
        relief.tube(pts,[.07]*len(pts),1,sides=12)
        if pattern=='sun':
            for i in range(9):
                a=i*math.pi/8
                pts=[(-.1+r*math.cos(a),2.25,2.04+r*math.sin(a)) for r in [.54,.65]]
                relief.tube(pts,[.012,.012],2,sides=8)
    elif pattern=='leaf':
        for i in range(7):
            a=(i-3)*.35
            relief.ellipsoid((-.1+.38*math.sin(a),2.24,2.02+.3*math.cos(a)),(.09,.025,.21),1 if i%2 else 2,rings=10,sides=20)
    else:
        for x,z,w,h in [(-.45,2.13,.25,.48),(-.08,2.34,.32,.22),(.3,2.02,.24,.28)]:
            relief.box((x,2.25,z),(w,.045,h),1 if x<0 else 2)
    obj=relief.object('DayStyle_'+style_id+'_relief',collection,style_mats,smooth=False);obj.parent=kit
    if atelier:obj.location=(-.3,D/2-2.3,.15)
    vessel=MeshBuilder()
    # Continuous segmented profiles on the shelf top; no zero-radius cap faces.
    profiles={'slats':[(0,.13),(.035,.16),(.09,.14),(.1,.125)],
              'grid':[(0,.075),(.22,.075)],
              'arc':[(0,.07),(.09,.15),(.20,.12),(.25,.055),(.28,.055)],
              'sun':[(0,.075),(.07,.12),(.20,.135),(.25,.085),(.28,.085)],
              'leaf':[(0,.11),(.06,.14),(.17,.16),(.20,.15)],
              'blocks':[(0,.12),(.045,.12),(.065,.065),(.20,.065)]}
    points=[(.58,2.08,1.652+z) for z,r in profiles[pattern]]
    vessel.tube(points,[r for z,r in profiles[pattern]],1,sides=64)
    obj=vessel.object('DayStyle_'+style_id+'_vessel',collection,style_mats,smooth=True);obj.parent=kit
    if atelier:obj.location=(-.3,D/2-2.3,0)
for key,parent in groups.items():
    x,y,z,a=m['layouts']['work']['poses'][key]
    parent.location=(x,y,z);parent.rotation_euler.z=math.radians(a)
if m.get('partsStudy'):
    bpy.context.view_layer.update()
    for key in ['sofa','chair','table','shelf']:
        parent=groups[key];part_groups={}
        for obj in parent.children_recursive:
            if obj.type!='MESH':continue
            name=obj.get('furniture_part')
            if not name:raise ValueError('Every study component needs a semantic identity')
            points=[Vector(c) for c in obj.bound_box];c=sum(points,Vector())/8
            if key in ('sofa','chair'):
                group='supports' if name.startswith('leg') else 'cushions' if name.startswith(('seat','back_1','back_2','back_3')) else 'shell'
                dx=math.copysign(.32,c.x) if abs(c.x)>.05 else 0
                dy=.35 if group=='cushions' else -.15 if group=='shell' else math.copysign(.15,c.y)
                dz=.42 if group=='cushions' else -.16 if group=='supports' else .08
            elif key=='table':
                group='top' if name=='top' else 'feet' if name.startswith('foot') else 'frame'
                dx=math.copysign(.26,c.x) if abs(c.x)>.05 else 0;dy=math.copysign(.22,c.y) if abs(c.y)>.05 else 0;dz=.4 if group=='top' else -.12 if group=='feet' else 0
            else:
                group='uprights' if name.startswith('upright') else 'boards' if name.startswith('board') else 'context'
                dx=math.copysign(.34,c.x) if group=='uprights' else 0;dy=.35 if group=='boards' else -.25 if group=='context' else 0;dz=.12
            obj['part_id']=key+':'+name;obj['part_group']=group
            obj['part_explode_world_gltf']=[dx,dz,-dy]
            part_groups.setdefault(group,[]).append(obj['part_id'])
        descriptions={
          'shell':'The upholstered base, arms and rear frame define this original design.',
          'supports':'Four modelled legs support the study; attachment hardware is not specified.',
          'cushions':'Separate seat and back cushions include fine seam geometry.',
          'top':'The top is a separate timber region; its material can change without rebuilding the frame.',
          'frame':'Separate legs, bearers and rails show the design structure; joints are not engineering-approved.',
          'feet':'Foot pads are visual study components, not verified spare parts.',
          'uprights':'Four upright panels define the shelf bays; no wall-anchor system is modelled.',
          'boards':'Four shelf boards are separated for visual explanation; fasteners and assembly order are unverified.',
          'context':'Books provide scale and are not structural furniture parts.'}
        parent['furniture_parts_guide']=json.dumps(dict(schema='original-furniture-parts-v1',item=key,representation='Original visual-component study; not IKEA furniture',verifiedAssembly=False,groups=[dict(id=g,label=g.capitalize(),description=descriptions[g],partIds=ids) for g,ids in part_groups.items()]),separators=(',',':'))

def camera(name,point,target,lens):
    data=bpy.data.cameras.new(name);data.lens=lens;data.clip_start=.03;data.clip_end=100
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.location=point
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj
scene.camera=camera('FurnitureArrival',(1.2,-2.3,1.55),(-2.7,.8,1.05),25) if atelier else camera('FurnitureArrival',(5.5,-7,4.8),(-.1,.3,.85),30)
camera('FurnitureDetail',(1,-2.4,1.7),(-3.7,.7,.65),34) if atelier else camera('FurnitureDetail',(3,-3,2.2),(-1,.3,.7),36)
camera('FurniturePlan',(0,-.01,15 if atelier else 9),(0,0,0),34)
camera('FurnitureSofa',(-1.1,-.7,1.15),(-3.65,.6,.62),48) if atelier else camera('FurnitureSofa',(.6,-2,1.5),(-2.2,.3,.55),42)
if atelier:
    camera('FurnitureOverview',(9.5,-11,8),(-.2,.5,1),32)
    camera('FurnitureDining',(.1,-2.8,1.6),(2.7,1,.85),30)
    camera('FurnitureGallery',(2,-.8,1.6),(1.3,3.1,1.4),32)
bpy.context.view_layer.update()
contact=[];bounds={}
for key,parent in groups.items():
    points=[parent.matrix_world.inverted()@o.matrix_world@Vector(c) for o in parent.children_recursive if o.type=='MESH' for c in o.bound_box]
    low=[min(p[i] for p in points) for i in range(3)];high=[max(p[i] for p in points) for i in range(3)]
    bounds[key]={'min':low,'max':high}
    if key!='lamp':assert abs(low[2])<.006,(key,low[2])
    contact.append({'item':key,'localLowestZ':low[2],'support':'ceiling attachment' if key=='lamp' else 'floor'})
points=[window_seat.matrix_world@Vector(c) for c in window_seat.bound_box]
bounds['window_seat']={'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]}
if atelier:
    for key,name in [('lounge_table','Day_LoungeTable'),('display_console','Day_DisplayConsole')]:
        obj=bpy.data.objects[name];points=[obj.matrix_world@Vector(c) for c in obj.bound_box]
        bounds[key]={'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]}
# Tiny, constant material regions share generated image resources. No texture is
# baked with the room's shadows or illumination.
meshes=[o for o in scene.objects if o.type=='MESH']
for obj in meshes:
    if not args.baseline:
        portable.box_uv(obj,metres=.12 if any(s.material==linen for s in obj.material_slots) else .8)
        obj.data.uv_layers.active.name='UVMap';obj.data.uv_layers.active.active_render=True
    assert all(math.isfinite(c) for v in obj.data.vertices for c in v.co)
    evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
    try:assert all(p.area>1e-12 for p in mesh.polygons),obj.name
    finally:evaluated.to_mesh_clear()
floor['study_bounds']=json.dumps(bounds,separators=(',',':'))
geometry_seconds=time.perf_counter()-started-source_seconds-surface_seconds
args.output.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
bpy.ops.wm.save_as_mainfile(filepath=str(args.output))
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==source_specs[k]['sha256'] for k,p in inputs.items())
receipt={'schemaVersion':1,'state':'furniture-room-candidate','variant':'baseline' if args.baseline else 'mapped-surfaces','manifestSha256':hashlib.sha256(args.manifest.read_bytes()).hexdigest(),'builderSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'interiorsSourceSha256':hashlib.sha256((ROOT/'studio/shared/procedural-assets/procassets/interiors.py').read_bytes()).hexdigest(),'surfaceSourceSha256':hashlib.sha256((ROOT/'studio/shared/procedural-assets/procassets/surface.py').read_bytes()).hexdigest(),'sources':m['assets'],'bounds':bounds,'contactChecks':contact,'meshObjects':len(meshes),'uniqueMeshDatablocks':len({o.data.as_pointer() for o in meshes}),'seconds':time.perf_counter()-started,'phaseSeconds':{'inputChecks':source_seconds,'materialPreparation':surface_seconds,'geometryAndChecks':geometry_seconds},'blenderVersion':bpy.app.version_string,'outputSha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),'sourcePreserved':True,'rendered':False,'productionAccepted':False}
receipt['contextSources']=m.get('contextAssets',{})
receipt['publicRealmSourceSha256']=hashlib.sha256((ROOT/'studio/shared/procedural-assets/procassets/public_realm.py').read_bytes()).hexdigest()
args.output.with_suffix('.assembly.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('FURNITURE_DAY',json.dumps({'variant':receipt['variant'],'seconds':receipt['seconds'],'meshObjects':len(meshes),'rendered':False}))
