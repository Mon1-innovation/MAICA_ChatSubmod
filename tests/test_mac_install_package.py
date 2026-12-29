import os
import shutil
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
MAC_SHIM_DIR = ROOT / "Contents" / "MacOS" / "lib" / "darwin-x86_64" / "Lib"
WINDOWS_SHIM_DIR = ROOT / "lib" / "windows-i686" / "Lib"
INSTALLER = ROOT / "macosx_install" / "mac_install.command"
MAGICK = Path("game/Submods/MAICA_ChatSubmod/macosx/magick")


def _shim_names(directory):
    return sorted(path.name for path in directory.iterdir() if path.suffix == ".py")


def test_mac_runtime_shims_match_the_windows_set():
    assert MAC_SHIM_DIR.is_dir()
    mac = _shim_names(MAC_SHIM_DIR)
    windows = _shim_names(WINDOWS_SHIM_DIR)

    assert mac
    assert mac == windows
    for name in mac:
        assert (MAC_SHIM_DIR / name).read_bytes() == (WINDOWS_SHIM_DIR / name).read_bytes()


@pytest.mark.parametrize("readme,language", [("README.md", "zh"), ("README_EN.md", "en")])
def test_readmes_link_to_the_installer_and_guide(readme, language):
    source = (ROOT / readme).read_text(encoding="utf-8")
    for path in (INSTALLER, INSTALLER.with_name("mac_install_{}.md".format(language))):
        assert f"]({path.relative_to(ROOT).as_posix()})" in source
    assert "-generic" in source and "-macosx" in source


def test_installer_targets_the_packaged_runtime_directory():
    source = INSTALLER.read_text(encoding="utf-8")

    assert source.startswith("#!/bin/bash")
    assert b"\r" not in INSTALLER.read_bytes()
    assert "Contents/MacOS/lib/darwin-x86_64/Lib" in source
    assert "Contents/Resources/autorun" in source
    assert 'app="$dir/DDLC.app"' in source
    assert 'RESIGN_MODE="no"' in source[:source.index("main()")]
    assert 'codesign --verify --deep --strict' in source
    assert 'resign_app "$APP" || die' in source
    assert "codesign --force --deep" not in source
    assert "xattr -cr" not in source


@pytest.mark.parametrize("language,notice", [
    ("zh", "> 这篇文档由AI编写"),
    ("en", "> This document was written by AI"),
])
def test_guide_documents_both_install_targets(language, notice):
    guide = INSTALLER.with_name(f"mac_install_{language}.md").read_text(encoding="utf-8")

    assert guide.splitlines()[0] == notice
    assert "Gatekeeper" in guide
    assert "zsh: killed" in guide
    assert "Contents/Resources/autorun" in guide
    assert "Contents/MacOS/lib/darwin-x86_64/Lib" in guide
    assert "mac_install.command" in guide


@pytest.mark.parametrize("shim_only", [False, True])
def test_install_from_outside_the_unpacked_directory(tmp_path, shim_only):
    bash = shutil.which("bash")
    if os.name == "nt" and shutil.which("git"):
        git_bash = Path(shutil.which("git")).parents[1] / "bin/bash.exe"
        if git_bash.is_file():
            bash = str(git_bash)
    if not bash:
        pytest.skip("installer requires bash")

    package = tmp_path / "unpacked release"
    script = package / INSTALLER.relative_to(ROOT)
    script.parent.mkdir(parents=True)
    shutil.copyfile(INSTALLER, script)
    shutil.copytree(MAC_SHIM_DIR, package / MAC_SHIM_DIR.relative_to(ROOT))
    if not shim_only:
        (package / MAGICK.parent).mkdir(parents=True)
        (package / MAGICK).write_bytes(b"macOS magick fixture")
        (package / "characters").mkdir()
        (package / "characters/HeavenForest.sce").touch()

    app = tmp_path / "Monika After Story.app"
    base = app / "Contents/Resources/autorun"
    (base / "game").mkdir(parents=True)
    (base / "game/keep.me").touch()
    lib = app / MAC_SHIM_DIR.relative_to(ROOT)
    lib.mkdir(parents=True)
    command = [bash, script.relative_to(tmp_path).as_posix(), "--app", app.name + "/", "--yes"]
    if shim_only:
        command.append("--shim-only")
    subprocess.run(command, cwd=tmp_path, check=True, stdin=subprocess.DEVNULL)

    assert (base / "game/keep.me").exists()
    assert not (base / "Contents").exists()
    for source in MAC_SHIM_DIR.glob("*.py"):
        assert (lib / source.name).read_bytes() == source.read_bytes()
    assert (base / "characters/HeavenForest.sce").exists() == (not shim_only)
    assert (base / MAGICK).exists() == (not shim_only)
    if not shim_only and os.name == "posix":
        assert os.access(base / MAGICK, os.X_OK)
