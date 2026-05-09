"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

interface Settings {
  whisper_model_size: string;
  whisper_device: string;
  whisper_compute_type: string;
  translation_provider: string;
  openai_api_key: string;
  openai_base_url: string;
  voice_engine: string;
  reference_audio_path: string;
  max_duration: number;
}

export default function SettingsPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.getSettings()
      .then((data) => setSettings(data as unknown as Settings))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    if (!settings) return;
    setSaving(true);
    try {
      const updated = await api.updateSettings(settings as unknown as Record<string, string>);
      setSettings(updated as unknown as Settings);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch (err) {
      console.error("Failed to save settings:", err);
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (key: keyof Settings, value: string | number) => {
    if (!settings) return;
    setSettings({ ...settings, [key]: value });
  };

  if (loading) {
    return <div className="flex justify-center py-20 text-gray-400">加载中...</div>;
  }

  if (!settings) {
    return <div className="flex justify-center py-20 text-red-400">加载设置失败</div>;
  }

  return (
    <div className="max-w-2xl mx-auto py-8 px-4">
      <h1 className="text-2xl font-bold text-white mb-6">设置</h1>

      <div className="space-y-6">
        <Section title="语音识别 (Whisper)">
          <Field label="模型大小">
            <select
              value={settings.whisper_model_size}
              onChange={(e) => handleChange("whisper_model_size", e.target.value)}
              className="input"
            >
              <option value="tiny">tiny（最快，精度最低）</option>
              <option value="base">base</option>
              <option value="small">small</option>
              <option value="medium">medium</option>
              <option value="large-v3">large-v3（最准确）</option>
            </select>
          </Field>
          <Field label="设备">
            <select
              value={settings.whisper_device}
              onChange={(e) => handleChange("whisper_device", e.target.value)}
              className="input"
            >
              <option value="cuda">CUDA（GPU）</option>
              <option value="cpu">CPU</option>
            </select>
          </Field>
          <Field label="计算类型">
            <select
              value={settings.whisper_compute_type}
              onChange={(e) => handleChange("whisper_compute_type", e.target.value)}
              className="input"
            >
              <option value="float16">float16（推荐）</option>
              <option value="int8">int8（更少显存）</option>
              <option value="float32">float32</option>
            </select>
          </Field>
        </Section>

        <Section title="翻译">
          <Field label="供应商">
            <select
              value={settings.translation_provider}
              onChange={(e) => handleChange("translation_provider", e.target.value)}
              className="input"
            >
              <option value="deepseek">DeepSeek（推荐）</option>
              <option value="gpt">OpenAI GPT</option>
              <option value="local">本地模型</option>
            </select>
          </Field>
          <Field label="API 密钥">
            <input
              type="password"
              value={settings.openai_api_key}
              onChange={(e) => handleChange("openai_api_key", e.target.value)}
              className="input"
              placeholder="sk-..."
            />
          </Field>
          <Field label="Base URL（可选）">
            <input
              type="text"
              value={settings.openai_base_url}
              onChange={(e) => handleChange("openai_base_url", e.target.value)}
              className="input"
              placeholder="https://api.deepseek.com/v1"
            />
          </Field>
        </Section>

        <Section title="音色克隆">
          <Field label="引擎">
            <select
              value={settings.voice_engine}
              onChange={(e) => handleChange("voice_engine", e.target.value)}
              className="input"
            >
              <option value="gpt-sovits">GPT-SoVITS</option>
              <option value="fish-speech">Fish Speech</option>
            </select>
          </Field>
          <Field label="参考音频路径">
            <input
              type="text"
              value={settings.reference_audio_path}
              onChange={(e) => handleChange("reference_audio_path", e.target.value)}
              className="input"
              placeholder="/path/to/reference.wav"
            />
          </Field>
        </Section>

        <Section title="视频限制">
          <Field label="最大时长（秒）">
            <input
              type="number"
              value={settings.max_duration}
              onChange={(e) => handleChange("max_duration", parseInt(e.target.value) || 300)}
              className="input"
            />
          </Field>
        </Section>

        <div className="flex items-center gap-3 pt-4">
          <button
            onClick={handleSave}
            disabled={saving}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded text-sm font-medium"
          >
            {saving ? "保存中..." : "保存设置"}
          </button>
          {saved && <span className="text-green-400 text-sm">已保存！</span>}
        </div>
      </div>

      <style jsx>{`
        .input {
          width: 100%;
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

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
      <h2 className="text-sm font-semibold text-gray-300 mb-3">{title}</h2>
      <div className="space-y-3">{children}</div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-xs text-gray-500 mb-1">{label}</label>
      {children}
    </div>
  );
}
