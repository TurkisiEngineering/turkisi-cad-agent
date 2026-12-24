"""Trusted entry point for blender -b --factory-startup. See run.py."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finish import finish, lights
from shot import degrees, progress


def rows(matrix):
    return [list(row) for row in matrix]


def import_rigid(scene, job):
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1
    if job["path"].lower().endswith(".glb"):
        result = bpy.ops.import_scene.gltf(filepath=job["path"], import_pack_images=True)
    else:
        scale = {"mm": .001, "m": 1, "in": .0254}[job["stl_unit"]]
        result = bpy.ops.wm.stl_import(filepath=job["path"], global_scale=scale, use_scene_unit=False)
    if "FINISHED" not in result:
        raise ValueError("Import failed")
    for obj in list(scene.objects):
        if obj.type not in {"MESH", "EMPTY"}:
            raise ValueError("Remove cameras, lights and non-rigid objects from the source")
    bpy.context.view_layer.update()
    objects = {obj.name: obj for obj in scene.objects}
    if not any(o.type == "MESH" and o.data.polygons for o in objects.values()):
        raise ValueError("No mesh faces in source")
    return objects


def tracks_by_node(objects, tracks):
    groups = {}
    for track in tracks:
        for name in track["nodes"]:
            if name not in objects:
                raise ValueError(f"Unknown node {name!r}, use --inspect first")
            groups.setdefault(name, []).append(track)
    for name in groups:
        parent = objects[name].parent
        while parent:
            if parent.name in groups:
                raise ValueError(f"Animate either {name} or ancestor {parent.name}, not both")
            parent = parent.parent
    return groups


def delta(track, t):
    shift = Vector(track.get("offset_mm", (0, 0, 0))) * (.001 * progress(track, t))
    pivot = Vector(track.get("pivot_mm", (0, 0, 0))) * .001
    rot = Matrix.Rotation(math.radians(degrees(track, t)), 4, Vector(track.get("axis", (0, 0, 1))))
    return Matrix.Translation(pivot + shift) @ rot @ Matrix.Translation(-pivot)


def key_pose(obj, frame):
    obj.keyframe_insert(data_path="location", frame=frame)
    obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def bounds(objects):
    return [obj.matrix_world @ Vector(p) for obj in objects for p in obj.bound_box]


def envelope(points):
    low = Vector(tuple(min(v) for v in zip(*points)))
    high = Vector(tuple(max(v) for v in zip(*points)))
    if not all(math.isfinite(x) for x in (*low, *high)) or (high - low).length < 1e-8:
        raise ValueError("Invalid assembly bounds")
    return (low + high) / 2, high - low


def animate(scene, objects, meshes, shot):
    groups = tracks_by_node(objects, shot["tracks"])
    rest = {name: objects[name].matrix_world.copy() for name in groups}
    for name in groups:
        objects[name].rotation_mode = "QUATERNION"
    count = shot["frames"]
    scene.frame_start, scene.frame_end = 1, count
    extents = []
    samples = {}
    first_pose = None
    moving = False
    for i in range(count):
        t = i / (count - 1)
        for name, tracks in groups.items():
            obj = objects[name]
            matrix = rest[name].copy()
            for track in tracks:
                matrix = delta(track, t) @ matrix
            previous = obj.rotation_quaternion.copy()
            obj.matrix_world = matrix
            if obj.rotation_quaternion.dot(previous) < 0:
                obj.rotation_quaternion.negate()
            key_pose(obj, i + 1)
        scene.frame_set(i + 1)
        for name, tracks in groups.items():
            expected = rest[name].copy()
            for track in tracks:
                expected = delta(track, t) @ expected
            actual = objects[name].matrix_world
            if max(abs(x-y) for a, b in zip(actual, expected) for x, y in zip(a, b)) > 2e-5:
                raise ValueError(f"Pose not representable for {name} at frame {i+1}")
        if i in (0, count // 2, count - 1, round(shot["still_at"] * (count - 1))):
            samples[str(i+1)] = {name: rows(objects[name].matrix_world) for name in groups}
        if first_pose is None:
            first_pose = [o.matrix_world.copy() for o in meshes]
        elif not moving:
            moving = any(o.matrix_world != m for o, m in zip(meshes, first_pose))
        # Keep constant memory per frame regardless of input mesh resolution.
        points = bounds(meshes)
        extents.append(envelope(points))
    if shot["output"] != "still" and not moving and (not shot["orbit"] or
            (abs(shot["orbit"]) == 720 and count == 2)):
        raise ValueError("No motion at sampled frames. Check pivots, angles and frame count.")
    return extents, samples


def camera_rig(scene, meshes, shot, extents):
    centers = [c + sign * .5 * d for c, d in extents for sign in (-1, 1)]
    center, span = envelope(centers)
    size = max(span)
    lights(scene, center, size, center.z - .5 * span.z, shot["background"])
    data = bpy.data.cameras.new("Product")
    data.type = "ORTHO"
    data.clip_start, data.clip_end = .01 * size, 12 * size
    cam = bpy.data.objects.new("Product", data)
    cam.rotation_mode = "QUATERNION"
    scene.collection.objects.link(cam)
    scene.camera = cam
    angle = math.radians(shot["elevation"])
    aspect = shot["width"] / shot["height"]
    count = shot["frames"]
    scale = 0
    for i in range(count):
        scene.frame_set(i + 1)
        # Don't duplicate the initial camera position at the end of a full orbit.
        u = i / (count if abs(shot["orbit"]) in (360, 720) else count - 1)
        az = math.radians(shot["azimuth"] + shot["orbit"] * u)
        direction = Vector((math.cos(az) * math.cos(angle), math.sin(az) * math.cos(angle), math.sin(angle)))
        cam.location = center + direction * size * 3
        rot = (-direction).to_track_quat("-Z", "Y")
        if rot.dot(cam.rotation_quaternion) < 0:
            rot.negate()
        cam.rotation_quaternion = rot
        key_pose(cam, i + 1)
        inverse = rot.inverted()
        for p in bounds(meshes):
            x, y, _ = inverse @ (p - center)
            scale = max(scale, abs(x) * max(1, 1/aspect), abs(y) * max(1, aspect))
    data.ortho_scale = 2.16 * scale


def main(config):
    job = json.loads(config.read_text(encoding="utf-8"))
    out = config.parent
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    objects = import_rigid(scene, job)
    meshes = [o for o in objects.values() if o.type == "MESH"]
    center, span = envelope(bounds(meshes))
    report = {
        "blender_version": bpy.app.version_string, "center_m": list(center), "span_m": list(span),
        "nodes": [{"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                   "matrix_world": rows(o.matrix_world)} for o in objects.values()],
    }
    if not job["inspect"]:
        finish(meshes, job)
        scene.render.engine = "CYCLES"
        scene.cycles.samples = job["samples"]
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 5
        scene.render.resolution_x, scene.render.resolution_y = job["width"], job["height"]
        scene.render.resolution_percentage = 100
        scene.render.fps = job["fps"]
        scene.render.image_settings.file_format = "PNG"
        scene.render.use_stamp_filename = False
        scene.render.image_settings.color_mode = "RGBA" if job["background"] == "transparent" else "RGB"
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        extents, report["poses"] = animate(scene, objects, meshes, job)
        camera_rig(scene, meshes, job, extents)
        frame = 1 + round(job["still_at"] * (job["frames"] - 1))
        scene.frame_set(frame)
        scene.render.filepath = "//frames/"
        # The factory Shading workspace can carry a home path in its file
        # browser. Replace the bytes first: a shorter string leaves a tail.
        for screen in bpy.data.screens:
            for area in screen.areas:
                for space in area.spaces:
                    if space.type == "FILE_BROWSER" and space.params:
                        space.params.directory = b"//" + b"_" * 900
                        space.params.directory = b"//"
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"), compress=False)
        if job["output"] in ("still", "both"):
            scene.render.filepath = str(out / "still.png")
            bpy.ops.render.render(write_still=True)
        if job["output"] in ("animation", "both"):
            scene.render.filepath = str(out / "frames") + "/"
            bpy.ops.render.render(animation=True)
    (out / "scene.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]))
