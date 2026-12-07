"""Package the public converter kit without CI metadata or local artefacts."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipInfo, ZipFile

ROOT = Path(__file__).resolve().parent
EXCLUDE = {".git", ".github", "__pycache__", ".venv"}


def tracked():
    for file in sorted(ROOT.rglob("*")):
        if not file.is_file():
            continue
        relative = file.relative_to(ROOT)
        if any(part in EXCLUDE for part in relative.parts):
            continue
        if file.suffix in {".zip", ".pyc"}:
            continue
        yield file, relative


def package(version):
    output = ROOT / f"Santa-Fe-UK-Converter-v{version}.zip"
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=6) as archive:
        for file, relative in tracked():
            info = ZipInfo(relative.as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, file.read_bytes())
    digest = sha256(output.read_bytes()).hexdigest()
    print(f"Built {output.name}")
    print(f"SHA-256: {digest}")
    return output, digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="0.4.1")
    arguments = parser.parse_args()
    package(arguments.version)
