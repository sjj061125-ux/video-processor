"use client";

import Link from "next/link";
import { Clock, CheckCircle, XCircle, Loader2, Trash2 } from "lucide-react";
import { useState } from "react";
import { api } from "@/lib/api";
import type { Task } from "@/types";

const statusConfig = {
  pending: { icon: Clock, color: "text-gray-500", bg: "bg-gray-100", label: "待处理" },
  processing: { icon: Loader2, color: "text-blue-500", bg: "bg-blue-50", label: "处理中" },
  completed: { icon: CheckCircle, color: "text-green-500", bg: "bg-green-50", label: "已完成" },
  failed: { icon: XCircle, color: "text-red-500", bg: "bg-red-50", label: "失败" },
};

export default function TaskCard({
  task,
  onDelete,
}: {
  task: Task;
  onDelete?: (id: string) => void;
}) {
  const config = statusConfig[task.status];
  const Icon = config.icon;
  const [deleting, setDeleting] = useState(false);

  const handleDelete = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm("确认删除此任务？")) return;
    setDeleting(true);
    try {
      await api.deleteTask(task.id);
      if (onDelete) onDelete(task.id);
    } catch (err) {
      console.error("删除失败:", err);
      setDeleting(false);
    }
  };

  return (
    <Link href={`/task/${task.id}`}>
      <div className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow group">
        <div className="flex items-center justify-between mb-2">
          <h3 className="font-medium text-gray-900 truncate flex-1 mr-2">{task.name}</h3>
          <div className="flex items-center gap-2">
            <span className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.bg} ${config.color}`}>
              <Icon className={`w-3 h-3 ${task.status === "processing" ? "animate-spin" : ""}`} />
              {config.label}
            </span>
            <button
              onClick={handleDelete}
              disabled={deleting}
              className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 rounded transition-all"
              title="删除"
            >
              <Trash2 className="w-3.5 h-3.5 text-red-500" />
            </button>
          </div>
        </div>
        {task.status === "processing" && (
          <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
            <div
              className="bg-blue-500 h-2 rounded-full transition-all"
              style={{ width: `${task.progress}%` }}
            />
          </div>
        )}
        {task.current_step && task.status === "processing" && (
          <p className="text-sm text-gray-500">{task.current_step} ({task.progress}%)</p>
        )}
        {task.error_message && task.status === "failed" && (
          <p className="text-sm text-red-500 truncate">{task.error_message}</p>
        )}
        <p className="text-xs text-gray-400 mt-2">
          {new Date(task.created_at).toLocaleString()}
        </p>
      </div>
    </Link>
  );
}
