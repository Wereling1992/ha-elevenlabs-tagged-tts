"""ElevenLabs TTS platform."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from elevenlabs import VoiceSettings
from elevenlabs.core import ApiError
from homeassistant.components.tts import TextToSpeechEntity, TtsAudioType, Voice
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    ATTR_TEXT_PREFIX,
    CONF_LANGUAGE_CODE,
    DEFAULT_APPLY_TEXT_NORMALIZATION,
    DEFAULT_MODEL,
    DEFAULT_OUTPUT_FORMAT,
    DEFAULT_SIMILARITY_BOOST,
    DEFAULT_SPEED,
    DEFAULT_STABILITY,
    DEFAULT_STYLE,
    DEFAULT_TEXT_PREFIX,
    DEFAULT_USE_SPEAKER_BOOST,
    DOMAIN,
    TTS_TIMEOUT,
)

_LOGGER = logging.getLogger(__name__)

SUPPORT_LANGUAGES = ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh", "zh-Hant", "zh-HK", "zh-TW", "yue", "ja", "hu", "ko"]

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ElevenLabs TTS platform via config entry."""
    # Get the client from the integration data
    if DOMAIN not in hass.data or config_entry.entry_id not in hass.data[DOMAIN]:
        _LOGGER.error("ElevenLabs integration not loaded")
        return
        
    client = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities([ElevenLabsTTSProvider(hass, client, config_entry)])


def _merge_options(
    defaults: dict[str, Any],
    profile: dict[str, Any] | None,
    call_options: dict[str, Any],
) -> dict[str, Any]:
    """Decide the final TTS settings from defaults, a voice profile, and per-call options.

    defaults:     integration-wide defaults (always contains every key)
    profile:      the selected voice profile's settings, or None if no profile was used
    call_options: options passed in the tts.speak call, e.g. {"speed": 1.2}
                  (when a profile is used, voice/voice_profile are already stripped)
    """
    # Preserves the original behaviour: a profile wins outright and per-call
    # options are ignored when a profile is selected.
    if profile is not None:
        return {**defaults, **profile}
    return {**defaults, **call_options}


def _find_voice_profile_name(
    candidate: Any, voice_profiles: dict[str, Any]
) -> str | None:
    """Return the canonical profile name for a case-insensitive match.

    Returns None when the candidate does not match a profile name; the caller
    must then leave the raw voice value untouched (ElevenLabs voice IDs are
    case-sensitive).
    """
    if not isinstance(candidate, str):
        return None
    folded = candidate.strip().casefold()
    if not folded:
        return None
    for name in voice_profiles:
        if name.casefold() == folded:
            return name
    return None


def _resolve_text_prefix(
    profile: dict[str, Any] | None, call_options: dict[str, Any]
) -> str:
    """Resolve text_prefix with per-call > profile > empty precedence.

    This is the single exception to the profile-wins rule in _merge_options.
    An explicit per-call value (including "") overrides the profile.
    """
    if ATTR_TEXT_PREFIX in call_options and call_options[ATTR_TEXT_PREFIX] is not None:
        return str(call_options[ATTR_TEXT_PREFIX])
    if profile is not None and profile.get(ATTR_TEXT_PREFIX) is not None:
        return str(profile[ATTR_TEXT_PREFIX])
    return DEFAULT_TEXT_PREFIX


