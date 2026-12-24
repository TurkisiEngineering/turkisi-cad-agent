"""Cycles materials and a scale-aware table-top light rig. Blender only."""
from mathutils import Vector
import bpy

# Linear RGB, metalness, roughness, clear coat. Appearance presets, not measured finishes.
FINISHES = {
    "steel": ((.49, .53, .59), 1, .265, 0),
    "aluminum": ((.76, .80, .84), .94, .29, 0),
    "copper": ((.93, .37, .105), .96, .235, 0),
    "orange": ((.82, .115, .012), .35, .305, .25),
    "graphite": ((.047, .066, .092), .63, .325, .12),
    "rubber": ((.009, .013, .019), 0, .54, 0),
    "ceramic": ((.76, .79, .81), .0, .28, .25),
}


def material(name, values=None):
    color, metallic, roughness, coat = values or FINISHES[name]
    mat = bpy.data.materials.new("Studio | " + name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    inputs = shader.inputs
    inputs["Base Color"].default_value = (*color, 1)
    inputs["Metallic"].default_value = metallic
    inputs["Roughness"].default_value = roughness
    inputs["Coat Weight"].default_value = coat
    if metallic:
        # Bind the grain to the part. No external texture or UV map required.
        coord = tree.nodes.new("ShaderNodeTexCoord")
        mapping = tree.nodes.new("ShaderNodeMapping")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        remap = tree.nodes.new("ShaderNodeMapRange")
        for i, node in enumerate((remap, noise, mapping, coord)):
            node.location = (-300 * (i + 1), -40)
        brushed = name in ("steel", "aluminum", "copper")
        mapping.inputs["Scale"].default_value = (1, 18, 5) if brushed else (1, 1, 1)
        noise.inputs["Scale"].default_value = 50 if brushed else 250
        noise.inputs["Detail"].default_value = 2
        remap.inputs["To Min"].default_value = roughness - .11
        remap.inputs["To Max"].default_value = roughness + .11
        tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
        tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"], remap.inputs["Value"])
        tree.links.new(remap.outputs["Result"], inputs["Roughness"])
    return mat


def finish(meshes, shot):
    targets = shot["materials"]
    missing = set(targets) - {m.name for m in meshes} - {"*"}
    if missing:
        raise ValueError(f"Unknown material targets: {sorted(missing)}")
    presets = {}
    for obj in meshes:
        selected = targets.get(obj.name, targets.get("*"))
        if selected:
            if selected not in presets:
                presets[selected] = material(selected)
            if not obj.material_slots:
                obj.data.materials.append(None)
            for slot in obj.material_slots:
                slot.link = "OBJECT"  # A repeated part can keep its own finish.
                slot.material = presets[selected]
        if shot["bevel_mm"]:
            scale = obj.matrix_world.to_scale()
            if max(scale) - min(scale) > 1e-5 or min(scale) <= 0:
                raise ValueError("Bevel requires uniform positive scale")
            edge = obj.modifiers.new("Presentation bevel", "BEVEL")
            edge.width = shot["bevel_mm"] / (1000 * scale.x)
            edge.segments = 3
            edge.limit_method = "ANGLE"
            edge.harden_normals = True
            normals = obj.modifiers.new("Weighted highlights", "WEIGHTED_NORMAL")
            normals.keep_sharp = True


def lights(scene, center, size, bottom, background):
    scene.world = bpy.data.worlds.new("Soft room")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (.42, .47, .57, 1)
    sky.inputs["Strength"].default_value = .6
    scene.render.film_transparent = background == "transparent"
    if not scene.render.film_transparent:
        bpy.ops.mesh.primitive_plane_add(size=size * 200, location=(*center.xy, bottom - .0001 * size))
        plane = bpy.context.object
        plane.name = "Studio floor"
        color = (.74, .76, .8) if background == "white" else (.036, .052, .078)
        plane.data.materials.append(material("floor", (color, 0, .53, 0)))
    for name, offset, dims, power, color in (
        ("Softbox", (-.9, -.75, 1.65), (1.45, 1), 52, (1, .93, .83)),
        ("Edge strip", (.12, 1.25, .98), (1.8, .36), 46, (.8, .91, 1)),
        ("Fill", (1.45, -.15, .62), (.6, 1.1), 21, (.83, .91, 1)),
    ):
        data = bpy.data.lights.new(name, "AREA")
        lamp = bpy.data.objects.new(name, data)
        scene.collection.objects.link(lamp)
        lamp.location = center + size * Vector(offset)
        lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z", "Y").to_euler()
        data.shape = "RECTANGLE"
        data.size, data.size_y = [d * size for d in dims]
        data.energy = power * size ** 2
        data.color = color
