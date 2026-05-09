"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";
import type { Task, Segment } from "@/types";
import TaskProgress from "@/components/TaskProgress";

export default function TaskDetailPage() {
  const params = useParams();
  const taskId = params.id as string;
  const [task, setTask] = useState<Task | null>(null);
  const [segments, setSegments] = useState<Segment[]>([]);
  const [subtitle, setSubtitle] = useState("");
  const [activeTab, setActiveTab] = useState<"info" | "subtitle" | "segments">("info");
  const [loading, setLoading] = useState(true);
  const [editingSegId, setEditingSegId] = useState<number | null>(null);
  const [editText, setEditText] = useState("");
  const [editTranslation, setEditTranslation] = useState("");

  const fetchTask = useCallback(async () => {
    try {
      const data = await api.getTask(taskId);
      setTask(data);
    } catch (err) {
      console.error("Failed to fetch task:", err);
    } finally {
      setLoading(false);
    }
  }, [taskId]);

  useEffect(() => {
    fetchTask();
    const interval = setInterval(fetchTask, 3000);
    return () => clearInterval(interval);
  }, [fetchTask]);

  useEffect(() => {
    if (task?.subtitle_path) {
      api.getSubtitle(taskId).then((r) => setSubtitle(r.content)).catch(console.error);
    }
    if (task?.segments) {
      api.getSegments(taskId).then((r) => setSegments(r.segments)).catch(console.error);
    }
  }, [task, taskId]);

  const handleCancel = async () => {
    try {
      await api.cancelTask(taskId);
      fetchTask();
    } catch (err) {
      console.error("Failed to cancel:", err);
    }
  };

  const handleRetry = async () => {
    try {
      await api.retryTask(taskId);
      fetchTask();
    } catch (err) {
      console.error("Failed to retry:", err);
    }
  };

  const handleSaveSubtitle = async () => {
    try {
      await api.updateSubtitle(taskId, subtitle);
      alert("Subtitle saved");
    } catch (err) {
      console.error("Failed to save subtitle:", err);
    }
  };

  const handleEditSegment = (seg: Segment) => {
    setEditingSegId(seg.id);
    setEditText(seg.text_zh);
    setEditTranslation(seg.text_vi || "");
  };

  const handleSaveSegment = async () => {
    if (!editingSegId) return;
    try {
      await api.updateSegment(taskId, editingSegId, editText, editTranslation);
      setEditingSegId(null);
      const updated = await api.getSegments(taskId);
      setSegments(updated.segments);
    } catch (err) {
      console.error("Failed to save segment:", err);
    }
  };

  if (loading) {
    return <div className="flex justify-center py-20 text-gray-400">加载中...</div>;
  }

  if (!task) {
    return <div className="flex justify-center py-20 text-red-400">任务未找到</div>;
  }

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-white">{task.name}</h1>
        <div className="flex gap-2">
          {task.status === "processing" && (
            <button onClick={handleCancel} className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded text-sm">
              取消
            </button>
          )}
          {task.status === "failed" && (
            <button onClick={handleRetry} className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded text-sm">
              重试
            </button>
          )}
          {task.status === "completed" && task.output_path && (
            <a
              href={api.getDownloadUrl(taskId, "output")}
              className="px-4 py-2 bg-green-600 hover:bg-green-700 rounded text-sm"
            >
              下载
            </a>
          )}
        </div>
      </div>

      <TaskProgress currentStep={task.current_step || null} status={task.status} />

      {task.error_message && (
        <div className="mt-4 p-4 bg-red-900/30 border border-red-700 rounded text-red-300 text-sm">
          {task.error_message}
        </div>
      )}

      <div className="flex gap-1 mt-6 border-b border-gray-700">
        {(["info", "subtitle", "segments"] as const).map((tab) => {
          const tabLabels = { info: "信息", subtitle: "字幕", segments: "片段" };
          return (
          <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 text-sm capitalize ${
                activeTab === tab
                  ? "text-white border-b-2 border-blue-500"
                  : "text-gray-400 hover:text-gray-200"
              }`}
            >
              {tabLabels[tab]}
            </button>
          );
        })}
      </div>

      <div className="mt-4">
        {activeTab === "info" && (
          <div className="space-y-3 text-sm text-gray-300">
            <div className="flex justify-between"><span className="text-gray-500">状态</span><span>{task.status}</span></div>
            <div className="flex justify-between"><span className="text-gray-500">创建时间</span><span>{new Date(task.created_at).toLocaleString()}</span></div>
            {task.duration && (
              <div className="flex justify-between"><span className="text-gray-500">时长</span><span>{Math.round(task.duration)}s</span></div>
            )}
            {task.completed_at && (
              <div className="flex justify-between"><span className="text-gray-500">完成时间</span><span>{new Date(task.completed_at).toLocaleString()}</span></div>
            )}
          </div>
        )}

        {activeTab === "subtitle" && (
          <div>
            {subtitle ? (
              <>
                <textarea
                  value={subtitle}
                  onChange={(e) => setSubtitle(e.target.value)}
                  className="w-full h-96 bg-gray-900 border border-gray-700 rounded p-3 text-sm text-gray-200 font-mono"
                />
                <button onClick={handleSaveSubtitle} className="mt-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded text-sm">
                  保存字幕
                </button>
              </>
            ) : (
              <p className="text-gray-500 text-sm">字幕尚未生成。</p>
            )}
          </div>
        )}

        {activeTab === "segments" && (
          <div className="space-y-3">
            {segments.length > 0 ? (
              segments.map((seg) => (
                <div key={seg.id} className="bg-gray-800 border border-gray-700 rounded p-3">
                  {editingSegId === seg.id ? (
                    <div className="space-y-2">
                      <div>
                        <label className="text-xs text-gray-500">原文</label>
                        <input
                          value={editText}
                          onChange={(e) => setEditText(e.target.value)}
                          className="w-full bg-gray-900 border border-gray-600 rounded px-2 py-1 text-sm text-gray-200"
                        />
                      </div>
                      <div>
                        <label className="text-xs text-gray-500">译文</label>
                        <input
                          value={editTranslation}
                          onChange={(e) => setEditTranslation(e.target.value)}
                          className="w-full bg-gray-900 border border-gray-600 rounded px-2 py-1 text-sm text-gray-200"
                        />
                      </div>
                      <div className="flex gap-2">
                        <button onClick={handleSaveSegment} className="px-3 py-1 bg-green-600 hover:bg-green-700 rounded text-xs">
                          保存
                        </button>
                        <button onClick={() => setEditingSegId(null)} className="px-3 py-1 bg-gray-600 hover:bg-gray-700 rounded text-xs">
                          取消
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div onClick={() => handleEditSegment(seg)} className="cursor-pointer">
                      <div className="flex justify-between text-xs text-gray-500 mb-1">
                        <span>{seg.start.toFixed(1)}s - {seg.end.toFixed(1)}s</span>
                        <span>点击编辑</span>
                      </div>
                      <p className="text-sm text-gray-200">{seg.text_zh}</p>
                      {seg.text_vi && (
                        <p className="text-sm text-blue-300 mt-1">{seg.text_vi}</p>
                      )}
                    </div>
                  )}
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-sm">暂无片段。</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
