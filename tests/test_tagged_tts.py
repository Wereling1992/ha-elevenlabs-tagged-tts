"""Tests for text_prefix injection/override, language_code, voice matching and models."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.elevenlabs_tagged_tts.config_flow import (
    LANGUAGE_CODE_KEY,
    MODEL_KEY,
    PROFILE_NAME_KEY,
    TEXT_PREFIX_KEY,
    VOICE_ID_KEY,
    _map_form_data_to_profile,
    _map_profile_to_form_data,
)
from custom_components.elevenlabs_tagged_tts.const import (
    ALLOWED_MODELS,
    DEFAULT_MODEL,
    DOMAIN,
    FALLBACK_MODELS,
)

ENTITY_ID = "tts.elevenlabs_tagged_tts"

LEGACY_PROFILE = {
    "voice": "voice123",
    "model_id": "eleven_multilingual_v2",
    "stability": 0.3,
    "similarity_boost": 0.75,
    "style": 0.0,
    "speed": 1.1,
    "use_speaker_boost": True,
    "apply_text_normalization": "auto",
}

CANTONESE_PROFILE = {
    **LEGACY_PROFILE,
    "text_prefix": "[Cantonese] ",
    "language_code": "yue",
}


async def _setup(hass: HomeAssistant, profiles: dict | None = None):
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        unique_id="tagged-test-entry",
        data={"api_key": "k"},
        options={"voice_profiles": profiles or {}},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity(hass: HomeAssistant):
    return hass.data["tts"].get_entity(ENTITY_ID)


def _form_defaults(schema) -> dict:
    return {
        k.schema: (k.default() if callable(k.default) else None)
        for k in schema.schema
    }


# --- constants / model list -------------------------------------------------


def test_fallback_models_include_v4_models() -> None:
    assert "eleven_v4" in FALLBACK_MODELS
    assert "eleven_v4_turbo" in FALLBACK_MODELS
    assert len(FALLBACK_MODELS) == 3


def test_allowed_and_fallback_models_are_exactly_three() -> None:
    expected = {"eleven_v3", "eleven_v4", "eleven_v4_turbo"}
    assert set(ALLOWED_MODELS) == expected
    assert len(ALLOWED_MODELS) == 3
    assert set(FALLBACK_MODELS) == expected
    assert len(FALLBACK_MODELS) == 3


def test_default_model_is_eleven_v4() -> None:
    assert DEFAULT_MODEL == "eleven_v4"


def test_supported_languages_include_cantonese() -> None:
    from custom_components.elevenlabs_tagged_tts.tts import SUPPORT_LANGUAGES

    assert "yue" in SUPPORT_LANGUAGES
    for code in ("zh", "zh-Hant", "zh-HK", "zh-TW"):
        assert code in SUPPORT_LANGUAGES


def test_supported_options_include_text_prefix(hass: HomeAssistant) -> None:
    from custom_components.elevenlabs_tagged_tts.tts import ElevenLabsTTSProvider

    provider = ElevenLabsTTSProvider(hass, object(), MockConfigEntry(domain=DOMAIN))
    assert "text_prefix" in provider.supported_options
    assert "text_prefix" not in provider.default_options


# --- text_prefix precedence / injection ------------------------------------


async def test_text_prefix_per_call_without_profile(hass, mock_client) -> None:
    await _setup(hass)
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"text_prefix": "[excited] "}
    )
    assert mock_client.last_convert_kwargs["text"] == "[excited] hello"


async def test_text_prefix_from_profile(hass, mock_client) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Cantonese"}
    )
    assert mock_client.last_convert_kwargs["text"] == "[Cantonese] hello"


async def test_text_prefix_per_call_overrides_profile(hass, mock_client) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello",
        "en",
        {"voice_profile": "Cantonese", "text_prefix": "[excited] "},
    )
    kwargs = mock_client.last_convert_kwargs
    assert kwargs["text"] == "[excited] hello"
    # Only text_prefix is exempt from profile-wins; other per-call options are ignored.
    assert kwargs["voice_settings"].stability == pytest.approx(0.3)
    assert kwargs["model_id"] == "eleven_v4"


async def test_text_prefix_explicit_empty_call_value_clears_profile(
    hass, mock_client
) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Cantonese", "text_prefix": ""}
    )
    assert mock_client.last_convert_kwargs["text"] == "hello"


async def test_empty_or_absent_prefix_leaves_text_unchanged(hass, mock_client) -> None:
    await _setup(hass)
    await _entity(hass).async_get_tts_audio("hello", "en", {"stability": 0.8})
    kwargs = mock_client.last_convert_kwargs
    assert kwargs["text"] == "hello"
    # Per-call options still work when no profile is selected.
    assert kwargs["voice_settings"].stability == pytest.approx(0.8)
    assert kwargs["model_id"] == "eleven_v4"
    assert kwargs["output_format"] == "mp3_44100_128"


async def test_text_prefix_is_concatenated_verbatim_without_added_space(
    hass, mock_client
) -> None:
    profiles = {
        "NoSpace": {**CANTONESE_PROFILE, "text_prefix": "[Cantonese]"},
        "WithSpace": CANTONESE_PROFILE,
    }
    await _setup(hass, profiles)
    entity = _entity(hass)

    await entity.async_get_tts_audio("hello", "en", {"voice_profile": "NoSpace"})
    assert mock_client.last_convert_kwargs["text"] == "[Cantonese]hello"

    await entity.async_get_tts_audio("hello", "en", {"voice_profile": "WithSpace"})
    assert mock_client.last_convert_kwargs["text"] == "[Cantonese] hello"


async def test_legacy_profile_without_new_fields_still_works(hass, mock_client) -> None:
    await _setup(hass, {"Old": LEGACY_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Old"}
    )
    kwargs = mock_client.last_convert_kwargs
    assert kwargs["text"] == "hello"
    assert kwargs["language_code"] == "en"
    assert kwargs["output_format"] == "mp3_44100_128"


async def test_legacy_profile_with_dead_settings_is_ignored(
    hass, mock_client
) -> None:
    profile = {
        **LEGACY_PROFILE,
        "model_id": "eleven_v4",
        "style": 0.9,
        "speed": 2.0,
        "use_speaker_boost": True,
    }
    await _setup(hass, {"Legacy": profile})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Legacy"}
    )
    settings = mock_client.last_convert_kwargs["voice_settings"]
    dumped = settings.model_dump(exclude_none=True)
    assert set(dumped) == {"stability", "similarity_boost"}
    assert dumped["stability"] == pytest.approx(0.3)
    assert dumped["similarity_boost"] == pytest.approx(0.75)


async def test_invalid_model_falls_back_to_default(hass, mock_client) -> None:
    await _setup(
        hass,
        {"Old": {**LEGACY_PROFILE, "model_id": "eleven_multilingual_v2"}},
    )
    entity = _entity(hass)
    await entity.async_get_tts_audio("hello", "en", {"voice_profile": "Old"})
    assert mock_client.last_convert_kwargs["model_id"] == DEFAULT_MODEL

    await entity.async_get_tts_audio(
        "hello", "en", {"model_id": "eleven_flash_v2_5"}
    )
    assert mock_client.last_convert_kwargs["model_id"] == DEFAULT_MODEL


# --- language_code ----------------------------------------------------------


async def test_language_code_profile_overrides_ha_language(hass, mock_client) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Cantonese"}
    )
    assert mock_client.last_convert_kwargs["language_code"] == "yue"


async def test_language_code_falls_back_to_ha_language(hass, mock_client) -> None:
    await _setup(hass, {"Old": LEGACY_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice_profile": "Old"}
    )
    assert mock_client.last_convert_kwargs["language_code"] == "en"


async def test_whitespace_language_code_falls_back_to_ha_language(
    hass, mock_client
) -> None:
    await _setup(hass, {"Blank": {**LEGACY_PROFILE, "language_code": "  "}})
    await _entity(hass).async_get_tts_audio(
        "hello", "fr", {"voice_profile": "Blank"}
    )
    assert mock_client.last_convert_kwargs["language_code"] == "fr"


# --- voice matching ---------------------------------------------------------


async def test_uppercase_voice_profile_name_matches_canonical_profile(
    hass, mock_client
) -> None:
    await _setup(hass, {"Cantonese Voice": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice": "  CANTONESE VOICE  "}
    )
    kwargs = mock_client.last_convert_kwargs
    assert kwargs["voice_id"] == "voice123"
    assert kwargs["text"] == "[Cantonese] hello"
    assert kwargs["language_code"] == "yue"


async def test_raw_voice_id_is_not_modified(hass, mock_client) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    raw_id = "21m00Tcm4TlvDq8ikWAM"
    await _entity(hass).async_get_tts_audio("hello", "en", {"voice": raw_id})
    kwargs = mock_client.last_convert_kwargs
    assert kwargs["voice_id"] == raw_id
    assert kwargs["text"] == "hello"


async def test_unknown_voice_value_passes_through_unchanged(hass, mock_client) -> None:
    await _setup(hass, {"Cantonese": CANTONESE_PROFILE})
    await _entity(hass).async_get_tts_audio(
        "hello", "en", {"voice": "NoSuchProfile"}
    )
    assert mock_client.last_convert_kwargs["voice_id"] == "NoSuchProfile"


# --- existing services remain available ------------------------------------


async def test_get_voices_service_still_works(hass, mock_client) -> None:
    from types import SimpleNamespace
    from unittest.mock import AsyncMock, MagicMock

    await _setup(hass)
    voice = SimpleNamespace(
        voice_id="voice123",
        name="Cantonese Voice",
        category="generated",
        description="A Cantonese voice",
        labels={"accent": "cantonese"},
    )
    other = SimpleNamespace(
        voice_id="voice999",
        name="Other",
        category="premade",
        description="Other voice",
        labels={},
    )
    mock_client.voices.get_all = AsyncMock(
        return_value=MagicMock(voices=[voice, other])
    )

    response = await hass.services.async_call(
        DOMAIN,
        "get_voices",
        {"voice_type": "generated"},
        blocking=True,
        return_response=True,
    )
    assert response == {
        "voices": [
            {
                "voice_id": "voice123",
                "name": "Cantonese Voice",
                "category": "generated",
                "description": "A Cantonese voice",
                "labels": {"accent": "cantonese"},
            }
        ]
    }


# --- config flow / profile mapping -----------------------------------------


def test_profile_mapping_roundtrip_and_legacy_defaults() -> None:
    legacy_form = _map_profile_to_form_data("Old", LEGACY_PROFILE)
    assert legacy_form[TEXT_PREFIX_KEY] == ""
    assert legacy_form[LANGUAGE_CODE_KEY] == ""
    mapped_legacy = _map_form_data_to_profile(
        {k: v for k, v in legacy_form.items() if k not in (TEXT_PREFIX_KEY, LANGUAGE_CODE_KEY)}
    )
    assert mapped_legacy["text_prefix"] == ""
    assert mapped_legacy["language_code"] == ""
    assert mapped_legacy["model_id"] == DEFAULT_MODEL
    assert not {"style", "speed", "use_speaker_boost"} & mapped_legacy.keys()

    full_form = {
        **legacy_form,
        TEXT_PREFIX_KEY: "[Cantonese] ",
        LANGUAGE_CODE_KEY: "yue",
    }
    mapped = _map_form_data_to_profile(full_form)
    assert mapped["text_prefix"] == "[Cantonese] "
    assert mapped["language_code"] == "yue"


async def test_options_flow_adds_profile_with_new_fields(hass, mock_client) -> None:
    entry = await _setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"action": "add_profile"}
    )
    assert result["step_id"] == "add_profile"
    schema_keys = {k.schema for k in result["data_schema"].schema}
    assert TEXT_PREFIX_KEY in schema_keys
    assert LANGUAGE_CODE_KEY in schema_keys

    form = _form_defaults(result["data_schema"])
    form.update(
        {
            PROFILE_NAME_KEY: "Cantonese",
            VOICE_ID_KEY: "voice123",
            MODEL_KEY: "eleven_v4",
            TEXT_PREFIX_KEY: "[Cantonese] ",
            LANGUAGE_CODE_KEY: "yue",
        }
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], form
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    profile = entry.options["voice_profiles"]["Cantonese"]
    assert profile["text_prefix"] == "[Cantonese] "
    assert profile["language_code"] == "yue"
    assert profile["model_id"] == "eleven_v4"
    assert not {"style", "speed", "use_speaker_boost"} & profile.keys()


async def test_options_flow_edit_legacy_profile_defaults_new_fields(
    hass, mock_client
) -> None:
    entry = await _setup(hass, {"Old": LEGACY_PROFILE})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"action": "modify_profile"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"selected_profile": "Old"}
    )
    assert result["step_id"] == "edit_profile"
    form = _form_defaults(result["data_schema"])
    assert form[TEXT_PREFIX_KEY] == ""
    assert form[LANGUAGE_CODE_KEY] == ""
    form.update({TEXT_PREFIX_KEY: "[Cantonese] ", LANGUAGE_CODE_KEY: "yue"})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], form
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["voice_profiles"]["Old"]["text_prefix"] == "[Cantonese] "
    assert entry.options["voice_profiles"]["Old"]["language_code"] == "yue"
