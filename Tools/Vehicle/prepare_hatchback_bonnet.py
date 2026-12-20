"""Separate the bonnet from the cabin prototype without changing its source.

Run from the project root with Blender Python. The panel origin matches BonnetMount.
"""
from pathlib import Path
import argparse
import bpy
import bmesh
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args()
source = Path('ArtSource/Vehicle/RoadsideHatchbackCabin.blend').resolve()
blend = Path('ArtSource/Vehicle/RoadsideHatchbackBonnet.blend').resolve()
folder = Path('Intermediate/VehicleSource').resolve()
body_fbx = folder / 'SK_RoadsideHatchbackBonnetBody.fbx'
panel_fbx = folder / 'SM_RoadsideHatchbackBonnet.fbx'
if not args.overwrite and any(p.exists() for p in (blend, body_fbx, panel_fbx)):
    raise RuntimeError('Output exists. Use --overwrite only if you intend to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
rig = bpy.data.objects['Armature']
bm = bmesh.new()
bm.from_mesh(body.data)
faces = [f for f in bm.faces if f.material_index == 0 and f.normal.z > 0.8
         and 140 < f.calc_center_median().x < 151 and 98 < f.calc_center_median().z < 105]
if len(faces) != 1 or len(faces[0].verts) != 4:
    raise RuntimeError('Expected one four-vertex bonnet surface')
face = faces[0]
pivot = Vector((145, 0, 101))
top = [v.co.copy() - pivot for v in face.verts]
if max(v.x for v in top) - min(v.x for v in top) < 100:
    raise RuntimeError('Unexpected bonnet dimensions')
bm.faces.remove(face)
bm.to_mesh(body.data)
bm.free()
body.data.update()

vertices = top + [v - Vector((0, 0, 2)) for v in top]
polygons = [tuple(range(4)), tuple(reversed(range(4, 8)))]
polygons += [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
mesh = bpy.data.meshes.new('RoadsideHatchbackBonnet')
mesh.from_pydata(vertices, [], polygons)
mesh.materials.append(body.data.materials[0])
mesh.update()
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
uv = mesh.uv_layers.new(name='UVMap')
for polygon in mesh.polygons:
    axis = max(range(3), key=lambda i: abs(polygon.normal[i]))
    axes = [i for i in range(3) if i != axis]
    for index in polygon.loop_indices:
        point = mesh.vertices[mesh.loops[index].vertex_index].co
        uv.data[index].uv = (point[axes[0]] / 150, point[axes[1]] / 150)
panel = bpy.data.objects.new('RoadsideHatchbackBonnet', mesh)
bpy.context.scene.collection.objects.link(panel)
panel.location = pivot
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
panel.location = (0, 0, 0)
panel.select_set(True)
bpy.context.view_layer.objects.active = panel
bpy.ops.export_scene.fbx(filepath=str(panel_fbx), object_types={'MESH'}, **settings)
print(f'Wrote {blend}, {body_fbx} and {panel_fbx}')
