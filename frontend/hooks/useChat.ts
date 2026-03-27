"use client";

import { useMutation } from "@tanstack/react-query";
import { useCallback } from "react";
import { toast } from "sonner";
import { AxiosError } from "axios";
import { sendVoiceMessage, sendTextMessage } from "@/lib/api";
import { useChatStore } from "@/stores/chatStore";
import type { Message, VoiceResponse } from "@/types";

function getErrorMessage(err: unknown): string {
  if (err instanceof AxiosError) {
    if (!err.response) return "Check your internet connection and try again.";
    const detail = err.response.data?.detail;
    if (typeof detail === "string") return detail;
    if (err.response.status >= 500) return "Server error. Please try again.";
  }
  return "Something went wrong. Please try again.";
}

function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

function base64ToBlobUrl(base64: string, mimeType = "audio/mpeg"): string {
  const bytes = atob(base64);
  const arr = new Uint8Array(bytes.length);
  for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
  const blob = new Blob([arr], { type: mimeType });
  return URL.createObjectURL(blob);
}

export function useChat() {
  const {
    messages,
    selectedLanguage,
    conversationContext,
    addMessage,
    setProcessing,
  } = useChatStore();

  const history = messages.map((m) => ({
    role: m.role,
    content: m.content,
  }));

  const handleResponse = useCallback(
    (response: VoiceResponse, userContent: string) => {
      // Add user message
      const userMsg: Message = {
        id: generateId(),
        role: "user",
        content: userContent,
        language: response.detected_language,
        timestamp: new Date(),
      };
      addMessage(userMsg);

      // Add assistant message
      const audioUrl = response.reply_audio_base64
        ? base64ToBlobUrl(response.reply_audio_base64)
        : undefined;

      const assistantMsg: Message = {
        id: generateId(),
        role: "assistant",
        content: response.reply_text,
        audioUrl,
        language: response.detected_language,
        englishTranslation: response.english_translation,
        timestamp: new Date(),
      };
      addMessage(assistantMsg);
    },
    [addMessage]
  );

  const voiceMutation = useMutation({
    mutationFn: (blob: Blob) =>
      sendVoiceMessage(blob, selectedLanguage, history, conversationContext),
    onMutate: () => setProcessing(true),
    onSuccess: (data) => handleResponse(data, data.transcript),
    onError: (err) => toast.error(getErrorMessage(err)),
    onSettled: () => setProcessing(false),
  });

  const textMutation = useMutation({
    mutationFn: (text: string) =>
      sendTextMessage(text, selectedLanguage, history, conversationContext),
    onMutate: () => setProcessing(true),
    onSuccess: (data, text) => handleResponse(data, text),
    onError: (err) => toast.error(getErrorMessage(err)),
    onSettled: () => setProcessing(false),
  });

  return {
    sendVoice: voiceMutation.mutate,
    sendText: textMutation.mutate,
    isLoading: voiceMutation.isPending || textMutation.isPending,
    error: voiceMutation.error || textMutation.error,
  };
}
