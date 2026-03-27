import type { LanguageCode, LanguageInfo } from "@/types";

export const LANGUAGES: Record<LanguageCode, LanguageInfo> = {
  ha: {
    code: "ha",
    name: "Hausa",
    nativeName: "Harshen Hausa",
    flag: "\u{1F1F3}\u{1F1EC}",
    region: "North",
  },
  yo: {
    code: "yo",
    name: "Yoruba",
    nativeName: "\u00C8d\u00E8 Yor\u00F9b\u00E1",
    flag: "\u{1F1F3}\u{1F1EC}",
    region: "Southwest",
  },
  ig: {
    code: "ig",
    name: "Igbo",
    nativeName: "As\u1EE5s\u1EE5 Igbo",
    flag: "\u{1F1F3}\u{1F1EC}",
    region: "Southeast",
  },
  ff: {
    code: "ff",
    name: "Fulani",
    nativeName: "Fulfulde",
    flag: "\u{1F1F3}\u{1F1EC}",
    region: "North",
  },
  en: {
    code: "en",
    name: "English",
    nativeName: "English",
    flag: "\u{1F1EC}\u{1F1E7}",
    region: "Fallback",
  },
} as const;

export const LANGUAGE_CODES = Object.keys(LANGUAGES) as LanguageCode[];

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
