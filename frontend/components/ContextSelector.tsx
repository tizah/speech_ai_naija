"use client";

import type { ConversationContext } from "@/stores/chatStore";
import { cn } from "@/lib/utils";

const CONTEXTS: { value: ConversationContext; label: string }[] = [
  { value: "general", label: "General" },
  { value: "banking", label: "Banking" },
  { value: "telecom", label: "Telecom" },
  { value: "health", label: "Health" },
];

interface ContextSelectorProps {
  value: ConversationContext;
  onChange: (ctx: ConversationContext) => void;
}

export default function ContextSelector({
  value,
  onChange,
}: ContextSelectorProps) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value as ConversationContext)}
      className={cn(
        "rounded-md border bg-secondary px-2 py-1 text-xs text-secondary-foreground",
        "focus:outline-none focus:ring-1 focus:ring-ring"
      )}
      aria-label="Select conversation context"
    >
      {CONTEXTS.map((ctx) => (
        <option key={ctx.value} value={ctx.value}>
          {ctx.label}
        </option>
      ))}
    </select>
  );
}
