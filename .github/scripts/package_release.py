"""Package the staged release tree from the current directory."""

import shutil
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


SUBMOD = Path("game/Submods/MAICA_ChatSubmod")
WINDOWS = SUBMOD / "magick.exe"
LINUX = SUBMOD / "magick"
MAC = SUBMOD / "macosx" / "magick"
INSTALLER = Path("macosx_install/mac_install.command")
GUIDE_ZH = Path("macosx_install/mac_install_zh.md")
GUIDE_EN = Path("macosx_install/mac_install_en.md")
EXECUTABLES = {LINUX, MAC, INSTALLER}


def package(version, platform):
    mac = platform == "macosx"
    roots = ["characters", "game"] + (["Contents", "macosx_install"] if mac else ["lib"])
    required = (MAC, INSTALLER, GUIDE_ZH, GUIDE_EN) if mac else (WINDOWS, LINUX)
    for root in roots:
        if not Path(root).is_dir():
            raise FileNotFoundError(f"Missing release directory: {root}")
    for path in required:
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(f"Missing or empty release file: {path}")

    with ZipFile(f"MAICA_ChatSubmod-{version}-{platform}.zip", "w") as archive:
        for root in roots:
            for path in sorted(Path(root).rglob("*")):
                if not path.is_file() or "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo"):
                    continue
                if mac and (path == LINUX or path.suffix == ".exe"):
                    continue
                if not mac and MAC.parent in path.parents:
                    continue

                # Artifact downloads lose Unix permissions. Restore them inside the ZIP.
                info = ZipInfo.from_file(path)
                info.create_system = 3
                info.external_attr = (0o100755 if path in EXECUTABLES else 0o100644) << 16
                info.compress_type = ZIP_DEFLATED
                with path.open("rb") as source, archive.open(info, "w") as target:
                    shutil.copyfileobj(source, target)


if __name__ == "__main__":
    for platform in ("generic", "macosx"):
        package(sys.argv[1], platform)
