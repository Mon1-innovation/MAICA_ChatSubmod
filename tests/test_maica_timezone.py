import builtins
import datetime
import io
import ntpath
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest


PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "game" / "python-packages"
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

import maica_timezone as tz


@pytest.fixture
def system(monkeypatch):
    # MAS can provide the name mapping without any local IANA transition data.
    monkeypatch.setattr(tz, "ZoneInfo", None)
    monkeypatch.setattr(tz, "pytz", None)
    monkeypatch.setattr(tz, "tz_win", {"America/Los_Angeles", "Asia/Tokyo", "Asia/Shanghai"})
    files = {}
    env = {}
    path = SimpleNamespace(join=ntpath.join, realpath=lambda filename: files.get(filename, filename))
    monkeypatch.setattr(tz, "os", SimpleNamespace(environ=env, path=path))

    def read_file(filename, mode):
        if filename not in files:
            raise IOError(filename)
        return io.BytesIO(files[filename])

    def set_clock(minutes, dst=0):
        now = 1784116800
        local = time.struct_time(time.gmtime(now + minutes * 60)[:8] + (dst,))
        clock = SimpleNamespace(time=lambda: now, localtime=lambda timestamp: local)
        monkeypatch.setattr(tz, "time", clock)

    monkeypatch.setattr(tz, "open", read_file, raising=False)
    set_clock(-420, dst=1)
    return SimpleNamespace(files=files, env=env, set_clock=set_clock)


def test_renpy_optional_import_failures_do_not_block_android_startup(monkeypatch):
    original_import = builtins.__import__

    def renpy_import(name, *args, **kwargs):
        if name in ("zoneinfo", "tzlocal.windows_tz"):
            # Some tzlocal releases import zoneinfo during package initialization.
            raise AttributeError("module 'sysconfig' has no attribute 'get_config_var'")
        if name == "pytz":
            raise Exception("Ren'Py could not load an optional package")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", renpy_import)
    monkeypatch.delitem(sys.modules, "maica_timezone")
    import maica_timezone as mobile

    monkeypatch.setitem(sys.modules, "jnius", None)
    monkeypatch.setenv("TZ", "UTC")
    mobile.time = SimpleNamespace(time=lambda: 0, localtime=time.gmtime)
    assert mobile.get_system_timezone(android=True) == "UTC"


def test_mas_pytz_avoids_enumerating_resources_and_checks_local_rules(system, monkeypatch):
    def enumerate_zones(name):
        pytest.fail("MAS pytz.timezone would scan all zone files via pkg_resources")

    def read_zone(name, stream):
        assert name == "America/Los_Angeles"
        assert stream.read() == b"TZif"
        return datetime.timezone(datetime.timedelta(hours=-7))

    mas = SimpleNamespace(
        load_resources=lambda path: None, _zdir="game/python-packages/pytz",
        timezone=enumerate_zones, tzfile=SimpleNamespace(build_tzinfo=read_zone),
    )
    monkeypatch.setattr(tz, "pytz", mas)
    windows = SimpleNamespace(get_localzone_name=lambda: "America/Los_Angeles")
    monkeypatch.setitem(sys.modules, "tzlocal.win32", windows)
    monkeypatch.setattr(tz, "_windows_dst_disabled", lambda: False)
    system.set_clock(-480)
    assert tz.get_system_timezone(windows=True) == "America/Los_Angeles"
    system.files[ntpath.join(mas._zdir, "zoneinfo", "America", "Los_Angeles")] = b"TZif"
    assert tz.get_system_timezone(windows=True) == "Etc/GMT+8"
    system.env["PYTZ_TZDATADIR"] = "custom"
    assert tz.get_system_timezone(windows=True) == "America/Los_Angeles"
    system.files[ntpath.join("custom", "America", "Los_Angeles")] = b"TZif"
    assert tz.get_system_timezone(windows=True) == "Etc/GMT+8"


def test_renpy_resource_errors_fall_back_to_verified_names_or_offset(system, monkeypatch):
    def unavailable(name):
        raise Exception(r"Backslash in filename, use '/' instead: pytz\zoneinfo\Africa\Abidjan")

    monkeypatch.setattr(tz, "ZoneInfo", unavailable)
    monkeypatch.setattr(tz, "pytz", SimpleNamespace(timezone=unavailable))
    system.env["TZ"] = "America/Los_Angeles"
    assert tz.get_system_timezone() == "America/Los_Angeles"
    system.env["TZ"] = "Unknown/Location"
    assert tz.get_system_timezone() == "Etc/GMT+7"
    system.set_clock(345)
    assert tz.get_system_timezone() == "Asia/Kathmandu"


def test_incomplete_platform_modules_do_not_block_other_sources(system, monkeypatch):
    def unavailable():
        raise AttributeError("Missing registry API")

    monkeypatch.setitem(sys.modules, "winreg", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "tzlocal.win32", SimpleNamespace(get_localzone_name=unavailable))
    assert tz.get_system_timezone(windows=True) == "Etc/GMT+7"
    monkeypatch.delattr(tz.os.path, "realpath")
    system.files["/etc/timezone"] = b"America/Los_Angeles"
    assert tz.get_system_timezone() == "America/Los_Angeles"


def test_clock_out_of_range_allows_language_fallback(system, monkeypatch):
    def unavailable(timestamp):
        raise OverflowError("localtime argument out of range")

    monkeypatch.setattr(tz.time, "localtime", unavailable)
    assert tz.get_system_timezone() is None


