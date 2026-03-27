import "@testing-library/jest-dom/jest-globals";
import { render, screen, fireEvent } from "@testing-library/react";
import LanguageSelector from "@/components/LanguageSelector";

describe("LanguageSelector", () => {
  it("renders all 5 language buttons", () => {
    const onChange = jest.fn();
    render(<LanguageSelector value="ha" onChange={onChange} />);

    const buttons = screen.getAllByRole("radio");
    expect(buttons).toHaveLength(5);
  });

  it("marks the selected language as checked", () => {
    const onChange = jest.fn();
    render(<LanguageSelector value="yo" onChange={onChange} />);

    const buttons = screen.getAllByRole("radio");
    const checked = buttons.find(
      (b) => b.getAttribute("aria-checked") === "true"
    );
    expect(checked).toBeDefined();
    expect(checked?.textContent).toContain("Yoruba");
  });

  it("calls onChange when a language is clicked", () => {
    const onChange = jest.fn();
    render(<LanguageSelector value="ha" onChange={onChange} />);

    const igboButton = screen.getAllByRole("radio").find((b) =>
      b.textContent?.includes("Igbo")
    );
    fireEvent.click(igboButton!);
    expect(onChange).toHaveBeenCalledWith("ig");
  });
});
