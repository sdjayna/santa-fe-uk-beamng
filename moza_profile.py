"""Create a separate Santa Fe wheelbase preset from a local MOZA R5 Pro export."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

NAME = "SANTA FE 2025 UK Premium PHEV - BeamNG"
# Pit House 1.4.2.7 identifies BeamNG.drive as game 24 in its game-launch log.
BEAMNG_GAMES = {"24": {"cars": []}}
SETTINGS = {
    "maximumSteeringAngle": 455, "maximumGameSteeringAngle": 455,
    "gameForceFeedbackStrength": 50, "maximumTorque": 65, "maximumSteeringSpeed": 70,
    "mechanicalDamper": 20, "mechanicalFriction": 8, "naturalInertiaV2": 140,
    "mechanicalSpringStrength": 0, "speedDependentDamping": 0,
    "safeDrivingEnabled": True, "gameForceFeedbackReversal": False,
    "absVibrationSwitch": False, "engineVibrationSwitch": False, "gearShiftVibrationSwitch": False,
    "gearJoltLevel": 0,
}

def build(source, destination):
    with ZipFile(source) as template:
        preset = json.loads(template.read("preset.json"))
        metadata = json.loads(template.read("metadata.json"))
    if preset.get("devices") != ["R5 Pro"] or preset.get("deviceType") != "Motor":
        raise ValueError("Choose an R5 Pro wheelbase preset exported from Pit House")
    params = preset["deviceParams"]
    if SETTINGS.keys() - params.keys():
        raise ValueError("Incompatible wheelbase parameter schema")
    params.update(SETTINGS)
    now = datetime.now().isoformat(timespec="seconds")
    preset.update(id=str(uuid4()), name=NAME, isOfficial=False, lastModified=now,
                  games=BEAMNG_GAMES, gameId=-1, carModels=[], tags=["R5 Pro", "BeamNG.drive"],
                  notes={"0":{"0":{"imageNotePath":[], "textNote":"UK plug-in hybrid road-car setup. "
                        "910 degrees lock to lock. Assisted steering feel is an estimate."}}})
    metadata.update(exported_at=now, exported_by="Santa Fe UK conversion kit")
    with ZipFile(destination, "x", ZIP_DEFLATED) as out:
        for name, value in (("preset.json", preset), ("metadata.json", metadata)):
            out.writestr(name, json.dumps(value, ensure_ascii=True, indent=2))
    return preset["id"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(build(args.source, args.destination))
