"""Separate the rear right door from the bonnet prototype in Blender.

Run from the project root with Blender Python. The door origin matches
RearRightDoorMount. Existing source files are preserved.
"""
from pathlib import Path
import argparse
import sys
import bpy
import bmesh
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
source = Path('ArtSource/Vehicle/RoadsideHatchbackRearLeftDoor.blend').resolve()
blend = Path('ArtSource/Vehicle/RoadsideHatchbackRearRightDoor.blend').resolve()
folder = Path('Intermediate/VehicleSource').resolve()
body_fbx = folder / 'SK_RoadsideHatchbackRearRightDoorBody.fbx'
door_fbx = folder / 'SM_RoadsideHatchbackRearRightDoor.fbx'
if not args.overwrite and any(p.exists() for p in (blend, body_fbx, door_fbx)):
    raise RuntimeError('Output exists. Use --overwrite only if you intend to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
rig = bpy.data.objects['Armature']
bm = bmesh.new()
bm.from_mesh(body.data)

def bounds(face, axis):
    values = [v.co[axis] for v in face.verts]
    return min(values), max(values)

def side_body(face):
    lo, hi = bounds(face, 1)
    return face.material_index == 0 and abs(lo + 75) < 0.01 and abs(hi + 75) < 0.01

def side_strip(face):
    lo, hi = bounds(face, 1)
    z0, z1 = bounds(face, 2)
    return face.material_index == 2 and lo >= -77.41 and hi <= -75.39 and z0 >= 71.99 and z1 <= 79.01

if sum(side_body(f) for f in bm.faces) != 2:
    raise RuntimeError('Expected two remaining right body sections')
for x in (-165, -35):
    faces = [f for f in bm.faces if side_body(f) or side_strip(f)]
    edges = {e for f in faces for e in f.edges}
    verts = {v for f in faces for v in f.verts}
    bmesh.ops.bisect_plane(bm, geom=list(verts) + list(edges) + faces,
                           plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=0.001)

def in_door(face):
    lo, hi = bounds(face, 0)
    return lo >= -165.01 and hi <= -34.99

def glass_or_handle(face):
    lo, hi = bounds(face, 1)
    return face.material_index in (1, 3) and lo >= -78.41 and hi <= -75.39

door_faces = [f for f in bm.faces if in_door(f) and (side_body(f) or side_strip(f) or glass_or_handle(f))]
if sum(side_body(f) for f in door_faces) != 1 or len(door_faces) < 8:
    raise RuntimeError('Door surfaces were not found')
pivot = Vector((-90, -75, 110))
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

for face in door_faces:
    points = [v.co.copy() for v in face.verts]
    if face.material_index == 1 and face.normal.y > 0:
        points.reverse()
    add_face(points, face.material_index)
    if side_body(face):
        inner = [p - Vector((0, -2, 0)) for p in points]
        add_face(list(reversed(inner)), 0)
        for i in range(len(points)):
            j = (i + 1) % len(points)
            add_face([points[i], inner[i], inner[j], points[j]], 0)
for face in door_faces:
    bm.faces.remove(face)
bm.to_mesh(body.data)
bm.free()
body.data.update()

mesh = bpy.data.meshes.new('RoadsideHatchbackRearRightDoor')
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
door = bpy.data.objects.new('RoadsideHatchbackRearRightDoor', mesh)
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
