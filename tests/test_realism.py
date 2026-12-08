import re
import unittest
from pathlib import Path

from realism import BALLAST_KG, FLOOR_NODES, MASS_RATIO, ballast, stiffen

ROOT = Path(__file__).resolve().parent.parent

BODY_FIXTURE = '''{
"ukmx5_fit_santafek_body_wagon": {
    "nodes": [
        ["id", "posX", "posY", "posZ", {"nodeWeight":7}],
        ["f3r",  -0.33,  0.3765, 0.23],
        ["f3l",   0.33,  0.3765, 0.23, {}],
        ["f4r",  -0.33,  0.99, 0.23, {"nodeWeight":5.0, "chemEnergy":1000,"burnRate":0.52,"flashPoint":300,"specHeat":0.8,"smokePoint":150,"selfIgnitionCoef":false}],
        ["f4l",   0.33,  0.99, 0.23, {"nodeWeight":5.0, "chemEnergy":1000,"burnRate":0.52,"flashPoint":300,"specHeat":0.8,"smokePoint":150,"selfIgnitionCoef":false}],
        ["f5r",  -0.4, -0.9, 0.62, {"group":"santafek_body","gps","collision":false}],
    ],
},
"ukmx5_fit_santafek_seat_FL": {"nodes": [["id", "posX", "posY", "posZ", {"nodeWeight":7}], ["f3r", 0, 0, 0, {"nodeWeight":9.0}]]},
}'''

SUSPENSION_FIXTURE = '''{
"ukmx5_fit_santafek_strut_F": {
    "beams": [
          ["id1:", "id2:"],
          {"beamPrecompression":1, "beamType":"|NORMAL"},
          {"beamDeform":35000,"beamStrength":250000},
          {"beamSpring":35000,"beamDamp":0},
          ["fh4r","fs1r", {"name":"spring_FR", "precompressionRange":0.15}],
          ["fh4l","fs1l", {"name":"spring_FL", "precompressionRange":0.15}],
          {"beamPrecompression":1.0, "beamType":"|BOUNDED", "beamLongBound":1, "beamShortBound":1},
          {"beamSpring":0,"beamDamp":4000},
          {"beamLimitSpring":0,"beamLimitDamp":0},
          ["fh1r","fs1r", {"name":"shock_FR", "beamDampFast":1600,"beamDampRebound":6900,"beamDampReboundFast":2300,"beamDampVelocitySplit":0.2,"dampCutoffHz":500}],
          ["fh1l","fs1l", {"name":"shock_FL", "beamDampFast":1600,"beamDampRebound":6900,"beamDampReboundFast":2300,"beamDampVelocitySplit":0.2,"dampCutoffHz":500}],
          {"beamSpring":0,"beamDamp":0},
          {"beamLimitSpring":51000,"beamLimitDamp":1000},
          ["fh4r","fs1r", {"longBoundRange":1,"shortBoundRange":0.045,"boundZone":0.1,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          ["fh4l","fs1l", {"longBoundRange":1,"shortBoundRange":0.045,"boundZone":0.1,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          {"beamSpring":0,"beamDamp":0},
          {"beamLimitSpring":251000,"beamLimitDamp":10000},
          ["fh4r","fs1r", {"longBoundRange":0.08,"shortBoundRange":0.075,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          ["fh4l","fs1l", {"longBoundRange":0.08,"shortBoundRange":0.075,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}],
    ],
},
"ukmx5_fit_santafek_spring_R": {
    "beams": [
          ["id1:", "id2:"],
          {"beamPrecompression":1, "beamType":"|NORMAL"},
          {"beamDeform":35000,"beamStrength":250000},
          {"beamSpring":40000,"beamDamp":0},
          {"beamSpring":0.5,"beamDamp":3.5e4},
          ["rh1r","r1rr", {"name":"spring_RR", "precompressionRange":0.183}],
          ["rh1l","r1ll", {"name":"spring_RL", "precompressionRange":0.183}],
    ],
},
"ukmx5_fit_santafek_shock_R": {
    "beams": [
          ["id1:", "id2:"],
          {"beamPrecompression":1.0, "beamType":"|BOUNDED", "beamLongBound":1.0, "beamShortBound":1.0},
          {"beamDeform":15000,"beamStrength":150000},
          {"beamLimitSpring":0,"beamLimitDamp":0},
          {"beamSpring":0,"beamDamp":4000},
          ["rh1r","r1rr", {"name":"shock_RR", "beamDampFast":1600,"beamDampRebound":6800,"beamDampReboundFast":2267,"beamDampVelocitySplit":0.2,"dampCutoffHz":500}],
          ["rh1l","r1ll", {"name":"shock_RL", "beamDampFast":1600,"beamDampRebound":6800,"beamDampReboundFast":2267,"beamDampVelocitySplit":0.2,"dampCutoffHz":500}],
          {"beamSpring":0,"beamDamp":0},
          {"beamLimitSpring":51000,"beamLimitDamp":1000},
          ["rh1r","r1rr", {"longBoundRange":1,"shortBoundRange":0.025,"boundZone":0.1,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          ["rh1l","r1ll", {"longBoundRange":1,"shortBoundRange":0.025,"boundZone":0.1,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          {"beamSpring":0,"beamDamp":0},
          {"beamLimitSpring":251000,"beamLimitDamp":10000},
          ["rh1r","r1rr", {"longBoundRange":0.08,"shortBoundRange":0.08,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}],
          ["rh1l","r1ll", {"longBoundRange":0.08,"shortBoundRange":0.08,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}],
    ],
},
}'''

