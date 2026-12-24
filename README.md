<img src="custom_components/elevenlabs_tagged_tts/brand/icon@2x.png" width="128" alt="ElevenLabs Tagged TTS icon">

# ElevenLabs Tagged TTS

A Home Assistant custom integration that puts an ElevenLabs audio tag in front of whatever your speaker says, so one voice can whisper, shout, laugh, slow down or change accent. Tags direct how a line is performed, so they work in any language you write: English, Japanese, Spanish, or anything else. Each voice profile keeps its own prefix, and an optional language code overrides the language hint sent to ElevenLabs. It is a fork of [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) at tag `v0.8.3`.

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/actions/workflows/validate.yaml/badge.svg)](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/actions/workflows/validate.yaml)
[![GitHub Release](https://img.shields.io/github/v/release/Wereling1992/ha-elevenlabs-tagged-tts)](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/releases)
[![License](https://img.shields.io/github/license/Wereling1992/ha-elevenlabs-tagged-tts.svg)](LICENSE)

- **Data source:** <https://api.elevenlabs.io> (the `elevenlabs` client library, `>=2.51.0,<3`)
- **Minimum Home Assistant version:** 2025.1.0
- **Runs with:** Home Assistant, set up from the UI (no YAML)

Documentation is also available in [繁體中文](README.zh-HK.md).

## Features

- **Prefix per voice profile**: every message sent through a profile starts with that profile's *Text Prefix*, copied exactly. Empty by default.
- **Prefix per call**: a `text_prefix` option on `tts.speak` replaces the profile prefix for one call, so the same voice can be `[whispering]` for a bedtime line and `[excited]` for a game result.
- **Any tag, in any language**: emotion, volume, pacing, reactions, accents and sound effects all work the same way. Tags are not a fixed list, and you can combine several, for example `[whispering, fearful]`.
- **Language code override**: an optional *Language Code* per profile, for example `ja` or `es`. Leave it empty to keep using the Home Assistant language. Audio tags are performance direction, not language, so the two settings do different jobs.
- **Three models only**: the model dropdown lists only models from your account that are one of `eleven_v3`, `eleven_v4` or `eleven_v4_turbo`. Other model IDs cannot be typed in.
- **Predictable audio**: every request asks for `mp3_44100_128` and returns `("mp3", audio_bytes)`, so the media player always gets the same format.
- **Profile by voice name**: a `voice` value that matches a profile name, ignoring case and surrounding spaces, selects that profile. Raw voice IDs are passed through untouched.
- **UI-only setup**: API key config flow, voice profile management and the native TTS platform. No YAML needed.

## Installation

### HACS (Recommended)

1. Open **HACS** → **Integrations**
2. Click the three dots (⋮) → **Custom repositories**
3. Add the following repository and select category **Integration**:
   ```
   https://github.com/Wereling1992/ha-elevenlabs-tagged-tts
   ```
4. Search for **ElevenLabs Tagged TTS** and download it
5. Restart Home Assistant
6. Go to **Settings → Devices & Services → Add Integration** and search for **ElevenLabs Tagged TTS**

### Manual Installation

1. Download the latest [Release](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/releases)
2. Copy the `custom_components/elevenlabs_tagged_tts` folder into your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant
4. Add the integration from the UI

You need Home Assistant 2025.1.0 or newer, an ElevenLabs API key with internet access to `api.elevenlabs.io`.

## Configuration

Go to **Settings → Devices & Services → Add Integration**, search for **ElevenLabs Tagged TTS**, then paste your ElevenLabs API key.

The key is checked with a real request before the entry is created:

| Result | What you see |
|---|---|
| Any ElevenLabs API error, such as a rejected key | *Invalid API key. Please check your ElevenLabs API key.* |
| Timeout or network error | *Could not connect to ElevenLabs. Check your network and try again.* |

The integration creates one TTS entity, `tts.elevenlabs_tagged_tts`, inside the *ElevenLabs Tagged TTS* integration entry.

To add or edit voices, open **Settings → Devices & Services → ElevenLabs Tagged TTS → Configure**. Each entry in the profile list is a reusable set of voice settings.

### Voice profiles

| Field | Meaning | Default |
|---|---|---|
| Profile Name | Unique name, also used as the selectable voice in Assist | — |
| Voice ID | ElevenLabs voice ID, required (use *Get Voices* to find one) | empty |
| Model | One of: `eleven_v3`, `eleven_v4`, `eleven_v4_turbo` | `eleven_v4` |
| Text Prefix | Text added before every message, copied exactly | empty |
| Language Code | API language override, e.g. `ja` | empty |
| Voice Stability | 0.0–1.0 | `0.5` |
| Similarity Boost | 0.0–1.0 | `0.75` |
| Apply Text Normalization | `auto`, `on` or `off` | `auto` |

Profiles created before this fork have no *Text Prefix* or *Language Code*; they keep working, and both fields default to empty when you edit them.

## Usage

### Per-call audio tags

An audio tag is a bracketed cue in plain words, placed before the words it affects. ElevenLabs reads it as performance direction: the emotion carries forward until the next tag, and several tags can be layered in one pair of brackets.

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "The results are in."
  options:
    voice: "YOUR_ELEVENLABS_VOICE_ID"
    text_prefix: "[nervous]"
```

The tag is sent as text, so it does not care what language follows it:

| Message | Text Prefix | Effect |
|---|---|---|
| `The results are in.` | `[nervous]` | hesitant delivery |
| `試験は満点でした。` | `[excited]` | delighted delivery |
| `Mañana empieza la fiesta.` | `[whispering]` | hushed delivery |

A per-call `text_prefix` replaces the profile prefix for that one message, and it also works without a profile.

### Audio tag categories

| Category | Examples | What it changes |
|---|---|---|
| Emotion | `[excited]`, `[sad]`, `[nervous]` | the mood of the line |
| Volume and delivery | `[whispers]`, `[shouts]`, `[softly]` | how loud or intense it sounds |
| Pacing | `[long pause]`, `[rushed]` | speed and timing |
| Reactions | `[laughs]`, `[sighs]` | added vocal reactions |
| Accent | `[British accent]`, `[American accent]` | the way words are pronounced |
| Sound effects | `[door slams]`, `[gunshot]` | background sound |

Tags are not restricted to this list. Write your own in natural language, or combine qualities such as `[whispering, playful]`.

Tags work on `eleven_v4`, `eleven_v4_turbo` and `eleven_v3`. On older models the bracketed text is sent as ordinary words.

Full reference: <https://elevenlabs.io/blog/elevenlabs-audio-tags-list>.

### Example profiles

Tags and language codes do different jobs, so a profile can set both. The voice ID below is an **example only**; use your own.

| Profile Name | Text Prefix | Language Code | Use |
|---|---|---|---|
| `Storyteller` | `[excited]` | empty | bedtime stories, game results |
| `Calm narrator` | `[softly]` | empty | nightly reading, quiet hours |
| `Japanese host` | `[warmly]` | `ja` | Japanese announcements |
| `Spanish guide` | `[cheerfully]` | `es` | Spanish announcements |

Then call one by name:

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.kitchen_speaker
  message: "Dinner is ready."
  options:
    voice_profile: "Calm narrator"
```

**Language Code** is the setting that pins the spoken language, through the ElevenLabs API. A prefix is only text in front of the message, so `[Japanese]` is a hint, not an official audio tag. `eleven_v4_turbo` can be used in place of `eleven_v4`.

### Selecting a profile by voice name

When Assist passes the selected voice, the value is matched against profile names ignoring case and surrounding spaces, so `voice: STORYTELLER` selects a profile named `Storyteller`. A value that matches no profile name is treated as an ElevenLabs voice ID and sent unchanged.

### Precedence

| Setting | Priority |
|---|---|
| `text_prefix` | per-call option > profile *Text Prefix* > empty |
| `language_code` | profile *Language Code* (if non-empty) > Home Assistant language |
| Other per-call options when a profile is selected | Ignored, profile values win |
| Other per-call options when no profile is selected | per-call option > integration default |

`text_prefix` is the only per-call option that can override a selected profile. It is joined to the message with no added space, so include a trailing space in the prefix if you want one.

## TTS Options

- `voice_profile` (optional): name of a saved voice profile.
- `voice` (optional): ElevenLabs voice ID, or a profile name (matched case-insensitively).
- `text_prefix` (optional): text prepended to this call's message; overrides the profile value. An empty string clears the profile prefix for that call.
- `model_id` (optional): one of `eleven_v3`, `eleven_v4` or `eleven_v4_turbo`; default `eleven_v4`. Any other value falls back to `eleven_v4`.
- `stability`, `similarity_boost`, `apply_text_normalization` (`auto`, `on`, `off`).

`language_code` is a profile setting only. When it is empty, the Home Assistant language passed to the TTS call is used.

## Services

### `elevenlabs_tagged_tts.get_voices`

Returns the voices on your ElevenLabs account. Run it from **Developer Tools → Actions** with **Return response** enabled. Optional filters:

```yaml
service: elevenlabs_tagged_tts.get_voices
data:
  voice_type: generated
  search_text: "narrator"
```

`voice_type` accepts `premade`, `cloned`, `generated` or `professional`.

## Troubleshooting

- **HTTP 402 on every call**: free ElevenLabs accounts cannot use `premade`, `professional` or library-cloned voices through the API, so the call fails with `paid_plan_required`. This includes the default voice `21m00Tcm4TlvDq8ikWAM` (Rachel). Create a voice with **Voice Design** (category `generated`), then look for `"category": "generated"` in the `get_voices` output and use that voice ID in your profile.
- **Tag read aloud as words**: the profile model does not support audio tags. Use `eleven_v4`, `eleven_v4_turbo` or `eleven_v3`.
- **Tags appear in the Assist chat reply**: the injected prefix is part of the text sent to the TTS engine, so it can also show up in the response text. Expected behaviour.
- **Changed stability or model is ignored**: when a profile is selected, per-call `stability`, `model_id` and similar options are ignored. Only `text_prefix` is an exception.
- **Voice ID plays the wrong voice**: only profile names are compared case-insensitively; voice IDs are case-sensitive and sent exactly as typed.
- **`No audio data received from ElevenLabs`**: the API returned an empty stream. Check the voice ID exists on your account and that the model supports the requested settings.
- **`Timed out generating ElevenLabs TTS audio`**: the request passed 60 seconds. Try a shorter message.
- **`Failed to fetch voices`**: the key was rejected while calling `get_voices`; the log line includes the HTTP status and ElevenLabs' own message.

Enable debug logging for the integration:

```yaml
logger:
  default: info
  logs:
    custom_components.elevenlabs_tagged_tts: debug
    elevenlabs: debug
```

## License

MIT. See [LICENSE](LICENSE).

## Credits

This project is a fork of [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) at tag `v0.8.3`. Thanks to the upstream author and contributors for the original integration, config and options flow, voice profile management and test suite.

Version `1.0.0` is the initial fork release: domain `elevenlabs_tagged_tts`, profile *Text Prefix* with a per-call override, *Language Code*, the `eleven_v4` and `eleven_v4_turbo` fallback models, fixed `mp3_44100_128` output and case-insensitive profile matching. Version `1.0.1` changes the default model to `eleven_v4` and restructures the Usage section to lead with emotion audio tags. Version `1.0.2` adds the `yue` and `zh-Hant`/`zh-HK`/`zh-TW` language codes so Cantonese voices can be selected in Assist. Version `1.0.3` adds the brand icon for the integration card. Version `1.0.4` limits the model to `eleven_v3`, `eleven_v4` and `eleven_v4_turbo` and removes the three settings that do nothing: style, speed and speaker boost.
