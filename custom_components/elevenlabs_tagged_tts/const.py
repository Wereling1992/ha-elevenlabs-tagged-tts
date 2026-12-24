"""Constants for the ElevenLabs Tagged TTS integration."""

DOMAIN = "elevenlabs_tagged_tts"

# Configuration constants
CONF_API_KEY = "api_key"

# Service names
SERVICE_GET_VOICES = "get_voices"
SERVICE_GENERATE_VOICE = "generate_voice"

# Service parameters
ATTR_TEXT = "text"
ATTR_MODEL_ID = "model_id"
ATTR_VOICE_ID = "voice_id"
ATTR_VOICE = "voice"
ATTR_PROFILE_NAME = "profile_name"
ATTR_STABILITY = "stability"
ATTR_SIMILARITY_BOOST = "similarity_boost"
ATTR_OUTPUT_PATH = "output_path"
ATTR_APPLY_TEXT_NORMALIZATION = "apply_text_normalization"
ATTR_TEXT_PREFIX = "text_prefix"
CONF_LANGUAGE_CODE = "language_code"

# Voice filtering parameters
ATTR_VOICE_TYPE = "voice_type"
ATTR_SEARCH_TEXT = "search_text"

# Media player parameters
ATTR_MEDIA_PLAYER_ENTITY = "media_player_entity"

# Defaults
DEFAULT_MODEL = "eleven_v4"
DEFAULT_STABILITY = 0.5
DEFAULT_SIMILARITY_BOOST = 0.75
DEFAULT_APPLY_TEXT_NORMALIZATION = "auto"
DEFAULT_TEXT_PREFIX = ""
DEFAULT_OUTPUT_FORMAT = "mp3_44100_128"

# Models supported by this integration. Every other model ID is rejected in
# the options flow and ignored at runtime.
ALLOWED_MODELS = [
    "eleven_v4",
    "eleven_v4_turbo",
    "eleven_v3",
]

# Fallback model list, used only when the ElevenLabs /v1/models endpoint
# can't be reached.
FALLBACK_MODELS = list(ALLOWED_MODELS)

# Per-request timeout for audio generation (seconds)
TTS_TIMEOUT = 60
