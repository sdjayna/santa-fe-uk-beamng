"""Build the UK add-on locally from the player's Santa Fe and BeamNG archives."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile
from finish import DESCRIPTION, MODEL_TITLE, prepare
from geometry import fit
from realism import ballast, stiffen

ROOT=Path(__file__).resolve().parent
VEH="vehicles/santafek/"
PRESET="uk_premium_phev_4wd"
INPUTS=("santafek.dae","[KR] 2.5 Prestige AWD.pc","santafek_interior.jbeam",
        "santafek_steeringwheels.jbeam","santafek_gauges.jbeam","santafek_suspension_F.jbeam",
        "etk_engine_i4_2.0_petrol.jbeam","etk_engine_i4_2.0_petrol_ecu.jbeam","santafek_fueltank.jbeam",
        "santafek_brakes.jbeam")


def build(donor, game, output, plate="AB24 CDE", font=None, chart=None):
    node=shutil.which("node")
    if not node: raise ValueError("Install Node.js 22 or newer and reopen the terminal")
    if output.exists(): raise ValueError("Choose an unused output filename")
    common=game/"content"/"vehicles"/"common.zip"
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        work=Path(scratch)
        source=work/"vehicle-source"
        source.mkdir()
        for f in (ROOT/"src").iterdir():
            if f.is_file():shutil.copy2(f,work/f.name)
        with ZipFile(donor) as original, ZipFile(common) as game_files:
            for file in INPUTS:
                (source/file).write_bytes(original.read(VEH+file))
            for axle in ("F","R"):
                for file in (f"wheels_{axle}_6.jbeam",f"tires_{axle}_18x8_standard.jbeam"):
                    (source/file).write_bytes(original.read(VEH+"add/"+file))
            (work/"etk_transmission_stock.jbeam").write_bytes(game_files.read("vehicles/common/etk/etk_transmission.jbeam"))
            for script in ("uk-cabin.cjs","uk-build.cjs"):
                subprocess.run([node,str(work/script)],cwd=work,check=True)
            package=work/"uk-package"
            car=package/VEH
            jbeam=(car/"ukmx5_parts.jbeam").read_bytes().decode()
            if not any(line.lstrip().startswith('["driver", -0.449') and '"rightHandCamera":true' in line for line in jbeam.split("\n")):
                raise ValueError("Missing active UK driver-camera row")
            for field,expected in (("soundConfig",-16),("soundConfigExhaust",-12)):
                block=re.search(r'"'+field+r'"\s*:\s*\{([^}]+)',jbeam)
                gain=block and re.search(r'"mainGain"\s*:\s*(-?[\d.]+)',block[1])
                if not gain or float(gain[1])!=expected:
                    raise ValueError("Incompatible donor audio definition: "+field)
            fit(original, source, car, PRESET)
            fitted=car/"ukmx5_fitted_parts.jbeam"
            fitted.write_text(stiffen(ballast(fitted.read_text(encoding="utf-8"))),
                              encoding="utf-8")
            from PIL import Image
            with Image.open(ROOT/"previews"/"uk-premium.jpg") as preview:
                preview.save(car/(PRESET+".png"))
        shutil.copy2(work/"ukmx5_cluster.html",car)
        prepare(car,plate,font,chart)
        metadata=package/"mod_info"/"santa_fe_uk_phev"
        (metadata/"images").mkdir(parents=True)
        shutil.copy2(ROOT/"previews"/"uk-premium.jpg",metadata/"icon.jpg")
        shutil.copy2(ROOT/"previews"/"uk-premium.jpg",metadata/"images"/"uk-premium.jpg")
        (metadata/"info.json").write_text(json.dumps({
            "title":MODEL_TITLE,"tag_line":"UK Premium plug-in hybrid in Terracotta Orange Solid (ZGE)",
            "authors":["Santa Fe UK project contributors"],"version_string":"0.4.2",
            "category_title":"Configurations","message":DESCRIPTION+" Requires the KWS 2024 Santa Fe base vehicle.",
            "via":"https://github.com/sdjayna/santa-fe-uk-beamng"
        },indent=2),encoding="utf-8")
        shutil.copy2(ROOT/"THIRD_PARTY.md",metadata)
        shutil.copy2(ROOT/"LICENSE",metadata)
        packed=work/"complete.zip"
        with ZipFile(packed,"w",ZIP_DEFLATED,compresslevel=6) as z:
            for file in sorted(package.rglob("*")):
                if file.is_file():z.write(file,file.relative_to(package).as_posix())
        with ZipFile(packed) as z:
            if z.testzip():raise ValueError("Generated ZIP failed its integrity check")
        packed.rename(output)
    print(f"Built {output}")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("donor",type=Path,help="Your copy of the KWS 2024 santafek mod ZIP")
    p.add_argument("game",type=Path,help="The BeamNG.drive installation folder containing content/vehicles")
    p.add_argument("output",type=Path,help="New add-on ZIP to create")
    p.add_argument("--plate",default="AB24 CDE",help="UK registration used on both plates")
    p.add_argument("--font",help="Legacy option accepted for compatibility. Plates use the prescribed UK alphabet.")
    p.add_argument("--glyph-chart",type=Path,help="Offline copy of the Schedule 4 Part 1 GIF from legislation.gov.uk")
    args=p.parse_args()
    build(args.donor,args.game,args.output,args.plate.upper(),args.font,args.glyph_chart)
