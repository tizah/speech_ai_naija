import axios from "axios";
import type {
  ChatRequest,
  ChatResponse,
  LanguageCode,
  VoiceResponse,
  ConversationRole,
} from "@/types";
import { API_BASE_URL } from "./constants";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120_000, // 2 min — Whisper can be slow first load
});

export async function sendVoiceMessage(
  audioBlob: Blob,
  language: LanguageCode,
  history: { role: ConversationRole; content: string }[],
  context: string = "general"
): Promise<VoiceResponse> {
  const form = new FormData();
  form.append("audio_file", audioBlob, "recording.webm");
  form.append("language_hint", language);
  form.append("conversation_history", JSON.stringify(history));
  form.append("context", context);

  const { data } = await client.post<VoiceResponse>("/api/voice", form);
  return data;
}

export async function sendTextMessage(
  text: string,
  language: LanguageCode,
  history: { role: ConversationRole; content: string }[],
  context: string = "general"
): Promise<VoiceResponse> {
  const body = { text, language, conversation_history: history, context };
  const { data } = await client.post<VoiceResponse>("/api/voice/text", body);
  return data;
}

export async function sendChatMessage(
  request: ChatRequest
): Promise<ChatResponse> {
  const { data } = await client.post<ChatResponse>("/api/chat", request);
  return data;
}

export async function getSupportedLanguages() {
  const { data } = await client.get("/api/languages");
  return data;
}
