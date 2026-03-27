# BUILD_PLAN.md — NaijaVoice Commit-by-Commit Build Guide

> This file is the single source of truth for building NaijaVoice incrementally.
> Each stage maps to one or more Git commits. Claude Code should complete all
> tasks in a stage before moving to the next. Each stage ends with a working,
> runnable checkpoint.

---

## Stage Overview

| Stage | Name | Commit Message | Checkpoint |
|-------|------|----------------|------------|
| 1 | Project Scaffold | `chore: initialize monorepo with Next.js and FastAPI` | Both servers start |
| 2 | Backend Models & Router Shell | `feat(backend): add Pydantic schemas and API router stubs` | API returns 200 mocks |
| 3 | STT Service | `feat(backend): integrate Whisper STT for African languages` | Audio → transcript |
| 4 | Language Detection | `feat(backend): add Nigerian language detection service` | Language code returned |
| 5 | Gemini LLM Service | `feat(backend): integrate Gemini 2.0 Flash with multilingual prompts` | Text → AI reply |
| 6 | TTS Service | `feat(backend): add Google Cloud TTS synthesis for Nigerian languages` | Text → audio |
| 7 | Full Backend Pipeline | `feat(backend): wire STT → LLM → TTS into unified /api/voice endpoint` | End-to-end backend |
| 8 | Frontend Shell | `feat(frontend): scaffold Next.js app with layout and routing` | App loads |
| 9 | Language Selector UI | `feat(frontend): add language selector component with Nigerian flags` | Language picker works |
| 10 | Voice Recorder | `feat(frontend): implement voice recording with MediaRecorder API` | Browser records audio |
| 11 | API Integration Layer | `feat(frontend): add TanStack Query hooks and API client` | Frontend hits backend |
| 12 | Conversation Thread UI | `feat(frontend): build conversation thread with message bubbles` | Messages render |
| 13 | Audio Playback | `feat(frontend): add audio player for TTS responses` | Responses play back |
| 14 | Zustand State | `feat(frontend): add Zustand store for conversation state` | State persists in session |
| 15 | Loading & Error States | `feat(frontend): add skeleton loaders and error boundaries` | Graceful UX |
| 16 | Styling & Polish | `feat(frontend): apply NaijaVoice brand theme and responsive design` | Looks production-ready |
| 17 | Docker & Env | `chore: add Dockerfile, docker-compose, and env templates` | Runs via Docker |
| 18 | Tests | `test: add Jest tests for frontend and pytest for backend` | Tests pass |

---

## Stage 1 — Project Scaffold

**Commit:** `chore: initialize monorepo with Next.js and FastAPI`

### Tasks
1. Create root `naija-voice-bot/` directory
2. Initialize `frontend/` as Next.js 14 app:
   ```bash
   npx create-next-app@latest frontend \
     --typescript --tailwind --eslint \
     --app --src-dir=false --import-alias="@/*"
   ```
3. Install frontend dependencies:
   ```bash
   cd frontend
   npm install zustand @tanstack/react-query axios
   npm install @radix-ui/react-select @radix-ui/react-dialog
   npm install lucide-react clsx tailwind-merge
   npx shadcn@latest init
   ```
4. Initialize `backend/` as Python FastAPI project:
   ```bash
   mkdir backend && cd backend
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install fastapi uvicorn python-multipart pydantic python-dotenv
   pip freeze > requirements.txt
   ```
5. Create root `.gitignore` covering both Node and Python artifacts
6. Create root `README.md` with project description
7. Create `frontend/.env.local` and `backend/.env` from templates in `CLAUDE.md`

### Files to Create
- `frontend/` (Next.js scaffold)
- `backend/main.py` (minimal FastAPI app with health check)
- `backend/requirements.txt`
- `.gitignore`
- `README.md`

### Checkpoint ✅
```bash
# Terminal 1
cd backend && uvicorn main:app --reload
# GET http://localhost:8000/health → { "status": "ok" }

# Terminal 2
cd frontend && npm run dev
# http://localhost:3000 → Next.js default page
```

---

## Stage 2 — Backend Models & Router Shell

**Commit:** `feat(backend): add Pydantic schemas and API router stubs`

