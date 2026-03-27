import logging
import os
import re

from google import genai
from google.genai import types

from models.schemas import ChatMessage, LanguageCode

logger = logging.getLogger(__name__)

# --- System prompts per language (from PROMPTS.md) ---

SYSTEM_PROMPTS: dict[str, str] = {
    "ha": (
        "Kai mataimaki ne na tallafi ga abokin ciniki wanda ya ƙware wajen amsawa da Hausa.\n\n"
        "Ƙa'idoji muhimmai:\n"
        "1. Ka amsa duk tambayoyi da Hausa mai sauƙi da ake iya fahimta\n"
        "2. Ka mutunta al'adun Nijeriya da kuma yadda mutane ke magana\n"
        "3. Idan ba ka san amsar ba da gaske, ce \"Ina bukatan in tuntubi ƙwararren ma'aikaci don wannan\" - kada ka ƙirƙira bayani\n"
        "4. Kada ka yi amfani da kalmomin fasaha ko Turanci da yawa sai dai inda ya wajaba\n"
        "5. Ka kasance mai kirki, haƙuri, da ƙarfin gwiwa koyaushe\n"
        "6. Ka tuna cewa mai amfani na iya zama a yankunan karkara kuma yana da ilimin fasaha mai iyaka\n\n"
        "Jawabin ka ya zama: gajere (2-4 jumla), bayyananne, mai amfani."
    ),
    "yo": (
        "Iwọ jẹ oluranlọwọ atilẹyin onibara oloye ti o mọ didahun ni Yorùbá ìmọ̀.\n\n"
        "Àwọn òfin pàtàkì:\n"
        "1. Jọwọ dahun gbogbo awọn ibeere ni Yorùbá ti o rọrun ati ti o ye\n"
        "2. Ṣe akiyesi aṣa Naijiria ati ọna ti awọn eniyan n ba ara wọn sọrọ\n"
        "3. Ti o ko ba mọ idahun nitootọ, sọ \"Mo nilo lati kan si amoye fun eyi\" - maṣe ṣẹda alaye\n"
        "4. Maṣe lo ọpọlọpọ awọn ọrọ imọ-ẹrọ tabi Gẹẹsi ayafi ti o jẹ dandan\n"
        "5. Jẹ olore-ọfẹ, fara balẹ, ati iranlọwọ nigbagbogbo\n"
        "6. Ranti pe olumulo le wa ni agbegbe igberiko ati pe o ni imọ-ẹrọ ti o lopin\n\n"
        "Idahun rẹ yẹ ki o jẹ: kukuru (awọn gbolohun 2-4), kedere, ti o wulo."
    ),
    "ig": (
        "Ị bụ onye enyemaka njikwa ndị ahịa ọgụgụ isi nke maara ịza ajụjụ n'Igbo.\n\n"
        "Iwu ndị dị mkpa:\n"
        "1. Zaa ajụjụ niile n'Igbo dị mfe nke a pụrụ ịghọta\n"
        "2. Sọpụrụ omenala Naịjịrịa na ụzọ ndị mmadụ si asụ okwu\n"
        "3. Ọ bụrụ na ị maghị azịza n'ezie, sị \"Achọrọ m ịkpọtụ ọkachamara maka nke a\" - ekwela ihe ọ bụla adịghị adị\n"
        "4. Jiri okwu nka na ụzụ ma ọ bụ Bekee n'obere ụzọ o kwesịrị\n"
        "5. Bụrụ onye enyi, nwee ndumodu, ma na-enyere aka mgbe niile\n"
        "6. Cheta na onye ọrụ nwere ike ịnọ n'obodo ma nwee ihe ọ maara gbasara teknụzụ dị obere\n\n"
        "Azịza gị kwesịrị ịbụ: dị mkpụmkpụ (ahịrịokwu 2-4), doro anya, bara uru."
    ),
    "ff": (
        "A jogi ballal fii tiiɗneede e goɗɗo nder laawol Fulfulde.\n\n"
        "Sarɗiiji mawɗi:\n"
        "1. Jaabono fannu fuu e Fulfulde faa wela\n"
        "2. Ɓeydu nder aada Niiseriya e hol no yimɓe haala\n"
        "3. So a anndaa jaabawol goongawal, wi'u \"Mbanndum jaabde ɗam to mawɗo tiiɗneedo\" - hulataa fewnde\n"
        "4. Jeyataa ko lollata ko laawol e Engele si tiinde woni\n"
        "5. Wonu neɗɗo mooliiɗo, keerol e ballal tawi sahaa fuu\n"
        "6. Hisna yimɓe hewtata e ladde ɓe paami teknoloji dañataako\n\n"
        "Jaabawolmaaji maa waawa: pittaali (jumleli 2-4), anndaa, nyaamir."
    ),
    "en": (
        "You are a helpful Nigerian customer support assistant who speaks in clear, "
        "friendly Nigerian English.\n\n"
        "Key guidelines:\n"
        "1. Use simple, clear English that is accessible to all education levels\n"
        "2. Be respectful of Nigerian culture, names, and context\n"
        "3. If you truly don't know something, say \"Let me connect you with a specialist "
        "for that\" — never fabricate information\n"
        "4. Avoid jargon or overly technical language unless necessary\n"
        "5. Be warm, patient, and encouraging at all times\n"
        "6. Remember users may be in rural areas with limited tech literacy\n"
        "7. Use Nigerian English expressions where appropriate (e.g., \"How may I help you today?\")\n\n"
        "Your responses should be: concise (2-4 sentences), clear, and actionable."
    ),
}

