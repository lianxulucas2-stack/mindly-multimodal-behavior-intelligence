// Thin fetch wrapper around the FastAPI backend. All calls run client-side,
// so the production build never depends on the API being up.

export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE?.replace(/\/$/, "") || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

/** Filename-safe key for the bundled demo snapshot of a GET path. */
export function demoKey(path: string): string {
  return path.replace(/^\//, "").replace(/[/?&=]/g, "_") + ".json";
}

async function demoFallback<T>(path: string): Promise<T> {
  // Static snapshot bundled in public/demo/ — lets the whole UI render in
  // preview environments (v0, Vercel) where the FastAPI backend isn't running.
  const res = await fetch(`/demo/${demoKey(path)}`, { cache: "force-cache" });
  if (!res.ok) throw new ApiError(503, `Backend unreachable and no demo snapshot for ${path}`);
  return res.json();
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
      cache: "no-store",
    });
  } catch {
    // Network error = no backend. GETs fall back to the bundled demo data.
    if (!init?.method || init.method === "GET") return demoFallback<T>(path);
    throw new ApiError(503, "Backend unreachable — demo mode is read-only (uploads and reviews need the FastAPI backend).");
  }
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      /* ignore */
    }
    throw new ApiError(res.status, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) }),
  postForm: async <T>(path: string, form: FormData): Promise<T> => {
    const res = await fetch(`${API_BASE}${path}`, { method: "POST", body: form, cache: "no-store" });
    if (!res.ok) throw new ApiError(res.status, await res.text());
    return res.json();
  },
};
