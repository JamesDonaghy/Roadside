"""Build the editable Blender source and FBX with Blender's Python module.

Run from the project root with bpy 5.2.6 available on PYTHONPATH.
"""
from pathlib import Path
import argparse
import sys
import bpy
import bmesh
from mathutils import Vector
sys.dont_write_bytecode = True
from hatchback_geometry import build_geometry


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--overwrite', action='store_true', help='Replace the generated Blender source and FBX')
    args = parser.parse_args()
    source = Path('ArtSource/Vehicle/RoadsideHatchback.blend').resolve()
    output = Path('Intermediate/VehicleSource/SK_RoadsideHatchback.fbx').resolve()
    if not args.overwrite and (source.exists() or output.exists()):
        raise RuntimeError('Output exists. Use --overwrite only if you intend to replace it.')
    vertices, faces, material_ids, owners, wheels = build_geometry()
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.01

    mesh = bpy.data.meshes.new('RoadsideHatchback')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    colors = [('Paint',(0.055,0.30,0.25)),('Glass',(0.035,0.075,0.09)),
              ('Rubber',(0.025,0.028,0.03)),('Trim',(0.32,0.34,0.32)),
              ('Headlamp',(0.85,0.76,0.49)),('TailLamp',(0.55,0.035,0.018))]
    for name, color in colors:
        material = bpy.data.materials.new('M_Hatchback' + name)
        material.diffuse_color = (*color, 1)
        material.use_nodes = True
        material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*color, 1)
        mesh.materials.append(material)
    for polygon, material_id in zip(mesh.polygons, material_ids):
        polygon.material_index = material_id
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    uv = mesh.uv_layers.new(name='UVMap')
    for polygon in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(polygon.normal[i]))
        axes = [i for i in range(3) if i != axis]
        for loop_index in polygon.loop_indices:
            vertex = mesh.vertices[mesh.loops[loop_index].vertex_index].co
            uv.data[loop_index].uv = (vertex[axes[0]], vertex[axes[1]])

    rig_data = bpy.data.armatures.new('HatchbackRig')
    rig = bpy.data.objects.new('Armature', rig_data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    root = rig_data.edit_bones.new('chassis')
    root.head, root.tail = (0,0,0), (0,0,10)
    # FBX conversion mirrors Blender's Y axis in Unreal.
    names = ['chassis','wheel_fr','wheel_fl','wheel_rr','wheel_rl']
    for name, center in zip(names[1:], wheels):
        bone = rig_data.edit_bones.new(name)
        bone.head = Vector(center)
        bone.tail = bone.head + Vector((0,0,10))
        bone.parent = root
    bpy.ops.object.mode_set(mode='OBJECT')

    body = bpy.data.objects.new('RoadsideHatchback', mesh)
    scene.collection.objects.link(body)
    body.parent = rig
    modifier = body.modifiers.new('HatchbackRig', 'ARMATURE')
    modifier.object = rig
    for i, name in enumerate(names):
        group = body.vertex_groups.new(name=name)
        group.add([j for j, owner in enumerate(owners) if owner == i], 1.0, 'REPLACE')

    source.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source))
    # bpy loads the bundled FBX exporter on startup.
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True, object_types={'ARMATURE','MESH'},
        add_leaf_bones=False, bake_anim=False, axis_forward='-Y', axis_up='Z',
        use_armature_deform_only=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
        mesh_smooth_type='FACE')
    print(f'Wrote {source} and {output}')


if __name__ == '__main__':
    main()
