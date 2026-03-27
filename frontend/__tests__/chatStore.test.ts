import { useChatStore } from "@/stores/chatStore";
import type { Message } from "@/types";

// Reset store before each test
beforeEach(() => {
  useChatStore.setState({
    messages: [],
    selectedLanguage: "ha",
    isProcessing: false,
    conversationContext: "general",
    autoPlayAudio: true,
  });
});

describe("chatStore", () => {
  it("starts with empty messages", () => {
    const { messages } = useChatStore.getState();
    expect(messages).toEqual([]);
  });

  it("adds a message", () => {
    const msg: Message = {
      id: "1",
      role: "user",
      content: "Hello",
      language: "en",
      timestamp: new Date(),
    };
    useChatStore.getState().addMessage(msg);
    expect(useChatStore.getState().messages).toHaveLength(1);
    expect(useChatStore.getState().messages[0].content).toBe("Hello");
  });

  it("changes language", () => {
    useChatStore.getState().setLanguage("yo");
    expect(useChatStore.getState().selectedLanguage).toBe("yo");
  });

  it("changes context", () => {
    useChatStore.getState().setContext("banking");
    expect(useChatStore.getState().conversationContext).toBe("banking");
  });

  it("toggles auto-play", () => {
    useChatStore.getState().setAutoPlay(false);
    expect(useChatStore.getState().autoPlayAudio).toBe(false);
  });

  it("clears conversation", () => {
    const msg: Message = {
      id: "1",
      role: "user",
      content: "Hi",
      language: "ha",
      timestamp: new Date(),
    };
    useChatStore.getState().addMessage(msg);
    expect(useChatStore.getState().messages).toHaveLength(1);

    useChatStore.getState().clearConversation();
    expect(useChatStore.getState().messages).toEqual([]);
  });

  it("sets processing state", () => {
    useChatStore.getState().setProcessing(true);
    expect(useChatStore.getState().isProcessing).toBe(true);
  });
});