### Tasks
1. Create `backend/models/schemas.py` with all Pydantic models:
   - `TranscribeRequest`, `TranscribeResponse`
   - `ChatRequest`, `ChatMessage`, `ChatResponse`
   - `SynthesizeRequest`
   - `LanguageCode` enum: `ha | yo | ig | ff | en`
   - `ConversationRole` enum: `user | assistant`

2. Create router stubs (return mock data, no real services yet):
   - `backend/routers/transcribe.py` → POST `/api/transcribe`
   - `backend/routers/chat.py` → POST `/api/chat`
   - `backend/routers/synthesize.py` → POST `/api/synthesize`

3. Register all routers in `backend/main.py` with `/api` prefix

4. Add CORS middleware to allow `localhost:3000`

5. Add `/api/languages` GET endpoint returning supported languages list

### Key Code Pattern
```python
# backend/routers/chat.py
from fastapi import APIRouter
from models.schemas import ChatRequest, ChatResponse

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    # STUB: return mock response
    return ChatResponse(
        reply="Mock reply in " + request.language,
        language=request.language,
        english_translation="Mock translation"
    )
```

### Checkpoint ✅
```bash
# All return 200 with mock data:
POST http://localhost:8000/api/transcribe   (with any audio file)
POST http://localhost:8000/api/chat        (with JSON body)
POST http://localhost:8000/api/synthesize  (with JSON body)
GET  http://localhost:8000/api/languages
```

---

## Stage 3 — STT Service (Whisper)

**Commit:** `feat(backend): integrate Whisper STT for African languages`

### New Dependencies
```bash
pip install transformers torch torchaudio pydub
pip install huggingface_hub
# Update requirements.txt
```

### Tasks
1. Create `backend/services/stt_service.py`:
   - Load `openai/whisper-large-v3` from HuggingFace on startup
   - Accept audio bytes + optional language hint
   - Return transcript string + detected language

2. Create `backend/utils/audio.py`:
   - `convert_to_wav(audio_bytes, source_format)` — converts webm/mp3 → wav 16kHz mono
   - `get_audio_duration(wav_bytes)` → float seconds

3. Update `backend/routers/transcribe.py` to call real `stt_service`

4. Handle file upload as `multipart/form-data` properly

### Key Code Pattern
```python
# backend/services/stt_service.py
from transformers import pipeline
import torch

class STTService:
    def __init__(self):
        self.model = pipeline(
            "automatic-speech-recognition",
            model="openai/whisper-large-v3",
            device="cuda" if torch.cuda.is_available() else "cpu",
            generate_kwargs={"language": None}  # auto-detect
        )

    def transcribe(self, audio_path: str, language_hint: str | None = None) -> dict:
        kwargs = {}
        if language_hint:
            kwargs["generate_kwargs"] = {"language": language_hint}
        
        result = self.model(audio_path, **kwargs)
        return {
            "transcript": result["text"].strip(),
            "detected_language": result.get("language", "en")
        }

# Singleton — load once at startup
stt_service = STTService()
```

### Checkpoint ✅
```bash
# Upload a Hausa/Yoruba audio file:
curl -X POST http://localhost:8000/api/transcribe \
  -F "audio_file=@test_hausa.wav" \
  -F "language_hint=ha"
# Returns real transcript
```

---

## Stage 4 — Language Detection

**Commit:** `feat(backend): add Nigerian language detection service`

### New Dependencies
```bash
pip install langdetect
```

### Tasks
1. Create `backend/services/language_service.py`:
   - `detect_language(text: str) -> LanguageCode`
   - Use `langdetect` as base + custom Nigerian keyword heuristics
   - Hausa keywords: `['ina', 'da', 'mai', 'shi', 'ta', 'ba', 'ko', 'ne', 'ce']`
   - Yoruba keywords: `['mo', 'ti', 'ni', 'ki', 'si', 'bi', 'se', 'lo', 'pe', 'je']`
   - Igbo keywords: `['m', 'ya', 'ha', 'nke', 'n\'', 'ọ', 'ị', 'ka', 'na', 'ma']`
   - Fallback to `en` if confidence is low

2. Integrate language detection into `transcribe` router:
   - After transcription, run language detection on transcript
   - Override whisper's detected language if keyword heuristic is more confident

3. Add `confidence` score to `TranscribeResponse`

