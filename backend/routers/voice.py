import base64
import json
import logging
import os
import time

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from models.schemas import (
    ChatMessage,
    LanguageCode,
    TextVoiceRequest,
    VoiceResponse,
)
from services.language_service import detect_language
from services.llm_service import llm_service
from services.stt_service import stt_service
from services.tts_service import tts_service
from utils.audio import convert_to_wav, get_audio_duration, guess_format_from_content_type

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_AUDIO_DURATION_SECONDS = 60.0


def _parse_history(raw: str | None) -> list[ChatMessage]:
    """Parse conversation_history from form field (JSON string)."""
    if not raw:
        return []
    try:
        items = json.loads(raw)
        return [ChatMessage(**item) for item in items]
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        logger.warning("Invalid conversation_history JSON: %s", e)
        return []


@router.post("/voice", response_model=VoiceResponse)
async def voice_pipeline(
    audio_file: UploadFile = File(...),
    language_hint: LanguageCode | None = Form(None),
    conversation_history: str | None = Form(None),
    context: str = Form("general"),
) -> VoiceResponse:
    """Full voice pipeline: audio-in -> transcript -> AI reply -> audio-out."""
    start = time.monotonic()

    # --- Step 1: Read and convert audio ---
    audio_bytes = await audio_file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file.")

    source_format = guess_format_from_content_type(audio_file.content_type)
    wav_path: str | None = None

    try:
        wav_path = convert_to_wav(audio_bytes, source_format)

        duration = get_audio_duration(wav_path)
        if duration > MAX_AUDIO_DURATION_SECONDS:
            raise HTTPException(
                status_code=400,
                detail=f"Audio too long ({duration:.1f}s). Maximum is {MAX_AUDIO_DURATION_SECONDS}s.",
            )
        if duration < 0.5:
            raise HTTPException(
                status_code=400,
                detail="Audio too short. Please record at least 1 second.",
            )

        # --- Step 2: Transcribe ---
        try:
            hint = language_hint.value if language_hint else None
            stt_result = stt_service.transcribe(wav_path, language_hint=hint)
            transcript = stt_result["transcript"]
        except Exception as e:
            logger.exception("STT failed in voice pipeline")
            raise HTTPException(status_code=500, detail=f"Speech recognition failed: {e}")

        # --- Step 3: Detect language ---
        try:
            whisper_lang = stt_result.get("detected_language", "en")
            heuristic_lang, heuristic_conf = detect_language(transcript)

            if heuristic_conf >= 0.6 and heuristic_lang != LanguageCode.ENGLISH:
                detected_language = heuristic_lang
            elif language_hint:
                detected_language = language_hint
            else:
                try:
                    detected_language = LanguageCode(whisper_lang)
                except ValueError:
                    detected_language = LanguageCode.ENGLISH
        except Exception as e:
            logger.warning("Language detection failed, using hint or English: %s", e)
            detected_language = language_hint or LanguageCode.ENGLISH

        # --- Step 4: Generate LLM reply ---
        history = _parse_history(conversation_history)
        try:
            llm_result = llm_service.generate_reply(
                message=transcript,
                language=detected_language,
                history=history,
                context=context,
            )
            reply_text = llm_result["reply"]
            english_translation = llm_result.get("english_translation")
        except Exception as e:
            logger.exception("LLM failed in voice pipeline")
            raise HTTPException(status_code=500, detail=f"AI response generation failed: {e}")

        # --- Step 5: Synthesize TTS ---
        try:
            audio_content = tts_service.synthesize(
                text=reply_text,
                language=detected_language.value,
            )
            reply_audio_base64 = base64.b64encode(audio_content).decode("utf-8")
        except Exception as e:
            logger.exception("TTS failed in voice pipeline")
            raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {e}")

        elapsed_ms = int((time.monotonic() - start) * 1000)

        return VoiceResponse(
            transcript=transcript,
            detected_language=detected_language,
            reply_text=reply_text,
            reply_audio_base64=reply_audio_base64,
            english_translation=english_translation,
            processing_time_ms=elapsed_ms,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Voice pipeline error")
        raise HTTPException(status_code=500, detail=f"Voice pipeline failed: {e}")
    finally:
        if wav_path:
            try:
                os.unlink(wav_path)
            except OSError:
                pass


@router.post("/voice/text", response_model=VoiceResponse)
async def voice_text_pipeline(request: TextVoiceRequest) -> VoiceResponse:
    """Text-in, voice-out pipeline for testing or text fallback."""
    start = time.monotonic()

    # --- Step 1: Detect language (if not obvious from request) ---
    detected_language = request.language

    # --- Step 2: Generate LLM reply ---
    try:
        llm_result = llm_service.generate_reply(
            message=request.text,
            language=detected_language,
            history=request.conversation_history,
            context=request.context,
        )
        reply_text = llm_result["reply"]
        english_translation = llm_result.get("english_translation")
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("LLM failed in text voice pipeline")
        raise HTTPException(status_code=500, detail=f"AI response generation failed: {e}")

    # --- Step 3: Synthesize TTS ---
    try:
        audio_content = tts_service.synthesize(
            text=reply_text,
            language=detected_language.value,
        )
        reply_audio_base64 = base64.b64encode(audio_content).decode("utf-8")
    except Exception as e:
        logger.exception("TTS failed in text voice pipeline")
        raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {e}")

    elapsed_ms = int((time.monotonic() - start) * 1000)

    return VoiceResponse(
        transcript=request.text,
        detected_language=detected_language,
        reply_text=reply_text,
        reply_audio_base64=reply_audio_base64,
        english_translation=english_translation,
        processing_time_ms=elapsed_ms,
    )
