export interface Deferred {
  promise: Promise<void>;
  resolve: () => void;
  reject: (err: unknown) => void;
}

export function deferred(): Deferred {
  let resolve!: () => void;
  let reject!: (err: unknown) => void;
  const promise = new Promise<void>((res, rej) => {
    resolve = res;
    reject = rej;
  });
  return { promise, resolve, reject };
}

/** A save function whose calls stay pending until the test settles them. */
export function controlledSave<T>() {
  const calls: { value: T; done: Deferred }[] = [];
  let active = 0;
  let maxActive = 0;
  const save = (value: T): Promise<void> => {
    const done = deferred();
    calls.push({ value, done });
    active++;
    maxActive = Math.max(maxActive, active);
    return done.promise.finally(() => {
      active--;
    });
  };
  return {
    save,
    calls,
    get maxActive() {
      return maxActive;
    },
    saved: () => calls.map((c) => c.value),
  };
}

export const tick = (ms = 0) => new Promise<void>((r) => setTimeout(r, ms));

/** Wait until `cond` holds, polling on the macrotask queue. */
export async function until(cond: () => boolean, ms = 500): Promise<void> {
  const end = Date.now() + ms;
  while (!cond()) {
    if (Date.now() > end) throw new Error("condition not met in time");
    await tick(1);
  }
}