### Checkpoint ✅
```bash
# Test with known Yoruba text:
POST /api/chat with { "message": "E kaaro, bawo ni?", "language": "auto" }
# detected_language should return "yo"
```

---

## Stage 5 — Gemini LLM Service

**Commit:** `feat(backend): integrate Gemini 2.0 Flash with multilingual prompts`

### New Dependencies
```bash
pip install google-generativeai
```

### Tasks
1. Create `backend/services/llm_service.py`:
   - Initialize `google.generativeai` with `GEMINI_API_KEY`
   - `generate_reply(message, language, history, context)` → string
   - Load system prompts from `PROMPTS.md` config (hardcode as dict in this service)
   - Handle conversation history (pass last 6 messages as context)
   - Include English translation in response when language != `en`

2. Update `backend/routers/chat.py` to call real `llm_service`

3. Add domain context support: banking, telecom, general, health

### Key Code Pattern
```python
# backend/services/llm_service.py
import google.generativeai as genai
from models.schemas import LanguageCode, ChatMessage

SYSTEM_PROMPTS = {
    "ha": """
        Kai mataimaki ne na tallafi ga abokin ciniki wanda ya ƙware wajen amsawa da Hausa.
        Ka amsa duk tambayoyi da Hausa mai sauƙi da mutunta al'adun Nijeriya.
        Idan ba ka san amsar ba, ce wa mai amfani ya tuntuɓi ma'aikaci.
        Kada ka yi amfani da kalmomin fasaha mai wuya.
    """,
    "yo": """
        Iwọ jẹ oluranlọwọ atilẹyin onibara ti o mọ didahun ni Yorùbá.
        Jọwọ dahun gbogbo awọn ibeere ni Yorùbá ti o rọrun ati ọwọ awọn aṣa Naijiria.
        Ti o ko ba mọ idahun, sọ fun olumulo lati kan si oṣiṣẹ.
    """,
    "ig": """
        Ị bụ onye enyemaka njikwa ndị ahịa nke maara ịza ajụjụ n'Igbo.
        Zaa ajụjụ niile n'Igbo dị mfe ma na-asọpụrụ omenala Naịjịrịa.
        Ọ bụrụ na ị maghị azịza, gwa onye ọrụ ka ọ kpọtụrụ onye ọrụ.
    """,
    "en": """
        You are a helpful Nigerian customer support assistant.
        Answer clearly and respectfully, using Nigerian context.
        If unsure, direct the user to speak with a human agent.
    """
}

class LLMService:
    def __init__(self):
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        self.model = genai.GenerativeModel("gemini-2.0-flash")

    def generate_reply(
        self,
        message: str,
        language: LanguageCode,
        history: list[ChatMessage],
        context: str = "general"
    ) -> dict:
        system_prompt = SYSTEM_PROMPTS.get(language.value, SYSTEM_PROMPTS["en"])
        
        # Build conversation for Gemini
        gemini_history = [
            {"role": msg.role, "parts": [msg.content]}
            for msg in history[-6:]  # last 6 messages
        ]
        
        chat = self.model.start_chat(history=gemini_history)
        full_prompt = f"{system_prompt}\n\nUser message: {message}"
        response = chat.send_message(full_prompt)
        
        return {
            "reply": response.text,
            "language": language.value
        }

llm_service = LLMService()
```

### Checkpoint ✅
```bash
POST http://localhost:8000/api/chat
{
  "message": "Ina so in sani game da asusun na",
  "language": "ha",
  "conversation_history": []
}
# Returns real Gemini reply in Hausa
```

---

## Stage 6 — TTS Service

**Commit:** `feat(backend): add Google Cloud TTS synthesis for Nigerian languages`

### New Dependencies
```bash
pip install google-cloud-texttospeech
```

### Tasks
1. Create `backend/services/tts_service.py`:
   - Initialize Google Cloud TTS client
   - `synthesize(text: str, language: LanguageCode) -> bytes`
   - Map language codes to Google TTS voice names (see `CLAUDE.md` table)
   - Return MP3 audio bytes
   - Add fallback: if Nigerian voice unavailable, use closest available

2. Update `backend/routers/synthesize.py` to call real `tts_service`

3. Return audio as `StreamingResponse` with `audio/mpeg` content type

