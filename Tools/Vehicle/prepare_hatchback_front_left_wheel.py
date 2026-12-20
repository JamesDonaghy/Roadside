"""Separate the front left wheel while preserving the Chaos wheel bones."""
from pathlib import Path
import argparse
import math
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

parser = argparse.ArgumentParser()
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
source = Path('ArtSource/Vehicle/RoadsideHatchbackRearHatch.blend').resolve()
blend = Path('ArtSource/Vehicle/RoadsideHatchbackFrontLeftWheel.blend').resolve()
folder = Path('Intermediate/VehicleSource').resolve()
body_fbx = folder / 'SK_RoadsideHatchbackFrontLeftWheelBody.fbx'
wheel_fbx = folder / 'SM_RoadsideHatchbackFrontLeftWheel.fbx'
if not args.overwrite and any(p.exists() for p in (blend, body_fbx, wheel_fbx)):
    raise RuntimeError('Output exists. Use --overwrite only to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
rig = bpy.data.objects['Armature']
group_index = body.vertex_groups['wheel_fl'].index
wheel_mesh = body.data.copy()
wheel_bm = bmesh.new()
wheel_bm.from_mesh(wheel_mesh)
deform = wheel_bm.verts.layers.deform.verify()
wheel_verts = [v for v in wheel_bm.verts if group_index in v[deform] and v[deform][group_index] > 0.99]
assert len(wheel_verts) == 80
bmesh.ops.delete(wheel_bm, geom=[v for v in wheel_bm.verts if v not in set(wheel_verts)], context='VERTS')
wheel_bm.to_mesh(wheel_mesh)
wheel_bm.free()
pivot = Vector((125, 77, 30))
wheel_mesh.transform(Matrix.Translation(-pivot))
# The original wheel is rotationally symmetric. Add lug details and a single
# valve marker so rotation is visible at low speeds.
detail_bm = bmesh.new()
detail_bm.from_mesh(wheel_mesh)
def add_wheel_detail(x, y, z, radius, material_index):
    transform = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    result = bmesh.ops.create_cone(detail_bm, cap_ends=True, cap_tris=False,
        segments=12, radius1=radius, radius2=radius, depth=0.8, matrix=transform)
    vertices = set(result['verts'])
    for face in detail_bm.faces:
        if all(v in vertices for v in face.verts):
            face.material_index = material_index

for index in range(5):
    angle = 2 * math.pi * index / 5
    add_wheel_detail(9 * math.cos(angle), 9.2, 9 * math.sin(angle), 1.3, 2)
add_wheel_detail(20, 8.7, 0, 2, 3)
detail_bm.to_mesh(wheel_mesh)
detail_bm.free()
wheel_mesh.update()
wheel = bpy.data.objects.new('RoadsideHatchbackFrontLeftWheel', wheel_mesh)
bpy.context.scene.collection.objects.link(wheel)
wheel.location = pivot

body_bm = bmesh.new()
body_bm.from_mesh(body.data)
deform = body_bm.verts.layers.deform.verify()
remove = [v for v in body_bm.verts if group_index in v[deform] and v[deform][group_index] > 0.99]
assert len(remove) == 80
bmesh.ops.delete(body_bm, geom=remove, context='VERTS')
body_bm.to_mesh(body.data)
body_bm.free()
body.data.update()
folder.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
settings = dict(use_selection=True, add_leaf_bones=False, bake_anim=False,
                axis_forward='-Y', axis_up='Z', apply_unit_scale=True,
                apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=str(body_fbx), object_types={'ARMATURE', 'MESH'},
    primary_bone_axis='Y', secondary_bone_axis='Z', use_armature_deform_only=True, **settings)
bpy.ops.object.select_all(action='DESELECT')
wheel.location = (0, 0, 0)
wheel.select_set(True)
bpy.context.view_layer.objects.active = wheel
bpy.ops.export_scene.fbx(filepath=str(wheel_fbx), object_types={'MESH'}, **settings)
print(f'Wrote {blend}, {body_fbx}, {wheel_fbx}')
