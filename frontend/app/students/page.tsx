"use client";

import { Dashboard } from "@/components/Dashboard";
import { StudentScope } from "@/components/StudentScope";
import { NotDiagnosticBanner } from "@/components/ui";

export default function StudentsPage() {
  return (
    <div className="space-y-5">
      <NotDiagnosticBanner />
      <StudentScope>{(sid) => <Dashboard studentId={sid} />}</StudentScope>
    </div>
  );
}
