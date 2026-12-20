"""Separate the rear hatch from the hatchback chassis in Blender."""
from pathlib import Path
import argparse
import sys
import bpy
import bmesh
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
source = Path('ArtSource/Vehicle/RoadsideHatchbackRearRightDoor.blend').resolve()
blend = Path('ArtSource/Vehicle/RoadsideHatchbackRearHatch.blend').resolve()
folder = Path('Intermediate/VehicleSource').resolve()
body_fbx = folder / 'SK_RoadsideHatchbackRearHatchBody.fbx'
door_fbx = folder / 'SM_RoadsideHatchbackRearHatch.fbx'
if not args.overwrite and any(p.exists() for p in (blend, body_fbx, door_fbx)):
    raise RuntimeError('Output exists. Use --overwrite only if you intend to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
rig = bpy.data.objects['Armature']
bm = bmesh.new()
bm.from_mesh(body.data)

def is_hatch_face(face):
    points = [v.co for v in face.verts]
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    zs = [p.z for p in points]
    # The three rear body surfaces and the rear glass form the hatch.
    if face.material_index == 0:
        return min(xs) >= -207.01 and max(xs) <= -110.99 and min(zs) >= 71.99 and min(ys) < -74.99 and max(ys) > 74.99
    return face.material_index == 1 and min(xs) >= -166.01 and max(xs) <= -114.99 and min(zs) >= 133.99

hatch_faces = [f for f in bm.faces if is_hatch_face(f)]
if len(hatch_faces) != 4:
    raise RuntimeError(f'Expected four hatch surfaces, found {len(hatch_faces)}')
pivot = Vector((-173, 0, 119))
vertices, polygons, material_ids = [], [], []
vertex_map = {}

def vertex_index(point):
    key = tuple(round(v, 5) for v in point)
    if key not in vertex_map:
        vertex_map[key] = len(vertices)
        vertices.append(tuple(Vector(point) - pivot))
    return vertex_map[key]

def add_face(points, material):
    polygons.append(tuple(vertex_index(p) for p in points))
    material_ids.append(material)

for face in hatch_faces:
    points = [v.co.copy() for v in face.verts]
    if face.material_index == 1 and face.normal.z < 0:
        points.reverse()
    add_face(points, face.material_index)
for face in hatch_faces:
    bm.faces.remove(face)
bm.to_mesh(body.data)
bm.free()
body.data.update()

mesh = bpy.data.meshes.new('RoadsideHatchbackRearHatch')
mesh.from_pydata(vertices, [], polygons)
for material in body.data.materials:
    mesh.materials.append(material)
for poly, material in zip(mesh.polygons, material_ids):
    poly.material_index = material
mesh.update()
uv = mesh.uv_layers.new(name='UVMap')
for poly in mesh.polygons:
    axis = max(range(3), key=lambda i: abs(poly.normal[i]))
    axes = [i for i in range(3) if i != axis]
    for index in poly.loop_indices:
        point = mesh.vertices[mesh.loops[index].vertex_index].co
        uv.data[index].uv = (point[axes[0]] / 150, point[axes[1]] / 150)
door = bpy.data.objects.new('RoadsideHatchbackRearHatch', mesh)
bpy.context.scene.collection.objects.link(door)
door.location = pivot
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
door.location = (0, 0, 0)
door.select_set(True)
bpy.context.view_layer.objects.active = door
bpy.ops.export_scene.fbx(filepath=str(door_fbx), object_types={'MESH'}, **settings)
print(f'Wrote {blend}, {body_fbx} and {door_fbx}')
