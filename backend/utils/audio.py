import io
import tempfile
from pathlib import Path

from pydub import AudioSegment


def convert_to_wav(audio_bytes: bytes, source_format: str = "webm") -> str:
    """Convert audio bytes (webm/mp3/ogg/m4a) to 16kHz mono WAV.

    Returns the path to the temporary WAV file. Caller is responsible
    for cleanup.
    """
    # Normalize format name
    fmt = source_format.lower().lstrip(".")
    if fmt in ("audio/webm", "audio/ogg", "audio/mpeg", "audio/mp4", "audio/wav"):
        fmt = fmt.split("/")[-1]
    if fmt == "mpeg":
        fmt = "mp3"

    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format=fmt)

    # Convert to 16kHz mono (Whisper requirement)
    audio = audio.set_frame_rate(16000).set_channels(1)

    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    audio.export(tmp.name, format="wav")
    tmp.close()
    return tmp.name


def get_audio_duration(wav_path: str) -> float:
    """Get duration of a WAV file in seconds."""
    audio = AudioSegment.from_wav(wav_path)
    return audio.duration_seconds


def guess_format_from_filename(filename: str | None) -> str:
    """Best-effort format guess from filename extension."""
    if not filename:
        return "webm"
    ext = Path(filename).suffix.lower().lstrip(".")
    return ext if ext else "webm"


def guess_format_from_content_type(content_type: str | None) -> str:
    """Best-effort format guess from MIME content type."""
    if not content_type:
        return "webm"
    mapping = {
        "audio/webm": "webm",
        "audio/ogg": "ogg",
        "audio/mpeg": "mp3",
        "audio/mp3": "mp3",
        "audio/wav": "wav",
        "audio/x-wav": "wav",
        "audio/mp4": "mp4",
        "audio/m4a": "m4a",
    }
    return mapping.get(content_type.split(";")[0].strip(), "webm")
