# ElevenLabs Tagged TTS for Home Assistant

A fork of [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) (baseline tag `v0.8.3`) that adds per-profile and per-call text prefixes (for example `[Cantonese] ` and ElevenLabs audio tags), an optional language code override, and the `eleven_v4` / `eleven_v4_turbo` models.

The integration registers as domain `elevenlabs_tagged_tts`; the default TTS entity ID is `tts.elevenlabs_tagged_tts`.

## What this fork adds

| Feature | Behaviour |
|---|---|
| Profile `text_prefix` | Text prepended verbatim to every message before it is sent to ElevenLabs. Empty by default. |
| Per-call `text_prefix` | `tts.speak` option that overrides the profile's `text_prefix` for one call (for example `[excited] `). |
| Profile `language_code` | Optional API language override, for example `yue` for Cantonese. Leave empty to use the Home Assistant language as before. |
| `eleven_v4` / `eleven_v4_turbo` | Added to the built-in fallback model list; models returned live by your account still appear in the dropdown, and any model ID can still be typed in. |
| Deterministic output format | Every request explicitly asks for `mp3_44100_128` and returns `("mp3", audio_bytes)`. |
| Case-insensitive profile names | A `voice` value that matches a profile name ignoring case and surrounding spaces selects that profile. Raw voice IDs are passed through untouched (they are case-sensitive). |

Everything from the upstream integration remains available: API key config flow, `get_voices` service, voice profile management, and the native TTS platform with stability, similarity boost, style, speed, speaker boost and text normalization options.

### Precedence rules

| Setting | Priority |
|---|---|
| `text_prefix` | per-call option > profile `text_prefix` > empty |
| `language_code` | profile `language_code` (if non-empty) > Home Assistant language |
| Other per-call options when a profile is selected | Ignored, profile values win (upstream behaviour) |
| Other per-call options when no profile is selected | per-call option > integration default |

`text_prefix` is the only per-call option that can override a selected profile. It is joined directly to the message with no automatically added space, so include a trailing space in the prefix if you want one.

## Installation

### HACS (custom repository)

1. Open **HACS → Integrations**.
2. Use the three-dot menu → **Custom repositories**.
3. Add `https://github.com/Wereling1992/ha-elevenlabs-tagged-tts` with category **Integration**.
4. Install **ElevenLabs Tagged TTS** and restart Home Assistant.

### Manual installation

1. Copy `custom_components/elevenlabs_tagged_tts` into your Home Assistant `custom_components/` folder.
2. Restart Home Assistant.

Requirements: Home Assistant 2025.1.0 or newer, an ElevenLabs API key, and internet access.

## Setup

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **ElevenLabs Tagged TTS** and enter your ElevenLabs API key.
3. Open the integration's **Configure** dialog to add voice profiles.

### Voice profile fields

Existing fields: Profile Name, Voice ID, Model, Voice Stability, Similarity Boost, Style Exaggeration, Speech Speed, Enable Speaker Boost, Apply Text Normalization.

New fields:

- **Text Prefix**: text added before every message, copied exactly (default empty). Example: `[Cantonese] ` including the trailing space.
- **Language Code**: optional API language override (default empty). Example: `yue` for Cantonese.

Old profiles created before this fork (without `text_prefix` or `language_code`) keep working; both fields default to empty when edited.

## Example: Cantonese voice lock

Set up a profile like this in the UI (the voice ID below is an **example only**; replace it with your own generated voice ID):

| Field | Example value |
|---|---|
| Profile Name | `Cantonese` |
| Voice ID | `21m00Tcm4TlvDq8ikWAM` *(example only)* |
| Model | `eleven_v4` |
| Text Prefix | `[Cantonese] ` |
| Language Code | `yue` |
| Voice Stability | `1` |
| Similarity Boost | `1` |
| Style Exaggeration | `0` |
| Speech Speed | `1` |
| Enable Speaker Boost | off (`false`) |

`eleven_v4_turbo` can be used in place of `eleven_v4`. Those stability/similarity/style/speed/speaker-boost values match the values used in the original n8n workflow baseline; they are stored per profile, not changed in the integration defaults.

Use the profile:

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "今日天氣好好。"
  options:
    voice_profile: Cantonese
```

### Per-call audio tags

Override the prefix for a single call. The profile's `text_prefix` is replaced by the per-call value:

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "好嘢！"
  options:
    voice_profile: Cantonese
    text_prefix: "[excited] "
```

ElevenLabs audio tags reference: <https://elevenlabs.io/blog/elevenlabs-audio-tags-list>.

A per-call `text_prefix` also works without a profile:

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "Hello there!"
  options:
    voice: "YOUR_ELEVENLABS_VOICE_ID"
    text_prefix: "[whispers] "
```

### Selecting a profile by voice name

When Assist passes the selected voice, the value is matched against profile names ignoring case and surrounding spaces, so `voice: CANTONESE` selects a profile named `Cantonese`. If the value does not match a profile name it is treated as an ElevenLabs voice ID and sent unchanged.

## TTS options

- `voice_profile` (optional): name of a saved voice profile.
- `voice` (optional): ElevenLabs voice ID, or a profile name (matched case-insensitively).
- `text_prefix` (optional): text prepended to this call's message; overrides the profile value. Empty string clears the profile prefix for that call.
- `model_id` (optional): model ID; default `eleven_multilingual_v2`.
- `stability`, `similarity_boost`, `style` (0.0–1.0), `speed` (0.25–4.0), `use_speaker_boost`, `apply_text_normalization` (`auto`, `on`, `off`).

`language_code` is a profile setting only. When empty, the Home Assistant language passed to the TTS call is used, same as upstream.

## Important notes and limitations

- **Free-tier 402 errors**: ElevenLabs free accounts cannot use `premade`, `professional`, or library-cloned voices through the API. Those calls return HTTP 402 (`paid_plan_required`). This includes the hardcoded default voice `21m00Tcm4TlvDq8ikWAM` (Rachel). Create a voice with **Voice Design** (category `generated`) and use its voice ID in your profile. Call `elevenlabs_tagged_tts.get_voices` (Developer Tools → Actions, with "Return response" enabled) and look for `"category": "generated"`.
- **Tags are visible in Assist UI**: the injected prefix (for example `[Cantonese]` or `[excited]`) is part of the text sent to the TTS engine, so it can also appear in the response text shown in the Assist chat UI. This is expected.
- **Profile wins for other options**: when a profile is selected, per-call `speed`, `stability`, `model_id` and similar options are ignored. Only `text_prefix` is an exception.
- **Raw voice IDs are untouched**: lowercase normalisation is applied only when comparing against profile names, never to voice IDs.

## Services

### `elevenlabs_tagged_tts.get_voices`

Returns voices from your ElevenLabs account. Optional filters:

```yaml
service: elevenlabs_tagged_tts.get_voices
data:
  voice_type: generated
  search_text: "cantonese"
```

## Fork credit and version

This project is a fork of [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) at tag `v0.8.3`. Thanks to the upstream author and contributors for the original integration, config/options flow, voice profile management and test suite.

| Version | Notes |
|---|---|
| `1.0.0` | Initial fork release: domain `elevenlabs_tagged_tts`, `text_prefix` profile field and per-call override, `language_code`, `eleven_v4` / `eleven_v4_turbo` fallback models, explicit `mp3_44100_128` output format, case-insensitive profile matching. |

## License

MIT, see [LICENSE](LICENSE).
