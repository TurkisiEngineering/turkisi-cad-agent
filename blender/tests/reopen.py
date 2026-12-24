"""Read the finished Blender file. Compare evaluated poses to the demo contract, not its log."""
import math
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def close(actual, expected, epsilon=1e-5):
    if not math.isclose(actual, expected, abs_tol=epsilon):
        raise AssertionError(f"{actual} != {expected}")


def verify():
    scene = bpy.context.scene
    root = scene.objects["Drive"]
    if len(root.children) != 19:
        raise AssertionError("Lost assembly nodes")
    fixed = scene.objects["Housing"].matrix_world.copy()
    angles = []
    levels = []
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        if scene.objects["Housing"].matrix_world != fixed:
            raise AssertionError("Moving housing")
        a, b = [scene.objects[n].matrix_world for n in ("InputWheel", "OutputWheel")]
        close(a.translation.x, -.024)
        close(b.translation.x, .036)
        close(a.translation.y, 0)
        close(b.translation.y, 0)
        close(a.translation.z, b.translation.z)
        first, second = (math.degrees(math.atan2(m[1][0], m[0][0])) for m in (a, b))
        close(36*first + 24*second, 0, .01)
        angles.append(first)
        levels.append(a.translation.z)
        for node in root.children:
            for p in node.bound_box:
                x, y, z = world_to_camera_view(scene, scene.camera, node.matrix_world @ Vector(p))
                if not (.001 < x < .999 and .001 < y < .999 and z > 0):
                    raise AssertionError(f"Clipping {node.name} at {frame}")
    close(max(angles), 98, .001)
    close(max(levels), .050)
    for i in (0, -1):
        close(angles[i], 0, .001)
        close(levels[i], .021)
    print(f"Reopened {scene.frame_end} frames. Ratio, endpoints, base, pivots and framing OK.")


if __name__ == "__main__":
    verify()
