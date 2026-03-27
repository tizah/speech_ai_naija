import io
import logging

import numpy as np
import scipy.io.wavfile
import torch
from google.cloud import texttospeech
from transformers import VitsModel, AutoTokenizer

logger = logging.getLogger(__name__)

# Facebook MMS-TTS model IDs for Nigerian languages
MMS_MODELS: dict[str, str] = {
    "ha": "facebook/mms-tts-hau",
    "yo": "facebook/mms-tts-yor",
    "ig": "facebook/mms-tts-ibo",
    "ff": "facebook/mms-tts-fuv",
}

# Google Cloud TTS for English (reliable, high quality)
GOOGLE_VOICE: tuple[str, str, texttospeech.SsmlVoiceGender] = (
    "en-US", "en-US-Standard-C", texttospeech.SsmlVoiceGender.FEMALE
)

MAX_TEXT_LENGTH = 4000


def _wav_bytes_to_mp3_bytes(waveform: np.ndarray, sample_rate: int) -> bytes:
    """Convert a numpy waveform to WAV bytes (used as output format)."""
    buf = io.BytesIO()
    # Normalize to int16 range
    if waveform.dtype == np.float32 or waveform.dtype == np.float64:
        waveform = np.clip(waveform, -1.0, 1.0)
        waveform = (waveform * 32767).astype(np.int16)
    scipy.io.wavfile.write(buf, sample_rate, waveform)
    return buf.getvalue()


class TTSService:
    def __init__(self) -> None:
        self._google_client: texttospeech.TextToSpeechClient | None = None
        self._mms_models: dict[str, tuple[VitsModel, AutoTokenizer]] = {}

    def _get_google_client(self) -> texttospeech.TextToSpeechClient:
        if self._google_client is None:
            self._google_client = texttospeech.TextToSpeechClient()
            logger.info("Google Cloud TTS client initialized.")
        return self._google_client

    def _get_mms_model(self, language: str) -> tuple[VitsModel, AutoTokenizer]:
        """Lazy-load MMS-TTS model for the given language."""
        if language not in self._mms_models:
            model_id = MMS_MODELS[language]
            logger.info("Loading MMS-TTS model %s...", model_id)
            model = VitsModel.from_pretrained(model_id)
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            model.eval()
            self._mms_models[language] = (model, tokenizer)
            logger.info("MMS-TTS model %s loaded.", model_id)
        return self._mms_models[language]

    def _synthesize_mms(self, text: str, language: str) -> bytes:
        """Synthesize using Facebook MMS-TTS (Hausa, Yoruba, Igbo, Fulani)."""
        model, tokenizer = self._get_mms_model(language)
        inputs = tokenizer(text, return_tensors="pt")

        with torch.no_grad():
            output = model(**inputs)

        waveform = output.waveform[0].cpu().numpy()
        sample_rate = model.config.sampling_rate

        return _wav_bytes_to_mp3_bytes(waveform, sample_rate)

    def _synthesize_google(self, text: str) -> bytes:
        """Synthesize English using Google Cloud TTS."""
        client = self._get_google_client()
        lang_code, voice_name, gender = GOOGLE_VOICE

        response = client.synthesize_speech(
            input=texttospeech.SynthesisInput(text=text),
            voice=texttospeech.VoiceSelectionParams(
                language_code=lang_code,
                name=voice_name,
                ssml_gender=gender,
            ),
            audio_config=texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=0.95,
            ),
        )
        return response.audio_content

    def synthesize(self, text: str, language: str) -> bytes:
        """Synthesize text to audio bytes.

        Uses Facebook MMS-TTS for Nigerian languages (ha, yo, ig, ff)
        and Google Cloud TTS for English.
        """
        if not text or not text.strip():
            raise ValueError("Cannot synthesize empty text.")

        if len(text) > MAX_TEXT_LENGTH:
            text = text[:MAX_TEXT_LENGTH]
            logger.warning("Text truncated to %d characters for TTS.", MAX_TEXT_LENGTH)

        # Use MMS-TTS for Nigerian languages
        if language in MMS_MODELS:
            try:
                return self._synthesize_mms(text, language)
            except Exception as e:
                logger.warning("MMS-TTS failed for %s: %s. Falling back to Google English.", language, e)

        # Use Google TTS for English or as fallback
        try:
            return self._synthesize_google(text)
        except Exception as e:
            logger.error("Google TTS also failed: %s", e)
            raise RuntimeError(f"All TTS methods failed for language '{language}'.") from e


# Singleton — lazy-initialized on first call
tts_service = TTSService()
