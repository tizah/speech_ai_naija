# ARCHITECTURE.md — NaijaVoice System Design

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER (Browser)                               │
│                                                                     │
│   Speaks in Hausa / Yoruba / Igbo / Fulani                         │
│                    │                                                │
│          ┌─────────▼──────────┐                                     │
│          │  Next.js Frontend  │                                     │
│          │  (Vercel)          │                                     │
│          │                    │                                     │
│          │  • VoiceRecorder   │ ← MediaRecorder API                │
│          │  • LanguageSelect  │                                     │
│          │  • ConvThread      │                                     │
│          │  • AudioPlayer     │                                     │
│          │  • Zustand store   │                                     │
│          └─────────┬──────────┘                                     │
└────────────────────┼────────────────────────────────────────────────┘
                     │  POST /api/voice
                     │  (multipart: audio_blob + language + history)
                     │
          ┌──────────▼──────────────────────────────────────┐
          │            FastAPI Backend (AWS)                 │
          │                                                  │
          │  ┌──────────────────────────────────────────┐   │
          │  │  1. Audio Conversion (pydub + ffmpeg)    │   │
          │  │     webm/ogg → wav 16kHz mono            │   │
          │  └──────────────┬───────────────────────────┘   │
          │                 │                                │
          │  ┌──────────────▼───────────────────────────┐   │
          │  │  2. Speech-to-Text (Whisper Large v3)    │   │
          │  │     HuggingFace Transformers pipeline    │   │
          │  │     WAXAL-compatible transcription       │   │
          │  │     → transcript + language detection    │   │
          │  └──────────────┬───────────────────────────┘   │
          │                 │                                │
          │  ┌──────────────▼───────────────────────────┐   │
          │  │  3. Language Validation                  │   │
          │  │     langdetect + Nigerian keyword rules  │   │
          │  │     → confirmed LanguageCode             │   │
          │  └──────────────┬───────────────────────────┘   │
          │                 │                                │
          │  ┌──────────────▼───────────────────────────┐   │
          │  │  4. LLM (Gemini 2.0 Flash)               │   │
          │  │     Language-specific system prompt      │   │
          │  │     + conversation history (last 6)      │   │
          │  │     + domain context (banking/telecom)   │   │
          │  │     → reply text in same language        │   │
          │  └──────────────┬───────────────────────────┘   │
          │                 │                                │
          │  ┌──────────────▼───────────────────────────┐   │
          │  │  5. Text-to-Speech (Google Cloud TTS)    │   │
          │  │     Nigerian voice profiles              │   │
          │  │     → MP3 audio bytes                    │   │
          │  └──────────────┬───────────────────────────┘   │
          │                 │                                │
          │  ┌──────────────▼───────────────────────────┐   │
          │  │  6. Response Assembly                    │   │
          │  │     { transcript, reply_text,            │   │
          │  │       reply_audio_base64, language,      │   │
          │  │       english_translation }              │   │
          │  └──────────────────────────────────────────┘   │
          └──────────────────────────────────────────────────┘
                     │
                     │  JSON response (text + base64 audio)
                     ▼
          Frontend decodes → renders MessageBubble + AudioPlayer
```

---

## Data Flow — Step by Step

### 1. User Speaks (Frontend)
```
User taps mic button
  → MediaRecorder.start()
  → Web Audio API AnalyserNode for waveform visualization
  → User speaks their question in Hausa/Yoruba/Igbo/Fulani
  → User taps mic again (or auto-stops at 60s)
  → MediaRecorder.stop() → Blob (audio/webm)
  → VoiceRecorder fires onRecordingComplete(blob)
```

### 2. User Message Added to Store
```
useChat.sendMessage(blob, selectedLanguage)
  → Add user message to Zustand store: {
      id: uuid(),
      role: "user",
      content: "[Recording...]",  // placeholder
      language: "ha",
      timestamp: new Date()
    }
  → isProcessing = true
  → Show loading bubble in ConversationThread
```

### 3. API Request (Frontend → Backend)
```
TanStack Query mutation fires:
  POST /api/voice
  Content-Type: multipart/form-data
  Body:
    audio_file: <blob>
    language_hint: "ha"
    conversation_history: JSON.stringify([...last 6 messages])
    context: "general"
```

### 4. Audio Processing (Backend)
```
FastAPI receives request
  → Save audio to temp file
  → pydub: convert webm → wav (16kHz, mono, 16-bit)
  → Validate: duration > 0.5s AND < 65s
```

### 5. Speech Recognition (Backend)
```
Whisper Large v3:
  Input: wav file path
  Language hint: "ha" (passed to generate_kwargs)
  Output: {
    text: "Ina so in sani game da asusun na",
    language: "ha"
  }
```

### 6. Language Validation (Backend)
```
language_service.detect("Ina so in sani game da asusun na")
  → Tokenize text
  → Score against Hausa keyword list: 3 matches (high confidence)
  → Whisper says "ha", heuristic confirms "ha"
  → Final: LanguageCode.HAUSA ("ha")
