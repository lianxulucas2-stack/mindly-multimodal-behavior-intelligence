"use client";

import { use, useEffect } from "react";
import { Dashboard } from "@/components/Dashboard";
import { NotDiagnosticBanner } from "@/components/ui";
import { useStudents } from "@/lib/store";

export default function StudentByIdPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { setCurrentId, currentId } = useStudents();

  useEffect(() => {
    if (id && id !== currentId) setCurrentId(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  return (
    <div className="space-y-5">
      <NotDiagnosticBanner />
      <Dashboard studentId={id} />
    </div>
  );
}
