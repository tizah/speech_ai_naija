from models.schemas import LanguageCode
from services.language_service import detect_language


def test_detect_hausa():
    text = "Ina so in sani game da asusun na"
    lang, conf = detect_language(text)
    assert lang == LanguageCode.HAUSA
    assert conf >= 0.5


def test_detect_yoruba():
    text = "E kaaro, bawo ni omo mi?"
    lang, conf = detect_language(text)
    assert lang == LanguageCode.YORUBA
    assert conf >= 0.5


def test_detect_igbo_diacritics():
    text = "Kedu ka ị mere? Ọ dị mma"
    lang, conf = detect_language(text)
    assert lang == LanguageCode.IGBO
    assert conf >= 0.5


def test_detect_english_fallback():
    text = "Hello, how are you doing today?"
    lang, _ = detect_language(text)
    assert lang == LanguageCode.ENGLISH


def test_empty_text():
    lang, conf = detect_language("")
    assert lang == LanguageCode.ENGLISH
    assert conf == 0.0
