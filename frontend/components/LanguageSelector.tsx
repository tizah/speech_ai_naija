"use client";

import { LANGUAGES, LANGUAGE_CODES } from "@/lib/constants";
import type { LanguageCode } from "@/types";
import { cn } from "@/lib/utils";

interface LanguageSelectorProps {
  value: LanguageCode;
  onChange: (lang: LanguageCode) => void;
}

export default function LanguageSelector({
  value,
  onChange,
}: LanguageSelectorProps) {
  return (
    <div className="flex flex-wrap gap-1.5" role="radiogroup" aria-label="Select language">
      {LANGUAGE_CODES.map((code) => {
        const lang = LANGUAGES[code];
        const isSelected = code === value;

        return (
          <button
            key={code}
            role="radio"
            aria-checked={isSelected}
            onClick={() => onChange(code)}
            className={cn(
              "flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-sm font-medium transition-colors",
              isSelected
                ? "border-primary bg-primary text-primary-foreground"
                : "border-border bg-secondary text-secondary-foreground hover:bg-accent"
            )}
          >
            <span aria-hidden="true">{lang.flag}</span>
            <span className="hidden sm:inline">{lang.nativeName}</span>
            <span className="sm:hidden">{lang.name}</span>
          </button>
        );
      })}
    </div>
  );
}
