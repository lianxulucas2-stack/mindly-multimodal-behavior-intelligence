"use client";

import { useStudents } from "@/lib/store";

export function StudentPicker() {
  const { students, currentId, setCurrentId, loading } = useStudents();

  if (loading) return <div className="h-9 w-56 animate-pulse rounded-lg bg-surface-sunk" />;
  if (!students.length) return null;

  return (
    <label className="flex items-center gap-2 text-sm">
      <span className="hidden text-ink-faint sm:inline">Student</span>
      <select
        className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-ink shadow-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
        value={currentId ?? ""}
        onChange={(e) => setCurrentId(e.target.value)}
      >
        {students.map((s) => (
          <option key={s.student_id} value={s.student_id}>
            {s.name} · age {s.age} · {s.focus_areas[0]?.replace("_", " ")}
          </option>
        ))}
      </select>
    </label>
  );
}
