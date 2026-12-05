import { initData } from "./telegram";

const BASE: string = (import.meta.env.VITE_API_BASE as string | undefined) ?? "";

export class ApiError extends Error {
  status: number;
  code: string;
  extra: Record<string, unknown>;

  constructor(status: number, code: string, message: string, extra: Record<string, unknown> = {}) {
    super(message);
    this.status = status;
    this.code = code;
    this.extra = extra;
  }

  /** Access problems that should open the paywall. */
  get isPaywall(): boolean {
    return this.status === 402;
  }
}

async function parseError(res: Response): Promise<ApiError> {
  let code = "error";
  let message = `Request failed (${res.status})`;
  let extra: Record<string, unknown> = {};
  try {
    const body = await res.json();
    const detail = body?.detail;
    if (typeof detail === "string") {
      message = detail;
    } else if (Array.isArray(detail)) {
      code = "validation";
      message = detail.map((d: { msg?: string }) => d.msg).filter(Boolean).join("; ") || message;
    } else if (detail && typeof detail === "object") {
      code = detail.code ?? code;
      message = detail.message ?? message;
      extra = detail;
    }
  } catch {
    /* non-JSON error */
  }
  return new ApiError(res.status, code, message, extra);
}

async function raw(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  headers.set("Authorization", `tma ${initData}`);
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, { ...init, headers });
  } catch {
    throw new ApiError(0, "network", "Network error. Check your connection and try again.");
  }
  if (!res.ok) throw await parseError(res);
  return res;
}

async function json<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await raw(path, init);
  return (await res.json()) as T;
}

export const api = {
  get: <T>(path: string) => json<T>(path),
  post: <T>(path: string, body?: unknown) =>
    json<T>(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  put: <T>(path: string, body: unknown) =>
    json<T>(path, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
  upload: <T>(path: string, form: FormData) => json<T>(path, { method: "POST", body: form }),
  blob: async (path: string): Promise<Blob> => (await raw(path)).blob(),
};
