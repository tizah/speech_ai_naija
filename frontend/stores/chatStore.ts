import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";
import type { LanguageCode, Message } from "@/types";

export type ConversationContext =
  | "general"
  | "banking"
  | "telecom"
  | "health";

interface ChatState {
  messages: Message[];
  selectedLanguage: LanguageCode;
  isProcessing: boolean;
  conversationContext: ConversationContext;
  autoPlayAudio: boolean;
}

interface ChatActions {
  addMessage: (msg: Message) => void;
  setLanguage: (lang: LanguageCode) => void;
  setProcessing: (v: boolean) => void;
  setContext: (ctx: ConversationContext) => void;
  setAutoPlay: (v: boolean) => void;
  clearConversation: () => void;
}

export type ChatStore = ChatState & ChatActions;

export const useChatStore = create<ChatStore>()(
  persist(
    (set) => ({
      messages: [],
      selectedLanguage: "ha",
      isProcessing: false,
      conversationContext: "general",
      autoPlayAudio: true,

      addMessage: (msg) =>
        set((s) => ({ messages: [...s.messages, msg] })),

      setLanguage: (lang) => set({ selectedLanguage: lang }),
      setProcessing: (v) => set({ isProcessing: v }),
      setContext: (ctx) => set({ conversationContext: ctx }),
      setAutoPlay: (v) => set({ autoPlayAudio: v }),

      clearConversation: () => set({ messages: [] }),
    }),
    {
      name: "naija-voice-chat",
      storage: createJSONStorage(() => sessionStorage),
      partialize: (state) => ({
        messages: state.messages,
        selectedLanguage: state.selectedLanguage,
        conversationContext: state.conversationContext,
        autoPlayAudio: state.autoPlayAudio,
      }),
    }
  )
);