SUSPENSION_THIN = '''{
"ukmx5_fit_santafek_strut_F": {"beams": [["id1:", "id2:"], {"beamSpring":35000}]},
"ukmx5_fit_santafek_spring_R": {"beams": [["id1:", "id2:"], {"beamSpring":40000}]},
"ukmx5_fit_santafek_shock_R": {"beams": [["id1:", "id2:"], {"beamSpring":0}]},
}'''


def header_default(text):
    header = re.search(r'^\s*\["id"[^\n]*$', text, re.MULTILINE)
    if not header:
        return None
    match = re.search(r'"nodeWeight"\s*:\s*([\d.]+)', header.group(0))
    return float(match[1]) if match else None


def node_weights(text):
    default = header_default(text)
    weights = {}
    for node in FLOOR_NODES:
        row = re.search(r'^\s*\["' + node + r'"[^\n]*$', text, re.MULTILINE).group(0)
        match = re.search(r'"nodeWeight"\s*:\s*([\d.]+)', row)
        weights[node] = float(match[1]) if match else default
    return weights


def torque_points(source):
    line = next(line for line in source.splitlines()
                if '"torque":[["rpm","torque"]' in line)
    return [(float(rpm), float(torque))
            for rpm, torque in re.findall(r'\[([\d.]+),([\d.]+)\]', line)]


class BallastTest(unittest.TestCase):
    def test_floor_nodes_add_185_kg(self):
        before = node_weights(BODY_FIXTURE)
        self.assertEqual(before["f3r"], 7.0)
        self.assertEqual(before["f4r"], 5.0)
        edited = ballast(BODY_FIXTURE)
        after = node_weights(edited)
        self.assertEqual(sum(after.values()) - sum(before.values()), BALLAST_KG)
        for node in FLOOR_NODES:
            self.assertEqual(after[node], before[node] + BALLAST_KG / len(FLOOR_NODES))

    def test_rows_without_object_get_absolute_weights(self):
        edited = ballast(BODY_FIXTURE)
        self.assertIn('["f3r",  -0.33,  0.3765, 0.23, {"nodeWeight":53.25}]', edited)
        self.assertIn('["f3l",   0.33,  0.3765, 0.23, {"nodeWeight":53.25}]', edited)
        self.assertIn('"nodeWeight":51.25', edited)

    def test_header_and_other_rows_unchanged(self):
        edited = ballast(BODY_FIXTURE)
        self.assertIn('["id", "posX", "posY", "posZ", {"nodeWeight":7}]', edited)
        row = re.search(r'^\s*\["f5r"[^\n]*$', edited, re.MULTILINE).group(0)
        self.assertNotIn('"nodeWeight"', row)
        self.assertIn('["f3r", 0, 0, 0, {"nodeWeight":9.0}]', edited)

    def test_variable_weight_raises(self):
        fixture = BODY_FIXTURE.replace(
            '["f3r",  -0.33,  0.3765, 0.23]',
            '["f3r",  -0.33,  0.3765, 0.23, {"nodeWeight":"$floorWeight"}]')
        with self.assertRaisesRegex(TypeError, "variable nodeWeight"):
            ballast(fixture)

    def test_missing_floor_node_raises(self):
        fixture = re.sub(r'^\s*\["f4l"[^\n]*\n', '', BODY_FIXTURE, flags=re.MULTILINE)
        with self.assertRaisesRegex(ValueError, "Missing floor node f4l"):
            ballast(fixture)