```

### 7. LLM Generation (Backend)
```
llm_service.generate_reply(
  message="Ina so in sani game da asusun na",
  language=LanguageCode.HAUSA,
  history=[...last 6 messages],
  context="general"
)
  → Load HAUSA system prompt from PROMPTS config
  → Build Gemini chat history
  → Send to Gemini 2.0 Flash API
  → Response: "Sannu! Don duba asusun ku, da fatan za a ba ni lambar asusun ku da lambar sirri."
```

### 8. Speech Synthesis (Backend)
```
tts_service.synthesize(
  text="Sannu! Don duba asusun ku...",
  language="ha"
)
  → Google Cloud TTS: ha-NG voice profile
  → Returns: MP3 bytes (typically ~50-100KB for short replies)
  → Encode to base64 string
```

### 9. Response Assembly (Backend)
```python
return {
  "transcript": "Ina so in sani game da asusun na",
  "detected_language": "ha",
  "reply_text": "Sannu! Don duba asusun ku, da fatan za a ba ni lambar asusun ku.",
  "reply_audio_base64": "//NExAAA...",
  "english_translation": "Hello! To check your account, please provide your account number.",
  "processing_time_ms": 2341
}
```

### 10. Frontend Renders Response
```
useChat receives VoiceResponse
  → Decode base64 → Blob URL
  → Update user message content with real transcript
  → Add assistant message to Zustand store: {
      role: "assistant",
      content: "Sannu! Don duba asusun ku...",
      audioUrl: blob:http://localhost:3000/...,
      language: "ha"
    }
  → isProcessing = false
  → ConversationThread auto-scrolls
  → AudioPlayer auto-plays if setting enabled
```

---

## Component Tree

```
app/chat/page.tsx
├── Header
│   ├── Logo
│   └── ContextSelector (general/banking/telecom/health)
│
├── LanguageSelector
│   └── LanguageButton × 5 (ha, yo, ig, ff, en)
│
├── ConversationThread
│   ├── EmptyState (when no messages)
│   ├── MessageBubble × n
│   │   ├── [user] TranscriptText + LanguageBadge
│   │   └── [assistant] ReplyText + TranslationToggle + AudioPlayer
│   └── LoadingBubble (while isProcessing)
│
└── VoiceRecorder
    ├── MicButton (hold/click to record)
    ├── WaveformVisualizer (Web Audio API)
    ├── RecordingTimer
    └── StatusText ("Tap to speak" in selected language)
```

---

## State Management (Zustand)

```typescript
// chatStore.ts
{
  // Conversation
  messages: Message[]           // all messages in session
  isProcessing: boolean         // true while API is running
  processingStage: string       // "Transcribing..." | "Thinking..." | "Preparing voice..."

  // Settings
  selectedLanguage: LanguageCode
  conversationContext: Context  // general | banking | telecom | health
  autoPlayAudio: boolean

  // Actions
  addMessage(msg: Message): void
  updateMessage(id: string, updates: Partial<Message>): void
  setLanguage(lang: LanguageCode): void
  setProcessing(stage: string | false): void
  clearConversation(): void
  setContext(ctx: Context): void
}
```

---

## API Error Handling Matrix

| Error | HTTP Code | Frontend Action |
|-------|-----------|-----------------|
| Audio file too short | 400 | Toast: "Recording too short, try again" |
| Audio file too long | 400 | Toast: "Max 60 seconds, please be brief" |
| Language not detected | 422 | Toast: "Language unclear, select manually" |
| Whisper model loading | 503 | Loading: "Preparing speech model..." (retry) |
| Gemini API quota | 429 | Toast: "Too many requests, please wait" |
| Google TTS unavailable | 502 | Show text reply only (no audio) |
| Network error | — | Toast: "Check your connection" |
| Unknown error | 500 | Toast: "Something went wrong" + retry button |

---

## Performance Considerations

### Whisper Model Loading
- Model is ~1.5GB — loads once on server startup (NOT per-request)
- First request after cold start may take 30-60s
- Use singleton pattern in `stt_service.py`
- Show "Loading speech model..." to user on first use

### Audio Optimization
- Frontend: record at lowest quality that preserves speech (8kHz is fine for voice)
- Backend: convert to 16kHz mono (Whisper's optimal input)
- Typical audio payload: 100-500KB for a 5-10s voice clip

### Gemini Latency
- Gemini 2.0 Flash is fast (~500ms typical)
- Keep conversation history to last 6 messages to avoid token bloat

### TTS Output Size
- MP3 at 24kHz: ~60KB per 5 seconds of speech
- Base64 encoding adds ~33% overhead (~80KB in JSON)
- For longer responses, consider streaming audio or S3 signed URL

---

## Future Enhancements (Post-MVP)

| Feature | Complexity | Value |
|---------|------------|-------|
| Streaming TTS (chunked audio) | Medium | Better UX for long replies |
| Fine-tune Whisper on WAXAL data | High | Better accuracy for Hausa/Igbo |
| WhatsApp Business API integration | Medium | Massive reach in Nigeria |
| Offline mode (on-device Whisper tiny) | High | Rural connectivity |
| Multi-speaker detection | High | Group support sessions |
| Analytics dashboard | Low | Usage insights per language |
| Business white-label | Low | Revenue path |
