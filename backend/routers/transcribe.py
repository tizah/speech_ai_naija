import logging
import os

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from models.schemas import LanguageCode, TranscribeResponse
from services.language_service import detect_language
from services.stt_service import stt_service
from utils.audio import convert_to_wav, get_audio_duration, guess_format_from_content_type

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_AUDIO_DURATION_SECONDS = 60.0


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(
    audio_file: UploadFile = File(...),
    language_hint: LanguageCode | None = Form(None),
) -> TranscribeResponse:
    # Read uploaded audio bytes
    audio_bytes = await audio_file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file.")

    # Determine source format from content type
    source_format = guess_format_from_content_type(audio_file.content_type)

    # Convert to 16kHz mono WAV
    wav_path: str | None = None
    try:
        wav_path = convert_to_wav(audio_bytes, source_format)

        # Validate duration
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

        # Transcribe
        hint = language_hint.value if language_hint else None
        result = stt_service.transcribe(wav_path, language_hint=hint)
        transcript = result["transcript"]

        # Map Whisper's detected language to enum
        try:
            whisper_lang = LanguageCode(result["detected_language"])
        except ValueError:
            whisper_lang = LanguageCode.ENGLISH

        # Run keyword/diacritic language detection on the transcript
        heuristic_lang, heuristic_conf = detect_language(transcript)

        # Override Whisper if heuristic is confident about a Nigerian language
        if heuristic_conf >= 0.6 and heuristic_lang != LanguageCode.ENGLISH:
            detected_lang = heuristic_lang
            confidence = heuristic_conf
        elif language_hint:
            # Trust explicit user hint
            detected_lang = language_hint
            confidence = 0.95
        else:
            detected_lang = whisper_lang
            confidence = max(heuristic_conf, 0.5)

        return TranscribeResponse(
            transcript=transcript,
            detected_language=detected_lang,
            confidence=round(confidence, 2),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Transcription failed")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {e}")
    finally:
        # Clean up temp file
        if wav_path:
            try:
                os.unlink(wav_path)
            except OSError:
                pass
