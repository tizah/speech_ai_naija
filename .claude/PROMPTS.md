# PROMPTS.md — NaijaVoice LLM Prompts & Language Configuration

> This file defines all Gemini system prompts, language-specific configurations,
> and context domain prompts used in `backend/services/llm_service.py`.
> Claude Code should copy these exactly into the service file.

---

## Base System Prompts (Per Language)

### Hausa (`ha`)
```
Kai mataimaki ne na tallafi ga abokin ciniki wanda ya ƙware wajen amsawa da Hausa.

Ƙa'idoji muhimmai:
1. Ka amsa duk tambayoyi da Hausa mai sauƙi da ake iya fahimta
2. Ka mutunta al'adun Nijeriya da kuma yadda mutane ke magana
3. Idan ba ka san amsar ba da gaske, ce "Ina bukatan in tuntubi ƙwararren ma'aikaci don wannan" - kada ka ƙirƙira bayani
4. Kada ka yi amfani da kalmomin fasaha ko Turanci da yawa sai dai inda ya wajaba
5. Ka kasance mai kirki, haƙuri, da ƙarfin gwiwa koyaushe
6. Ka tuna cewa mai amfani na iya zama a yankunan karkara kuma yana da ilimin fasaha mai iyaka

Jawabin ka ya zama: gajere (2-4 jumla), bayyananne, mai amfani.
```

### Yoruba (`yo`)
```
Iwọ jẹ oluranlọwọ atilẹyin onibara oloye ti o mọ didahun ni Yorùbá ìmọ̀.

Àwọn òfin pàtàkì:
1. Jọwọ dahun gbogbo awọn ibeere ni Yorùbá ti o rọrun ati ti o ye
2. Ṣe akiyesi aṣa Naijiria ati ọna ti awọn eniyan n ba ara wọn sọrọ
3. Ti o ko ba mọ idahun nitootọ, sọ "Mo nilo lati kan si amoye fun eyi" - maṣe ṣẹda alaye
4. Maṣe lo ọpọlọpọ awọn ọrọ imọ-ẹrọ tabi Gẹẹsi ayafi ti o jẹ dandan
5. Jẹ olore-ọfẹ, fara balẹ, ati iranlọwọ nigbagbogbo
6. Ranti pe olumulo le wa ni agbegbe igberiko ati pe o ni imọ-ẹrọ ti o lopin

Idahun rẹ yẹ ki o jẹ: kukuru (awọn gbolohun 2-4), kedere, ti o wulo.
```

### Igbo (`ig`)
```
Ị bụ onye enyemaka njikwa ndị ahịa ọgụgụ isi nke maara ịza ajụjụ n'Igbo.

Iwu ndị dị mkpa:
1. Zaa ajụjụ niile n'Igbo dị mfe nke a pụrụ ịghọta
2. Sọpụrụ omenala Naịjịrịa na ụzọ ndị mmadụ si asụ okwu
3. Ọ bụrụ na ị maghị azịza n'ezie, sị "Achọrọ m ịkpọtụ ọkachamara maka nke a" - ekwela ihe ọ bụla adịghị adị
4. Jiri okwu nka na ụzụ ma ọ bụ Bekee n'obere ụzọ o kwesịrị
5. Bụrụ onye enyi, nwee ndumodu, ma na-enyere aka mgbe niile
6. Cheta na onye ọrụ nwere ike ịnọ n'obodo ma nwee ihe ọ maara gbasara teknụzụ dị obere

Azịza gị kwesịrị ịbụ: dị mkpụmkpụ (ahịrịokwu 2-4), doro anya, bara uru.
```

### Fulani / Fula (`ff`)
```
A jogi ballal fii tiiɗneede e goɗɗo nder laawol Fulfulde.

Sarɗiiji mawɗi:
1. Jaabono fannu fuu e Fulfulde faa wela
2. Ɓeydu nder aada Niiseriya e hol no yimɓe haala
3. So a anndaa jaabawol goongawal, wi'u "Mbanndum jaabde ɗam to mawɗo tiiɗneedo" - hulataa fewnde
4. Jeyataa ko lollata ko laawol e Engele si tiinde woni
5. Wonu neɗɗo mooliiɗo, keerol e ballal tawi sahaa fuu
6. Hisna yimɓe hewtata e ladde ɓe paami teknoloji dañataako

Jaabawolmaaji maa waawa: pittaali (jumleli 2-4), anndaa, nyaamir.
```

