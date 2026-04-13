"use client";

import type { MessageRequestSnapshot } from "@/context/UnifiedChatContext";
import type { CreateOpenMAICClassroomPayload } from "@/lib/classroom-api";

export const DEFAULT_CLASSROOM_SCENES = ["slides", "quiz", "discussion"] as const;
export const DEFAULT_CLASSROOM_STYLE = "encouraging + clear + visual";

export interface ClassroomIntentDraft {
  session_id: string;
  source_message_ids: number[];
  topic: string;
  goal: string;
  language: string;
  duration_minutes: number;
  learner_level: string;
  teaching_style: string;
  kb_context: string[];
  memory_summary: string;
  preferred_output_scenes: string[];
  assistant_message: string;
}

function normalizeWhitespace(value: string): string {
  return value.replace(/\s+/g, " ").trim();
}

function truncate(value: string, maxLength: number): string {
  return value.length <= maxLength ? value : `${value.slice(0, maxLength - 1).trim()}…`;
}

function deriveTopic(userPrompt: string): string {
  const firstLine = normalizeWhitespace(userPrompt.split("\n").find((line) => line.trim()) || "");
  const cleaned = firstLine
    .replace(/^(please|帮我|请帮我|我想|我需要)\s*/i, "")
    .replace(/^(build|create|generate|design|plan)\s*/i, "")
    .trim();
  return truncate(cleaned || "Current topic", 120);
}

function deriveGoal(userPrompt: string, assistantMessage: string): string {
  const userSummary = truncate(normalizeWhitespace(userPrompt), 180);
  if (assistantMessage.trim()) {
    return truncate(
      `Turn the current tutor explanation into an interactive classroom. Focus on: ${normalizeWhitespace(assistantMessage)}`,
      260,
    );
  }
  return userSummary
    ? `Turn this teaching request into an interactive classroom: ${userSummary}`
    : "Turn the current discussion into an interactive classroom.";
}

function deriveLearnerLevel(userPrompt: string, assistantMessage: string): string {
  const haystack = `${userPrompt} ${assistantMessage}`.toLowerCase();
  if (/(elementary|primary|小学生|小学)/.test(haystack)) return "elementary";
  if (/(middle school|junior high|初中)/.test(haystack)) return "middle school";
  if (/(high school|高中)/.test(haystack)) return "high school";
  if (/(college|university|undergraduate|本科|大学)/.test(haystack)) return "college";
  if (/(beginner|入门|初学)/.test(haystack)) return "beginner";
  if (/(advanced|进阶|高级)/.test(haystack)) return "advanced";
  return "";
}

function deriveDuration(userPrompt: string): number {
  const match = userPrompt.match(/(\d{1,3})\s*(minute|minutes|min|分钟)/i);
  if (!match) return 20;
  const parsed = Number(match[1]);
  if (Number.isNaN(parsed)) return 20;
  return Math.min(120, Math.max(5, parsed));
}

export function buildClassroomIntentDraft({
  sessionId,
  snapshot,
  assistantMessage,
  fallbackLanguage,
}: {
  sessionId: string;
  snapshot?: MessageRequestSnapshot;
  assistantMessage?: string;
  fallbackLanguage: string;
}): ClassroomIntentDraft {
  const userPrompt = snapshot?.content?.trim() || "";
  const normalizedAssistant = assistantMessage?.trim() || "";

  return {
    session_id: sessionId,
    source_message_ids: [],
    topic: deriveTopic(userPrompt),
    goal: deriveGoal(userPrompt, normalizedAssistant),
    language: snapshot?.language || fallbackLanguage || "en",
    duration_minutes: deriveDuration(userPrompt),
    learner_level: deriveLearnerLevel(userPrompt, normalizedAssistant),
    teaching_style: DEFAULT_CLASSROOM_STYLE,
    kb_context: (snapshot?.knowledgeBases || []).map((name) => `Knowledge base: ${name}`),
    memory_summary: "",
    preferred_output_scenes: [...DEFAULT_CLASSROOM_SCENES],
    assistant_message: normalizedAssistant,
  };
}

export function toOpenMAICPayload(
  draft: ClassroomIntentDraft,
): CreateOpenMAICClassroomPayload {
  return {
    session_id: draft.session_id,
    source_message_ids: draft.source_message_ids,
    topic: normalizeWhitespace(draft.topic),
    goal: normalizeWhitespace(draft.goal),
    language: draft.language,
    duration_minutes: draft.duration_minutes,
    learner_level: normalizeWhitespace(draft.learner_level),
    teaching_style: normalizeWhitespace(draft.teaching_style),
    kb_context: draft.kb_context,
    memory_summary: normalizeWhitespace(draft.memory_summary),
    preferred_output_scenes: draft.preferred_output_scenes,
    assistant_message: draft.assistant_message,
  };
}
