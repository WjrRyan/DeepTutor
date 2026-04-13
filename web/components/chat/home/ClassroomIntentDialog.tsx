"use client";

import { BookOpen, Clock3, Loader2, Sparkles } from "lucide-react";
import { useTranslation } from "react-i18next";
import Modal from "@/components/common/Modal";
import type { ClassroomIntentDraft } from "@/lib/classroom-intent";

const AVAILABLE_SCENES = [
  { value: "slides", label: "Slides" },
  { value: "quiz", label: "Quiz" },
  { value: "discussion", label: "Discussion" },
];

export default function ClassroomIntentDialog({
  open,
  draft,
  onClose,
  onChange,
  onSubmit,
  submitting,
}: {
  open: boolean;
  draft: ClassroomIntentDraft | null;
  onClose: () => void;
  onChange: (next: ClassroomIntentDraft) => void;
  onSubmit: () => void;
  submitting: boolean;
}) {
  const { t } = useTranslation();

  if (!open || !draft) return null;

  const updateField = <K extends keyof ClassroomIntentDraft>(
    field: K,
    value: ClassroomIntentDraft[K],
  ) => {
    onChange({ ...draft, [field]: value });
  };

  const toggleScene = (scene: string) => {
    const exists = draft.preferred_output_scenes.includes(scene);
    const nextScenes = exists
      ? draft.preferred_output_scenes.filter((item) => item !== scene)
      : [...draft.preferred_output_scenes, scene];
    updateField("preferred_output_scenes", nextScenes.length ? nextScenes : [scene]);
  };

  const canSubmit =
    Boolean(draft.topic.trim()) &&
    Boolean(draft.goal.trim()) &&
    draft.preferred_output_scenes.length > 0;

  return (
    <Modal
      isOpen={open}
      onClose={submitting ? () => undefined : onClose}
      title={t("Build interactive classroom")}
      titleIcon={<BookOpen className="h-5 w-5" />}
      width="xl"
    >
      <div className="space-y-5 p-5">
        <div className="rounded-2xl border border-[var(--border)] bg-[var(--secondary)]/55 p-4">
          <div className="flex items-start gap-3">
            <div className="mt-0.5 rounded-full bg-[var(--card)] p-2 text-[var(--foreground)] shadow-sm">
              <Sparkles size={16} strokeWidth={1.8} />
            </div>
            <div className="space-y-1">
              <div className="text-sm font-medium text-[var(--foreground)]">
                {t("Review the classroom intent before sending it to OpenMAIC.")}
              </div>
              <div className="text-xs text-[var(--muted-foreground)]">
                {t("DeepTutor pre-filled this from the current chat, assistant response, and selected knowledge bases.")}
              </div>
            </div>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <label className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Topic")}
            </div>
            <input
              value={draft.topic}
              onChange={(event) => updateField("topic", event.target.value)}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] px-3 py-2.5 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
              placeholder={t("Vectors for high school students")}
            />
          </label>

          <label className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Learner level")}
            </div>
            <input
              value={draft.learner_level}
              onChange={(event) => updateField("learner_level", event.target.value)}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] px-3 py-2.5 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
              placeholder={t("high school / beginner / college")}
            />
          </label>
        </div>

        <label className="space-y-2">
          <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
            {t("Teaching goal")}
          </div>
          <textarea
            value={draft.goal}
            onChange={(event) => updateField("goal", event.target.value)}
            rows={3}
            className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] px-3 py-2.5 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
            placeholder={t("Help students understand vector basics through visual explanation and quick checks.")}
          />
        </label>

        <div className="grid gap-4 md:grid-cols-[160px,1fr,140px]">
          <label className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Duration")}
            </div>
            <div className="relative">
              <Clock3 className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted-foreground)]" />
              <input
                type="number"
                min={5}
                max={120}
                value={draft.duration_minutes}
                onChange={(event) =>
                  updateField(
                    "duration_minutes",
                    Math.max(5, Math.min(120, Number(event.target.value) || 20)),
                  )
                }
                className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] py-2.5 pl-9 pr-3 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
              />
            </div>
          </label>

          <label className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Teaching style")}
            </div>
            <input
              value={draft.teaching_style}
              onChange={(event) => updateField("teaching_style", event.target.value)}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] px-3 py-2.5 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
            />
          </label>

          <label className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Language")}
            </div>
            <select
              value={draft.language}
              onChange={(event) => updateField("language", event.target.value)}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] px-3 py-2.5 text-sm text-[var(--foreground)] outline-none transition focus:border-[var(--foreground)]/25"
            >
              <option value="en">{t("English")}</option>
              <option value="zh">{t("Chinese")}</option>
            </select>
          </label>
        </div>

        <div className="space-y-2">
          <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
            {t("Preferred scenes")}
          </div>
          <div className="flex flex-wrap gap-2">
            {AVAILABLE_SCENES.map((scene) => {
              const selected = draft.preferred_output_scenes.includes(scene.value);
              return (
                <button
                  key={scene.value}
                  type="button"
                  onClick={() => toggleScene(scene.value)}
                  className={`rounded-full border px-3 py-1.5 text-xs font-medium transition ${
                    selected
                      ? "border-[var(--foreground)] bg-[var(--foreground)] text-[var(--background)]"
                      : "border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] hover:bg-[var(--secondary)]"
                  }`}
                >
                  {t(scene.label)}
                </button>
              );
            })}
          </div>
        </div>

        {draft.kb_context.length ? (
          <div className="space-y-2">
            <div className="text-xs font-medium uppercase tracking-wide text-[var(--muted-foreground)]">
              {t("Knowledge context")}
            </div>
            <div className="flex flex-wrap gap-2">
              {draft.kb_context.map((item) => (
                <span
                  key={item}
                  className="rounded-full border border-[var(--border)] bg-[var(--secondary)]/45 px-3 py-1 text-xs text-[var(--muted-foreground)]"
                >
                  {item}
                </span>
              ))}
            </div>
          </div>
        ) : null}
      </div>

      <div className="flex items-center justify-between gap-3">
        <div className="text-xs text-[var(--muted-foreground)]">
          {t("The generated classroom will continue to appear in this chat and notebook history.")}
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onClose}
            disabled={submitting}
            className="rounded-xl border border-[var(--border)] px-4 py-2 text-sm font-medium text-[var(--foreground)] transition hover:bg-[var(--secondary)] disabled:cursor-not-allowed disabled:opacity-50"
          >
            {t("Cancel")}
          </button>
          <button
            type="button"
            onClick={onSubmit}
            disabled={!canSubmit || submitting}
            className="inline-flex items-center gap-2 rounded-xl bg-[var(--foreground)] px-4 py-2 text-sm font-medium text-[var(--background)] transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <BookOpen className="h-4 w-4" />}
            {t("Create classroom")}
          </button>
        </div>
      </div>
    </Modal>
  );
}
