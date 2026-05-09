"use client";

import Link from "next/link";
import { Video, List, Settings, Mic } from "lucide-react";

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 font-bold text-xl text-blue-600">
          <Video className="w-6 h-6" />
          视频处理
        </Link>
        <div className="flex items-center gap-4">
          <Link href="/tasks" className="flex items-center gap-1 text-gray-600 hover:text-blue-600 transition-colors">
            <List className="w-4 h-4" />
            任务
          </Link>
          <Link href="/voices" className="flex items-center gap-1 text-gray-600 hover:text-blue-600 transition-colors">
            <Mic className="w-4 h-4" />
            音色
          </Link>
          <Link href="/settings" className="flex items-center gap-1 text-gray-600 hover:text-blue-600 transition-colors">
            <Settings className="w-4 h-4" />
            设置
          </Link>
        </div>
      </div>
    </nav>
  );
}
