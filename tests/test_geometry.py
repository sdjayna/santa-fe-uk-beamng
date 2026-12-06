import unittest

import numpy as np

from geometry import AXLES, adjust_coordinates, edit_rows, part_definitions, scale_y, sections, wheel_mount, width_map


class GeometryTest(unittest.TestCase):
    def test_axle_positions_and_bumper_mounts(self):
        front, rear = (AXLES[axle][0] for axle in ("F", "R"))
        self.assertAlmostEqual(scale_y(rear) - scale_y(front), 2.815)
        np.testing.assert_array_equal(scale_y(np.array([-2.4, -2.304, 2.507, 2.6])),
                                      [-2.4, -2.304, 2.507, 2.6])

    def test_body_and_mirror_share_mounting_surface(self):
        body, mirror = (1.031087, 1.031448), (1.17425, 1.17425)
        np.testing.assert_allclose(width_map(np.array([-body[0], body[1]]), "body", body, mirror),
                                   [-.950, .950])
        np.testing.assert_allclose(width_map(np.array([-mirror[0], mirror[1]]), "santafek_mirror_L", body, mirror),
                                   [-1.103, 1.103])
        self.assertAlmostEqual(width_map(.950, "santafek_mirror_L", body, mirror),
                               width_map(.950, "body", body, mirror))

    def test_jbeam_edit_keeps_other_tables_and_local_wheel_geometry(self):
        front_part = '''{
           "front":{"slots":[["wheel_F_5","wheel","Wheel",{"nodeOffset":{
              "x":"$=case($trackwidth_F == nil, $trackoffset_F+0.31, $trackwidth_F)", "y":-1.40,"z":0.33}}]],
              // A [ bracket inside a comment.
              "nodes":[["id","posX","posY","posZ"],["n",1.031,-1.34,0.35]],
              "pressures":[["FL",0.255,0.36875,35]]},
           "rear":{"nodes":[["n",1.031,1.43,0.35]]}
        }'''
        parts = part_definitions(front_part)
        self.assertEqual(set(parts), {"front", "rear"})
        fitted = sections(parts["front"], {
            "slots": lambda s: wheel_mount(s, "F"),
            "nodes": lambda s: adjust_coordinates(s, "body", (1.031, 1.031), (1.17425, 1.17425))
        })
        self.assertIn('$trackoffset_F+0.25350000', fitted)
        self.assertIn('"y":-1.42250000', fitted)
        self.assertIn('["n",0.95000000,-1.36250000,0.35]', fitted)
        self.assertIn('["FL",0.255,0.36875,35]', fitted)

    def test_mesh_edit_leaves_node_group_names_and_comments_intact(self):
        source = '[//["shell", ["shell"]]\n["shell", ["shell"]], {"group":["shell"]}]'
        edited = edit_rows(source, lambda row: row.replace('"shell"', '"fitted_shell"', 1))
        self.assertEqual(edited, '[//["shell", ["shell"]]\n["fitted_shell", ["shell"]], {"group":["shell"]}]')
