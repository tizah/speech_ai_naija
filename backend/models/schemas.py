from enum import Enum

from pydantic import BaseModel, Field


class LanguageCode(str, Enum):
    HAUSA = "ha"
    YORUBA = "yo"
    IGBO = "ig"
    FULANI = "ff"
    ENGLISH = "en"


class ConversationRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class TranscribeResponse(BaseModel):
    transcript: str
    detected_language: LanguageCode
    confidence: float = Field(ge=0.0, le=1.0)


class ChatMessage(BaseModel):
    role: ConversationRole
    content: str


class ChatRequest(BaseModel):
    message: str
    language: LanguageCode
    conversation_history: list[ChatMessage] = []
    context: str = "general"


class ChatResponse(BaseModel):
    reply: str
    language: LanguageCode
    english_translation: str | None = None


class SynthesizeRequest(BaseModel):
    text: str
    language: LanguageCode


class VoiceResponse(BaseModel):
    transcript: str
    detected_language: LanguageCode
    reply_text: str
    reply_audio_base64: str
    english_translation: str | None = None
    processing_time_ms: int


class TextVoiceRequest(BaseModel):
    text: str
    language: LanguageCode
    conversation_history: list[ChatMessage] = []
    context: str = "general"


class LanguageInfo(BaseModel):
    code: LanguageCode
    name: str
    native_name: str
    region: str


SUPPORTED_LANGUAGES: list[LanguageInfo] = [
    LanguageInfo(code=LanguageCode.HAUSA, name="Hausa", native_name="Harshen Hausa", region="North"),
    LanguageInfo(code=LanguageCode.YORUBA, name="Yoruba", native_name="Ede Yoruba", region="Southwest"),
    LanguageInfo(code=LanguageCode.IGBO, name="Igbo", native_name="Asusu Igbo", region="Southeast"),
    LanguageInfo(code=LanguageCode.FULANI, name="Fulani", native_name="Fulfulde", region="North"),
    LanguageInfo(code=LanguageCode.ENGLISH, name="English", native_name="English", region="Fallback"),
]
