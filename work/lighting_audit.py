"""Standalone Blender inventory used by survey.py and inspect_data.py.

Counts describe shader graphs, not the appearance of rendered materials.
This file needs only Blender's standard Python environment.
"""
from collections import Counter
from pathlib import Path
import hashlib


def file_hash(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as file:
        for data in iter(lambda: file.read(2 ** 20), b""):
            hasher.update(data)
    return hasher.hexdigest()


def shader(mat):
    if not mat or not mat.node_tree:
        return "no_nodes", []
    nodes = mat.node_tree.nodes
    stack = [n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output]
    seen = set()
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        for socket in node.inputs:
            if node.type == "OUTPUT_MATERIAL" and socket.name != "Surface":
                continue
            stack.extend(link.from_node for link in socket.links)
    kinds = sorted({n.type for n in seen})
    if any(t.startswith("BSDF_") for t in kinds):
        return "light_responsive_graph", kinds
    if "GROUP" in kinds:
        return "node_group", kinds
    if "EMISSION" in kinds:
        return "emission_graph", kinds
    return "other", kinds


def audit_scene(scene):
    lights = []
    classes = Counter()
    mats = {}
    for obj in scene.objects:
        if obj.hide_render:
            continue
        if obj.type == "LIGHT":
            lights.append(dict(name=obj.name, type=obj.data.type, power=float(obj.data.energy)))
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            if not slot.material:
                continue
            mat = slot.material
            if mat.name not in mats:
                category, kinds = shader(mat)
                mats[mat.name] = dict(classification=category, node_types=kinds)
            classes[mats[mat.name]["classification"]] += 1
    return dict(scene=scene.name, engine=scene.render.engine, lights=lights,
                material_assignments=dict(classes), materials=mats)
