from __future__ import unicode_literals

from maica_savefile import (
    PLAYER_ADDITION_MAX_BYTES,
    PLAYER_ADDITIONS_MAX_ITEMS,
    TEXT_TYPES,
    PlayerAdditionsValidationError,
    utf8_byte_length,
    validate_player_addition_item,
)


SETTING_RENAMES = {
    "sfe_aggressive": "prompt_pname_repl",
    "mf_aggressive": "mf_llm_concl",
    "tnd_aggressive": "mf_const_tools",
    "esc_aggressive": "esearch_llm_concl",
    "amt_aggressive": "mf_precheck_mt",
    "pre_additive": "mf_context_rnds",
    "post_additive": "mt_context_rnds",
    "dscl_pvn": "gen_quality_chk",
    "pre_astp": "mf_disable_loop",
    "post_astp": "mt_disable_loop",
    "enforce_lang": "gen_enforce_lang",
    "sf_extraction": "savefile_access",
    "max_length": "session_len_limit",
}

ADVANCED_SETTING_KEYS = (
    "max_tokens",
    "seed",
    "top_p",
    "temperature",
    "frequency_penalty",
    "presence_penalty",
    "prompt_pname_repl",
    "prompt_monika_nickname",
    "prompt_allow_nickname",
    "mf_llm_concl",
    "mf_sf_access_impl",
    "mf_const_sf_access",
    "mf_const_tools",
    "esearch_llm_concl",
    "mf_precheck_mt",
    "memory_concl_arc",
    "nsfw_acceptive",
    "mf_context_rnds",
    "mt_context_rnds",
    "mf_disable_loop",
    "mt_disable_loop",
    "gen_enforce_lang",
)

RETIRED_PERSISTENT_SETTINGS = (
    "ic_prep",
    "twk_super",
)

TRISTATE_SETTINGS = (
    "mf_sf_access_impl",
    "mf_const_sf_access",
    "memory_concl_arc",
)

TRISTATE_DEFAULTS = {
    "mf_sf_access_impl": 1,
    "mf_const_sf_access": 0,
    "memory_concl_arc": 1,
}

DEFAULT_SESSION_RNDS_LIMIT = 24

MSPIRE_SEARCH_TYPE_MIGRATIONS = {
    "percise_page": "precise_page",
    "in_percise_category": "in_precise_category",
}

try:
    INTEGER_TYPES = (int, long)
except NameError:
    INTEGER_TYPES = (int,)


def _rename_values(values):
    for old, new in SETTING_RENAMES.items():
        if old in values:
            values[new] = values[old]
            values.pop(old, None)


def filter_advanced_settings(values, status=None):
    if not isinstance(values, dict):
        return {}

    filtered = {}
    for key in ADVANCED_SETTING_KEYS:
        if key not in values:
            continue
        if status is not None and not status.get(key, False):
            continue
        filtered[key] = values[key]
    return filtered


def cleanup_advanced_settings(values, status):
    allowed = set(ADVANCED_SETTING_KEYS)
    for key in list(values):
        if key not in allowed:
            values.pop(key, None)
    for key in list(status):
        if key not in allowed:
            status.pop(key, None)
    return values


def remove_retired_persistent_settings(values, status=None):
    for key in RETIRED_PERSISTENT_SETTINGS:
        values.pop(key, None)
        if status is not None:
            status.pop(key, None)
    return values


def normalize_tristate_values(values, warning_callback=None, fill_missing=True):
    for key in TRISTATE_SETTINGS:
        if key not in values and not fill_missing:
            continue
        existed = key in values
        default = TRISTATE_DEFAULTS[key]
        value = values.get(key, default)
        if isinstance(value, bool):
            value = int(value)
        elif not isinstance(value, INTEGER_TYPES) or value not in (0, 1, 2):
            if existed and warning_callback is not None:
                warning_callback(
                    "MAICA: invalid persisted value for {}; reset to {}".format(
                        key, default
                    )
                )
            value = default
        values[key] = value
    return values


def normalize_session_round_limit(values):
    if "session_rnds_limit" not in values:
        return
    limit = values["session_rnds_limit"]
    if isinstance(limit, bool) or not isinstance(limit, INTEGER_TYPES):
        values["session_rnds_limit"] = DEFAULT_SESSION_RNDS_LIMIT
    elif limit != -1:
        values["session_rnds_limit"] = max(10, min(limit, 60))


def migrate_mspire_13004_search_type(values):
    """Preserve pre-1.3.004 MSpire behavior across the backend algorithm change."""
    if not isinstance(values, dict):
        return False
    if values.get("mspire_search_type") != "in_fuzzy_all":
        return False
    values["mspire_search_type"] = "in_precise_category"
    return True


def migrate_setting_values(
    values,
    status=None,
    warning_callback=None,
    fill_missing_tristates=True,
):
    _rename_values(values)
    if status is not None:
        _rename_values(status)

    remove_retired_persistent_settings(values, status)
    normalize_tristate_values(
        values,
        warning_callback,
        fill_missing=fill_missing_tristates,
    )

    if values.get("mf_const_tools") == 3:
        values["mf_const_tools"] = 2
    mspire_search_type = values.get("mspire_search_type")
    if mspire_search_type in MSPIRE_SEARCH_TYPE_MIGRATIONS:
        values["mspire_search_type"] = MSPIRE_SEARCH_TYPE_MIGRATIONS[
            mspire_search_type
        ]
    session_len_limit = values.get("session_len_limit")
    if (
        isinstance(session_len_limit, INTEGER_TYPES)
        and not isinstance(session_len_limit, bool)
        and session_len_limit > 28672
    ):
        values["session_len_limit"] = 28672
    normalize_session_round_limit(values)

    return values


def backup_and_filter_player_additions(
    values,
    backup,
    limit=PLAYER_ADDITIONS_MAX_ITEMS,
    bytes_limit=PLAYER_ADDITION_MAX_BYTES,
    backup_initialized=False,
):
    if not backup_initialized and not backup:
        backup.extend(values)

    active = []
    for value in values:
        if len(active) >= limit:
            break
        try:
            validate_player_addition_item(value, bytes_limit=bytes_limit)
        except PlayerAdditionsValidationError:
            continue
        active.append(value)
    return active
