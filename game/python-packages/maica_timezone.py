"""Resolve the system timezone for MAICA on both Python 2 and Python 3."""

import calendar
import datetime
import os
import re
import time

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

try:
    import pytz
except ImportError:
    pytz = None

try:
    # MAS ships this mapping even when its pytz package has no zoneinfo files.
    from tzlocal.windows_tz import tz_win
except ImportError:
    tz_win = {}


# IANA has no fixed Etc/GMT identifiers for fractional hours.
_FRACTIONAL_ZONES = {
    -570: "Pacific/Marquesas",
    -210: "America/St_Johns",
    -150: "America/St_Johns",
    210: "Asia/Tehran",
    270: "Asia/Kabul",
    330: "Asia/Kolkata",
    345: "Asia/Kathmandu",
    390: "Asia/Yangon",
    525: "Australia/Eucla",
    570: "Australia/Darwin",
    765: "Pacific/Chatham",
    825: "Pacific/Chatham",
}


def _windows_dst_disabled():
    # Windows keeps the same zone key when the user turns off DST adjustment.
    try:
        try:
            import winreg
        except ImportError:
            import _winreg as winreg
        path = r"SYSTEM\CurrentControlSet\Control\TimeZoneInformation"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            return bool(winreg.QueryValueEx(key, "DynamicDaylightTimeDisabled")[0])
    except (ImportError, IOError, OSError):
        return False


def _system_names(windows, android):
    if android:
        try:
            from jnius import autoclass
            yield autoclass("java.util.TimeZone").getDefault().getID()
        except Exception:
            # Some Android ports lack PyJNIus or cannot access the Java VM.
            pass
    elif windows:
        if _windows_dst_disabled():
            return
        try:
            # Read the Windows key and its IANA mapping without loading pytz data.
            from tzlocal.win32 import get_localzone_name
            yield get_localzone_name()
        except (ImportError, IOError, OSError, LookupError, ValueError):
            pass

    yield os.environ.get("TZ")
    if windows or android:
        return

    # A live zoneinfo link takes precedence over a stale /etc/timezone.
    try:
        yield os.path.realpath("/etc/localtime")
    except (OSError, ValueError):
        pass
    for path in ("/etc/timezone", "/etc/TZ", "/var/db/zoneinfo"):
        try:
            with open(path, "rb") as stream:
                line = stream.readline(256).decode("ascii")
            yield line.split("#", 1)[0]
        except (IOError, OSError, UnicodeError):
            pass


def _zone_name(value):
    if not value:
        return None
    name = value.strip().lstrip(":")
    if name.startswith("/") and "/zoneinfo/" in name:
        name = name.split("/zoneinfo/", 1)[1]
    if name.startswith(("posix/", "right/")):
        name = name.split("/", 1)[1]
    if name in ("UTC", "GMT", "Etc/UTC", "Etc/GMT"):
        return "UTC"
    if "/" not in name:
        return name if name in tz_win else None
    # Reject local placeholders, POSIX rules and paths before any file lookup.
    if not re.match(r"^[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)+$", name):
        return None
    return name


def _has_zone_file(name):
    # Older MAS mappings lack newer names such as Europe/Kyiv. Unix hosts
    # often have system zoneinfo even when the Python runtime has none.
    for root in ("/usr/share/zoneinfo/", "/var/db/timezone/zoneinfo/"):
        try:
            with open(root + name, "rb") as stream:
                if stream.read(4) == b"TZif":
                    return True
        except (IOError, OSError):
            pass
    return False


def _fixed_zone(offset):
    if offset == 0:
        return "UTC"
    if offset % 3600 == 0 and -12 * 3600 <= offset <= 14 * 3600:
        # The observed offset already includes DST. Etc/GMT uses the opposite sign.
        return "Etc/GMT%+d" % (-offset // 3600)
    return None


def _usable_zone(name, timestamp, offset):
    if name == "UTC" or name.startswith("Etc/GMT"):
        return name == _fixed_zone(offset)
    for lookup in (ZoneInfo, pytz.timezone if pytz else None):
        if lookup is None:
            continue
        try:
            zone = lookup(name)
            local = datetime.datetime.fromtimestamp(timestamp, zone)
            return local.utcoffset().total_seconds() == offset
        except (LookupError, IOError, OSError, ValueError):
            continue
    # Without transition data we can still verify the identifier.
    return (
        name in tz_win or name in _FRACTIONAL_ZONES.values()
        or name in ("Australia/Adelaide", "Australia/Lord_Howe")
        or _has_zone_file(name)
    )


def get_system_timezone(windows=False, android=False):
    """Return a backend-compatible IANA name or None for language fallback."""
    timestamp = int(time.time())
    local = time.localtime(timestamp)
    offset = calendar.timegm(local) - timestamp
    for value in _system_names(windows, android):
        name = _zone_name(value)
        if name and _usable_zone(name, timestamp, offset):
            return name

    if offset % 3600 == 0:
        return _fixed_zone(offset)
    if offset % 60:
        return None

    minutes = offset // 60
    if minutes == 630:
        name = "Australia/Adelaide" if local.tm_isdst > 0 else "Australia/Lord_Howe"
    else:
        name = _FRACTIONAL_ZONES.get(minutes)
    if name and _usable_zone(name, timestamp, offset):
        return name
    return None
