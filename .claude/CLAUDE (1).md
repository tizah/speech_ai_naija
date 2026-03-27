# NaijaVoice — Multilingual Voice Customer Support Bot
## Project Context for Claude Code

---

## What This App Does

NaijaVoice is a web-based voice customer support bot that allows Nigerian users to:
1. **Speak** a question or support request in Hausa, Yoruba, Igbo, or Fulani
2. Have their speech **transcribed** using a Whisper model fine-tuned on the WAXAL African language dataset
3. Receive an AI-generated **answer** from Gemini 2.0 Flash (prompted with Nigerian cultural context)
4. Hear the answer **spoken back** in their language via Google Cloud TTS

The app targets businesses (banks, telcos, insurance, government) that serve Nigerian customers who are more comfortable speaking in their native language than English.

---

## Tech Stack

### Frontend
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **State:** Zustand
- **Server State / API calls:** TanStack Query (React Query v5)
- **Audio:** Web Audio API + MediaRecorder API (built-in browser)
- **UI Components:** shadcn/ui

### Backend
- **Framework:** Python FastAPI
- **Runtime:** Python 3.11+
- **Speech-to-Text:** HuggingFace `openai/whisper-large-v3` (WAXAL-compatible)
- **Language Detection:** `langdetect` + custom heuristic for Nigerian languages
- **LLM:** Google Gemini 2.0 Flash (`google-generativeai` SDK)
- **Text-to-Speech:** Google Cloud TTS (`google-cloud-texttospeech`)
- **Audio Processing:** `pydub`, `ffmpeg`

### Infrastructure
- **Frontend Deploy:** Vercel
- **Backend Deploy:** AWS Lambda (containerized via ECR) or EC2 t3.small
- **Storage:** AWS S3 (for audio file temp storage)
- **Env Management:** `.env.local` (frontend), `.env` (backend)

---

## Monorepo Structure

```
naija-voice-bot/
├── CLAUDE.md                   ← You are here
├── BUILD_PLAN.md               ← Commit-by-commit build stages
├── ARCHITECTURE.md             ← System design diagrams & data flow
├── PROMPTS.md                  ← All LLM system prompts & language configs
│
├── frontend/                   ← Next.js App
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx            ← Home / landing
│   │   └── chat/
│   │       └── page.tsx        ← Main voice chat interface
│   ├── components/
│   │   ├── VoiceRecorder.tsx
│   │   ├── LanguageSelector.tsx
│   │   ├── ConversationThread.tsx
│   │   ├── MessageBubble.tsx
│   │   └── AudioPlayer.tsx
│   ├── stores/
│   │   └── chatStore.ts        ← Zustand store
│   ├── hooks/
│   │   ├── useVoiceRecorder.ts
│   │   └── useChat.ts
│   ├── lib/
│   │   ├── api.ts              ← API client (TanStack Query wrappers)
│   │   └── constants.ts        ← Language codes, config
│   └── types/
│       └── index.ts
│
├── backend/                    ← FastAPI App
│   ├── main.py                 ← FastAPI app entry point
│   ├── routers/
│   │   ├── transcribe.py       ← POST /api/transcribe
│   │   ├── chat.py             ← POST /api/chat
│   │   └── synthesize.py       ← POST /api/synthesize
│   ├── services/
│   │   ├── stt_service.py      ← Whisper STT logic
│   │   ├── llm_service.py      ← Gemini integration
│   │   ├── tts_service.py      ← Google Cloud TTS logic
│   │   └── language_service.py ← Language detection
│   ├── models/
│   │   └── schemas.py          ← Pydantic request/response models
│   ├── utils/
│   │   └── audio.py            ← Audio conversion helpers
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml          ← Local dev (frontend + backend)
└── .github/
    └── workflows/
        └── deploy.yml
```

---

## Supported Languages

| Language | Code | HuggingFace Whisper Tag | Google TTS Voice |
|----------|------|--------------------------|------------------|
| Hausa    | `ha` | `ha`                     | `ha-NG-Standard-A` |
| Yoruba   | `yo` | `yo`                     | `yo-NG-Standard-A` |
| Igbo     | `ig` | `ig`                     | `ig-NG-Standard-A` |
| Fulani (Fula) | `ff` | `ff`                | `fr-FR-Standard-A` (fallback) |
| English (fallback) | `en` | `en` | `en-NG-Standard-A` |

---

## Key API Contracts

### POST /api/transcribe
```json
Request (multipart/form-data):
  audio_file: File (webm/wav/mp3)
  language_hint: string (optional — "ha" | "yo" | "ig" | "ff")

Response:
  {
    "transcript": "Ina so in sani game da asusun na",
    "detected_language": "ha",
    "confidence": 0.94
  }
```

### POST /api/chat
```json
Request:
  {
    "message": "Ina so in sani game da asusun na",
    "language": "ha",
    "conversation_history": [...],
    "context": "banking"  // optional domain context
  }

Response:
  {
    "reply": "Sannu! Don duba asusun ku, da fatan za a ba ni lambar asusun ku.",
    "language": "ha",
    "english_translation": "Hello! To check your account, please provide your account number."
  }
```

### POST /api/synthesize
```json
Request:
  {
    "text": "Sannu! Don duba asusun ku...",
    "language": "ha"
  }

Response (binary):
  audio/mpeg stream
```

---

## Environment Variables

### Frontend (`frontend/.env.local`)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=NaijaVoice
```

### Backend (`backend/.env`)
```
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_CLOUD_PROJECT=your_gcp_project
GOOGLE_APPLICATION_CREDENTIALS=./gcp-credentials.json
HUGGINGFACE_TOKEN=your_hf_token
AWS_S3_BUCKET=naija-voice-audio-temp
ENVIRONMENT=development
```

---

## Code Conventions

- All TypeScript: strict mode, no `any`
- All Python: type hints on every function, Pydantic models for all I/O
- Components: functional only, no class components
- Naming: camelCase (TS), snake_case (Python)
- Error handling: every API call wrapped in try/catch; FastAPI uses HTTPException
- Commits: follow Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`)
- Tests: Jest + React Testing Library (frontend), pytest (backend)

---

## Running Locally

```bash
# Clone and install
git clone https://github.com/tizah/naija-voice-bot
cd naija-voice-bot

# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Or with Docker:
```bash
docker-compose up --build
```

---

## Build Stages Reference

See `BUILD_PLAN.md` for the full commit-by-commit breakdown.
See `ARCHITECTURE.md` for system flow diagrams.
See `PROMPTS.md` for all Gemini system prompts per language/domain.
