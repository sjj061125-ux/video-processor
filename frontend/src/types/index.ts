export interface Task {
  id: string;
  name: string;
  status: "pending" | "processing" | "completed" | "failed";
  current_step: string | null;
  progress: number;
  source_filename: string;
  source_path: string;
  audio_path: string | null;
  duration: number | null;
  transcription: string | null;
  segments: string | null;
  translation: string | null;
  subtitle_path: string | null;
  voice_clone_path: string | null;
  output_path: string | null;
  error_message: string | null;
  settings: string | null;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface TaskList {
  tasks: Task[];
  total: number;
}

export interface Segment {
  id: number;
  start: number;
  end: number;
  text_zh: string;
  text_vi?: string;
  audio_path: string;
}

export interface TaskProgress {
  step: string;
  progress: number;
  message: string;
  data?: Record<string, unknown>;
}

export interface Voice {
  id: string;
  name: string;
  engine: string;
  reference_audio_path: string;
  reference_text?: string;
  created_at: string;
}
