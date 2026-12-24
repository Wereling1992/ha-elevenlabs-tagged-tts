<img src="custom_components/elevenlabs_tagged_tts/brand/icon@2x.png" width="128" alt="ElevenLabs Tagged TTS icon">

# ElevenLabs Tagged TTS

Home Assistant 自定義整合，喺你喇叭講嘅每句前面加一個 ElevenLabs audio tag，所以同一把聲可以細聲講、大叫、笑或者轉口音，文字用咩語言都照樣有效。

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
- **逐次呼叫前綴**：`tts.speak` 嘅 `text_prefix` 選項會蓋過 profile 前綴，只用喺嗰次呼叫，所以同一把聲可以床邊故事用 `[whispering]`、講遊戲結果用 `[excited]`。
- **任何 tag、任何語言**：情緒、音量、節奏、反應聲、口音同音效全部同一種用法。Tag 唔係固定清單，亦可以疊用好幾個，例如 `[whispering, fearful]`。
- **語言碼覆寫**：每個 profile 可選填 *Language Code*，例如 `ja` 或 `es`。留空就照舊用 Home Assistant 嘅語言。Audio tag 係表演指示、唔係語言，兩個設定各有各做。
- **只限三個 model**：model 下拉選單只會列出你帳戶入面屬於 `eleven_v3`、`eleven_v4` 或 `eleven_v4_turbo` 嘅 model。其他 model ID 唔可以自行輸入。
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
| Model | `eleven_v3`、`eleven_v4`、`eleven_v4_turbo` 三揀一 | `eleven_v4` |
| Text Prefix | 每句之前加嘅文字，原文照抄 | 空白 |
| Language Code | API 語言覆寫，例如 `ja` | 空白 |
| Voice Stability | 0.0–1.0 | `0.5` |
| Similarity Boost | 0.0–1.0 | `0.75` |
| Apply Text Normalization | `auto`、`on` 或 `off` | `auto` |

## 用法

### 逐次呼叫 audio tag

Audio tag 就係用方括號包住、用普通文字寫嘅指示，放喺受影響嘅字之前。ElevenLabs 會當佢係表演指示：情緒會一直延續到下一 tag，同一個括號入面亦可以疊幾層。

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.living_room_speaker
  message: "成績出咗喇。"
  options:
    voice: "YOUR_ELEVENLABS_VOICE_ID"
    text_prefix: "[nervous]"
```

Tag 係當文字送出，所以後面接咩語言都一樣：

| 訊息 | Text Prefix | 效果 |
|---|---|---|
| `The results are in.` | `[nervous]` | 講得猶豫 |
| `試験は満点でした。` | `[excited]` | 講得興奮 |
| `Mañana empieza la fiesta.` | `[whispering]` | 細細聲講 |

逐次傳 `text_prefix` 只會覆寫嗰一則訊息嘅 profile 前綴；冇 profile 都用得。

### Tag 類別

| 類別 | 例子 | 改變啲咩 |
|---|---|---|
| 情緒 | `[excited]`、`[sad]`、`[nervous]` | 成句嘅心情 |
| 音量同演出 | `[whispers]`、`[shouts]`、`[softly]` | 幾大聲、幾用力 |
| 節奏 | `[long pause]`、`[rushed]` | 速度同停頓 |
| 反應聲 | `[laughs]`、`[sighs]` | 加插笑聲、嘆氣 |
| 口音 | `[British accent]`、`[American accent]` | 讀字嘅口音 |
| 音效 | `[door slams]`、`[gunshot]` | 背景聲 |

Tag 唔限於呢個清單。你可以用自然語言自己寫，或者疊埋幾種特質，例如 `[whispering, playful]`。

Tag 支援三個 model：`eleven_v4`、`eleven_v4_turbo` 同 `eleven_v3`。

完整參考：<https://elevenlabs.io/blog/elevenlabs-audio-tags-list>。

### Profile 例子

Tag 同語言碼做唔同嘅事，所以一個 profile 可以兩樣都設。下面嘅 voice ID **只係例子**，請用你自己嘅。

| Profile Name | Text Prefix | Language Code | 用途 |
|---|---|---|---|
| `Storyteller` | `[excited]` | 空白 | 床邊故事、遊戲結果 |
| `Calm narrator` | `[softly]` | 空白 | 每晚朗讀、安靜時段 |
| `Japanese host` | `[warmly]` | `ja` | 日文廣播 |
| `Spanish guide` | `[cheerfully]` | `es` | 西班牙文廣播 |

之後用名呼叫：

```yaml
service: tts.speak
data:
  entity_id: tts.elevenlabs_tagged_tts
  media_player_entity_id: media_player.kitchen_speaker
  message: "Dinner is ready."
  options:
    voice_profile: "Calm narrator"
