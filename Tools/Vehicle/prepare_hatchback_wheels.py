"""Separate all four wheel visuals while retaining the Chaos wheel bones."""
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
blend = Path('ArtSource/Vehicle/RoadsideHatchbackWheels.blend').resolve()
folder = Path('Intermediate/VehicleSource').resolve()
body_fbx = folder / 'SK_RoadsideHatchbackWheelsBody.fbx'
wheel_specs = [
    ('FrontLeft', 'wheel_fl', (125, 77, 30), 1),
    ('FrontRight', 'wheel_fr', (125, -77, 30), -1),
    ('RearLeft', 'wheel_rl', (-135, 77, 30), 1),
    ('RearRight', 'wheel_rr', (-135, -77, 30), -1),
]
wheel_fbxs = [folder / f'SM_RoadsideHatchback{name}Wheel.fbx' for name, *_ in wheel_specs]
outputs = [blend, body_fbx, *wheel_fbxs]
if not args.overwrite and any(p.exists() for p in outputs):
    raise RuntimeError('Output exists. Use --overwrite only to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
rig = bpy.data.objects['Armature']
wheel_objects = []

for label, group_name, pivot_tuple, outer_sign in wheel_specs:
    group_index = body.vertex_groups[group_name].index
    wheel_mesh = body.data.copy()
    wheel_bm = bmesh.new()
    wheel_bm.from_mesh(wheel_mesh)
    deform = wheel_bm.verts.layers.deform.verify()
    wheel_verts = [v for v in wheel_bm.verts if group_index in v[deform] and v[deform][group_index] > 0.99]
    if len(wheel_verts) != 80:
        raise RuntimeError(f'Expected 80 vertices for {group_name}, found {len(wheel_verts)}')
    selected = set(wheel_verts)
    bmesh.ops.delete(wheel_bm, geom=[v for v in wheel_bm.verts if v not in selected], context='VERTS')
    wheel_bm.to_mesh(wheel_mesh)
    wheel_bm.free()
    pivot = Vector(pivot_tuple)
    wheel_mesh.transform(Matrix.Translation(-pivot))
    detail_bm = bmesh.new()
    detail_bm.from_mesh(wheel_mesh)

    def add_wheel_detail(x, y, z, radius, material_index):
        transform = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        result = bmesh.ops.create_cone(detail_bm, cap_ends=True, cap_tris=False,
            segments=12, radius1=radius, radius2=radius, depth=0.8, matrix=transform)
        verts = set(result['verts'])
        for face in detail_bm.faces:
            if all(v in verts for v in face.verts):
                face.material_index = material_index

    for index in range(5):
        angle = 2 * math.pi * index / 5
        add_wheel_detail(9 * math.cos(angle), outer_sign * 9.2, 9 * math.sin(angle), 1.3, 2)
    add_wheel_detail(20, outer_sign * 8.7, 0, 2, 3)
    detail_bm.to_mesh(wheel_mesh)
    detail_bm.free()
    wheel_mesh.update()
    wheel = bpy.data.objects.new(f'RoadsideHatchback{label}Wheel', wheel_mesh)
    bpy.context.scene.collection.objects.link(wheel)
    wheel.location = pivot
    wheel_objects.append(wheel)

body_bm = bmesh.new()
body_bm.from_mesh(body.data)
deform = body_bm.verts.layers.deform.verify()
indices = {body.vertex_groups[group].index for _, group, _, _ in wheel_specs}
remove = [v for v in body_bm.verts if any(index in v[deform] and v[deform][index] > 0.99 for index in indices)]
if len(remove) != 320:
    raise RuntimeError(f'Expected 320 wheel vertices on chassis, found {len(remove)}')
bmesh.ops.delete(body_bm, geom=remove, context='VERTS')
body_bm.to_mesh(body.data)
body_bm.free()
body.data.update()
folder.mkdir(parents=True, exist_ok=True)
folder.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
settings = dict(use_selection=True, add_leaf_bones=False, bake_anim=False,
                axis_forward='-Y', axis_up='Z', apply_unit_scale=True,
                apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE')
for wheel, (label, _, pivot_tuple, _), filename in zip(wheel_objects, wheel_specs, wheel_fbxs):
    wheel.location = (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    wheel.select_set(True)
    bpy.context.view_layer.objects.active = wheel
    bpy.ops.export_scene.fbx(filepath=str(filename), object_types={'MESH'}, **settings)
    wheel.location = Vector(pivot_tuple)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=str(body_fbx), object_types={'ARMATURE', 'MESH'},
    primary_bone_axis='Y', secondary_bone_axis='Z', use_armature_deform_only=True, **settings)
print(f'Wrote {blend}, {body_fbx} and all four wheel FBXs')