class ElevenLabsTTSProvider(TextToSpeechEntity):
    """ElevenLabs TTS provider."""

    def __init__(self, hass: HomeAssistant, client, config_entry: ConfigEntry) -> None:
        """Initialize ElevenLabs TTS provider."""
        self.hass = hass
        self._client = client
        self._config_entry = config_entry
        # Shown in the UI; also slugifies to the tts.elevenlabs_tagged_tts entity_id
        self._attr_name = "ElevenLabs Tagged TTS"

    @property
    def unique_id(self) -> str:
        """Return a unique ID for this TTS entity."""
        # One entity per config entry; a fixed ID collides with multiple API keys
        return f"{DOMAIN}_{self._config_entry.entry_id}"

    @property
    def default_language(self) -> str:
        """Return the default language."""
        return "en"

    @property
    def supported_languages(self) -> list[str]:
        """Return list of supported languages."""
        return SUPPORT_LANGUAGES

    @property
    def supported_options(self) -> list[str]:
        """Return list of supported options."""
        return [
            "voice_profile",
            "voice",
            "model_id", 
            "stability",
            "similarity_boost",
            "style",
            "speed",
            "use_speaker_boost",
            "apply_text_normalization",
            ATTR_TEXT_PREFIX,
        ]

    @property
    def default_options(self) -> dict[str, Any]:
        """Return dict of default options."""
        return {
            "voice": "21m00Tcm4TlvDq8ikWAM",  # Default Rachel voice
            "model_id": DEFAULT_MODEL,
            "stability": DEFAULT_STABILITY,
            "similarity_boost": DEFAULT_SIMILARITY_BOOST,
            "style": DEFAULT_STYLE,
            "speed": DEFAULT_SPEED,
            "use_speaker_boost": DEFAULT_USE_SPEAKER_BOOST,
            "apply_text_normalization": DEFAULT_APPLY_TEXT_NORMALIZATION,
        }

    @callback
    def async_get_supported_voices(self, language: str) -> list[Voice]:
        """Return list of supported voices for Assist pipeline."""
        voices = []
        
        # Get voice profiles from config entry
        voice_profiles = self._config_entry.options.get("voice_profiles", {})
        
        _LOGGER.debug("Getting supported voices for language %s, found %d voice profiles", 
                     language, len(voice_profiles))
        
        # Add each configured voice profile as a selectable voice
        for profile_name, profile_data in voice_profiles.items():
            voice_id = profile_data.get("voice", "")
            
            # Create a Voice object for this profile
            # The voice_id in Voice() becomes the identifier used in the Assist pipeline
            # When selected, it will be passed as the "voice" option to async_get_tts_audio
            voices.append(
                Voice(
                    voice_id=profile_name,  # Use profile name as the voice identifier
                    name=profile_name,  # Display name in UI
                )
            )
            _LOGGER.debug("Added voice profile '%s' (ElevenLabs voice: %s) to supported voices", 
                         profile_name, voice_id)
        
        # If no profiles configured, return empty list to use default
        if not voices:
            _LOGGER.debug("No voice profiles configured, Assist will use default voice")
        
        return voices

    async def async_get_tts_audio(
        self, message: str, language: str, options: dict[str, Any] | None = None
    ) -> TtsAudioType:
        """Load TTS audio file from ElevenLabs."""
        _LOGGER.debug("TTS request received for message length: %d", len(message))
        _LOGGER.debug("Language: %s", language) 
        _LOGGER.debug("Options: %s", options)
        
        if options is None:
            options = {}
        
        # Get voice profiles from config entry
        voice_profiles = self._config_entry.options.get("voice_profiles", {})
        
        # Check if voice_profile is explicitly provided
        voice_profile_name = options.get("voice_profile")
        
        # If no explicit voice_profile but "voice" is provided, check if it matches a
        # profile name (case-insensitively). Raw voice IDs are case-sensitive and
        # are never rewritten.
        if not voice_profile_name and "voice" in options:
            potential_profile = _find_voice_profile_name(options["voice"], voice_profiles)
            if potential_profile is not None:
                voice_profile_name = potential_profile
                _LOGGER.debug("Voice '%s' matches a voice profile, using profile settings", potential_profile)
        
        _LOGGER.debug("Voice profile requested: %s", voice_profile_name)
        
        profile = voice_profiles.get(voice_profile_name) if voice_profile_name else None
        if voice_profile_name and profile is None:
            _LOGGER.warning("Voice profile '%s' not found in profiles %s, using default options",
                          voice_profile_name, list(voice_profiles.keys()))
        
        call_options = dict(options)
        if profile is not None:
            # "voice" held the profile name, not an ElevenLabs voice ID
            call_options.pop("voice", None)
            call_options.pop("voice_profile", None)
        merged_options = _merge_options(self.default_options, profile, call_options)

        # text_prefix is the only per-call option that may override a profile.
        text_prefix = _resolve_text_prefix(profile, call_options)
        text = f"{text_prefix}{message}" if text_prefix else message
        if text_prefix:
            _LOGGER.debug(
                "Applied text_prefix %r (message length %d -> %d)",
                text_prefix,
                len(message),
                len(text),
            )

        language_code = ""
        if profile is not None and profile.get(CONF_LANGUAGE_CODE) is not None:
            language_code = str(profile[CONF_LANGUAGE_CODE]).strip()
        if not language_code:
            language_code = language

        voice_id = merged_options["voice"]
        model_id = merged_options["model_id"]
        stability = merged_options["stability"]
        similarity_boost = merged_options["similarity_boost"]
        style = merged_options["style"]
        speed = merged_options["speed"]
        use_speaker_boost = merged_options["use_speaker_boost"]
        apply_text_normalization = merged_options["apply_text_normalization"]
        
        voice_settings = VoiceSettings(
            stability=stability,
            similarity_boost=similarity_boost,
            style=style,
            use_speaker_boost=use_speaker_boost,
            speed=speed,
        )
        
        convert_params = {
            "text": text,
            "voice_id": voice_id,
            "model_id": model_id,
            "voice_settings": voice_settings,
            "apply_text_normalization": apply_text_normalization,
            "output_format": DEFAULT_OUTPUT_FORMAT,
            # Every current TTS model accepts this (scripts/probe_model_params.py)
            "language_code": language_code,
        }
        
        try:
            async with asyncio.timeout(TTS_TIMEOUT):
                # Collect all audio bytes from the async generator
                chunks = [
                    chunk async for chunk in self._client.text_to_speech.convert(**convert_params)
                ]
        except TimeoutError as err:
            raise HomeAssistantError("Timed out generating ElevenLabs TTS audio") from err
        except ApiError as err:
            # err.body carries ElevenLabs' explanation (e.g. unsupported setting for a model)
            raise HomeAssistantError(
                f"ElevenLabs API error {err.status_code}: {err.body}"
            ) from err
        
        audio_bytes = b"".join(chunks)
        if not audio_bytes:
            raise HomeAssistantError("No audio data received from ElevenLabs")
        
        _LOGGER.debug(
            "Generated %d bytes of audio for voice %s with model %s%s",
            len(audio_bytes),
            voice_id,
            model_id,
            f" using profile '{voice_profile_name}'" if voice_profile_name else "",
        )
        return ("mp3", audio_bytes)
