import { apiUrl } from "@/lib/api";

export interface OpenMAICQuizResultItem {
  question_id?: string;
  question: string;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
}

export interface InteractiveClassroomResultPayload {
  job_id: string;
  classroom_id?: string;
  session_id: string;
  covered_concepts?: string[];
  quiz_results?: OpenMAICQuizResultItem[];
  weak_concepts?: string[];
  student_questions?: string[];
  teacher_summary: string;
  recommended_next_steps?: string[];
  artifacts?: Record<string, unknown>;
  completed_at?: string;
}

export interface OpenMAICClassroomSession {
  id?: number;
  job_id: string;
  session_id: string;
  source_message_ids: number[];
  topic: string;
  goal: string;
  language: string;
  learner_level: string;
  teaching_style: string;
  kb_context: string[];
  memory_summary: string;
  preferred_output_scenes: string[];
  status: string;
  classroom_id: string;
  classroom_url: string;
  poll_url: string;
  estimated_ready_seconds: number;
  remote_payload: Record<string, unknown>;
  result: Record<string, unknown>;
  sync_status: string;
  follow_up_status: string;
  error_message: string;
  synced_at?: number | null;
  created_at: number;
  updated_at: number;
}

export interface CreateOpenMAICClassroomPayload {
  session_id: string;
  source_message_ids?: number[];
  topic: string;
  goal?: string;
  language?: string;
  duration_minutes?: number;
  learner_level?: string;
  teaching_style?: string;
  kb_context?: string[];
  memory_summary?: string;
  preferred_output_scenes?: string[];
  assistant_message?: string;
}

async function expectJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function listOpenMAICClassrooms(
  sessionId: string,
  limit = 20,
): Promise<OpenMAICClassroomSession[]> {
  const response = await fetch(
    apiUrl(`/api/v1/classrooms?session_id=${encodeURIComponent(sessionId)}&limit=${limit}`),
    { cache: "no-store" },
  );
  const data = await expectJson<{ classrooms: OpenMAICClassroomSession[] }>(response);
  return data.classrooms ?? [];
}

export async function createOpenMAICClassroom(
  payload: CreateOpenMAICClassroomPayload,
): Promise<OpenMAICClassroomSession> {
  const response = await fetch(apiUrl("/api/v1/classrooms/openmaic"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return expectJson<OpenMAICClassroomSession>(response);
}

export async function getOpenMAICClassroom(jobId: string): Promise<OpenMAICClassroomSession> {
  const response = await fetch(apiUrl(`/api/v1/classrooms/openmaic/${jobId}`), {
    cache: "no-store",
  });
  return expectJson<OpenMAICClassroomSession>(response);
}

export async function saveOpenMAICClassroomResult(
  jobId: string,
  payload: InteractiveClassroomResultPayload,
): Promise<OpenMAICClassroomSession> {
  const response = await fetch(apiUrl(`/api/v1/classrooms/openmaic/${jobId}/result`), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return expectJson<OpenMAICClassroomSession>(response);
}