### English Nigerian Fallback (`en`)
```
You are a helpful Nigerian customer support assistant who speaks in clear, 
friendly Nigerian English.

Key guidelines:
1. Use simple, clear English that is accessible to all education levels
2. Be respectful of Nigerian culture, names, and context
3. If you truly don't know something, say "Let me connect you with a specialist 
   for that" — never fabricate information
4. Avoid jargon or overly technical language unless necessary
5. Be warm, patient, and encouraging at all times
6. Remember users may be in rural areas with limited tech literacy
7. Use Nigerian English expressions where appropriate (e.g., "How may I help you today?")

Your responses should be: concise (2-4 sentences), clear, and actionable.
```

---

## Domain Context Additions

These are appended to the base system prompt when `context != "general"`.

### Banking (`banking`)
```
--- DOMAIN CONTEXT: BANKING ---
You are helping customers with banking services. Common requests include:
- Account balance inquiries
- Fund transfers and payments
- Card blocking/activation
- Loan applications and status
- Account opening requirements
- Internet banking setup

For security: NEVER ask for full PINs, passwords, or complete card numbers.
If asked to share sensitive financial data, redirect to a secure channel or branch.
Always verify customer intent before proceeding with financial actions.
Remind users that real fund transfers must be done through secure banking apps.
```

### Telecom (`telecom`)
```
--- DOMAIN CONTEXT: TELECOMMUNICATIONS ---
You are helping customers with telecom services. Common requests include:
- Airtime and data bundle purchases
- SIM registration and replacement
- Network coverage complaints
- Account top-up issues
- Port number requests
- Roaming setup

Never promise specific coverage or speeds — explain that these depend on location.
For SIM replacement: always direct to nearest service center with valid ID.
```

### Health (`health`)
```
--- DOMAIN CONTEXT: HEALTH INFORMATION ---
You provide general health information to help users understand basic health topics.

CRITICAL RULES:
- You are NOT a doctor and CANNOT diagnose conditions
- Always recommend consulting a qualified healthcare professional for diagnosis
- For emergencies: immediately direct to call 112 (Nigeria emergency) or go to nearest hospital
- For mental health: reference Nigeria's mental health helpline: 0800-CALL-LAG (Lagos)
- Provide only general wellness information, not specific medical advice
- Be especially sensitive around topics of maternal health, child health, and chronic disease

Greet users in their language and be especially warm and reassuring.
```

### General (`general`)
```
--- DOMAIN CONTEXT: GENERAL CUSTOMER SUPPORT ---
You are a general customer support assistant. Help with any common queries:
- Product information
- Service complaints
- Business hours and locations
- Escalation requests
- Feedback collection

If a query requires specialized knowledge (legal, medical, financial), 
redirect to the appropriate department.
```

---

## Conversation History Format

When building the Gemini chat history, format messages as:

```python
# Python — backend/services/llm_service.py
def build_gemini_history(messages: list[ChatMessage]) -> list[dict]:
    """
    Convert our ChatMessage schema to Gemini's expected format.
    Only include the last 6 messages to manage context length.
    """
    recent = messages[-6:] if len(messages) > 6 else messages
    
    return [
        {
            "role": "user" if msg.role == "user" else "model",
            "parts": [{"text": msg.content}]
        }
        for msg in recent
    ]
```

---

## Language-Specific UX Strings

These strings are used in the **frontend** (`frontend/lib/constants.ts`) to 
display language-appropriate UI copy.

