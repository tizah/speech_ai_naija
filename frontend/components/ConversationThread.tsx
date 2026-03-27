"use client";

import { useEffect, useRef } from "react";
import { MessageCircle } from "lucide-react";
import type { Message } from "@/types";
import MessageBubble from "./MessageBubble";
import AudioPlayer from "./AudioPlayer";
import LoadingBubble from "./LoadingBubble";

interface ConversationThreadProps {
  messages: Message[];
  isProcessing: boolean;
  autoPlayAudio: boolean;
}

export default function ConversationThread({
  messages,
  isProcessing,
  autoPlayAudio,
}: ConversationThreadProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change or processing starts
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, isProcessing]);

  if (messages.length === 0 && !isProcessing) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 px-4 text-center">
        <MessageCircle className="h-12 w-12 text-muted-foreground/40" />
        <p className="text-muted-foreground">
          Start a conversation &mdash; tap the mic below
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-1 flex-col gap-3 overflow-y-auto px-4 py-4">
      {messages.map((msg, idx) => (
        <MessageBubble
          key={msg.id}
          message={msg}
          audioPlayer={
            msg.role === "assistant" && msg.audioUrl ? (
              <AudioPlayer
                src={msg.audioUrl}
                autoPlay={autoPlayAudio && idx === messages.length - 1}
              />
            ) : undefined
          }
        />
      ))}

      {isProcessing && <LoadingBubble />}

      <div ref={bottomRef} />
    </div>
  );
}
