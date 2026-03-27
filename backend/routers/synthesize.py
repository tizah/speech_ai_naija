import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from models.schemas import SynthesizeRequest
from services.tts_service import tts_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/synthesize")
async def synthesize(request: SynthesizeRequest) -> Response:
    try:
        audio_bytes = tts_service.synthesize(
            text=request.text,
            language=request.language.value,
        )
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=speech.mp3"},
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error("TTS synthesis failed: %s", e)
        raise HTTPException(status_code=503, detail="Text-to-speech service unavailable.")
    except Exception as e:
        logger.exception("TTS synthesis error")
        raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {e}")