### Key Code Pattern
```python
# backend/services/tts_service.py
from google.cloud import texttospeech

VOICE_MAP = {
    "ha": ("ha-NG", "ha-NG-Standard-A", texttospeech.SsmlVoiceGender.FEMALE),
    "yo": ("yo-NG", "yo-NG-Standard-A", texttospeech.SsmlVoiceGender.FEMALE),
    "ig": ("ig-NG", "ig-NG-Standard-A", texttospeech.SsmlVoiceGender.FEMALE),
    "ff": ("fr-FR", "fr-FR-Standard-C", texttospeech.SsmlVoiceGender.FEMALE),  # fallback
    "en": ("en-NG", "en-NG-Standard-A", texttospeech.SsmlVoiceGender.FEMALE),
}

class TTSService:
    def __init__(self):
        self.client = texttospeech.TextToSpeechClient()

    def synthesize(self, text: str, language: str) -> bytes:
        lang_code, voice_name, gender = VOICE_MAP.get(language, VOICE_MAP["en"])
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code=lang_code,
            name=voice_name,
            ssml_gender=gender
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )
        
        response = self.client.synthesize_speech(
            input=synthesis_input, voice=voice, audio_config=audio_config
        )
        return response.audio_content

tts_service = TTSService()
```

### Checkpoint ✅
```bash
POST http://localhost:8000/api/synthesize
{ "text": "Sannu! Yaya za mu taimake ka yau?", "language": "ha" }
# Returns MP3 audio blob — play it in browser or VLC
```

---

## Stage 7 — Full Backend Pipeline

**Commit:** `feat(backend): wire STT → LLM → TTS into unified /api/voice endpoint`

### Tasks
1. Add new `backend/routers/voice.py` with POST `/api/voice`:
   - Accepts `audio_file` + `language_hint` + `conversation_history` + `context`
   - Calls: `stt_service.transcribe()` → `language_service.detect()` → `llm_service.generate_reply()` → `tts_service.synthesize()`
   - Returns JSON with transcript, reply text, language, AND audio as base64

2. Add proper error handling at each pipeline step with meaningful error messages

3. Add request logging middleware

4. Add a `POST /api/voice/text` endpoint (text-in, voice-out) for fallback/testing

### Response Shape
```json
{
  "transcript": "Ina so in sani game da asusun na",
  "detected_language": "ha",
  "reply_text": "Sannu! Don duba asusun ku, da fatan za a ba ni lambar asusun ku.",
  "reply_audio_base64": "SUQzBAAAAAAAI1RTU0UAAAAP...",
  "english_translation": "Hello! To check your account, please provide your account number.",
  "processing_time_ms": 1843
}
```

### Checkpoint ✅
```bash
# Full pipeline in one request:
curl -X POST http://localhost:8000/api/voice \
  -F "audio_file=@hausa_question.wav" \
  -F "language_hint=ha" \
  -F "conversation_history=[]"
# Returns JSON with transcript + text reply + base64 audio
```

---

## Stage 8 — Frontend Shell

**Commit:** `feat(frontend): scaffold Next.js app with layout and routing`

### Tasks
1. Update `frontend/app/layout.tsx`:
   - Add TanStack Query Provider wrapping the app
   - Add global font (Geist or Inter)
   - Set metadata: title "NaijaVoice — Customer Support in Your Language"
   - Dark mode support via `next-themes`

2. Create `frontend/app/page.tsx` — Landing page:
   - Hero: "Get Support in Your Language"
   - Subtext explaining the 4 supported languages
   - CTA button → `/chat`
   - Simple, clean layout

3. Create `frontend/app/chat/page.tsx` — Chat page shell:
   - Header with NaijaVoice logo
   - Placeholder for LanguageSelector
   - Placeholder for ConversationThread
   - Placeholder for VoiceRecorder

4. Create `frontend/types/index.ts` with all TypeScript types:
   ```typescript
   export type LanguageCode = 'ha' | 'yo' | 'ig' | 'ff' | 'en'
   
   export interface Message {
     id: string
     role: 'user' | 'assistant'
     content: string
     audioUrl?: string
     language: LanguageCode
     timestamp: Date
   }
   
   export interface VoiceResponse {
     transcript: string
     detected_language: LanguageCode
     reply_text: string
     reply_audio_base64: string
     english_translation?: string
     processing_time_ms: number
   }
   ```

