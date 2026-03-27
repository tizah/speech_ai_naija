"use client";

import { Mic, Square } from "lucide-react";
import { useEffect, useRef } from "react";
import { useVoiceRecorder } from "@/hooks/useVoiceRecorder";
import type { LanguageCode } from "@/types";
import { cn } from "@/lib/utils";

const RECORD_PROMPTS: Record<LanguageCode, string> = {
  ha: "Danna don magana",
  yo: "T\u1EB9 lati s\u1ECDr\u1ECD",
  ig: "P\u1ECBa \u1ECBkwup\u1EE5ta okwu",
  ff: "Jokku ngam",
  en: "Tap to speak",
};

interface VoiceRecorderProps {
  language: LanguageCode;
  onRecordingComplete: (blob: Blob) => void;
  disabled?: boolean;
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

function Waveform({ analyser }: { analyser: AnalyserNode | null }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rafRef = useRef<number>(0);

  useEffect(() => {
    if (!analyser || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);

    function draw() {
      rafRef.current = requestAnimationFrame(draw);
      analyser!.getByteFrequencyData(dataArray);

      ctx!.clearRect(0, 0, canvas.width, canvas.height);
      const barWidth = canvas.width / bufferLength;
      const centerY = canvas.height / 2;

      for (let i = 0; i < bufferLength; i++) {
        const barHeight = (dataArray[i] / 255) * centerY;
        ctx!.fillStyle = "hsl(var(--primary) / 0.6)";
        ctx!.fillRect(
          i * barWidth,
          centerY - barHeight,
          barWidth - 1,
          barHeight * 2
        );
      }
    }

    draw();
    return () => cancelAnimationFrame(rafRef.current);
  }, [analyser]);

  return (
    <canvas
      ref={canvasRef}
      width={200}
      height={40}
      className="h-10 w-full max-w-[200px] opacity-80"
    />
  );
}

export default function VoiceRecorder({
  language,
  onRecordingComplete,
  disabled = false,
}: VoiceRecorderProps) {
  const {
    isRecording,
    startRecording,
    stopRecording,
    audioBlob,
    error,
    duration,
    analyserNode,
  } = useVoiceRecorder();

  // Fire callback when recording finishes
  useEffect(() => {
    if (audioBlob) {
      onRecordingComplete(audioBlob);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [audioBlob]);

  const handleClick = () => {
    if (disabled) return;
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  return (
    <div className="flex flex-col items-center gap-3">
      {isRecording && (
        <div className="flex items-center gap-3">
          <Waveform analyser={analyserNode} />
          <span className="font-mono text-sm text-muted-foreground">
            {formatTime(duration)}
          </span>
        </div>
      )}

      <button
        onClick={handleClick}
        disabled={disabled}
        aria-label={isRecording ? "Stop recording" : "Start recording"}
        className={cn(
          "relative flex h-16 w-16 items-center justify-center rounded-full transition-all",
          disabled && "cursor-not-allowed opacity-50",
          isRecording
            ? "bg-destructive text-destructive-foreground"
            : "bg-primary text-primary-foreground hover:bg-primary/90"
        )}
      >
        {/* Pulse ring when recording */}
        {isRecording && (
          <span className="absolute inset-0 animate-ping rounded-full bg-destructive/30" />
        )}
        {isRecording ? (
          <Square className="h-6 w-6" />
        ) : (
          <Mic className="h-7 w-7" />
        )}
      </button>

      <span className="text-sm text-muted-foreground">
        {error ? (
          <span className="text-destructive">{error}</span>
        ) : isRecording ? (
          "Recording..."
        ) : (
          RECORD_PROMPTS[language]
        )}
      </span>
    </div>
  );
}
