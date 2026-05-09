"use client";

import { Loader2, CheckCircle, Circle } from "lucide-react";

const STEPS = [
  "extract_audio",
  "transcribe",
  "remove_silence",
  "segment",
  "translate",
  "generate_subtitle",
  "clone_voice",
  "compose",
];

const STEP_LABELS: Record<string, string> = {
  extract_audio: "提取音频",
  transcribe: "语音识别",
  remove_silence: "去除静音",
  segment: "切分段",
  translate: "翻译",
  generate_subtitle: "生成字幕",
  clone_voice: "音色克隆",
  compose: "合成",
};

interface TaskProgressProps {
  currentStep: string | null;
  status: string;
}

export default function TaskProgress({ currentStep, status }: TaskProgressProps) {
  const currentIndex = currentStep ? STEPS.indexOf(currentStep) : -1;

  return (
    <div className="flex items-center gap-1 overflow-x-auto py-2">
      {STEPS.map((step, index) => {
        const isCompleted = status === "completed" || (currentIndex >= 0 && index < currentIndex);
        const isCurrent = step === currentStep && status === "processing";
        const isPending = !isCompleted && !isCurrent;

        return (
          <div key={step} className="flex items-center">
            <div className="flex flex-col items-center min-w-[80px]">
              {isCompleted ? (
                <CheckCircle className="w-6 h-6 text-green-500" />
              ) : isCurrent ? (
                <Loader2 className="w-6 h-6 text-blue-500 animate-spin" />
              ) : (
                <Circle className="w-6 h-6 text-gray-300" />
              )}
              <span className={`text-xs mt-1 text-center ${isCurrent ? "text-blue-600 font-medium" : isCompleted ? "text-green-600" : "text-gray-400"}`}>
                {STEP_LABELS[step]}
              </span>
            </div>
            {index < STEPS.length - 1 && (
              <div className={`w-8 h-0.5 mx-1 ${isCompleted ? "bg-green-500" : "bg-gray-200"}`} />
            )}
          </div>
        );
      })}
    </div>
  );
}