5. Create `frontend/lib/constants.ts`:
   ```typescript
   export const LANGUAGES = {
     ha: { name: 'Hausa', nativeName: 'Harshen Hausa', flag: '🇳🇬', region: 'North' },
     yo: { name: 'Yoruba', nativeName: 'Èdè Yorùbá', flag: '🇳🇬', region: 'Southwest' },
     ig: { name: 'Igbo', nativeName: 'Asụsụ Igbo', flag: '🇳🇬', region: 'Southeast' },
     ff: { name: 'Fulani', nativeName: 'Fulfulde', flag: '🇳🇬', region: 'North' },
     en: { name: 'English', nativeName: 'English', flag: '🇬🇧', region: 'Fallback' },
   } as const
   ```

### Checkpoint ✅
- `npm run dev` loads without errors
- `/` shows landing page
- `/chat` shows chat shell (empty placeholders are fine)

---

## Stage 9 — Language Selector Component

**Commit:** `feat(frontend): add language selector component with Nigerian flags`

### Tasks
1. Create `frontend/components/LanguageSelector.tsx`:
   - Dropdown/button group showing 4+1 languages
   - Displays: flag emoji + native name + English name
   - Selected language highlighted
   - Accessible (keyboard nav, ARIA labels)
   - Props: `value: LanguageCode`, `onChange: (lang: LanguageCode) => void`

2. Create `frontend/components/ui/LanguageFlag.tsx`:
   - Simple component for flag + label combo

3. Integrate `LanguageSelector` into `/chat` page

4. Add `shadcn/ui` Select or custom button group — use button group for better mobile UX

### Checkpoint ✅
- Language selector renders on `/chat`
- Clicking a language updates selected state visually

---

## Stage 10 — Voice Recorder Component

**Commit:** `feat(frontend): implement voice recording with MediaRecorder API`

### Tasks
1. Create `frontend/hooks/useVoiceRecorder.ts`:
   ```typescript
   // Returns: { isRecording, startRecording, stopRecording, audioBlob, audioUrl, error }
   // Uses: navigator.mediaDevices.getUserMedia + MediaRecorder
   // Format: audio/webm (Chrome) with fallback to audio/ogg
   // Max duration: 60 seconds (auto-stop)
   // Min duration: 1 second (prevent accidental clicks)
   ```

2. Create `frontend/components/VoiceRecorder.tsx`:
   - Large circular microphone button (hold to record OR click to toggle)
   - Visual pulse animation while recording
   - Waveform visualizer using Web Audio API `AnalyserNode`
   - Recording timer (00:00 → 01:00)
   - "Tap to speak" instruction text in selected language
   - Props: `onRecordingComplete: (blob: Blob) => void`, `language: LanguageCode`

3. Add permission handling:
   - Check for microphone permission on mount
   - Show "Allow Microphone" prompt if denied
   - Graceful error message for unsupported browsers

### Instruction text per language
```typescript
export const RECORD_PROMPTS = {
  ha: "Danna don magana",
  yo: "Tẹ lati sọrọ",
  ig: "Pịa ịkwupụta okwu",
  ff: "Jokku ngam",
  en: "Tap to speak"
}
```

### Checkpoint ✅
- Microphone button appears on `/chat`
- Clicking it requests mic permission, starts recording
- Timer counts up, stops at 60s
- `onRecordingComplete` fires with the audio Blob
- Visual waveform pulses during recording

---

## Stage 11 — API Integration Layer

**Commit:** `feat(frontend): add TanStack Query hooks and API client`

### Tasks
1. Create `frontend/lib/api.ts`:
   ```typescript
   // Base axios instance pointing to NEXT_PUBLIC_API_URL
   // sendVoiceMessage(audioBlob, languageCode, history) → VoiceResponse
   // sendTextMessage(text, languageCode, history) → VoiceResponse
   // getSupportedLanguages() → Language[]
   ```

2. Create `frontend/hooks/useChat.ts`:
   ```typescript
   // Wraps TanStack Query useMutation
   // Handles: sendVoice, sendText
   // Returns: { sendMessage, isLoading, error, lastResponse }
   // Converts base64 audio → Blob URL on response
   ```

