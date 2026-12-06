import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from finish import PRESET, PAINT, prepare

class PlateTest(unittest.TestCase):
    def test_custom_plate_pair_and_positions(self):
        with tempfile.TemporaryDirectory() as tmp:
            car=Path(tmp)
            pc=car/(PRESET+".pc")
            pc.write_text(json.dumps({"paints":[{}],"parts":{}}))
            (car/("info_"+PRESET+".json")).write_text('{"Description":"UK."}')
            prepare(car,"AB24 CDE")
            data=json.loads(pc.read_text())
            self.assertEqual(data["licenseName"],"AB24 CDE")
            self.assertEqual(data["paints"][0],PAINT)
            doc=ET.parse(car/"ukmx5_reg.dae")
            for axle,edge in (("F",-2.28),("R",2.494)):
                name="ukmx5_reg_"+axle
                self.assertEqual(data["parts"]["santafek_licenseplate_"+axle],name)
                points=list(map(float,doc.find(".//{*}float_array[@id='"+name+"posA']").text.split()))
                y=points[1::3]
                self.assertTrue(max(y)<edge if axle=="F" else min(y)>edge)
                with Image.open(car/(name+".png")) as im:
                    self.assertEqual(im.size,(1040,222))
                    r,g,b=im.getpixel((4,4))
                    self.assertGreater(r,210)
                    self.assertTrue(b<150 if axle=="R" else b>190)
    def test_invalid_registration(self):
        with self.assertRaises(ValueError):
            prepare(Path("."),"",None)

