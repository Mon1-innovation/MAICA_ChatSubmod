from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAC_SHIM_DIR = ROOT / "Contents" / "MacOS" / "lib" / "darwin-x86_64" / "Lib"
WINDOWS_SHIM_DIR = ROOT / "lib" / "windows-i686" / "Lib"
INSTALLER = ROOT / "mac_install.command"
GUIDE = ROOT / "mac_install.md"
WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"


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


def test_installer_and_guide_are_packaged_with_the_mac_zip():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    package_step = workflow[
        workflow.index("- name: Create zip packages") :
        workflow.index("- name: Generate Release Notes")
    ]

    assert "chmod +x mac_install.command" in package_step

    mac_zip = package_step[package_step.index("MAICA_ChatSubmod-${version}-macosx.zip") :]
    assert "mac_install.command" in mac_zip
    assert "mac_install.md" in mac_zip


def test_installer_targets_the_packaged_runtime_directory():
    source = INSTALLER.read_text(encoding="utf-8")

    assert source.startswith("#!/bin/bash")
    assert "\r" not in source
    assert "Contents/MacOS/lib/darwin-x86_64/Lib" in source
    assert "Contents/Resources/autorun" in source
    assert "codesign --force --deep --sign -" in source


def test_guide_documents_both_install_targets():
    guide = GUIDE.read_text(encoding="utf-8")

    assert "Contents/Resources/autorun" in guide
    assert "Contents/MacOS/lib/darwin-x86_64/Lib" in guide
    assert "mac_install.command" in guide