3. Create `frontend/stores/chatStore.ts` (Zustand):
   ```typescript
   interface ChatStore {
     messages: Message[]
     selectedLanguage: LanguageCode
     isProcessing: boolean
     addMessage: (msg: Message) => void
     setLanguage: (lang: LanguageCode) => void
     clearConversation: () => void
   }
   ```

4. Wire `VoiceRecorder.onRecordingComplete` → `useChat.sendMessage` → store update

### Checkpoint ✅
```bash
# In browser:
1. Select "Hausa"
2. Record a voice message
3. Check Network tab — POST /api/voice fires with audio blob
4. Response returns (may be slow first time — Whisper loading)
```

---

## Stage 12 — Conversation Thread UI

**Commit:** `feat(frontend): build conversation thread with message bubbles`

### Tasks
1. Create `frontend/components/ConversationThread.tsx`:
   - Scrollable container (auto-scrolls to bottom on new message)
   - Maps `messages` array from Zustand store
   - Shows loading skeleton while `isProcessing`
   - Empty state: "Start a conversation — tap the mic below"

2. Create `frontend/components/MessageBubble.tsx`:
   - User bubble: right-aligned, green/brand color
   - Assistant bubble: left-aligned, white/card
   - Shows: message text, timestamp, language badge
   - If user message: show transcript text
   - If assistant message: show reply text + optional English translation toggle
   - Audio play button if `audioUrl` is present

3. Create `frontend/components/TranslationToggle.tsx`:
   - Small link "Show English translation" below assistant messages
   - Expandable, not visible by default

### Checkpoint ✅
- Full conversation renders in chat page
- User messages appear right-aligned after recording
- Assistant reply appears left-aligned after API returns
- Conversation auto-scrolls

---

## Stage 13 — Audio Player

**Commit:** `feat(frontend): add audio player for TTS responses`

### Tasks
1. Create `frontend/components/AudioPlayer.tsx`:
   - Compact inline player (not full browser controls)
   - Play/pause button
   - Progress bar
   - Duration display
   - Auto-plays when new assistant message arrives (configurable)
   - Uses HTML5 `<audio>` with JS control

2. Add `useAudioPlayer.ts` hook:
   ```typescript
   // Manages play/pause state
   // Converts base64 to blob URL
   // Cleans up blob URLs on unmount
   // Handles: play, pause, seek, ended
   ```

3. Integrate `AudioPlayer` into `MessageBubble` for assistant messages

4. Add "Auto-play responses" toggle in settings panel

### Checkpoint ✅
- Assistant message shows audio player
- Clicking play speaks the Hausa/Yoruba/Igbo reply
- Progress bar updates as audio plays

---

## Stage 14 — Zustand State Polish

**Commit:** `feat(frontend): add Zustand store for conversation state`

### Tasks
1. Expand `chatStore.ts`:
   - Persist conversation to `sessionStorage` (not localStorage — privacy)
   - Add `conversationContext` field: `'general' | 'banking' | 'telecom' | 'health'`
   - Add `autoPlayAudio: boolean` preference
   - Add `totalMessages: number` computed value

2. Create `frontend/components/ContextSelector.tsx`:
   - Small dropdown: General | Banking | Telecom | Health
   - Changing context adds system note to conversation

3. Add "Clear conversation" button with confirmation dialog

4. Add conversation summary header: "4 messages · Hausa · Banking"

### Checkpoint ✅
- Refreshing the page restores conversation from sessionStorage
- Changing context updates the Gemini prompts used

---

## Stage 15 — Loading & Error States

**Commit:** `feat(frontend): add skeleton loaders and error boundaries`

### Tasks
1. Create `frontend/components/LoadingBubble.tsx`:
   - Animated "thinking" dots while API is processing
   - Shows estimated time: "Processing speech..." → "Thinking..." → "Speaking..."
   - Uses 3-stage status from `useChat` hook

2. Add error states:
   - Mic permission denied → friendly prompt with link to settings
   - API error → "Something went wrong, please try again" with retry button
   - Network error → "Check your connection"
   - Language not detected → "We couldn't detect your language, please select manually"

3. Add `ErrorBoundary` component wrapping the chat page

4. Add toast notifications using shadcn/ui `Sonner` for transient errors

5. Handle slow Whisper first-load (model loading): show "Loading speech model..." spinner

### Checkpoint ✅
- Disconnect network → graceful error shown
- Deny microphone → clear instruction shown
- API 500 → error toast shown, conversation not broken

