"use client";

import Link from "next/link";
import { Mic, Trash2, Send } from "lucide-react";
import { useState } from "react";

import LanguageSelector from "@/components/LanguageSelector";
import VoiceRecorder from "@/components/VoiceRecorder";
import ConversationThread from "@/components/ConversationThread";
import ContextSelector from "@/components/ContextSelector";
import { useChatStore } from "@/stores/chatStore";
import { useChat } from "@/hooks/useChat";

export default function ChatPage() {
  const {
    messages,
    selectedLanguage,
    isProcessing,
    conversationContext,
    autoPlayAudio,
    setLanguage,
    setContext,
    clearConversation,
  } = useChatStore();

  const { sendVoice, sendText, isLoading } = useChat();
  const [textInput, setTextInput] = useState("");

  const handleTextSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = textInput.trim();
    if (!trimmed || isLoading) return;
    sendText(trimmed);
    setTextInput("");
  };

  return (
    <div className="mx-auto flex h-screen w-full max-w-3xl flex-col">
      {/* Header */}
      <header className="flex flex-wrap items-center gap-3 border-b px-4 py-3">
        <Link href="/" className="mr-auto flex items-center gap-1.5">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-brand-green">
            <Mic className="h-3.5 w-3.5 text-white" />
          </div>
          <span className="text-lg font-bold">NaijaVoice</span>
        </Link>

        <ContextSelector value={conversationContext} onChange={setContext} />

        {messages.length > 0 && (
          <button
            onClick={clearConversation}
            className="rounded-md p-1.5 text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition-colors"
            aria-label="Clear conversation"
            title="Clear conversation"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        )}
      </header>

      {/* Language selector bar */}
      <div className="flex items-center justify-center border-b px-4 py-2">
        <LanguageSelector value={selectedLanguage} onChange={setLanguage} />
      </div>

      {/* Conversation summary */}
      {messages.length > 0 && (
        <div className="px-4 py-1.5 text-center text-xs text-muted-foreground">
          {messages.length} message{messages.length !== 1 ? "s" : ""} &middot;{" "}
          {selectedLanguage.toUpperCase()} &middot;{" "}
          {conversationContext.charAt(0).toUpperCase() +
            conversationContext.slice(1)}
        </div>
      )}

      {/* Messages */}
      <ConversationThread
        messages={messages}
        isProcessing={isProcessing}
        autoPlayAudio={autoPlayAudio}
      />

      {/* Input area */}
      <div className="border-t px-4 py-4">
        {/* Text input fallback */}
        <form
          onSubmit={handleTextSubmit}
          className="mb-3 flex items-center gap-2"
        >
          <input
            type="text"
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Or type a message..."
            disabled={isLoading}
            className="flex-1 rounded-full border bg-secondary px-4 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={!textInput.trim() || isLoading}
            className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-primary-foreground disabled:opacity-50 transition-colors hover:bg-primary/90"
            aria-label="Send text message"
          >
            <Send className="h-4 w-4" />
          </button>
        </form>

        {/* Voice recorder */}
        <VoiceRecorder
          language={selectedLanguage}
          onRecordingComplete={sendVoice}
          disabled={isLoading}
        />
      </div>
    </div>
  );
}
