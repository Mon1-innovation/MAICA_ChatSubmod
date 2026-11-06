import ast
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = ROOT / "game" / "python-packages"
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

import maica_mtrigger


def _builtin_trigger_runtime(monkeypatch, web_music=False):
    source_path = ROOT / "game" / "Submods" / "MAICA_ChatSubmod" / "trigger.rpy"
    source = source_path.read_text(encoding="utf-8").split(
        "init 999 python in maica:", 1
    )[1]
    source = "\n".join(
        line[4:] if line.startswith("    ") else line for line in source.splitlines()
    )
    tree = ast.parse(source, filename=str(source_path))
    names = {
        "_reserved_mtrigger_item_error",
        "_add_mtrigger_item",
        "_valid_mtrigger_selection",
        "get_unlocked_games",
        "minigame_callback",
        "ClothesTrigger",
        "HairTrigger",
        "MinigameTrigger",
        "WeatherTrigger",
        "MusicTrigger",
        "AccessoryTrigger",
    }
    tree.body = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names
    ]

    calls = []
    invalid = []
    store = ModuleType("store")
    store.__path__ = []
    store.renpy = SimpleNamespace(call=lambda *args: calls.append(args))
    store.mas_submod_utils = SimpleNamespace(
        isSubmodInstalled=lambda name: web_music and name == "Netease Music"
    )
    store.songs = SimpleNamespace(
        music_choices=[("Song", "song.ogg"), ("__none__", "legacy.ogg")],
        getPlayingMusicName=lambda: "Song",
    )
    store.mas_play_song = lambda song: calls.append(("play_song", song))
    entry = lambda name: SimpleNamespace(display_name=name, unlocked=True)
    store.mas_selspr = SimpleNamespace(
        CLOTH_SEL_MAP={"outfit": entry("Outfit"), "legacy": entry("__none__")},
        HAIR_SEL_MAP={"hair": entry("Hair"), "legacy": entry("__none__")},
        ACS_SEL_MAP={"hat": entry("Hat"), "legacy": entry("__none__")},
    )
    worn_hat = SimpleNamespace(name="hat")
    store.monika_chr = SimpleNamespace(
        clothes=SimpleNamespace(name="outfit"),
        hair=SimpleNamespace(name="hair"),
        get_acs=lambda: [worn_hat, SimpleNamespace(name="legacy")],
    )
    store.mas_games = SimpleNamespace(game_db={
        "valid": SimpleNamespace(prompt="Chess", eventlabel="game_chess"),
        "legacy": SimpleNamespace(prompt="__none__", eventlabel="game_legacy"),
    })
    store.mas_isGameUnlocked = lambda name: name != "Hangman" and name != "上吊小人"
    store.mas_isMoniAff = lambda higher: True
    sunny = SimpleNamespace(prompt="Sunny", unlocked=True)
    store.mas_weather_def = sunny
    store.mas_current_weather = sunny
    store.mas_weather = ModuleType("store.mas_weather")
    store.mas_weather.WEATHER_MAP = {
        "def": sunny,
        "legacy": SimpleNamespace(prompt="__none__", unlocked=True),
        "rain": SimpleNamespace(prompt="Rain", unlocked=True),
    }
    monkeypatch.setitem(sys.modules, "store", store)
    monkeypatch.setitem(sys.modules, "store.mas_weather", store.mas_weather)

    namespace = dict(vars(maica_mtrigger))
    namespace.update({
        "store": store,
        "_": lambda text: text,
        "log_invalid_mtrigger": lambda *args, **kwargs: invalid.append((args, kwargs)),
    })
    exec(compile(tree, str(source_path), "exec"), namespace)
    namespace["unlocked_games_dict"] = namespace["get_unlocked_games"]()

    manager = maica_mtrigger.MTriggerManager()
    for name, args in (
        ("ClothesTrigger", (maica_mtrigger.common_switch_template, "clothes")),
        ("HairTrigger", (maica_mtrigger.common_switch_template, "hair")),
        ("MinigameTrigger", ()),
        ("WeatherTrigger", ()),
        ("MusicTrigger", ()),
        ("AccessoryTrigger", ()),
    ):
        manager.add_trigger(namespace[name](*args))
    return SimpleNamespace(
        manager=manager, store=store, calls=calls, invalid=invalid, worn_hat=worn_hat
    )


@pytest.fixture
def runtime(monkeypatch):
    return _builtin_trigger_runtime(monkeypatch)


def test_builtin_switches_exclude_reserved_names_from_built_payload(runtime):
    built = {item["name"]: item["exprop"]["item_list"]
             for item in runtime.manager.build_data()}

    assert set(built) == {"clothes", "hair", "minigame", "weather", "music", "accessory"}
    assert all("__none__" not in choices for choices in built.values())
    assert "wear|__none__" not in built["accessory"]
    assert "unwear|__none__" not in built["accessory"]
    assert {"玩家挑选", "Outfit"} <= set(built["clothes"])
    assert {"玩家挑选", "Hair"} <= set(built["hair"])
    assert {"玩家自行选择", "Chess"} <= set(built["minigame"])
    assert {"Sunny", "Rain"} <= set(built["weather"])
    assert {"玩家自行选择", "Song", "停止/静音"} <= set(built["music"])
    assert {"wear|玩家挑选", "wear|Hat", "unwear|Hat"} <= set(built["accessory"])
    rejected = {args[0] for args, kwargs in runtime.invalid
                if args[1] == "__none__" and "reserved" in kwargs.get("reason", "")}
    assert rejected == set(built)


