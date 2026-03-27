import logging

from fastapi import APIRouter, HTTPException
from google.genai.errors import ClientError

from models.schemas import ChatRequest, ChatResponse
from services.llm_service import llm_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = llm_service.generate_reply(
            message=request.message,
            language=request.language,
            history=request.conversation_history,
            context=request.context,
        )
        return ChatResponse(
            reply=result["reply"],
            language=request.language,
            english_translation=result.get("english_translation"),
        )
    except RuntimeError as e:
        logger.error("LLM configuration error: %s", e)
        raise HTTPException(status_code=503, detail=str(e))
    except ClientError as e:
        logger.error("Gemini API error: %s", e)
        raise HTTPException(status_code=502, detail="AI service returned an error. Please try again.")
    except Exception as e:
        logger.exception("LLM generation failed")
        raise HTTPException(status_code=500, detail=f"Failed to generate reply: {e}")