```

**Language Code** 係真正鎖定語言嘅設定，經 ElevenLabs API 生效。前綴只係訊息前面嘅文字，所以 `[Japanese]` 係提示、唔係官方 audio tag。`eleven_v4_turbo` 可以代替 `eleven_v4`。

### 用 voice 名揀 profile

Assist 傳入已揀 voice 時，個值會同 profile 名比對，忽略大小寫同前後空格，所以 `voice: STORYTELLER` 會揀到名為 `Storyteller` 嘅 profile。對唔上任何 profile 名就會當係 ElevenLabs voice ID，原封不動傳出。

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
- `model_id`（可選）：只接受 `eleven_v3`、`eleven_v4`、`eleven_v4_turbo`；預設 `eleven_v4`。其他值會 fallback 返 `eleven_v4`。
- `stability`、`similarity_boost`、`apply_text_normalization`（`auto`、`on`、`off`）。

`language_code` 只係 profile 設定。留空時會用傳入 TTS 呼叫嘅 Home Assistant 語言。

## 服務

### `elevenlabs_tagged_tts.get_voices`

回傳你 ElevenLabs 帳戶入面嘅聲線。喺 **Developer Tools → Actions** 執行，記得開 **Return response**。可選篩選：

```yaml
service: elevenlabs_tagged_tts.get_voices
data:
  voice_type: generated
  search_text: "narrator"
```

`voice_type` 可填 `premade`、`cloned`、`generated` 或 `professional`。

## 自動化範例

早上天氣報告，用平靜聲線：

```yaml
automation:
  - alias: "Morning briefing with a calm voice"
    trigger:
      - platform: time
        at: "07:30:00"
    action:
      - service: tts.speak
        data:
          entity_id: tts.elevenlabs_tagged_tts
          media_player_entity_id: media_player.kitchen_speaker
          message: "Good morning. It is 18 degrees and cloudy today."
          options:
            voice_profile: "Calm narrator"
```

有人按門鐘時講大聲啲：

```yaml
automation:
  - alias: "Doorbell announcement"
    trigger:
      - platform: state
        entity_id: binary_sensor.doorbell
        to: "on"
    action:
      - service: tts.speak
        data:
          entity_id: tts.elevenlabs_tagged_tts
          media_player_entity_id: media_player.hall_speaker
          message: "Someone is at the front door."
          options:
            voice_profile: "Calm narrator"
            text_prefix: "[shouts] "
```

## 故障排除

- **每次呼叫都 402**：ElevenLabs 免費帳戶唔可以用 API 叫 `premade`、`professional` 或 library clone 出嚟嘅聲線，會回 `paid_plan_required`。連預設 voice `21m00Tcm4TlvDq8ikWAM`（Rachel）都包括在內。用 **Voice Design** 建立聲線（category `generated`），喺 `get_voices` 輸出搵 `"category": "generated"`，然後喺 profile 用嗰個 voice ID。
- **Tag 被當文字讀出**：profile 用嘅 model 唔支援 audio tag。請用 `eleven_v4`、`eleven_v4_turbo` 或 `eleven_v3`。
- **Assist 對話見到 tag**：注入嘅前綴本身就係送去 TTS engine 嘅文字，所以 Assist 回應文字都可能見到。屬預期行為。
- **改咗 stability 或 model 冇效**：揀咗 profile 時，逐次嘅 `stability`、`model_id` 等會被忽略。只有 `text_prefix` 例外。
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

Audio tag 用法參考 ElevenLabs 官方清單：<https://elevenlabs.io/blog/elevenlabs-audio-tags-list>。
