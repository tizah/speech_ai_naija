import Link from "next/link";
import { Mic } from "lucide-react";
import { Button } from "@/components/ui/button";

const GREETINGS = [
  { text: "Sannu!", lang: "Hausa" },
  { text: "\u1EB8 k\u00E0\u00E0b\u1ECD\u0300!", lang: "Yoruba" },
  { text: "Nn\u1ECD\u1ECD!", lang: "Igbo" },
  { text: "Jam waali!", lang: "Fulani" },
];

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col">
      <main className="flex flex-1 flex-col items-center justify-center px-4">
        <div className="mx-auto max-w-2xl text-center">
          {/* Logo */}
          <div className="mb-6 flex items-center justify-center gap-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary">
              <Mic className="h-6 w-6 text-primary-foreground" />
            </div>
            <span className="text-2xl font-bold tracking-tight">
              NaijaVoice
            </span>
          </div>

          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
            Get Support in{" "}
            <span className="text-brand-green">Your Language</span>
          </h1>

          <p className="mt-4 text-lg text-muted-foreground">
            Speak to a customer support assistant in{" "}
            <strong>Hausa</strong>, <strong>Yoruba</strong>,{" "}
            <strong>Igbo</strong>, or <strong>Fulani</strong>. Just tap and talk.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            {GREETINGS.map((g) => (
              <span
                key={g.lang}
                className="rounded-full border border-brand-green/20 bg-brand-green/5 px-4 py-2 text-sm font-medium"
              >
                {g.text}{" "}
                <span className="text-muted-foreground">({g.lang})</span>
              </span>
            ))}
          </div>

          <div className="mt-10">
            <Link href="/chat">
              <Button
                size="lg"
                className="bg-brand-green text-base text-white hover:bg-brand-green/90"
              >
                Start a Conversation
              </Button>
            </Link>
          </div>
        </div>
      </main>

      <footer className="py-6 text-center text-xs text-muted-foreground">
        Powered by Whisper &middot; Gemini 2.0 Flash &middot; Google Cloud TTS
      </footer>
    </div>
  );
}