class StiffenTest(unittest.TestCase):
    def test_front_and_rear_rates(self):
        edited = stiffen(SUSPENSION_FIXTURE)
        self.assertIn('{"beamSpring":38360,"beamDamp":0}', edited)
        self.assertIn('{"beamSpring":43840,"beamDamp":0}', edited)
        self.assertIn('"beamDampFast":1754,"beamDampRebound":7562,"beamDampReboundFast":2521', edited)
        self.assertIn('"beamDampFast":1754,"beamDampRebound":7453,"beamDampReboundFast":2485', edited)
        self.assertIn('"beamLimitSpring":55896,"beamLimitDamp":1096', edited)
        self.assertIn('"beamLimitSpring":275096,"beamLimitDamp":10960', edited)
        self.assertIn('{"beamSpring":0,"beamDamp":4384}', edited)

    def test_decimal_and_exponent_rates(self):
        edited = stiffen(SUSPENSION_FIXTURE)
        self.assertIn('{"beamSpring":0.548,"beamDamp":38360}', edited)

    def test_zeroes_and_other_values_unchanged(self):
        edited = stiffen(SUSPENSION_FIXTURE)
        self.assertIn('{"beamSpring":0,"beamDamp":0}', edited)
        self.assertIn('{"beamLimitSpring":0,"beamLimitDamp":0}', edited)
        self.assertIn('"beamLimitDampRebound":0', edited)
        self.assertIn('"beamDeform":35000', edited)
        self.assertIn('"beamDeform":15000', edited)

    def test_variable_rate_raises(self):
        fixture = SUSPENSION_FIXTURE.replace(
            '{"beamSpring":35000,"beamDamp":0}',
            '{"beamSpring":"$springRate","beamDamp":0}')
        with self.assertRaisesRegex(TypeError, "variable rate"):
            stiffen(fixture)

    def test_minimum_edit_count(self):
        with self.assertRaisesRegex(ValueError, "expected at least"):
            stiffen(SUSPENSION_THIN)


class EngineSourceTest(unittest.TestCase):
    def test_curve_peak_and_power(self):
        points = torque_points((ROOT / "src" / "uk-build.cjs").read_text(encoding="utf-8"))
        self.assertEqual(max(torque for _, torque in points), 265)
        power = max(torque * rpm / 9549.3 for rpm, torque in points)
        self.assertAlmostEqual(power, 117.6, delta=0.1)

    def test_wastegate_fully_open(self):
        source = (ROOT / "src" / "uk-build.cjs").read_text(encoding="utf-8")
        self.assertRegex(source, r'"wastegateStart"\s*:\s*0\b')
        self.assertRegex(source, r'"wastegateLimit"\s*:\s*0\b')
        self.assertNotIn('"wastegateStart":5.5', source)

    def test_ratios_and_driveline(self):
        source = (ROOT / "src" / "uk-build.cjs").read_text(encoding="utf-8")
        ratios = re.search(r'"gearRatios":\[([^\]]+)\]', source)
        values = [float(value) for value in ratios[1].split(",")]
        for ratio in (4.639, 2.826, 1.841, 1.386, 1.000, 0.772):
            self.assertIn(ratio, values)
        self.assertIn(-3.385, values)
        self.assertRegex(source, r'gearRatio\s*:\s*3\.648')
        self.assertIn('"batteryCapacity":13.8', source)

    def test_coupler_caps(self):
        coupler = (ROOT / "src" / "ukmx5HybridCoupler.lua").read_text(encoding="utf-8")
        self.assertIn('min(304,72000/max(omega,1))', coupler)
        self.assertIn('min(367,186100/max(omega,1))', coupler)
        self.assertEqual(MASS_RATIO, 1.096)
