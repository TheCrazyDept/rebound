"""Build the standalone app from the five runtime modules. No data files."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
MODULES = ("bounds.py", "essential.py", "influence.py", "rebound.py", "restricted.py")

def build():
    files = {name: (ROOT / name).read_bytes() for name in MODULES}
    files["__main__.py"] = b"from rebound import main\nmain()\n"
    target = ROOT / "dist" / "rebound.pyz"
    target.parent.mkdir(exist_ok=True)
    if target.parent.is_symlink() or target.is_symlink():
        raise ValueError("Use a local build directory without symlinks")
    with ZipFile(target, "w") as app:
        for name, data in files.items():
            entry = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100600 << 16
            app.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(target) as app:
        if app.namelist() != list(files) or any(app.read(k) != v for k,v in files.items()):
            raise RuntimeError("The packaged files do not match the source")
    print(target)

if __name__ == "__main__":
    build()
