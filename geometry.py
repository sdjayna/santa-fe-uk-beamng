"""Fit the selected UK parts to the MY25 dimensions using the local donor."""
import json
import re
from xml.etree import ElementTree as ET

import numpy as np

VEHICLE = "vehicles/santafek/"
PREFIX = "ukmx5_fit_"
NS = "http://www.collada.org/2005/11/COLLADASchema"
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/|[{}\[\]:]')
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
XYZ_ROW = re.compile(
    rf'(\[\s*"(?:\\.|[^"\\])*"\s*,\s*)({NUMBER})(\s*,\s*)({NUMBER})(?=\s*,\s*{NUMBER})'
)
AXLES = {"F": (-1.340, 1.750, 1.637, -0.0225, 0.31),
         "R": (1.430, 1.810, 1.647, 0.0225, 0.34)}


def spans(source, level):
    """Return keyed JBeam tables and objects at the requested nesting level."""
    tokens = [m for m in TOKEN.finditer(source) if not m[0].startswith("/")]
    stack = []
    for i, token in enumerate(tokens):
        if token[0] in ("[", "{"):
            stack.append((i, token))
        elif token[0] in ("]", "}"):
            start, opener = stack.pop()
            if len(stack) == level and start >= 2 and tokens[start - 1][0] == ":":
                key = tokens[start - 2]
                if key[0].startswith('"'):
                    yield json.loads(key[0]), key.start(), opener.start(), token.end()


def part_definitions(source):
    return {name: source[key:end] for name, key, _, end in spans(source, 1)}


def sections(source, edits):
    for name, _, start, end in sorted(spans(source, 1), key=lambda s: s[2], reverse=True):
        if name in edits:
            source = source[:start] + edits[name](source[start:end]) + source[end:]
    return source


def edit_rows(table, edit):
    depth = 0
    rows = []
    for token in TOKEN.finditer(table):
        if token[0] in ("[", "{"):
            if depth == 1 and token[0] == "[":
                start = token.start()
            depth += 1
        elif token[0] in ("]", "}"):
            depth -= 1
            if depth == 1 and token[0] == "]":
                rows.append((start, token.end()))
    for start, end in reversed(rows):
        table = table[:start] + edit(table[start:end]) + table[end:]
    return table


def scale_y(y):
    front, rear = AXLES["F"], AXLES["R"]
    return y + np.interp(y, [-2.304, front[0], rear[0], 2.507],
                         [0, front[3], rear[3], 0])


def width_map(x, mesh, body_edges, mirror_edges):
    negative = x < 0
    body = np.where(negative, body_edges[0], body_edges[1])
    mirror = np.where(negative, mirror_edges[0], mirror_edges[1])
    scale = 0.950 / body
    if mesh.startswith("santafek_mirror_"):
        # Keep the mating surface on the door; fit the outer end of each housing.
        root = 0.950
        outer = (1.103 - root * scale) / (mirror - root)
        magnitude = np.abs(x)
        return np.sign(x) * np.where(magnitude <= root, magnitude * scale,
                                     root * scale + (magnitude - root) * outer)
    return x * scale


def adjust_coordinates(table, mesh, body_edges, mirror_edges):
    def replace(match):
        x = width_map(float(match[2]), mesh, body_edges, mirror_edges)
        y = scale_y(float(match[4]))
        return f"{match[1]}{x:.8f}{match[3]}{y:.8f}"
    return edit_rows(table, lambda row: XYZ_ROW.sub(replace, row, count=1))


def wheel_mount(table, axle):
    _, source, target, shift, base = AXLES[axle]
    pattern = re.compile(
        rf'(\$trackoffset_{axle}\+)({NUMBER})([^\n]*?"y"\s*:\s*)({NUMBER})'
    )
    def replace(match):
        if float(match[2]) != base:
            raise ValueError(f"Donor axle {axle} uses a different wheel mount")
        return f"{match[1]}{base + (target - source) / 2:.8f}{match[3]}{float(match[4]) + shift:.8f}"
    result, count = pattern.subn(replace, table)
    if count != 1:
        raise ValueError(f"Could not locate the wheel mount for axle {axle}")
    return result


