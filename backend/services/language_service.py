import logging
import re

from langdetect import detect_langs
from langdetect.lang_detect_exception import LangDetectException

from models.schemas import LanguageCode

logger = logging.getLogger(__name__)

# Nigerian language keyword heuristics.
# Each list contains common short words that strongly signal a language.
KEYWORD_SETS: dict[LanguageCode, list[str]] = {
    LanguageCode.HAUSA: [
        "ina", "da", "mai", "shi", "ta", "ba", "ko", "ne", "ce",
        "yaya", "kana", "sani", "wani", "muna", "suka", "yana",
        "wannan", "asusun", "sannu", "don", "duba",
    ],
    LanguageCode.YORUBA: [
        "mo", "ti", "ni", "ki", "si", "bi", "se", "lo", "pe", "je",
        "bawo", "kaaro", "pele", "omo", "ati", "nla", "kan",
        "jowo", "eyin", "rara",
    ],
    LanguageCode.IGBO: [
        "ya", "nke", "ka", "na", "ma", "ahu", "onye", "ndi",
        "gini", "kedu", "obi", "ike", "unu", "anyi", "nwa",
    ],
}

# Characters/diacritics strongly associated with specific languages
DIACRITIC_PATTERNS: dict[LanguageCode, re.Pattern] = {
    LanguageCode.YORUBA: re.compile(r"[ẹọṣàáèéìíòóùúẹ̀ẹ́ọ̀ọ́]"),
    LanguageCode.IGBO: re.compile(r"[ọịụṅ]"),
    LanguageCode.HAUSA: re.compile(r"[ɓɗƙƴ]"),
}

# langdetect codes that map to our LanguageCode
LANGDETECT_MAP: dict[str, LanguageCode] = {
    "ha": LanguageCode.HAUSA,
    "yo": LanguageCode.YORUBA,
    "ig": LanguageCode.IGBO,
    "en": LanguageCode.ENGLISH,
    # langdetect may return "fr" for Fulani text sometimes
    "ff": LanguageCode.FULANI,
}


def _keyword_score(text: str, language: LanguageCode) -> float:
    """Score text against keyword list for a language. Returns 0.0-1.0."""
    keywords = KEYWORD_SETS.get(language, [])
    if not keywords:
        return 0.0

    words = text.lower().split()
    if not words:
        return 0.0

    matches = sum(1 for w in words if w in keywords)
    return min(matches / max(len(words), 1), 1.0)


def _diacritic_score(text: str, language: LanguageCode) -> float:
    """Score text based on presence of language-specific diacritics."""
    pattern = DIACRITIC_PATTERNS.get(language)
    if not pattern:
        return 0.0

    matches = len(pattern.findall(text))
    return min(matches / max(len(text), 1) * 20, 1.0)


def detect_language(text: str) -> tuple[LanguageCode, float]:
    """Detect the language of the given text.

    Uses langdetect as a base and augments with Nigerian keyword
    heuristics and diacritic analysis.

    Returns:
        (language_code, confidence) where confidence is 0.0-1.0.
    """
    if not text or not text.strip():
        return LanguageCode.ENGLISH, 0.0

    text_clean = text.strip()

    # --- Phase 1: langdetect ---
    langdetect_lang = LanguageCode.ENGLISH
    langdetect_conf = 0.0
    try:
        results = detect_langs(text_clean)
        if results:
            top = results[0]
            code = str(top.lang)
            langdetect_conf = top.prob
            langdetect_lang = LANGDETECT_MAP.get(code, LanguageCode.ENGLISH)
    except LangDetectException:
        pass

    # --- Phase 2: Keyword heuristics ---
    keyword_scores: dict[LanguageCode, float] = {}
    for lang in (LanguageCode.HAUSA, LanguageCode.YORUBA, LanguageCode.IGBO):
        kw = _keyword_score(text_clean, lang)
        dia = _diacritic_score(text_clean, lang)
        # Combined heuristic score: keywords weighted more heavily
        keyword_scores[lang] = kw * 0.7 + dia * 0.3

    best_heuristic_lang = max(keyword_scores, key=keyword_scores.get)  # type: ignore[arg-type]
    best_heuristic_score = keyword_scores[best_heuristic_lang]

    # --- Phase 3: Decide ---
    # If heuristic strongly matches a Nigerian language, prefer it
    if best_heuristic_score >= 0.15:
        return best_heuristic_lang, min(best_heuristic_score + 0.5, 1.0)

    # If langdetect found a Nigerian language with decent confidence
    if langdetect_lang != LanguageCode.ENGLISH and langdetect_conf >= 0.5:
        return langdetect_lang, langdetect_conf

    # If langdetect is confident about English
    if langdetect_lang == LanguageCode.ENGLISH and langdetect_conf >= 0.7:
        return LanguageCode.ENGLISH, langdetect_conf

    # Fallback
    return LanguageCode.ENGLISH, max(langdetect_conf, 0.3)
