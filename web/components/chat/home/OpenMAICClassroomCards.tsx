"use client";

import { BookOpen, ExternalLink, RefreshCcw } from "lucide-react";
import { useTranslation } from "react-i18next";
import type { OpenMAICClassroomSession } from "@/lib/classroom-api";

function statusLabel(status: string, syncStatus: string) {
  if (syncStatus === "synced") return "Saved";
  if (status === "queued") return "Queued";
  if (status === "running") return "Generating";
  if (status === "succeeded") return "Ready";
  if (status === "completed") return "Completed";
  if (status === "failed") return "Failed";
  return status || "Pending";
}

function statusClasses(status: string, syncStatus: string) {
  if (syncStatus === "synced") return "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-200";
  if (status === "failed") return "bg-rose-100 text-rose-700 dark:bg-rose-950/50 dark:text-rose-200";
  if (status === "succeeded" || status === "completed") return "bg-sky-100 text-sky-700 dark:bg-sky-950/50 dark:text-sky-200";
  return "bg-amber-100 text-amber-700 dark:bg-amber-950/50 dark:text-amber-200";
}

export default function OpenMAICClassroomCards({
  classrooms,
  creatingTopic,
  error,
  onRefreshJob,
}: {
  classrooms: OpenMAICClassroomSession[];
  creatingTopic: string | null;
  error: string;
  onRefreshJob: (jobId: string) => void;
}) {
  const { t } = useTranslation();

  if (!classrooms.length && !creatingTopic && !error) return null;

  return (
    <div className="mx-auto mb-4 flex w-full flex-col gap-3">
      {creatingTopic ? (
        <div className="rounded-2xl border border-[var(--border)] bg-[var(--card)] px-4 py-3 shadow-sm">
          <div className="flex items-center gap-2 text-[13px] font-medium text-[var(--foreground)]">
            <BookOpen size={16} strokeWidth={1.8} />
            <span>{t("Creating interactive classroom")}</span>
          </div>
          <div className="mt-1 text-[12px] text-[var(--muted-foreground)]">{creatingTopic}</div>
        </div>
      ) : null}
      {error ? (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-[12px] text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/30 dark:text-rose-200">
          {error}
        </div>
      ) : null}
      {classrooms.map((classroom) => {
        const result = classroom.result as {
          teacher_summary?: string;
          weak_concepts?: string[];
          recommended_next_steps?: string[];
        };
        const isPolling = classroom.status === "queued" || classroom.status === "running";
        const isReady = Boolean(classroom.classroom_url) && classroom.status !== "failed";

        return (
          <div
            key={classroom.job_id}
            className="rounded-2xl border border-[var(--border)] bg-[var(--card)] px-4 py-3 shadow-sm"
          >
            <div className="flex items-start gap-3">
              <div className="mt-0.5 rounded-full bg-[var(--secondary)] p-2 text-[var(--foreground)]">
                <BookOpen size={15} strokeWidth={1.8} />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <div className="truncate text-[13px] font-semibold text-[var(--foreground)]">
                    {classroom.topic}
                  </div>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${statusClasses(classroom.status, classroom.sync_status)}`}
                  >
                    {statusLabel(classroom.status, classroom.sync_status)}
                  </span>
                </div>
                {classroom.goal ? (
                  <div className="mt-1 text-[12px] text-[var(--muted-foreground)]">
                    {classroom.goal}
                  </div>
                ) : null}
                {classroom.error_message ? (
                  <div className="mt-2 text-[12px] text-rose-600 dark:text-rose-300">
                    {classroom.error_message}
                  </div>
                ) : null}
                {result.teacher_summary ? (
                  <div className="mt-3 rounded-xl bg-[var(--secondary)]/55 px-3 py-2 text-[12px] text-[var(--foreground)]">
                    <div className="font-medium">{t("Class summary")}</div>
                    <div className="mt-1 whitespace-pre-wrap text-[var(--muted-foreground)]">
                      {result.teacher_summary}
                    </div>
                    {Array.isArray(result.weak_concepts) && result.weak_concepts.length ? (
                      <div className="mt-2 text-[11px] text-[var(--muted-foreground)]">
                        {t("Weak concepts")}: {result.weak_concepts.join(", ")}
                      </div>
                    ) : null}
                    {Array.isArray(result.recommended_next_steps) &&
                    result.recommended_next_steps.length ? (
                      <div className="mt-2 text-[11px] text-[var(--muted-foreground)]">
                        {t("Next steps")}: {result.recommended_next_steps.join(" · ")}
                      </div>
                    ) : null}
                  </div>
                ) : classroom.status === "succeeded" || classroom.status === "completed" ? (
                  <div className="mt-3 text-[12px] text-[var(--muted-foreground)]">
                    {t("Classroom ready. Waiting for lesson result sync to show the summary card.")}
                  </div>
                ) : null}
                <div className="mt-3 flex flex-wrap gap-2">
                  {isReady ? (
                    <button
                      type="button"
                      onClick={() => window.open(classroom.classroom_url, "_blank", "noopener,noreferrer")}
                      className="inline-flex items-center gap-1.5 rounded-full bg-[var(--foreground)] px-3 py-1.5 text-[12px] font-medium text-[var(--background)] transition-opacity hover:opacity-90"
                    >
                      <ExternalLink size={13} strokeWidth={1.8} />
                      {t("Open classroom")}
                    </button>
                  ) : null}
                  {isPolling ? (
                    <button
                      type="button"
                      onClick={() => onRefreshJob(classroom.job_id)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-[var(--border)] px-3 py-1.5 text-[12px] font-medium text-[var(--foreground)] transition-colors hover:bg-[var(--secondary)]"
                    >
                      <RefreshCcw size={13} strokeWidth={1.8} />
                      {t("Refresh")}
                    </button>
                  ) : null}
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
