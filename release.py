"""Package the public converter kit without CI metadata or local artefacts."""
import argparse
import subprocess
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
EXCLUDE = {".git", ".github", "__pycache__", ".venv", ".mypy_cache", ".ruff_cache"}
SKIP_SUFFIXES = {".zip", ".pyc"}


def tracked():
    """Yield the files the kit ships, from git when the checkout has it."""
    if (ROOT / ".git").exists():
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others",
             "--exclude-standard"],
            capture_output=True, check=True).stdout.decode()
        for name in listed.split("\0"):
            if not name:
                continue
            relative = Path(name)
            if any(part in EXCLUDE for part in relative.parts):
                continue
            if relative.suffix in SKIP_SUFFIXES or relative.name == ".DS_Store":
                continue
            file = ROOT / relative
            if file.is_file():
                yield file, relative
        return
    for file in sorted(ROOT.rglob("*")):
        if not file.is_file():
            continue
        relative = file.relative_to(ROOT)
        if any(part in EXCLUDE for part in relative.parts):
            continue
        if file.suffix in SKIP_SUFFIXES or file.name == ".DS_Store":
            continue
        yield file, relative


def package(version):
    output = ROOT / f"Santa-Fe-UK-Converter-v{version}.zip"
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=6) as archive:
        for file, relative in tracked():
            info = ZipInfo(relative.as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, file.read_bytes())
    digest = sha256(output.read_bytes()).hexdigest()
    print(f"Built {output.name} ({output.stat().st_size:,} bytes)")
    print(f"SHA-256: {digest}")
    return output, digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="0.4.2")
    arguments = parser.parse_args()
    package(arguments.version)