@pytest.mark.parametrize("name,choice,expected", [
    ("clothes", "__none__", ("mtrigger_change_clothes", "mas_pick_a_clothes")),
    ("clothes", "玩家挑选", ("mtrigger_change_clothes", "mas_pick_a_clothes")),
    ("hair", "__none__", ("mtrigger_change_hair", "mas_pick_a_clothes")),
    ("hair", "玩家挑选", ("mtrigger_change_hair", "mas_pick_a_clothes")),
    ("minigame", "__none__", ("mtrigger_minigame", "mas_pick_a_game")),
    ("minigame", "玩家自行选择", ("mtrigger_minigame", "mas_pick_a_game")),
    ("weather", "__none__", None),
    ("music", "__none__", None),
    ("accessory", "__none__", None),
    ("accessory", "wear|Hat", ("mtrigger_change_acs", "hat")),
])
def test_legacy_and_readable_choices_keep_their_callback_behavior(runtime, name, choice, expected):
    runtime.manager.triggered(name, {"choice": choice})
    runtime.manager.run_trigger()
    assert runtime.calls == ([] if expected is None else [expected])


@pytest.mark.parametrize("name", ["clothes", "hair", "minigame", "weather", "music", "accessory"])
def test_null_choice_does_not_perform_an_action(runtime, name):
    runtime.manager.triggered(name, {"choice": None})
    runtime.manager.run_trigger()
    assert runtime.calls == []


def test_accessory_unwear_remains_available(runtime):
    runtime.manager.triggered("accessory", {"choice": "unwear|Hat"})
    runtime.manager.run_trigger()
    assert runtime.calls == [("mtrigger_unwear_acs", runtime.worn_hat)]


def test_empty_weather_is_skipped_and_returns_when_data_recovers(runtime):
    legacy = SimpleNamespace(prompt="__none__", unlocked=True)
    runtime.store.mas_weather_def = legacy
    runtime.store.mas_weather.WEATHER_MAP = {"legacy": legacy}

    assert "weather" not in {item["name"] for item in runtime.manager.build_data()}
    assert runtime.manager.trigger_status("weather") is True

    sunny = SimpleNamespace(prompt="Sunny", unlocked=True)
    runtime.store.mas_weather_def = sunny
    runtime.store.mas_weather.WEATHER_MAP = {"def": sunny}
    built = {item["name"]: item for item in runtime.manager.build_data()}
    assert built["weather"]["exprop"]["item_list"] == ["Sunny"]
    runtime.manager.triggered("weather", {"choice": "Sunny"})
    runtime.manager.run_trigger()
    assert runtime.calls == [("mtrigger_weather", sunny)]


@pytest.mark.parametrize("payload,expected_label,expected_selection", [
    ({"choice": "Song", "suggestion": None}, "mtrigger_music_auto", "Song"),
    ({"choice": "Song"}, "mtrigger_music_auto", "Song"),
    ({"choice": "Song", "suggestion": "Online song"}, "mtrigger_neteasemusic_search", "Online song"),
    ({"choice": None, "suggestion": "Online song"}, "mtrigger_neteasemusic_search", "Online song"),
    ({"choice": None, "suggestion": None}, None, None),
    ({"choice": "__none__", "suggestion": None}, None, None),
])
def test_web_music_uses_choice_when_suggestion_is_null(
    monkeypatch, payload, expected_label, expected_selection
):
    runtime = _builtin_trigger_runtime(monkeypatch, web_music=True)
    built = {item["name"]: item for item in runtime.manager.build_data()}
    assert built["music"]["exprop"]["suggestion"] is True
    runtime.manager.triggered("music", payload)
    runtime.manager.run_trigger()

    if expected_label is None:
        assert runtime.calls == []
    else:
        assert len(runtime.calls) == 1
        assert runtime.calls[0][0] == expected_label
        assert runtime.calls[0][-1] == expected_selection


@pytest.mark.parametrize("prefer_suggestion,payload,expected", [
    (True, {"choice": "Song", "suggestion": None}, "Song"),
    (True, {"choice": "Song", "suggestion": ""}, ""),
    (True, {"choice": "Song", "suggestion": False}, False),
    (False, {"choice": "Song", "suggestion": "Other"}, "Song"),
    (False, {"choice": None, "suggestion": "Other"}, "Other"),
])
def test_suggestion_priority_preserves_non_null_values(prefer_suggestion, payload, expected):
    values = []
    trigger = maica_mtrigger.MTriggerBase(
        maica_mtrigger.common_switch_template,
        "switch",
        callback=values.append,
        exprop=maica_mtrigger.MTriggerExprop(
            item_name_zh="music", item_list=["Song"], suggestion=True
        ),
        perf_suggestion=prefer_suggestion,
    )
    trigger.triggered(payload)
    assert values == [expected]
