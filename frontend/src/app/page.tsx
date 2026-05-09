"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import UploadZone from "@/components/UploadZone";
import TaskCard from "@/components/TaskCard";
import { api } from "@/lib/api";
import type { Task } from "@/types";

const MODES = [
  { value: "full", label: "完整", desc: "字幕 + 配音" },
  { value: "edit", label: "仅剪辑", desc: "字幕，无配音" },
  { value: "dub", label: "仅配音", desc: "配音，不切段" },
] as const;

const LANGS = [
  { value: "vi", label: "越南语", flag: "🇻🇳" },
  { value: "en", label: "English", flag: "🇺🇸" },
] as const;

export default function Home() {
  const router = useRouter();
  const [recentTasks, setRecentTasks] = useState<Task[]>([]);
  const [mode, setMode] = useState<string>("full");
  const [targetLang, setTargetLang] = useState<string>("vi");

  const fetchTasks = useCallback(() => {
    api.getTasks().then(({ tasks }) => setRecentTasks(tasks.slice(0, 5)));
  }, []);

  useEffect(() => { fetchTasks(); }, [fetchTasks]);

  const handleUpload = async (file: File) => {
    const task = await api.upload(file, mode, targetLang);
    router.push(`/task/${task.id}`);
  };

  const handleDelete = (id: string) => {
    setRecentTasks((prev) => prev.filter((t) => t.id !== id));
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">视频处理</h1>
        <p className="text-gray-600">上传视频，自动处理：去静音、翻译、生成双语字幕、越南语配音</p>
      </div>

      {/* Mode selector */}
      <div className="flex gap-2">
        {MODES.map((m) => (
          <button
            key={m.value}
            onClick={() => setMode(m.value)}
            className={`flex-1 p-3 rounded-lg border-2 text-center transition-colors ${
              mode === m.value
                ? "border-blue-500 bg-blue-50"
                : "border-gray-200 hover:border-gray-300"
            }`}
          >
            <div className="font-semibold text-gray-900 text-sm">{m.label}</div>
            <div className="text-xs text-gray-500">{m.desc}</div>
          </button>
        ))}
      </div>

      {/* Language selector */}
      <div className="flex gap-2">
        {LANGS.map((l) => (
          <button
            key={l.value}
            onClick={() => setTargetLang(l.value)}
            className={`flex items-center gap-2 px-5 py-2 rounded-lg border-2 transition-colors ${
              targetLang === l.value
                ? "border-blue-500 bg-blue-50"
                : "border-gray-200 hover:border-gray-300"
            }`}
          >
            <span className="text-lg">{l.flag}</span>
            <span className="font-medium text-sm">{l.label}</span>
          </button>
        ))}
      </div>

      <UploadZone onUpload={handleUpload} />

      {recentTasks.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold text-gray-800 mb-4">最近任务</h2>
          <div className="grid gap-3">
            {recentTasks.map((task) => (
              <TaskCard key={task.id} task={task} onDelete={handleDelete} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
