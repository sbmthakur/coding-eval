/**
 * Debounced autosave for the document editor.
 *
 * Every keystroke calls `schedule(doc)`. Once the user has paused for
 * `delayMs`, the latest document is written with `save`. Saves must never run
 * concurrently — the backend rejects overlapping writes for the same document.
 */
export interface AutoSaverOptions<T> {
  save: (value: T) => Promise<void>;
  delayMs: number;
  onError?: (err: unknown) => void;
}

export class AutoSaver<T> {
  private readonly save: (value: T) => Promise<void>;
  private readonly delayMs: number;
  private readonly onError: (err: unknown) => void;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private pending: { value: T } | null = null;
  private inFlight: Promise<void> | null = null;
  saves = 0;

  constructor(opts: AutoSaverOptions<T>) {
    this.save = opts.save;
    this.delayMs = opts.delayMs;
    this.onError = opts.onError ?? (() => {});
  }

  /** Queue `value` to be saved once input pauses for `delayMs`. */
  schedule(value: T): void {
    this.pending = { value };
    if (this.timer !== null) clearTimeout(this.timer);
    this.timer = setTimeout(() => {
      this.timer = null;
      void this.run();
    }, this.delayMs);
  }

  /** True while there is unsaved or in-flight work. */
  get busy(): boolean {
    return this.pending !== null || this.inFlight !== null || this.timer !== null;
  }

  private async run(): Promise<void> {
    if (this.inFlight) return;
    const next = this.pending;
    if (next === null) return;
    this.pending = null;
    this.inFlight = this.save(next.value);
    try {
      await this.inFlight;
      this.saves++;
      this.inFlight = null;
    } catch (err) {
      this.onError(err);
    }
  }

  /** Save any pending value now. Resolves once it has been written. */
  async flush(): Promise<void> {
    if (this.timer !== null) {
      clearTimeout(this.timer);
      this.timer = null;
    }
    await this.run();
  }
}
