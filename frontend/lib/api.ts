import { z } from "zod";

/**
 * Typed fetch wrapper. All requests go to same-origin `/api/*`, which Next.js rewrites to
 * the FastAPI backend (see next.config.ts) so auth cookies stay first-party.
 */

const errorEnvelope = z.object({
  error: z.object({
    code: z.string(),
    message: z.string(),
    details: z.record(z.string(), z.unknown()).default({}),
  }),
});

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly code: string,
    message: string,
    public readonly details: Record<string, unknown> = {},
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export async function apiFetch<T>(
  path: string,
  schema: z.ZodType<T>,
  init?: RequestInit,
): Promise<T> {
  const res = await fetch(path, {
    ...init,
    credentials: "include",
    headers: { Accept: "application/json", ...init?.headers },
  });
  const body: unknown = await res.json().catch(() => null);

  if (!res.ok) {
    const parsed = errorEnvelope.safeParse(body);
    if (parsed.success) {
      const { code, message, details } = parsed.data.error;
      throw new ApiError(res.status, code, message, details);
    }
    throw new ApiError(res.status, `HTTP_${res.status}`, res.statusText || "Request failed");
  }
  return schema.parse(body);
}

export const healthSchema = z.object({
  status: z.literal("ok"),
  service: z.string(),
  environment: z.string(),
});
export type Health = z.infer<typeof healthSchema>;

export const getHealth = () => apiFetch("/api/health", healthSchema);
