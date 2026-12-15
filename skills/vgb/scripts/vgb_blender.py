"""Blender helper for the VGB Asset Engine (run inside Blender, never standalone).

blender -b --factory-startup --disable-autoexec -P vgb_blender.py -- convert <in> <out>
blender -b --factory-startup --disable-autoexec -P vgb_blender.py -- thumbnail <in> <out.png> [size]
Only file importers are used; no scripts embedded in assets are executed.
"""
import math
import sys
from pathlib import Path

import bpy  # type: ignore  # provided by Blender


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_any(path: Path):
    ext = path.suffix.lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(path))
        else:
            bpy.ops.import_scene.obj(filepath=str(path))
    elif ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=str(path))
        else:
            bpy.ops.import_mesh.stl(filepath=str(path))
    elif ext == ".ply":
        if hasattr(bpy.ops.wm, "ply_import"):
            bpy.ops.wm.ply_import(filepath=str(path))
        else:
            bpy.ops.import_mesh.ply(filepath=str(path))
    elif ext == ".dae":
        if not hasattr(bpy.ops.wm, "collada_import"):
            raise SystemExit("COLLADA não suportado nesta versão do Blender")
        bpy.ops.wm.collada_import(filepath=str(path))
    else:
        raise SystemExit(f"formato de entrada não suportado: {ext}")


def export_any(path: Path):
    ext = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB" if ext == ".glb" else "GLTF_SEPARATE")
    elif ext == ".fbx":
        bpy.ops.export_scene.fbx(filepath=str(path), path_mode="COPY", embed_textures=True)
    elif ext == ".obj":
        bpy.ops.wm.obj_export(filepath=str(path))
    elif ext == ".stl":
        bpy.ops.wm.stl_export(filepath=str(path))
    else:
        raise SystemExit(f"formato de saída não suportado: {ext}")


def thumbnail(src: Path, dst: Path, size: int):
    import_any(src)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise SystemExit("sem malhas para renderizar")
    from mathutils import Vector  # type: ignore
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center, radius = (lo + hi) / 2, max((hi - lo).length / 2, 1e-4)
    cam_data = bpy.data.cameras.new("vgb_cam")
    cam = bpy.data.objects.new("vgb_cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    direction = Vector((1.0, -1.2, 0.8)).normalized()
    cam.location = center + direction * radius * 3.2
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 50
    bpy.context.scene.camera = cam
    sun = bpy.data.objects.new("vgb_sun", bpy.data.lights.new("vgb_sun", "SUN"))
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.context.scene.collection.objects.link(sun)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    cmd, src, dst = argv[0], Path(argv[1]), Path(argv[2])
    clear()
    if cmd == "convert":
        import_any(src)
        export_any(dst)
    elif cmd == "thumbnail":
        thumbnail(src, dst, int(argv[3]) if len(argv) > 3 else 256)
    else:
        raise SystemExit(f"comando desconhecido: {cmd}")


main()
