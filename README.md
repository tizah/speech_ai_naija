# NaijaVoice — Multilingual Voice Customer Support Bot

NaijaVoice is a web-based voice customer support bot that allows Nigerian users to speak their questions in **Hausa**, **Yoruba**, **Igbo**, or **Fulani** and receive AI-powered voice responses in their language.

## How It Works

1. **Speak** a question in your language
2. **Transcription** via Whisper (fine-tuned for African languages)
3. **AI Response** from Gemini 2.0 Flash (with Nigerian cultural context)
4. **Voice Reply** spoken back in your language via Google Cloud TTS

<img width="868" height="513" alt="image" src="https://github.com/user-attachments/assets/62694a7f-1c99-4bba-80b1-9a7a5a3298a9" />


   <img width="834" height="405" alt="image" src="https://github.com/user-attachments/assets/8fecbc6a-6b98-44ea-9351-45b70c76db3f" />


   <img width="864" height="358" alt="image" src="https://github.com/user-attachments/assets/d816275c-d2cf-457b-a816-6f28b7e93ec9" />



## Tech Stack

- **Frontend:** Next.js 14, TypeScript, Tailwind CSS, Zustand, TanStack Query
- **Backend:** FastAPI, Whisper Large v3, Gemini 2.0 Flash, Google Cloud TTS

## Getting Started

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### With Docker

```bash
docker-compose up --build
```

## Supported Languages

| Language | Code | Region |
|----------|------|--------|
| Hausa | `ha` | North |
| Yoruba | `yo` | Southwest |
| Igbo | `ig` | Southeast |
| Fulani | `ff` | North |
| English | `en` | Fallback |