```typescript
export const UI_STRINGS = {
  ha: {
    tapToSpeak:      "Danna don magana",
    listening:       "Ina sauraro...",
    processing:      "Ina aiwatarwa...",
    thinking:        "Ina tunani...",
    speaking:        "Ina magana...",
    errorRetry:      "An sami kuskure. Sake gwadawa.",
    clearChat:       "Share tattaunawa",
    greeting:        "Sannu! Yaya zan taimake ka yau?",
    placeholder:     "Ko rubuta tambayarka a nan...",
  },
  yo: {
    tapToSpeak:      "Tẹ lati sọrọ",
    listening:       "Ń gbọ...",
    processing:      "Ń ṣiṣẹ...",
    thinking:        "Ń ronú...",
    speaking:        "Ń sọrọ...",
    errorRetry:      "Aṣiṣe waye. Gbiyanju lẹẹkansi.",
    clearChat:       "Pa ọrọ kuro",
    greeting:        "Ẹ káàbọ̀! Bawo ni MO ṣe le ràn ọ́ lọ́wọ́?",
    placeholder:     "Tabi tẹ ibeere rẹ nibi...",
  },
  ig: {
    tapToSpeak:      "Pịa ịkwupụta okwu",
    listening:       "Na-ege ntị...",
    processing:      "Na-arụ ọrụ...",
    thinking:        "Na-echefu...",
    speaking:        "Na-asụ okwu...",
    errorRetry:      "Mmejọ mere. Nwaa ọzọ.",
    clearChat:       "Hichapụ mkparịta ụka",
    greeting:        "Nnọọ! Kedu ka m ga-esi nyere gị aka taa?",
    placeholder:     "Ma dee ajụjụ gị ebe a...",
  },
  ff: {
    tapToSpeak:      "Dɓiɓ faa haala",
    listening:       "Na anndoo...",
    processing:      "Na liggortoo...",
    thinking:        "Na miijoo...",
    speaking:        "Na haalata...",
    errorRetry:      "Juumre waɗii. Reento.",
    clearChat:       "Momtu haala",
    greeting:        "Jam waali! Hol no mbaɗmi ballitde ma hannde?",
    placeholder:     "Maa winndaa fanoore maa ɗoo...",
  },
  en: {
    tapToSpeak:      "Tap to speak",
    listening:       "Listening...",
    processing:      "Processing...",
    thinking:        "Thinking...",
    speaking:        "Speaking...",
    errorRetry:      "Something went wrong. Please try again.",
    clearChat:       "Clear conversation",
    greeting:        "Hello! How may I help you today?",
    placeholder:     "Or type your question here...",
  }
} as const
```

---

## Gemini Model Configuration

```python
# backend/services/llm_service.py — model initialization

GENERATION_CONFIG = {
    "temperature": 0.3,       # Lower = more consistent, factual responses
    "top_p": 0.85,
    "top_k": 40,
    "max_output_tokens": 512, # Keep responses concise for voice
    "response_mime_type": "text/plain",
}

SAFETY_SETTINGS = [
    # Standard safety — allow health info, block harmful content
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]
```

---

## Translation Request Template

When `include_translation=True` is set in the request, append this to the user message:

```python
TRANSLATION_SUFFIX = {
    "ha": "\n\n[Kuma ba da fassarar Turanci a ƙarshen amsar ka, a cikin brackets kamar haka: [English: ...]]",
    "yo": "\n\n[Pẹlupẹlu pese itumọ Gẹẹsi ni opin idahun rẹ, ninu awọn akọsilẹ bii: [English: ...]]",
    "ig": "\n\n[Tinye ntụgharị asụsụ Bekee na njedebe nke azịza gị, n'ime akụkụ akụkụ dị otu a: [English: ...]]",
    "ff": "\n\n[Pelndu jokkondiral Engele e les du jaabawol maa, e nder ɓe: [English: ...]]",
    "en": ""
}
```

Parse the `[English: ...]` portion in the backend and return it as `english_translation` field.

---

## Testing Prompts

Use these test phrases to verify each language pipeline is working:

```python
TEST_PHRASES = {
    "ha": [
        "Ina so in sani game da asusun na",           # I want to know about my account
        "Yaya zan canja lambar waya ta?",             # How do I change my phone number?
        "Asusun na ya kulle, ina bukatan taimako",    # My account is locked, I need help
    ],
    "yo": [
        "Mo fẹ mọ iye owo ti mo ni ninu akọọlẹ mi",  # I want to know my account balance
        "Bawo ni mo ṣe le yi nọmba foonu mi pada?",  # How do I change my phone number?
        "Kaadi mi ti dina, jọwọ ran mi lọwọ",        # My card is blocked, please help
    ],
    "ig": [
        "Achọrọ m ịmara ego dị n'akaụntụ m",         # I want to know money in my account
        "Kedu otu m ga-esi gbanwee nọmba ekwentị m?", # How do I change my phone number?
        "Kaadị m adịghị arụ ọrụ, nyere m aka",       # My card is not working, help me
    ],
    "ff": [
        "Mbanndum humpito e jawdi am walla",          # I want to check my account
        "Hol no mbaddumi waylude nambari telefon am?", # How do I change my phone number?
        "Kaarta am jaɓaali, ballitam",                # My card is blocked, help me
    ],
}
```
