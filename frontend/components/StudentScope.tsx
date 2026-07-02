"use client";

import { useStudents } from "@/lib/store";
import { ErrorState, Loading } from "./ui";

/** Renders children with the currently-selected student id, or a fallback. */
export function StudentScope({
  children,
}: {
  children: (studentId: string, name: string) => React.ReactNode;
}) {
  const { current, loading, error } = useStudents();
  if (error) return <ErrorState message={error} />;
  if (loading || !current) return <Loading label="Loading students…" />;
  return <>{children(current.student_id, current.name)}</>;
}

export function PageHeader({ title, subtitle }: { title: string; subtitle?: string }) {
  const { current } = useStudents();
  return (
    <div className="mb-6">
      <h1 className="text-2xl font-semibold text-ink">{title}</h1>
      {subtitle && <p className="mt-1 text-sm text-ink-faint">{subtitle}</p>}
      {current && (
        <p className="mt-1 text-xs text-ink-faint">
          Viewing <span className="font-medium text-ink-soft">{current.name}</span> — change with the
          picker in the top bar.
        </p>
      )}
    </div>
  );
}
