import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace

import pytest


API_RPY = Path(__file__).resolve().parents[1] / "game" / "Submods" / "MAICA_ChatSubmod" / "api.rpy"
PACKAGE_ROOT = API_RPY.parents[2] / "python-packages"
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

import migrations


def _extract_function(source, function_name):
    marker = "    def {}():".format(function_name)
    start = source.index(marker)
    next_def = source.find("\n    def ", start + len(marker))
    if next_def == -1:
        return source[start:]
    return source[start:next_def].split("\n    @", 1)[0]


def test_start_maica_rechecks_certifi_after_fixer_without_downgrading():
    source = API_RPY.read_text(encoding="utf-8")
    start_maica = _extract_function(source, "start_maica")

    assert start_maica.index("maica_apply_platform_provider()") < start_maica.index("check_accessibility()")
    assert "if not store.mas_can_import.certifi():" in start_maica
    assert "provider_id" not in start_maica
    assert "maica_start_certifi_download_in_background" not in source
    assert "maica_download_certifi_files" not in source
    assert "maica_certifi_download_thread_running" not in source
    assert "maica_can_update_cacert" not in source


@pytest.mark.parametrize("platform,previous,saved,expected", [
    ("mac", "other", 2, 1),
    ("linux", "other", "2", 1),
    ("linux", "other", 9999, 9999),
    ("mac", "other", 7, 7),
    ("windows", "other", 2, 2),
    ("android", "android", 2, 2),
    ("android", "other", 1, 2),
    ("android", "other", 9999, 9999),
    ("mac", "android", 2, 1),
])
def test_provider_upgrade_and_platform_switch(platform, previous, saved, expected):
    renpy = SimpleNamespace(
        macintosh=platform == "mac", linux=platform in ("linux", "android"),
        android=platform == "android",
    )
    persistent = SimpleNamespace(maica_setting_dict={"provider_id": saved}, _last_boot_os=previous)
    ai = SimpleNamespace(provider_id=saved)
    store = SimpleNamespace(persistent=persistent, maica=SimpleNamespace(maica_instance=ai))
    scope = dict(renpy=renpy, store=store, persistent=persistent)
    source = API_RPY.with_name("migrations.rpy").read_text(encoding="utf-8")
    assert '("1.9.12", migration_1_9_12)' in source
    exec(textwrap.dedent(_extract_function(source, "migration_1_9_12")), scope)
    api = API_RPY.read_text(encoding="utf-8")
    exec(textwrap.dedent(_extract_function(api, "maica_apply_platform_provider")), scope)

    def boot(previous_version, dev=False):
        upgrade = migrations.migration_instance(previous_version, "1.9.12", force_current=dev)
        upgrade.migration_queue = [("1.9.12", scope["migration_1_9_12"])]
        upgrade.migrate()
        scope["maica_apply_platform_provider"]()

    boot("1.9.11")
    assert persistent.maica_setting_dict["provider_id"] == ai.provider_id == expected
    persistent.maica_setting_dict["provider_id"] = 2
    boot("1.9.12")
    assert ai.provider_id == 2
    boot("1.9.12", dev=True)
    assert ai.provider_id == (1 if platform in ("mac", "linux") else 2)


def test_start_maica_leaves_topic_reconciliation_to_the_post_migration_hook():
    start_maica = _extract_function(API_RPY.read_text(encoding="utf-8"), "start_maica")

    assert 'maica_reconcile_topic_state' not in start_maica
    assert 'mas_lockEVL("maica_main", "EVE")' not in start_maica
    assert 'mas_unlockEVL("maica_main", "EVE")' not in start_maica


def test_topic_reconciliation_runs_after_the_migration_plugin():
    api = API_RPY.read_text(encoding="utf-8")
    assert '@store.mas_submod_utils.functionplugin("ch30_preloop", priority=-50)' in api
    assert '@store.mas_submod_utils.functionplugin("ch30_preloop", priority=-25)' in api
    assert 'def maica_topic_state_startup_check():' in api
    assert 'store.maica_reconcile_topic_state(reason="startup")' in api
