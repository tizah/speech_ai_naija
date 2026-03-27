export type LanguageCode = "ha" | "yo" | "ig" | "ff" | "en";

export type ConversationRole = "user" | "assistant";

export interface Message {
  id: string;
  role: ConversationRole;
  content: string;
  audioUrl?: string;
  language: LanguageCode;
  englishTranslation?: string;
  timestamp: Date;
}

export interface VoiceResponse {
  transcript: string;
  detected_language: LanguageCode;
  reply_text: string;
  reply_audio_base64: string;
  english_translation?: string;
  processing_time_ms: number;
}

export interface ChatRequest {
  message: string;
  language: LanguageCode;
  conversation_history: { role: ConversationRole; content: string }[];
  context?: string;
}

export interface ChatResponse {
  reply: string;
  language: LanguageCode;
  english_translation?: string;
}

export interface LanguageInfo {
  code: LanguageCode;
  name: string;
  nativeName: string;
  flag: string;
  region: string;
}
