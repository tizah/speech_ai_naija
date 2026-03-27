import logging
import os

import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline

logger = logging.getLogger(__name__)

# Map our LanguageCode values to Whisper language tokens
WHISPER_LANGUAGE_MAP: dict[str, str] = {
    "ha": "hausa",
    "yo": "yoruba",
    "ig": "igbo",
    "ff": "fulah",
    "en": "english",
}


class STTService:
    def __init__(self) -> None:
        self._pipe: pipeline | None = None

    def _load_model(self) -> None:
        """Lazy-load the Whisper model on first call."""
        if self._pipe is not None:
            return

        model_id = "openai/whisper-large-v3"
        device = "cuda" if torch.cuda.is_available() else "cpu"
        torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

        logger.info("Loading Whisper model %s on %s...", model_id, device)

        model = AutoModelForSpeechSeq2Seq.from_pretrained(
            model_id,
            torch_dtype=torch_dtype,
            low_cpu_mem_usage=True,
            use_safetensors=True,
            token=os.environ.get("HUGGINGFACE_TOKEN"),
        )
        model.to(device)

        processor = AutoProcessor.from_pretrained(
            model_id,
            token=os.environ.get("HUGGINGFACE_TOKEN"),
        )

        self._pipe = pipeline(
            "automatic-speech-recognition",
            model=model,
            tokenizer=processor.tokenizer,
            feature_extractor=processor.feature_extractor,
            torch_dtype=torch_dtype,
            device=device,
            return_language=True,
        )

        logger.info("Whisper model loaded successfully.")

    def transcribe(
        self, audio_path: str, language_hint: str | None = None
    ) -> dict[str, str]:
        """Transcribe an audio file and return transcript + detected language.

        Args:
            audio_path: Path to a 16kHz mono WAV file.
            language_hint: Optional language code (ha/yo/ig/ff/en) to guide Whisper.

        Returns:
            {"transcript": "...", "detected_language": "ha"}
        """
        self._load_model()
        assert self._pipe is not None

        generate_kwargs: dict = {}
        if language_hint and language_hint in WHISPER_LANGUAGE_MAP:
            generate_kwargs["language"] = WHISPER_LANGUAGE_MAP[language_hint]

        result = self._pipe(
            audio_path,
            generate_kwargs=generate_kwargs,
            return_timestamps=False,
        )

        transcript: str = result["text"].strip()

        # Extract detected language from Whisper output
        detected = "en"
        if "chunks" in result and result["chunks"]:
            detected = result["chunks"][0].get("language", "en")
        elif language_hint:
            detected = language_hint

        # Reverse-map Whisper language names back to our codes
        reverse_map = {v: k for k, v in WHISPER_LANGUAGE_MAP.items()}
        if detected in reverse_map:
            detected = reverse_map[detected]

        return {
            "transcript": transcript,
            "detected_language": detected,
        }


# Singleton — lazy-loaded on first request
stt_service = STTService()
