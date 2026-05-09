"use client";

import { useEffect, useState, useCallback } from "react";
import { api } from "@/lib/api";
import type { Voice } from "@/types";
import { Plus, Trash2, Play, Mic, Check } from "lucide-react";

export default function VoicesPage() {
  const [voices, setVoices] = useState<Voice[]>([]);
  const [activeId, setActiveId] = useState("");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [name, setName] = useState("");
  const [engine, setEngine] = useState("cosyvoice2");
  const [playing, setPlaying] = useState<string | null>(null);

  const fetchVoices = useCallback(() => {
    api.getVoices().then(({ voices }) => setVoices(voices)).finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    api.getSettings().then((s) => setActiveId(s.active_voice_id || "")).catch(() => {});
    fetchVoices();
  }, [fetchVoices]);

  const handleUpload = async () => {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = "audio/*";
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (!file || !name.trim()) return;
      setUploading(true);
      try {
        await api.createVoice(name.trim(), engine, file);
        setName("");
        fetchVoices();
      } finally {
        setUploading(false);
      }
    };
    input.click();
  };

  const handleDelete = async (id: string) => {
    if (!confirm("确认删除此音色？")) return;
    await api.deleteVoice(id);
    if (activeId === id) {
      setActiveId("");
      await api.updateSettings({ active_voice_id: "" });
    }
    fetchVoices();
  };

  const handleSelect = async (id: string) => {
    setActiveId(id);
    await api.updateSettings({ active_voice_id: id });
    window.location.reload();
  };

  const handlePreview = (voice: Voice) => {
    const audio = new Audio(api.getVoicePreviewUrl(voice.id));
    audio.onended = () => setPlaying(null);
    setPlaying(voice.id);
    audio.play();
  };

  if (loading) {
    return <div className="flex justify-center py-20 text-gray-400">加载中...</div>;
  }

  return (
    <div className="max-w-3xl mx-auto py-8 px-4">
      <h1 className="text-2xl font-bold text-white mb-6">音色管理</h1>

      {/* Upload form */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4 mb-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-3">添加新音色</h2>
        <div className="flex gap-3 mb-3">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="音色名称（如：我的声音）"
            className="flex-1 input"
          />
          <select
            value={engine}
            onChange={(e) => setEngine(e.target.value)}
            className="input w-48"
          >
            <option value="fish-speech">Fish Speech 1.5</option>
            <option value="gpt-sovits">GPT-SoVITS</option>
          </select>
        </div>
        <button
          onClick={handleUpload}
          disabled={uploading || !name.trim()}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded text-sm"
        >
          <Plus className="w-4 h-4" />
          {uploading ? "上传中..." : "上传参考音频"}
        </button>
      </div>

      {/* Voice list */}
      <div className="space-y-3">
        {voices.length === 0 ? (
          <p className="text-gray-500 text-center py-12">暂无音色。上传参考音频创建第一个音色。</p>
        ) : (
          voices.map((voice) => (
            <div
              key={voice.id}
              className={`bg-gray-800 border rounded-lg p-4 flex items-center justify-between ${
                activeId === voice.id ? "border-blue-500 ring-1 ring-blue-500" : "border-gray-700"
              }`}
            >
              <div className="flex items-center gap-3">
                <button
                  onClick={() => handlePreview(voice)}
                  className="p-2 bg-gray-700 hover:bg-gray-600 rounded-full transition-colors"
                  title="试听参考音频"
                >
                  <Play className={`w-4 h-4 ${playing === voice.id ? "text-green-400" : "text-gray-300"}`} />
                </button>
                <div>
                  <h3 className="font-medium text-white">{voice.name}</h3>
                  <p className="text-xs text-gray-400">
                    {voice.engine} · {new Date(voice.created_at).toLocaleDateString()}
                  </p>
                </div>
                {activeId === voice.id && (
                  <span className="flex items-center gap-1 px-2 py-0.5 bg-green-900/50 text-green-400 rounded text-xs">
                    <Check className="w-3 h-3" />
                    使用中
                  </span>
                )}
              </div>
              <div className="flex items-center gap-2">
                {activeId !== voice.id && (
                  <button
                    onClick={() => handleSelect(voice.id)}
                    className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 rounded text-xs"
                  >
                    选择使用
                  </button>
                )}
                <button
                  onClick={() => handleDelete(voice.id)}
                  className="p-1.5 hover:bg-red-900/50 rounded transition-colors"
                  title="删除"
                >
                  <Trash2 className="w-4 h-4 text-red-400" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      <style jsx>{`
        .input {
          background: rgb(17 24 39);
          border: 1px solid rgb(55 65 81);
          border-radius: 0.375rem;
          padding: 0.5rem 0.75rem;
          font-size: 0.875rem;
          color: rgb(229 231 235);
        }
        .input:focus {
          outline: none;
          border-color: rgb(59 130 246);
        }
      `}</style>
    </div>
  );
}