class Collada:
    def __init__(self, path):
        self.root = ET.parse(path).getroot()
        self.library = self.root.find("{*}library_geometries")
        self.meshes = {g.get("id"): g for g in self.library}
        self.scene = self.root.find(".//{*}library_visual_scenes/{*}visual_scene")
        self.nodes = {n.get("name"): n for n in self.scene.findall("{*}node")
                      if n.find("{*}instance_geometry") is not None}
        if any(n.find("{*}node") is not None for n in self.scene.findall("{*}node")):
            raise ValueError("The Santa Fe donor has a different mesh hierarchy")

    def mesh(self, name):
        node = self.nodes[name]
        ref = node.find("{*}instance_geometry").get("url")[1:]
        geometry = self.meshes[ref]
        matrix = np.fromstring(node.find("{*}matrix").text, sep=" ").reshape(4, 4)
        mesh = geometry.find("{*}mesh")
        source_id = mesh.find("{*}vertices/{*}input[@semantic='POSITION']").get("source")[1:]
        positions = mesh.find(f'{{*}}source[@id="{source_id}"]/{{*}}float_array')
        vertices = np.fromstring(positions.text, sep=" ").reshape(-1, 3)
        world = vertices @ matrix[:3, :3].T + matrix[:3, 3]
        return node, geometry, matrix, positions, world

    def convert(self, name, new_name, body_edges, mirror_edges):
        node, geometry, matrix, positions, world = self.mesh(name)
        original_y = float(np.median(world[:, 1]))
        if name == "santafek_door_FL":
            # This trim includes a small mirror mounting bracket inside the housing.
            bracket = (world[:, 0] > 0.95) & (world[:, 2] > 1.085) & (world[:, 1] < -0.48)
            world[bracket, 0] = width_map(world[bracket, 0], "santafek_mirror_L", body_edges, mirror_edges)
            world[~bracket, 0] = width_map(world[~bracket, 0], name, body_edges, mirror_edges)
        else:
            world[:, 0] = width_map(world[:, 0], name, body_edges, mirror_edges)
        world[:, 1] = scale_y(world[:, 1])
        rotation = matrix[:3, :3]
        inverse = np.linalg.inv(rotation)
        pivot = matrix[:3, 3].copy()
        matrix[:3, 3] = (width_map(pivot[0], name, body_edges, mirror_edges), scale_y(pivot[1]), pivot[2])
        # Keep the authored axes and update local vertices relative to the translated pivot.
        local = (world - matrix[:3, 3]) @ inverse.T
        positions.text = " ".join(f"{v:.7g}" for v in local.ravel())
        node.find("{*}matrix").text = " ".join(f"{v:.9g}" for v in matrix.ravel())
        # Transform the authored normals with the local slope of the longitudinal fit.
        sx = (width_map(1.11, name, body_edges, mirror_edges)
              - width_map(1.10, name, body_edges, mirror_edges)) / .01
        sy = (scale_y(original_y + .005) - scale_y(original_y - .005)) / .01
        if sy <= 0:
            sy = 1
        for array in geometry.findall(".//{*}float_array"):
            if not array.get("id", "").endswith("-normals-array"):
                continue
            normals = np.fromstring(array.text, sep=" ").reshape(-1, 3)
            normals = ((normals @ inverse) / [sx, sy, 1]) @ rotation
            normals /= np.maximum(1e-12, np.linalg.norm(normals, axis=1, keepdims=True))
            array.text = " ".join(f"{v:.7g}" for v in normals.ravel())
        # Give each derivative its own Collada IDs, including vertex and UV sources.
        geometry_id = new_name.replace(".", "_") + "-mesh"
        ids = {entry.get("id"): geometry_id + "-" + str(i)
               for i, entry in enumerate(geometry.iter()) if entry.get("id")}
        old_ref = node.find("{*}instance_geometry").get("url")[1:]
        ids[old_ref] = geometry_id
        for entry in geometry.iter():
            for key in ("id", "source"):
                value = entry.get(key, "")
                if value.removeprefix("#") in ids:
                    entry.set(key, ("#" if value.startswith("#") else "") + ids[value.removeprefix("#")])
        self.meshes[geometry_id] = self.meshes.pop(old_ref)
        geometry.set("name", new_name)
        instance = node.find("{*}instance_geometry")
        instance.set("name", new_name)
        instance.set("url", "#" + geometry_id)
        node.set("name", new_name)
        node.set("id", new_name.replace(".", "_"))

    def write(self, path, names):
        nodes = [node for node in self.scene if node.get("name") in names]
        refs = {n.find("{*}instance_geometry").get("url")[1:] for n in nodes}
        self.scene[:] = nodes
        self.library[:] = [self.meshes[ref] for ref in self.meshes if ref in refs]
        ET.register_namespace("", NS)
        ET.ElementTree(self.root).write(path, encoding="utf-8", xml_declaration=True)


