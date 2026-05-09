const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  // Upload
  upload: async (file: File, mode: string = "full", targetLang: string = "vi") => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("mode", mode);
    formData.append("target_lang", targetLang);
    const res = await fetch(`${API_BASE}/api/upload`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) {
      const error = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(error.detail || "Upload failed");
    }
    return res.json();
  },

  // Tasks
  getTasks: () => request<{ tasks: import("@/types").Task[]; total: number }>("/api/tasks"),
  getTask: (id: string) => request<import("@/types").Task>(`/api/tasks/${id}`),
  deleteTask: (id: string) => request(`/api/tasks/${id}`, { method: "DELETE" }),
  retryTask: (id: string) => request<import("@/types").Task>(`/api/tasks/${id}/retry`, { method: "POST" }),
  cancelTask: (id: string) => request<import("@/types").Task>(`/api/tasks/${id}/cancel`, { method: "POST" }),
  startTask: (id: string) => request<import("@/types").Task>(`/api/tasks/${id}/start`, { method: "POST" }),

  // Subtitle
  getSubtitle: (taskId: string) => request<{ content: string }>(`/api/tasks/${taskId}/subtitle`),
  updateSubtitle: (taskId: string, content: string) =>
    request(`/api/tasks/${taskId}/subtitle`, {
      method: "PUT",
      body: JSON.stringify({ content }),
    }),

  // Segments
  getSegments: (taskId: string) => request<{ segments: import("@/types").Segment[] }>(`/api/tasks/${taskId}/segments`),
  updateSegment: (taskId: string, segId: number, text_zh: string, text_vi: string) =>
    request(`/api/tasks/${taskId}/segments/${segId}`, {
      method: "PUT",
      body: JSON.stringify({ text_zh, text_vi }),
    }),

  // Settings
  getSettings: () => request<Record<string, string>>("/api/settings"),
  updateSettings: (data: Record<string, string>) =>
    request("/api/settings", {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  // Download URLs
  getDownloadUrl: (taskId: string, type: "output" | "subtitle" | "audio") =>
    `${API_BASE}/api/tasks/${taskId}/download/${type}`,

  // Voices
  getVoices: () => request<{ voices: import("@/types").Voice[] }>("/api/voices"),
  createVoice: async (name: string, engine: string, file: File, refText?: string) => {
    const formData = new FormData();
    formData.append("name", name);
    formData.append("engine", engine);
    formData.append("file", file);
    if (refText) formData.append("reference_text", refText);
    const res = await fetch(`${API_BASE}/api/voices`, { method: "POST", body: formData });
    if (!res.ok) throw new Error("创建音色失败");
    return res.json() as Promise<import("@/types").Voice>;
  },
  deleteVoice: (id: string) => request(`/api/voices/${id}`, { method: "DELETE" }),
  getVoicePreviewUrl: (id: string) => `${API_BASE}/api/voices/${id}/preview`,
};
