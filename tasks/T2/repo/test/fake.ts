import type { FetchLike, ResponseLike } from "../src/client.ts";

export type Step = number | { status: number; body?: unknown; headers?: Record<string, string> } | Error;

/** A fetch that replays `steps` in order: a status, a full response, or a thrown error. */
export function scriptedFetch(steps: Step[]) {
  const calls: { url: string; method?: string; headers?: Record<string, string>; body?: string }[] = [];
  const fetch: FetchLike = async (url, init) => {
    calls.push({ url, ...init });
    const step = steps.shift();
    if (step === undefined) throw new Error("scriptedFetch: no more steps");
    if (step instanceof Error) throw step;
    const s = typeof step === "number" ? { status: step } : step;
    const headers = Object.fromEntries(Object.entries(s.headers ?? {}).map(([k, v]) => [k.toLowerCase(), v]));
    const res: ResponseLike = {
      status: s.status,
      headers: { get: (name) => headers[name.toLowerCase()] ?? null },
      json: async () => s.body ?? {},
      text: async () => JSON.stringify(s.body ?? {}),
    };
    return res;
  };
  return { fetch, calls };
}

/** A sleep that records requested delays and resolves immediately. */
export function recordingSleep() {
  const delays: number[] = [];
  const sleep = async (ms: number) => {
    delays.push(ms);
  };
  return { sleep, delays };
}
