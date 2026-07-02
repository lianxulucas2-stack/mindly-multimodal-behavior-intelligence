"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import type { Student } from "@/types";

interface StudentStore {
  students: Student[];
  loading: boolean;
  error: string | null;
  currentId: string | null;
  current: Student | null;
  setCurrentId: (id: string) => void;
  reload: () => void;
}

const Ctx = createContext<StudentStore | null>(null);
const LS_KEY = "mindly.currentStudent";

export function StudentProvider({ children }: { children: React.ReactNode }) {
  const [students, setStudents] = useState<Student[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentId, setCurrentIdState] = useState<string | null>(null);
  const [nonce, setNonce] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api
      .get<Student[]>("/api/students")
      .then((list) => {
        if (cancelled) return;
        setStudents(list);
        const saved = typeof window !== "undefined" ? localStorage.getItem(LS_KEY) : null;
        const valid = saved && list.some((s) => s.student_id === saved);
        setCurrentIdState(valid ? saved : list[0]?.student_id ?? null);
        setError(null);
      })
      .catch((e) => !cancelled && setError(e.message))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [nonce]);

  const setCurrentId = (id: string) => {
    setCurrentIdState(id);
    if (typeof window !== "undefined") localStorage.setItem(LS_KEY, id);
  };

  const value = useMemo<StudentStore>(
    () => ({
      students,
      loading,
      error,
      currentId,
      current: students.find((s) => s.student_id === currentId) ?? null,
      setCurrentId,
      reload: () => setNonce((n) => n + 1),
    }),
    [students, loading, error, currentId],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useStudents(): StudentStore {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useStudents must be used within StudentProvider");
  return ctx;
}
