"use client";

import { useState, useEffect, useCallback } from "react";
import TaskCard from "@/components/TaskCard";
import { api } from "@/lib/api";
import type { Task } from "@/types";

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  const fetchTasks = useCallback(() => {
    setLoading(true);
    api.getTasks()
      .then(({ tasks, total }) => {
        setTasks(tasks);
        setTotal(total);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { fetchTasks(); }, [fetchTasks]);

  const handleDelete = (id: string) => {
    setTasks((prev) => prev.filter((t) => t.id !== id));
    setTotal((prev) => prev - 1);
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">所有任务 ({total})</h1>
      </div>

      {loading ? (
        <p className="text-gray-500">加载中...</p>
      ) : tasks.length === 0 ? (
        <p className="text-gray-500 text-center py-12">暂无任务。上传视频开始处理。</p>
      ) : (
        <div className="grid gap-3">
          {tasks.map((task) => (
            <TaskCard key={task.id} task={task} onDelete={handleDelete} />
          ))}
        </div>
      )}
    </div>
  );
}
