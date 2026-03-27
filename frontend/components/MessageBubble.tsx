"use client";

import { useState } from "react";
import { ChevronDown, ChevronUp } from "lucide-react";
import type { Message } from "@/types";
import { LANGUAGES } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface MessageBubbleProps {
  message: Message;
  audioPlayer?: React.ReactNode;
}

function formatTimestamp(date: Date): string {
  const d = date instanceof Date ? date : new Date(date);
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function MessageBubble({
  message,
  audioPlayer,
}: MessageBubbleProps) {
  const [showTranslation, setShowTranslation] = useState(false);
  const isUser = message.role === "user";
  const lang = LANGUAGES[message.language];

  return (
    <div
      className={cn("flex w-full", isUser ? "justify-end" : "justify-start")}
    >
      <div
        className={cn(
          "max-w-[85%] rounded-2xl px-4 py-3 sm:max-w-[70%]",
          isUser
            ? "rounded-br-md bg-primary text-primary-foreground"
            : "rounded-bl-md bg-card border text-card-foreground"
        )}
      >
        <p className="whitespace-pre-wrap text-sm leading-relaxed">
          {message.content}
        </p>

        {/* Audio player slot for assistant messages */}
        {!isUser && audioPlayer && <div className="mt-2">{audioPlayer}</div>}

        {/* Translation toggle for assistant messages */}
        {!isUser && message.englishTranslation && (
          <div className="mt-2">
            <button
              onClick={() => setShowTranslation((v) => !v)}
              className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              {showTranslation ? (
                <ChevronUp className="h-3 w-3" />
              ) : (
                <ChevronDown className="h-3 w-3" />
              )}
              {showTranslation ? "Hide translation" : "Show English translation"}
            </button>
            {showTranslation && (
              <p className="mt-1 text-xs italic text-muted-foreground">
                {message.englishTranslation}
              </p>
            )}
          </div>
        )}

        {/* Meta line */}
        <div
          className={cn(
            "mt-1.5 flex items-center gap-2 text-[10px]",
            isUser ? "text-primary-foreground/60" : "text-muted-foreground"
          )}
        >
          <span>{formatTimestamp(message.timestamp)}</span>
          <span className="rounded bg-black/10 px-1 py-0.5 font-medium uppercase">
            {lang?.name ?? message.language}
          </span>
        </div>
      </div>
    </div>
  );
}
