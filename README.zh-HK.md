# ElevenLabs Tagged TTS

Home Assistant 自定義整合，透過 ElevenLabs 語音講嘢，可以為每個 voice profile 或每次呼叫加文字前綴（例如語言提示 `[Cantonese] ` 或情緒 audio tag `[excited] `），另可選語言碼覆寫。ElevenLabs audio tag 係用嚟標示情緒／表演方式，唔係語言；語言鎖定靠 `language_code`，例如 `yue`。呢個係 [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) tag `v0.8.3` 嘅 fork。

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/actions/workflows/validate.yaml/badge.svg)](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/actions/workflows/validate.yaml)
[![GitHub Release](https://img.shields.io/github/v/release/Wereling1992/ha-elevenlabs-tagged-tts)](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/releases)
[![License](https://img.shields.io/github/license/Wereling1992/ha-elevenlabs-tagged-tts.svg)](LICENSE)

- **數據源**：<https://api.elevenlabs.io>（`elevenlabs` client library，`>=2.51.0,<3`）
- **最低 Home Assistant 版本**：2025.1.0
- **配合**：Home Assistant，全部喺 UI 設定（唔需要 YAML）

English documentation: [README.md](README.md).

## 功能

- **每個 voice profile 一個前綴**：經 profile 講嘅每一句，開頭都會加該 profile 嘅 *Text Prefix*，原文照抄。預設留空。
- **逐次呼叫前綴**：`tts.speak` 嘅 `text_prefix` 選項會蓋過 profile 前綴，只用喺嗰次呼叫，所以同一把聲可以一句 `[Cantonese]` 語言提示、一句 `[excited]` 情緒 audio tag。
- **語言碼覆寫**：每個 profile 可選填 *Language Code*，例如粵語用 `yue`。留空就照舊用 Home Assistant 嘅語言。
- **`eleven_v4` 同 `eleven_v4_turbo`**：已加入內建備用 model 清單。你帳戶實際有嘅 model 一樣會出現喺下拉選單，亦可以自己輸入任何 model ID。
- **固定音訊格式**：每次請求都指定 `mp3_44100_128`，回傳 `("mp3", audio_bytes)`，media player 收到嘅格式一致。
- **用 voice 名揀 profile**：`voice` 值如果同 profile 名對得上（忽略大小寫同前後空格）就會揀用該 profile。原始 voice ID 原封不動傳出去。
- **全 UI 設定**：API key config flow、voice profile 管理同原生 TTS 平台，唔需要寫 YAML。

## 安裝

### HACS（推薦）

1. 開 **HACS** → **Integrations**
2. 撳三點選單（⋮）→ **Custom repositories**
3. 加入以下 repo，category 揀 **Integration**：
   ```
   https://github.com/Wereling1992/ha-elevenlabs-tagged-tts
   ```
4. 搜尋 **ElevenLabs Tagged TTS** 並下載
5. 重啟 Home Assistant
6. 去 **Settings → Devices & Services → Add Integration**，搜尋 **ElevenLabs Tagged TTS**

### 手動安裝

1. 下載最新 [Release](https://github.com/Wereling1992/ha-elevenlabs-tagged-tts/releases)
2. 將 `custom_components/elevenlabs_tagged_tts` 資料夾複製到 Home Assistant 嘅 `config/custom_components/`
3. 重啟 Home Assistant
4. 喺 UI 加入整合

需要 Home Assistant 2025.1.0 或更新版本、一個 ElevenLabs API key，同埋可以連到 `api.elevenlabs.io`。

## 設定

去 **Settings → Devices & Services → Add Integration**，搵 **ElevenLabs Tagged TTS**，貼上你嘅 ElevenLabs API key。

建立 entry 之前會用真實請求驗證個 key：

| 結果 | 你會見到 |
|---|---|
| ElevenLabs API 回任何錯誤，例如 key 被拒 | *Invalid API key. Please check your ElevenLabs API key.* |
| 逾時或網絡錯誤 | *Could not connect to ElevenLabs. Check your network and try again.* |

整合會建立一個 TTS entity `tts.elevenlabs_tagged_tts`，喺 *ElevenLabs Tagged TTS* 嘅 integration entry 入面。

要新增或修改聲線，開 **Settings → Devices & Services → ElevenLabs Tagged TTS → Configure**。profile 清單入面每一項都係一組可以重複使用嘅聲線設定。

### Voice profile

| 欄位 | 意思 | 預設 |
|---|---|---|
| Profile Name | 唯一名稱，同時係 Assist 入面可揀嘅 voice | — |
| Voice ID | ElevenLabs voice ID，必填（可用 *Get Voices* 搵） | 空白 |
| Model | 從你帳戶揀，或自行輸入任何 model ID | `eleven_v4` |
| Text Prefix | 每句之前加嘅文字，原文照抄 | 空白 |
| Language Code | API 語言覆寫，例如 `yue` | 空白 |
| Voice Stability | 0.0–1.0 | `0.5` |
| Similarity Boost | 0.0–1.0 | `0.75` |
| Style Exaggeration | 0.0–1.0 | `0.0` |
| Speech Speed | 0.25–4.0 | `1.0` |
| Enable Speaker Boost | 開或關 | 開 |
| Apply Text Normalization | `auto`、`on` 或 `off` | `auto` |

呢個 fork 之前建立嘅 profile 冇 *Text Prefix* 同 *Language Code*；佢哋照樣運作，編輯時兩個欄位預設空白。

## 用法

### 逐次呼叫 audio tag

官方 ElevenLabs audio tag 係控制情緒／語氣（例如 `[excited]`、`[whispering]`、`[sad]`），唔係語言；官方清單見下面。

逐次傳 `text_prefix` 只會覆寫嗰一則訊息嘅 profile 前綴；冇 profile 都用得：

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "好嘢！"
  options:
    voice: "YOUR_ELEVENLABS_VOICE_ID"
    text_prefix: "[excited] "
```

ElevenLabs audio tag 參考：<https://elevenlabs.io/blog/elevenlabs-audio-tags-list>。

### 粵語聲線鎖定

喺 UI 建立一個咁樣嘅 profile（下面嘅 voice ID **只係例子**，請換成你自己 generated voice 嘅 ID），然後用 `voice_profile: Cantonese` 呼叫：

| 欄位 | 例子值 |
|---|---|
| Profile Name | `Cantonese` |
| Voice ID | `YOUR_GENERATED_VOICE_ID` *(example only)* |
| Model | `eleven_v4` |
| Text Prefix | `[Cantonese] ` |
| Language Code | `yue` |
| Voice Stability | `1` |
| Similarity Boost | `1` |
| Style Exaggeration | `0` |
| Speech Speed | `1` |
| Enable Speaker Boost | off |

語言鎖定靠 **Language Code = `yue`**（正確機制）。`[Cantonese] ` 前綴係可選文字提示，唔係官方 ElevenLabs audio tag。`eleven_v4_turbo` 可以代替 `eleven_v4`；呢啲數值跟返原本 n8n workflow baseline，存喺 profile 入面，唔會改動整合嘅預設值。

### 用 voice 名揀 profile

Assist 傳入已揀 voice 時，個值會同 profile 名比對，忽略大小寫同前後空格，所以 `voice: CANTONESE` 會揀到名為 `Cantonese` 嘅 profile。對唔上任何 profile 名就會當係 ElevenLabs voice ID，原封不動傳出。

### 優先次序

| 設定 | 優先次序 |
|---|---|
| `text_prefix` | 逐次選項 > profile *Text Prefix* > 空白 |
| `language_code` | profile *Language Code*（非空白）> Home Assistant 語言 |
| 揀咗 profile 時嘅其他逐次選項 | 忽略，profile 值優先 |
| 冇揀 profile 時嘅其他逐次選項 | 逐次選項 > 整合預設 |

`text_prefix` 係唯一可以蓋過所選 profile 嘅逐次選項。佢會直接駁落訊息，唔會自動加空格，想要空格就自己喺前綴尾加。

## TTS 選項

- `voice_profile`（可選）：已儲存 voice profile 嘅名。
- `voice`（可選）：ElevenLabs voice ID，或 profile 名（忽略大小寫比對）。
- `text_prefix`（可選）：喺今次呼叫嘅訊息前加文字；會蓋過 profile 值。傳空字串會清走該次呼叫嘅 profile 前綴。
- `model_id`（可選）：model ID；預設 `eleven_v4`。
- `stability`、`similarity_boost`、`style`（0.0–1.0）、`speed`（0.25–4.0）、`use_speaker_boost`、`apply_text_normalization`（`auto`、`on`、`off`）。

`language_code` 只係 profile 設定。留空時會用傳入 TTS 呼叫嘅 Home Assistant 語言。

## 服務

### `elevenlabs_tagged_tts.get_voices`

回傳你 ElevenLabs 帳戶入面嘅聲線。喺 **Developer Tools → Actions** 執行，記得開 **Return response**。可選篩選：

```yaml
service: elevenlabs_tagged_tts.get_voices
data:
  voice_type: generated
  search_text: "cantonese"
```

`voice_type` 可填 `premade`、`cloned`、`generated` 或 `professional`。

## 故障排除

- **每次呼叫都 402**：ElevenLabs 免費帳戶唔可以用 API 叫 `premade`、`professional` 或 library clone 出嚟嘅聲線，會回 `paid_plan_required`。連預設 voice `21m00Tcm4TlvDq8ikWAM`（Rachel）都包括在內。用 **Voice Design** 建立聲線（category `generated`），喺 `get_voices` 輸出搵 `"category": "generated"`，然後喺 profile 用嗰個 voice ID。
- **Assist 對話見到 tag**：注入嘅前綴本身就係送去 TTS engine 嘅文字，所以 Assist 回應文字都可能見到。屬預期行為。
- **改咗 speed 或 model 冇效**：揀咗 profile 時，逐次嘅 `speed`、`stability`、`model_id` 等會被忽略。只有 `text_prefix` 例外。
- **Voice ID 出錯聲**：只有 profile 名會忽略大小寫比對；voice ID 區分大小寫，會原樣送出。
- **`No audio data received from ElevenLabs`**：API 回傳空音訊。檢查 voice ID 係咪真係喺你帳戶，同埋 model 支唔支援所要求嘅設定。
- **`Timed out generating ElevenLabs TTS audio`**：請求超過 60 秒。試下講短啲。
- **`Failed to fetch voices`**：呼叫 `get_voices` 時個 key 被拒；log 會連 HTTP status 同 ElevenLabs 自己嘅訊息一齊寫。

為整合開 debug log：

```yaml
logger:
  default: info
  logs:
    custom_components.elevenlabs_tagged_tts: debug
    elevenlabs: debug
```

## 授權

MIT，見 [LICENSE](LICENSE)。

## 鳴謝

本專案係 [loryanstrant/HA-ElevenLabs-Custom-TTS](https://github.com/loryanstrant/HA-ElevenLabs-Custom-TTS) tag `v0.8.3` 嘅 fork。多謝上游作者同貢獻者提供原本嘅整合、config 同 options flow、voice profile 管理同測試套件。

版本 `1.0.0` 係首個 fork release：domain `elevenlabs_tagged_tts`、profile *Text Prefix* 同逐次覆寫、*Language Code*、`eleven_v4` 同 `eleven_v4_turbo` 備用 model、固定 `mp3_44100_128` 輸出、忽略大小寫嘅 profile 比對。版本 `1.0.1` 將預設 model 改做 `eleven_v4`，並重排用法一節，以情緒 audio tag 示例打頭。