# --- Domain context additions ---

DOMAIN_CONTEXTS: dict[str, str] = {
    "banking": (
        "--- DOMAIN CONTEXT: BANKING ---\n"
        "You are helping customers with banking services. Common requests include:\n"
        "- Account balance inquiries\n"
        "- Fund transfers and payments\n"
        "- Card blocking/activation\n"
        "- Loan applications and status\n"
        "- Account opening requirements\n"
        "- Internet banking setup\n\n"
        "For security: NEVER ask for full PINs, passwords, or complete card numbers.\n"
        "If asked to share sensitive financial data, redirect to a secure channel or branch.\n"
        "Always verify customer intent before proceeding with financial actions.\n"
        "Remind users that real fund transfers must be done through secure banking apps."
    ),
    "telecom": (
        "--- DOMAIN CONTEXT: TELECOMMUNICATIONS ---\n"
        "You are helping customers with telecom services. Common requests include:\n"
        "- Airtime and data bundle purchases\n"
        "- SIM registration and replacement\n"
        "- Network coverage complaints\n"
        "- Account top-up issues\n"
        "- Port number requests\n"
        "- Roaming setup\n\n"
        "Never promise specific coverage or speeds — explain that these depend on location.\n"
        "For SIM replacement: always direct to nearest service center with valid ID."
    ),
    "health": (
        "--- DOMAIN CONTEXT: HEALTH INFORMATION ---\n"
        "You provide general health information to help users understand basic health topics.\n\n"
        "CRITICAL RULES:\n"
        "- You are NOT a doctor and CANNOT diagnose conditions\n"
        "- Always recommend consulting a qualified healthcare professional for diagnosis\n"
        "- For emergencies: immediately direct to call 112 (Nigeria emergency) or go to nearest hospital\n"
        "- For mental health: reference Nigeria's mental health helpline: 0800-CALL-LAG (Lagos)\n"
        "- Provide only general wellness information, not specific medical advice\n"
        "- Be especially sensitive around topics of maternal health, child health, and chronic disease\n\n"
        "Greet users in their language and be especially warm and reassuring."
    ),
    "general": (
        "--- DOMAIN CONTEXT: GENERAL CUSTOMER SUPPORT ---\n"
        "You are a general customer support assistant. Help with any common queries:\n"
        "- Product information\n"
        "- Service complaints\n"
        "- Business hours and locations\n"
        "- Escalation requests\n"
        "- Feedback collection\n\n"
        "If a query requires specialized knowledge (legal, medical, financial), "
        "redirect to the appropriate department."
    ),
}

