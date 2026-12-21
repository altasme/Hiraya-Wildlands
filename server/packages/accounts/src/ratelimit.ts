// Fixed-window rate limiter (ENG-006a). In-memory: correct for ONE API process (VS-1); a multi-process
// deployment needs a shared store (KI-ENG-010).
export class RateLimiter {
  private readonly hits = new Map<string, { start: number; n: number }>();
  private readonly max: number;
  private readonly windowMs: number;
  private readonly now: () => number;
  constructor(max: number, windowMs: number, now: () => number = Date.now) {
    this.max = max;
    this.windowMs = windowMs;
    this.now = now;
  }
  /** Counts one attempt for `key`; returns false when the key is over its limit for the current window. */
  allow(key: string): boolean {
    const t = this.now();
    const h = this.hits.get(key);
    if (!h || t - h.start >= this.windowMs) {
      if (this.hits.size > 10_000) this.sweep(t);
      this.hits.set(key, { start: t, n: 1 });
      return true;
    }
    h.n += 1;
    return h.n <= this.max;
  }
  private sweep(t: number): void {
    for (const [k, h] of this.hits) if (t - h.start >= this.windowMs) this.hits.delete(k);
  }
}