---

## Stage 16 — Styling & Polish

**Commit:** `feat(frontend): apply NaijaVoice brand theme and responsive design`

### Tasks
1. Design system in `tailwind.config.ts`:
   ```typescript
   // Brand colors inspired by Nigerian flag + earth tones
   colors: {
     brand: {
       green: '#008751',   // Nigerian flag green
       white: '#FFFFFF',
       gold:  '#D4A017',   // warm accent
       dark:  '#1A1A2E',   // deep navy for dark mode
       earth: '#8B4513',   // earthy brown accent
     }
   }
   ```

2. Style all components with Tailwind using brand colors

3. Make fully responsive:
   - Mobile: single column, recorder at bottom (WhatsApp-style)
   - Desktop: centered chat panel, max-width 720px

4. Add NaijaVoice logo (text-based with flag emoji):
   ```
   🎙️ NaijaVoice
   ```

5. Add landing page hero section with language showcase:
   - "Sannu!" (Hausa) | "Ẹ káàbọ̀!" (Yoruba) | "Nnọọ!" (Igbo) | "Jam waali!" (Fulani)

6. Add footer: "Powered by Google WAXAL • Gemini 2.0 Flash"

7. Add page transitions with `framer-motion` (optional but nice)

### Checkpoint ✅
- App looks polished and professional on mobile and desktop
- Nigerian green brand color visible throughout
- All 4 languages shown on landing page

---

## Stage 17 — Docker & Environment

**Commit:** `chore: add Dockerfile, docker-compose, and env templates`

### Tasks
1. Create `backend/Dockerfile`:
   ```dockerfile
   FROM python:3.11-slim
   RUN apt-get update && apt-get install -y ffmpeg
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY . .
   EXPOSE 8000
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. Create `docker-compose.yml`:
   - `backend` service: FastAPI on port 8000
   - `frontend` service: Next.js on port 3000
   - Shared `.env` file mounting

3. Create `frontend/Dockerfile` for production Next.js build

4. Create `.env.template` files (no real values, just keys)

5. Update `README.md` with full setup instructions

### Checkpoint ✅
```bash
docker-compose up --build
# Both services start, app fully works via Docker
```

---

## Stage 18 — Tests

**Commit:** `test: add Jest tests for frontend and pytest for backend`

### Frontend Tests (Jest + React Testing Library)
Create `frontend/__tests__/`:
- `LanguageSelector.test.tsx` — renders all 5 languages, fires onChange
- `VoiceRecorder.test.tsx` — renders, handles permission denied
- `MessageBubble.test.tsx` — renders user and assistant variants
- `chatStore.test.ts` — Zustand store mutations
- `useChat.test.ts` — mock API calls, loading state

### Backend Tests (pytest)
Create `backend/tests/`:
- `test_transcribe.py` — mock Whisper, test endpoint
- `test_chat.py` — mock Gemini, test language routing
- `test_synthesize.py` — mock GCP TTS, test audio return
- `test_language_service.py` — test keyword detection for each language
- `test_voice_pipeline.py` — integration test of full pipeline

### Checkpoint ✅
```bash
cd frontend && npm test         # All tests pass
cd backend && pytest tests/     # All tests pass
```

---

## Git Log — Expected Final Output

```
test: add Jest tests for frontend and pytest for backend
feat(frontend): apply NaijaVoice brand theme and responsive design
feat(frontend): add skeleton loaders and error boundaries
feat(frontend): add Zustand store for conversation state
feat(frontend): add audio player for TTS responses
feat(frontend): build conversation thread with message bubbles
feat(frontend): add TanStack Query hooks and API client
feat(frontend): implement voice recording with MediaRecorder API
feat(frontend): add language selector component with Nigerian flags
feat(frontend): scaffold Next.js app with layout and routing
feat(backend): wire STT → LLM → TTS into unified /api/voice endpoint
feat(backend): add Google Cloud TTS synthesis for Nigerian languages
feat(backend): integrate Gemini 2.0 Flash with multilingual prompts
feat(backend): add Nigerian language detection service
feat(backend): integrate Whisper STT for African languages
feat(backend): add Pydantic schemas and API router stubs
chore: initialize monorepo with Next.js and FastAPI
```
