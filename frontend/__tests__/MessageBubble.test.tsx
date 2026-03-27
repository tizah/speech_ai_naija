import "@testing-library/jest-dom/jest-globals";
import { render, screen, fireEvent } from "@testing-library/react";
import MessageBubble from "@/components/MessageBubble";
import type { Message } from "@/types";

const userMessage: Message = {
  id: "1",
  role: "user",
  content: "Ina so in sani game da asusun na",
  language: "ha",
  timestamp: new Date("2026-01-01T12:00:00"),
};

const assistantMessage: Message = {
  id: "2",
  role: "assistant",
  content: "Sannu! Yaya za mu taimake ka?",
  language: "ha",
  englishTranslation: "Hello! How can we help you?",
  timestamp: new Date("2026-01-01T12:00:05"),
};

describe("MessageBubble", () => {
  it("renders user message content", () => {
    render(<MessageBubble message={userMessage} />);
    expect(screen.getByText(userMessage.content)).toBeTruthy();
  });

  it("renders assistant message content", () => {
    render(<MessageBubble message={assistantMessage} />);
    expect(screen.getByText(assistantMessage.content)).toBeTruthy();
  });

  it("shows translation toggle for assistant messages", () => {
    render(<MessageBubble message={assistantMessage} />);

    const toggle = screen.getByText("Show English translation");
    expect(toggle).toBeTruthy();

    fireEvent.click(toggle);
    expect(screen.getByText("Hello! How can we help you?")).toBeTruthy();
  });

  it("does not show translation toggle for user messages", () => {
    render(<MessageBubble message={userMessage} />);
    expect(screen.queryByText("Show English translation")).toBeNull();
  });

  it("shows language badge", () => {
    render(<MessageBubble message={userMessage} />);
    expect(screen.getByText("Hausa")).toBeTruthy();
  });
});
