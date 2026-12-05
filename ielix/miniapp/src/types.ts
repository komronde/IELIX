export type Module = "writing" | "speaking" | "reading" | "listening";
export type AccessState = "none" | "trial" | "start" | "pro" | "vip";

export interface User {
  id: number;
  telegram_id: number;
  username: string | null;
  first_name: string | null;
  full_name: string | null;
  photo_url: string | null;
  target_band: number | null;
  exam_type: "academic" | "general";
  exam_date: string | null;
  native_language: string | null;
  onboarded: boolean;
  trial_started_at: string | null;
  created_at: string;
}

export interface Access {
  state: AccessState;
  active: boolean;
  expires_at: string | null;
  paid_until: string | null;
  seconds_left: number;
  trial_available: boolean;
  trial_used: boolean;
  trial_hours: number;
  limits: Record<Module, number | null>;
  used: Record<Module, number>;
  model_answer: boolean;
}

export interface Plan {
  code: "start" | "pro" | "vip";
  name: string;
  tagline: string;
  stars: number;
  days: number;
  limits: Record<Module, number | null>;
  model_answer: boolean;
  highlights: string[];
}

export interface MeResponse {
  user: User;
  access: Access;
  plans: Plan[];
}

export interface Criterion {
  key: string;
  name: string;
  band: number;
  comment: string;
}

export interface Correction {
  original: string;
  improved: string;
  explanation: string;
}

export interface AIResult {
  overall_band: number;
  criteria: Criterion[];
  summary: string;
  strengths: string[];
  improvements: string[];
  corrections: Correction[];
  model_answer: string | null;
  transcript: string | null;
  word_count?: number;
  pronunciation_assessed?: boolean;
}

export interface QuizDetail {
  id: string;
  text: string;
  type: "tfng" | "mcq" | "gap";
  options: string[] | null;
  your_answer: string;
  correct_answer: string;
  correct: boolean;
  explanation: string;
}

export interface QuizResultData {
  correct: number;
  total: number;
  overall_band: number;
  details: QuizDetail[];
  script?: string;
}

export interface Attempt {
  id: number;
  module: Module;
  variant: string;
  title: string;
  status: string;
  band: number | null;
  access_source: string;
  created_at: string;
  completed_at: string | null;
  input?: Record<string, unknown>;
  result?: AIResult | QuizResultData | null;
}

export interface Chart {
  kind: "bar" | "line";
  title: string;
  unit: string;
  labels: string[];
  series: { name: string; values: number[] }[];
}

export interface WritingPrompt {
  id: string;
  task: "task1" | "task2";
  exam_type: "academic" | "general" | "both";
  title: string;
  prompt: string;
  chart: Chart | null;
}

export interface SpeakingPrompt {
  id: string;
  part: "part1" | "part2" | "part3";
  topic: string;
  seconds: number;
  questions?: string[];
  cue_card?: { title: string; bullets: string[] };
}

export interface QuizQuestion {
  id: string;
  type: "tfng" | "mcq" | "gap";
  text: string;
  options?: string[];
}

export interface QuizTestSummary {
  id: string;
  title: string;
  level: string;
  questions: number;
  minutes: number | null;
  section: string | null;
}

export interface QuizTest {
  id: string;
  title: string;
  level: string;
  instructions: string;
  questions: QuizQuestion[];
  minutes: number | null;
  section: string | null;
  passage?: string[];
}

export interface ProgressData {
  total_attempts: number;
  overall_recent_band: number | null;
  target_band: number | null;
  streak_days: number;
  modules: Record<Module, { attempts: number; average: number | null; best: number | null; latest: number | null }>;
  trend: { id: number; module: Module; band: number | null; created_at: string }[];
  activity: { date: string; count: number }[];
}
