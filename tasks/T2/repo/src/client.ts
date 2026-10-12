/**
 * Thin JSON client used by the sync worker to talk to the catalogue API.
 *
 * `fetch` and `sleep` are injectable so tests never touch the network or the
 * clock.
 */
export interface ResponseLike {
  status: number;
  headers: { get(name: string): string | null };
  json(): Promise<unknown>;
  text(): Promise<string>;
}

export type FetchLike = (url: string, init?: { method?: string; headers?: Record<string, string>; body?: string }) => Promise<ResponseLike>;

export class HttpError extends Error {
  readonly status: number;
  readonly body: string;
  constructor(status: number, body: string, url: string) {
    super(`HTTP ${status} from ${url}`);
    this.name = "HttpError";
    this.status = status;
    this.body = body;
  }
}

export interface ClientOptions {
  baseUrl: string;
  token?: string;
  fetch?: FetchLike;
  sleep?: (ms: number) => Promise<void>;
}

const realSleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

export class Client {
  private readonly baseUrl: string;
  private readonly token: string | undefined;
  private readonly fetchImpl: FetchLike;
  private readonly sleep: (ms: number) => Promise<void>;

  constructor(opts: ClientOptions) {
    this.baseUrl = opts.baseUrl.replace(/\/+$/, "");
    this.token = opts.token;
    this.fetchImpl = opts.fetch ?? (globalThis.fetch as unknown as FetchLike);
    this.sleep = opts.sleep ?? realSleep;
  }

  private headers(): Record<string, string> {
    const h: Record<string, string> = { accept: "application/json" };
    if (this.token) h.authorization = `Bearer ${this.token}`;
    return h;
  }

  async request(method: string, path: string, body?: unknown): Promise<unknown> {
    const url = `${this.baseUrl}/${path.replace(/^\/+/, "")}`;
    const init = {
      method,
      headers: body === undefined ? this.headers() : { ...this.headers(), "content-type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    };
    const res = await this.fetchImpl(url, init);
    if (res.status < 200 || res.status >= 300) {
      throw new HttpError(res.status, await res.text(), url);
    }
    return res.status === 204 ? null : res.json();
  }

  getJson(path: string): Promise<unknown> {
    return this.request("GET", path);
  }

  postJson(path: string, body: unknown): Promise<unknown> {
    return this.request("POST", path, body);
  }
}