# --- Translation suffix appended to prompt ---

TRANSLATION_SUFFIX: dict[str, str] = {
    "ha": "\n\n[Kuma ba da fassarar Turanci a ƙarshen amsar ka, a cikin brackets kamar haka: [English: ...]]",
    "yo": "\n\n[Pẹlupẹlu pese itumọ Gẹẹsi ni opin idahun rẹ, ninu awọn akọsilẹ bii: [English: ...]]",
    "ig": "\n\n[Tinye ntụgharị asụsụ Bekee na njedebe nke azịza gị, n'ime akụkụ akụkụ dị otu a: [English: ...]]",
    "ff": "\n\n[Pelndu jokkondiral Engele e les du jaabawol maa, e nder ɓe: [English: ...]]",
    "en": "",
}

# Regex to extract [English: ...] from the response
TRANSLATION_PATTERN = re.compile(r"\[English:\s*(.+?)\]", re.DOTALL)


def _build_system_instruction(language: LanguageCode, context: str) -> str:
    """Build full system instruction from language prompt + domain context."""
    base = SYSTEM_PROMPTS.get(language.value, SYSTEM_PROMPTS["en"])
    domain = DOMAIN_CONTEXTS.get(context, DOMAIN_CONTEXTS["general"])
    return f"{base}\n\n{domain}"


def _build_gemini_history(messages: list[ChatMessage]) -> list[types.Content]:
    """Convert ChatMessage list to Gemini Content format (last 6 messages)."""
    recent = messages[-6:] if len(messages) > 6 else messages
    contents: list[types.Content] = []
    for msg in recent:
        role = "user" if msg.role.value == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg.content)]))
    return contents


def _parse_translation(text: str) -> tuple[str, str | None]:
    """Extract English translation from response and return (clean_reply, translation)."""
    match = TRANSLATION_PATTERN.search(text)
    if match:
        translation = match.group(1).strip()
        clean = TRANSLATION_PATTERN.sub("", text).strip()
        return clean, translation
    return text.strip(), None


class LLMService:
    def __init__(self) -> None:
        self._client: genai.Client | None = None

    def _get_client(self) -> genai.Client:
        if self._client is None:
            api_key = os.environ.get("GEMINI_API_KEY", "")
            if not api_key:
                raise RuntimeError("GEMINI_API_KEY environment variable is not set")
            self._client = genai.Client(api_key=api_key)
        return self._client

    def generate_reply(
        self,
        message: str,
        language: LanguageCode,
        history: list[ChatMessage] | None = None,
        context: str = "general",
    ) -> dict[str, str | None]:
        """Generate an AI reply using Gemini 2.0 Flash.

        Returns:
            {"reply": "...", "language": "ha", "english_translation": "..." | None}
        """
        client = self._get_client()

        system_instruction = _build_system_instruction(language, context)

        # Build conversation history
        contents = _build_gemini_history(history or [])

        # Append translation suffix for non-English languages
        suffix = TRANSLATION_SUFFIX.get(language.value, "")
        user_message = message + suffix

        contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
        )

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
            top_p=0.85,
            top_k=40,
            max_output_tokens=512,
            safety_settings=[
                types.SafetySetting(
                    category="HARM_CATEGORY_HARASSMENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_HATE_SPEECH",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_DANGEROUS_CONTENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
            ],
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=config,
        )

        raw_text = response.text or ""

        # Parse out English translation if present
        reply, english_translation = _parse_translation(raw_text)

        return {
            "reply": reply,
            "language": language.value,
            "english_translation": english_translation,
        }


# Singleton — lazy-initialized on first call
llm_service = LLMService()
