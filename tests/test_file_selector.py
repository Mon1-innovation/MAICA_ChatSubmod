import errno
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


GAME = Path(__file__).resolve().parents[1] / "game"
if str(GAME / "python-packages") not in sys.path:
    sys.path.insert(0, str(GAME / "python-packages"))

import file_selector


def picker(monkeypatch, platform, *responses):
    popen = Mock(side_effect=responses)
    monkeypatch.setattr(file_selector, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(file_selector, "subprocess", SimpleNamespace(Popen=popen, PIPE=-1))
    return popen


def result(output="", status=0):
    return SimpleNamespace(returncode=status, communicate=lambda: (output.encode("utf-8"), b""))


def test_mac_picker_keeps_prompt_out_of_script_and_preserves_unicode_path(monkeypatch):
    path = "/Users/测试/My Photos/a 'picture'.png"
    title = '选择 "image"'
    popen = picker(monkeypatch, "darwin", result(path + "\n"))
    assert file_selector.select_file(title) == path
    args = popen.call_args.args[0]
    assert args[:2] == ["/usr/bin/osascript", "-e"]
    assert title not in args[2] and args[3] == title.encode("utf-8")
    assert not popen.call_args.kwargs.get("shell")


def test_linux_falls_back_only_if_zenity_is_missing(monkeypatch):
    missing = OSError(errno.ENOENT, "missing")
    popen = picker(monkeypatch, "linux2", missing, result("/tmp/a b.png\n"))
    assert file_selector.select_file() == "/tmp/a b.png"
    assert [call.args[0][0] for call in popen.call_args_list] == ["zenity", "kdialog"]
    picker(monkeypatch, "linux", missing, missing)
    with pytest.raises(RuntimeError, match="zenity or kdialog"):
        file_selector.select_file()


@pytest.mark.parametrize("platform,response", [("darwin", result("\n")), ("linux", result(status=1))])
def test_cancel_does_not_reopen_picker(monkeypatch, platform, response):
    popen = picker(monkeypatch, platform, response)
    assert file_selector.select_file() == ""
    assert popen.call_count == 1


def test_picker_error_is_reported_without_upload(monkeypatch):
    picker(monkeypatch, "linux", result(status=2))
    path = GAME / "Submods/MAICA_ChatSubmod/screen_subs_vista.rpy"
    source = path.read_text(encoding="utf-8")
    body = source[source.index("    def maica_upload_new_image"):source.index("    def maica_reupload_image")]
    store = Mock()
    messages = []
    renpy = SimpleNamespace(linux=True, notify=messages.append, substitute=str)
    scope = dict(store=store, renpy=renpy, _=str)
    exec(textwrap.dedent(body), scope)
    scope["maica_upload_new_image"]()
    store.maica.upload_vista_image.assert_not_called()
    assert len(messages) == 1 and "zenity" in messages[0]
