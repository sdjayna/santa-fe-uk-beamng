import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from moza_profile import SETTINGS,build

class ProfileTest(unittest.TestCase):
    def test_packaged_preset_matches_tuning(self):
        preset_path=Path(__file__).resolve().parents[1]/"presets"/"2025-santa-fe-uk-r5-pro.mzpreset"
        with ZipFile(preset_path) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()),{"metadata.json","preset.json"})
            preset=json.loads(archive.read("preset.json"))
        self.assertEqual(preset["devices"],["R5 Pro"])
        self.assertFalse(preset["isOfficial"])
        self.assertEqual(preset["games"],{"24":{"cars":[]}})
        for key,value in SETTINGS.items():
            self.assertEqual(preset["deviceParams"][key],value,key)

    def test_new_independent_r5_profile(self):
        with TemporaryDirectory() as tmp:
            source=Path(tmp)/"original.mzpreset"
            output=Path(tmp)/"santa-fe.mzpreset"
            model={"id":"original","isOfficial":True,"devices":["R5 Pro"],"deviceType":"Motor",
                   "games":{"1":{}},"deviceParams":{**SETTINGS,"maximumSteeringAngle":450,"extra":17}}
            with ZipFile(source,"w") as z:
                z.writestr("preset.json",json.dumps(model))
                z.writestr("metadata.json","{}")
            new_id=build(source,output)
            with ZipFile(output) as z:
                actual=json.loads(z.read("preset.json"))
            self.assertNotEqual(new_id,model["id"])
            self.assertFalse(actual["isOfficial"])
            self.assertEqual(actual["deviceParams"]["maximumSteeringAngle"]*2,910)
            self.assertEqual(actual["deviceParams"]["extra"],17)
            self.assertTrue(actual["deviceParams"]["safeDrivingEnabled"])
            self.assertEqual(actual["games"],{"24":{"cars":[]}})
            with ZipFile(source) as z:
                self.assertEqual(json.loads(z.read("preset.json")),model)
