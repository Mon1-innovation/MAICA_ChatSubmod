import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
PACKAGER = ROOT / ".github" / "scripts" / "package_release.py"


def test_zip_and_artifact_are_created_even_when_release_is_skipped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    package_step = workflow.index("- name: Create zip package")
    artifact_step = workflow.index("- name: Upload artifact")
    release_step = workflow.index("- name: Create Release")

    assert package_step < artifact_step < release_step
    for step_name in (
        "Create release version file",
        "Download Ignore Translation Conflicts dependency",
        "Download CertifiFixer dependency",
        "Copy documentation into submod package",
        "Stage macOS ImageMagick",
        "Create zip package",
        "Generate Release Notes",
        "Upload artifact",
    ):
        block = workflow.split("- name: " + step_name, 1)[1].split("\n    - name:", 1)[0]
        assert "\n      if:" not in block

    artifact = workflow[artifact_step:release_step]
    for block in (artifact, workflow[release_step:]):
        prefix = "MAICA_ChatSubmod-${{ steps.get_version.outputs.version }}"
        assert prefix + "-generic.zip" in block
        assert prefix + "-macosx.zip" in block
        assert prefix + ".zip" not in block
    assert "release_notes.md" in artifact


def test_packager_selects_platform_files_and_restores_unix_permissions(tmp_path):
    submod = "game/Submods/MAICA_ChatSubmod/"
    common = {
        "characters/HeavenForest.sce",
        submod + "api.rpy",
        "game/python-packages/maica_release_version",
    }
    generic = {
        submod + "magick",
        submod + "magick.exe",
        submod + "lib/bin/futurize.exe",
        "lib/windows-i686/Lib/Cookie.py",
        "lib/linux-x86_64/lib/python2.7/Cookie.py",
    }
    mac = {
        submod + "macosx/magick",
        submod + "macosx/LICENSE",
        "macosx_install/mac_install.command",
        "macosx_install/mac_install_zh.md",
        "macosx_install/mac_install_en.md",
        "Contents/MacOS/lib/darwin-x86_64/Lib/Cookie.py",
    }
    for name in common | generic | mac | {"game/__pycache__/cache.pyc", "game/old.pyo"}:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name, encoding="utf-8")

    subprocess.run([sys.executable, str(PACKAGER), "test"], cwd=tmp_path, check=True)

    for suffix, files in (("generic", generic), ("macosx", mac)):
        with ZipFile(tmp_path / f"MAICA_ChatSubmod-test-{suffix}.zip") as archive:
            assert set(archive.namelist()) == common | files
            for info in archive.infolist():
                assert archive.read(info) == info.filename.encode("utf-8")
                if info.filename.endswith(("/magick", ".command")):
                    assert info.create_system == 3
                    assert (info.external_attr >> 16) & 0o111 == 0o111

    # A failed macOS build must never lead to a release with the Linux fallback.
    (tmp_path / submod / "macosx/magick").write_bytes(b"")
    result = subprocess.run(
        [sys.executable, str(PACKAGER), "missing"], cwd=tmp_path, capture_output=True
    )
    assert result.returncode != 0
    assert b"magick" in result.stderr
    assert not (tmp_path / "MAICA_ChatSubmod-missing-macosx.zip").exists()