def fit(donor, source, car, preset):
    donor_mesh = Collada(source / "santafek.dae")
    cabin_mesh = Collada(car / "ukmx5_cabin.dae")
    body = donor_mesh.mesh("santafek_body")[-1]
    body_edges = (-float(body[:, 0].min()), float(body[:, 0].max()))
    mirror_edges = (-float(donor_mesh.mesh("santafek_mirror_R")[-1][:, 0].min()),
                    float(donor_mesh.mesh("santafek_mirror_L")[-1][:, 0].max()))
    if not (np.allclose(body_edges, [1.031, 1.031], atol=.002) and
            np.allclose(mirror_edges, [1.17425, 1.17425], atol=.002)):
        raise ValueError("This donor already has different body or mirror dimensions")

    parts = {}
    for name in donor.namelist():
        if name.startswith(VEHICLE) and name.endswith(".jbeam"):
            parts.update(part_definitions(donor.read(name).decode("utf-8-sig")))
    local_path = car / "ukmx5_parts.jbeam"
    local = part_definitions(local_path.read_text(encoding="utf-8"))
    parts.update(local)
    cfg_path = car / (preset + ".pc")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    selected = cfg["parts"]

    references = {}
    fitted = {}
    def mesh_row(table, column):
        # Flexbody and mirror mesh names are in the first column, prop meshes in the second.
        prefix = r'(\[\s*"(?:\\.|[^"\\])*"\s*,\s*)' if column == 1 else r'(\[\s*)'
        pattern = re.compile(prefix + r'"([^"\n]+)"')
        def rename(match):
            name = match[2]
            if name not in donor_mesh.nodes and name not in cabin_mesh.nodes:
                return match[0]
            if name.startswith(("santafek_whe", "santafek_tir")):
                return match[0]
            target = name if name in cabin_mesh.nodes else PREFIX + name
            references[name] = target
            return match[1] + json.dumps(target)
        return edit_rows(table, lambda row: pattern.sub(rename, row, count=1))

    for slot, name in tuple(selected.items()):
        if name not in parts or slot.startswith(("wheel_", "santafek_tire")):
            continue
        edits = {"nodes": lambda table: adjust_coordinates(table, name, body_edges, mirror_edges),
                 "camerasInternal": lambda table: adjust_coordinates(table, name, body_edges, mirror_edges),
                 "flexbodies": lambda table: mesh_row(table, 0),
                 "mirrors": lambda table: mesh_row(table, 0),
                 "props": lambda table: mesh_row(table, 1)}
        if slot in ("santafek_suspension_F", "santafek_suspension_R"):
            edits["slots"] = lambda table: wheel_mount(table, slot[-1])
        old = parts[name]
        new = sections(old, edits)
        if old == new:
            continue
        if name in local:
            local[name] = new
        else:
            fitted[name] = json.dumps(PREFIX + name) + new[len(json.dumps(name)):]
            selected[slot] = PREFIX + name

    if len(references) < 30 or any(selected.get("santafek_suspension_" + a) ==
                                    "santafek_suspension_" + a for a in AXLES):
        raise ValueError("Incomplete Santa Fe body and suspension fit")
    for name, target in references.items():
        collada = cabin_mesh if name in cabin_mesh.nodes else donor_mesh
        collada.convert(name, target, body_edges, mirror_edges)
    donor_mesh.write(car / "ukmx5_fitted_body.dae", set(references.values()))
    cabin_mesh.write(car / "ukmx5_cabin.dae", set(cabin_mesh.nodes))
    local_path.write_text("{\n" + ",\n".join(local.values()) + "\n}", encoding="utf-8")
    (car / "ukmx5_fitted_parts.jbeam").write_text("{\n" + ",\n".join(fitted.values()) + "\n}", encoding="utf-8")
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"Fitted {len(fitted)} selected donor parts and {len(references)} meshes to UK dimensions")
