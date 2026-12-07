"""Model the UK PHEV pack, motor and suspension rates in fitted JBeam text."""
import re

from geometry import edit_rows, part_definitions, sections

BALLAST_KG = 185.0
MASS_RATIO = 1.096

BODY = "ukmx5_fit_santafek_body_wagon"
FLOOR_NODES = ("f3r", "f3l", "f4r", "f4l")
# The donor body's f3 floor nodes inherit 7 kg; f4 carries 5 kg explicitly.
# Absolute weights must add 46.25 kg to each, so the ballast is exactly 185 kg.
INHERITED_KG = {"f3r": 7.0, "f3l": 7.0, "f4r": 5.0, "f4l": 5.0}
WEIGHTS = {node: INHERITED_KG[node] + BALLAST_KG / len(FLOOR_NODES)
           for node in FLOOR_NODES}
SUSPENSION = ("ukmx5_fit_santafek_strut_F", "ukmx5_fit_santafek_spring_R",
              "ukmx5_fit_santafek_shock_R")
RATE = re.compile(
    r'("(?:beamSpring|beamDamp|beamDampFast|beamDampRebound|beamDampReboundFast|'
    r'beamLimitSpring|beamLimitDamp)"\s*:\s*)(-?\d+(?:\.\d+)?)'
)


def ballast(text):
    """Add 185 kg across the floor nodes of the fitted wagon body."""
    part = part_definitions(text).get(BODY)
    if part is None:
        raise ValueError("Missing fitted body part " + BODY)

    def set_weight(row):
        node = re.match(r'\s*\["([^"]+)"', row)
        if not node or node[1] not in WEIGHTS:
            return row
        weight = str(WEIGHTS[node[1]])
        if '"nodeWeight"' in row:
            return re.sub(r'("nodeWeight"\s*:\s*)[\d.]+',
                          lambda match: match[1] + weight, row, count=1)
        return re.sub(r'(\{)', lambda match: match[1] + '"nodeWeight":' + weight + ',',
                      row, count=1)

    nodes = sections(part, {"nodes": lambda table: edit_rows(table, set_weight)})
    return text.replace(part, nodes, 1)


def stiffen(text):
    """Scale spring and damper rates by 1.096 for the 185 kg mass increase."""
    def scale(table):
        return RATE.sub(lambda match: match[1] + str(round(float(match[2]) * MASS_RATIO)),
                         table)

    for name in SUSPENSION:
        part = part_definitions(text).get(name)
        if part is None:
            raise ValueError("Missing fitted suspension part " + name)
        beams = sections(part, {"beams": scale})
        text = text.replace(part, beams, 1)
    return text