def test_windows_uses_mas_registry_mapping_without_pytz_data(system, monkeypatch):
    windows = SimpleNamespace(get_localzone_name=lambda: "America/Los_Angeles")
    monkeypatch.setitem(sys.modules, "tzlocal.win32", windows)
    monkeypatch.setattr(tz, "_windows_dst_disabled", lambda: False)
    assert tz.get_system_timezone(windows=True) == "America/Los_Angeles"

    def unavailable():
        raise OSError("Registry unavailable")

    windows.get_localzone_name = unavailable
    assert tz.get_system_timezone(windows=True) == "Etc/GMT+7"


def test_windows_disabled_dst_uses_fixed_offset_even_in_summer(system, monkeypatch):
    system.set_clock(-480)
    windows = SimpleNamespace(get_localzone_name=lambda: "America/Los_Angeles")
    monkeypatch.setitem(sys.modules, "tzlocal.win32", windows)
    monkeypatch.setattr(tz, "_windows_dst_disabled", lambda: True)
    assert tz.get_system_timezone(windows=True) == "Etc/GMT+8"


def test_android_uses_java_timezone_and_handles_missing_bridge(system, monkeypatch):
    def autoclass(name):
        assert name == "java.util.TimeZone"
        return SimpleNamespace(getDefault=lambda: SimpleNamespace(getID=lambda: "Asia/Tokyo"))

    system.set_clock(540)
    monkeypatch.setitem(sys.modules, "jnius", SimpleNamespace(autoclass=autoclass))
    assert tz.get_system_timezone(android=True) == "Asia/Tokyo"
    monkeypatch.setitem(sys.modules, "jnius", None)
    assert tz.get_system_timezone(android=True) == "Etc/GMT-9"


@pytest.mark.parametrize("value,expected", [
    (b"Asia/Tokyo", "Asia/Tokyo"),
    (b"Asia/\xff", "Etc/GMT-9"),
    (object(), "Etc/GMT-9"),
])
def test_android_handles_non_text_bridge_values(system, monkeypatch, value, expected):
    java_zone = SimpleNamespace(getID=lambda: value)
    bridge = SimpleNamespace(autoclass=lambda name: SimpleNamespace(getDefault=lambda: java_zone))
    monkeypatch.setitem(sys.modules, "jnius", bridge)
    system.set_clock(540)
    assert tz.get_system_timezone(android=True) == expected


def test_unix_prefers_tz_then_live_link_then_text_file(system):
    system.files["/etc/timezone"] = b" Asia/Shanghai # local zone\n"
    system.files["/etc/localtime"] = "/var/db/timezone/zoneinfo/America/Los_Angeles"
    system.env["TZ"] = ":/usr/share/zoneinfo/Asia/Tokyo"
    system.set_clock(540)
    assert tz.get_system_timezone() == "Asia/Tokyo"
    system.env.clear()
    system.set_clock(-420, dst=1)
    assert tz.get_system_timezone() == "America/Los_Angeles"
    del system.files["/etc/localtime"]
    system.set_clock(480)
    assert tz.get_system_timezone() == "Asia/Shanghai"


def test_unix_recognizes_system_zone_files_missing_from_mas(system):
    system.set_clock(180)
    system.env["TZ"] = ":Europe/Kyiv"
    system.files["/usr/share/zoneinfo/Europe/Kyiv"] = b"TZif2"
    assert tz.get_system_timezone() == "Europe/Kyiv"
    system.files["/usr/share/zoneinfo/Europe/Kyiv"] = b"invalid"
    assert tz.get_system_timezone() == "Etc/GMT-3"


def test_utc_overrides_localtime_and_stale_fixed_offsets_are_ignored(system):
    system.set_clock(0)
    system.env["TZ"] = "UTC"
    system.files["/etc/localtime"] = "/usr/share/zoneinfo/Asia/Shanghai"
    assert tz.get_system_timezone() == "UTC"
    system.env["TZ"] = "Etc/GMT+8"
    system.files.clear()
    assert tz.get_system_timezone() == "UTC"


@pytest.mark.parametrize("value", [
    "MAS", "local", "Bogus/Location", "/etc/localtime", "../Asia/Tokyo",
    "PST8PDT,M3.2.0/2,M11.1.0/2", "Asia/Tokyo\x00",
])
def test_unknown_names_never_reach_the_backend(system, value):
    system.env["TZ"] = value
    system.files["/etc/timezone"] = b"TZif2\xff"
    assert tz.get_system_timezone() == "Etc/GMT+7"


@pytest.mark.parametrize("minutes,dst,expected", [
    (-720, 0, "Etc/GMT+12"),
    (-420, 1, "Etc/GMT+7"),
    (-240, 0, "Etc/GMT+4"),
    (0, 0, "UTC"),
    (60, 1, "Etc/GMT-1"),
    (345, 0, "Asia/Kathmandu"),
    (600, 0, "Etc/GMT-10"),
    (630, 0, "Australia/Lord_Howe"),
    (630, 1, "Australia/Adelaide"),
    (840, 0, "Etc/GMT-14"),
    (321, 0, None),
])
def test_offset_fallback_uses_actual_wall_time(system, minutes, dst, expected):
    system.set_clock(minutes, dst)
    assert tz.get_system_timezone() == expected


def test_available_rules_reject_a_zone_with_the_wrong_offset(system, monkeypatch):
    system.env["TZ"] = "America/Los_Angeles"
    monkeypatch.setattr(tz, "ZoneInfo", lambda name: datetime.timezone(datetime.timedelta(hours=-7)))
    assert tz.get_system_timezone() == "America/Los_Angeles"
    system.set_clock(-480)
    assert tz.get_system_timezone() == "Etc/GMT+8"
