"""Model the UK PHEV pack, motor and suspension rates in fitted JBeam text."""
import re
from functools import partial

from geometry import edit_rows, part_definitions, sections

BALLAST_KG = 185.0
MASS_RATIO = 1.096
BODY = "ukmx5_fit_santafek_body_wagon"
FLOOR_NODES = ("f3r", "f3l", "f4r", "f4l")
SHARE = BALLAST_KG / len(FLOOR_NODES)
SUSPENSION = ("ukmx5_fit_santafek_strut_F", "ukmx5_fit_santafek_spring_R",
              "ukmx5_fit_santafek_shock_R")
MIN_RATE_EDITS = 12
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
WEIGHT = re.compile(r'("nodeWeight"\s*:\s*)("[^"]*"|' + NUMBER + r')')
RATE = re.compile(
    r'("(?:beamSpring|beamDampFast|beamDampReboundFast|beamDampRebound|'
    r'beamDamp|beamLimitSpring|beamLimitDamp)"\s*:\s*)("[^"]*"|' + NUMBER + r')'
)


def _rows(table):
    found = []

    def keep(row):
        found.append(row)
        return row

    edit_rows(table, keep)
    return found


def _node_id(row):
    match = re.match(r'\s*\[\s*"([^"]+)"', row)
    return match[1] if match else None


def _weight(row):
    match = WEIGHT.search(row)
    if not match:
        return None
    token = match[2]
    return token if token.startswith('"') else float(token)


def _literal(value):
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text or "0"


def _rows_by_id(table):
    return {_node_id(row): row for row in _rows(table) if _node_id(row)}


def _effective(rows, node):
    row = rows.get(node)
    if row is None:
        raise ValueError("Missing floor node " + node)
    weight = _weight(row)
    if weight is None:
        weight = _weight(rows.get("id", ""))
        if weight is None:
            raise ValueError("Missing default nodeWeight for floor nodes")
    if isinstance(weight, str):
        raise TypeError(f"Floor node {node} inherits the variable nodeWeight {weight}")
    return weight


def ballast(text):
    """Add 185 kg across the floor nodes of the fitted wagon body."""
    part = part_definitions(text).get(BODY)
    if part is None:
        raise ValueError("Missing fitted body part " + BODY)

    captured = {}

    def capture(table):
        captured["nodes"] = table
        return table

    sections(part, {"nodes": capture})
    if "nodes" not in captured:
        raise ValueError("Fitted body has no nodes section")
    before = {node: _effective(_rows_by_id(captured["nodes"]), node)
              for node in FLOOR_NODES}
    edited = []

    def set_weight(row):
        node = _node_id(row)
        if node not in before:
            return row
        edited.append(node)
        value = _literal(before[node] + SHARE)
        match = WEIGHT.search(row)
        if match:
            return row[:match.start(2)] + value + row[match.end(2):]
        brace = row.find("{")
        if brace >= 0:
            rest = row[brace + 1:]
            separator = "" if rest.lstrip().startswith("}") else ","
            return row[:brace + 1] + '"nodeWeight":' + value + separator + rest
        return re.sub(r'(\]\s*)$',
                      lambda match: ', {"nodeWeight":' + value + '}]',
                      row, count=1)

    nodes = sections(part, {"nodes": lambda table: edit_rows(table, set_weight)})
    if len(edited) != len(FLOOR_NODES) or set(edited) != set(FLOOR_NODES):
        raise ValueError("Ballast edited " + str(len(edited)) +
                         " rows, expected exactly " + str(len(FLOOR_NODES)))

    after_capture = {}

    def capture_after(table):
        after_capture["nodes"] = table
        return table

    sections(nodes, {"nodes": capture_after})
    after_rows = _rows_by_id(after_capture["nodes"])
    after = {}
    for node in FLOOR_NODES:
        weight = _weight(after_rows[node])
        if weight is None or isinstance(weight, str):
            raise ValueError("Floor node " + node + " has no absolute nodeWeight")
        after[node] = weight
    delta = sum(after.values()) - sum(before.values())
    if abs(delta - BALLAST_KG) > 1e-6:
        raise ValueError(f"Ballast delta is {delta} kg, expected {BALLAST_KG} kg")
    for node in FLOOR_NODES:
        if abs(after[node] - before[node] - SHARE) > 1e-6:
            raise ValueError("Floor node " + node + " did not receive " + str(SHARE) + " kg")
    return text.replace(part, nodes, 1)


def _scaled(literal):
    value = float(literal) * MASS_RATIO
    if re.fullmatch(r"[-+]?\d+", literal):
        return str(round(value))
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text or "0"


def _scale_rates(table, name, count):
    def replace(match):
        token = match[2]
        if token.startswith('"'):
            raise TypeError(f"Suspension part {name} uses the variable rate {token}")
        count[0] += 1
        return match[1] + _scaled(token)
    return RATE.sub(replace, table)


def stiffen(text):
    """Scale spring and damper rates by 1.096 for the 185 kg mass increase."""
    total = 0
    for name in SUSPENSION:
        part = part_definitions(text).get(name)
        if part is None:
            raise ValueError("Missing fitted suspension part " + name)
        count = [0]
        beams = sections(part, {"beams": partial(_scale_rates, name=name, count=count)})
        if count[0] == 0:
            raise ValueError("Suspension part " + name + " has no numeric spring or damper rates")
        total += count[0]
        text = text.replace(part, beams, 1)
    if total < MIN_RATE_EDITS:
        raise ValueError(f"Scaled {total} suspension rates, expected at least {MIN_RATE_EDITS}")
    return text
