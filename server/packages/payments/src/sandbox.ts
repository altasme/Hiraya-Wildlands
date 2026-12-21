// SandboxProvider (ENG-007, M0/VS-1): a fake provider for development and tests. NEVER moves real money.
// Webhooks are signed with HMAC-SHA256 over the raw body, header "x-sandbox-signature", so the same
// verify-then-trust path is exercised as with a real provider.
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";
import type { Checkout, CheckoutRequest, PaymentProvider, ProviderStatus, WebhookEvent, WebhookKind } from "./types.ts";

const KINDS: readonly string[] = ["paid", "failed", "expired", "refunded"];

export class SandboxProvider implements PaymentProvider {
  readonly id = "sandbox";
  private readonly secret: string;
  private readonly now: () => Date;
  private readonly state = new Map<string, { status: ProviderStatus; amount: number }>();
  private seq = 0;
  constructor(secret: string, now: () => Date = () => new Date()) {
    if (secret.length < 16) throw new Error("sandbox webhook secret must be at least 16 characters");
    this.secret = secret;
    this.now = now;
  }

  async createCheckout(p: CheckoutRequest): Promise<Checkout> {
    const providerRef = `sbx_${randomBytes(9).toString("hex")}`;
    this.state.set(providerRef, { status: "pending", amount: p.amountCentavos });
    return { providerRef, checkoutUrl: `sandbox://pay/${providerRef}`, expiresAt: new Date(this.now().getTime() + 30 * 60_000) };
  }

  verifyWebhook(headers: Record<string, string>, rawBody: Buffer): WebhookEvent | null {
    const got = Buffer.from(headers["x-sandbox-signature"] ?? "", "hex");
    const want = createHmac("sha256", this.secret).update(rawBody).digest();
    if (got.length !== want.length || !timingSafeEqual(got, want)) return null;
    try {
      const e = JSON.parse(rawBody.toString("utf8")) as Partial<WebhookEvent>;
      if (typeof e.id !== "string" || typeof e.providerRef !== "string" || typeof e.currency !== "string"
        || !KINDS.includes(String(e.kind)) || !Number.isSafeInteger(e.amountCentavos)) return null;
      return { id: e.id, kind: e.kind as WebhookKind, providerRef: e.providerRef, amountCentavos: e.amountCentavos!, currency: e.currency };
    } catch {
      return null;
    }
  }

  async getStatus(providerRef: string): Promise<ProviderStatus> {
    const s = this.state.get(providerRef);
    if (!s) throw new Error(`sandbox: unknown providerRef ${providerRef}`);
    return s.status;
  }

  async refund(providerRef: string, amountCentavos: number): Promise<{ refunded: boolean }> {
    const s = this.state.get(providerRef);
    if (!s || s.status !== "paid" || amountCentavos > s.amount) return { refunded: false };
    s.status = "refunded";
    return { refunded: true };
  }

  /** Test and dev helper: the signed webhook the "provider" would send, and the provider-side state change. */
  simulate(providerRef: string, kind: WebhookKind, over: Partial<WebhookEvent> = {}): { headers: Record<string, string>; rawBody: Buffer } {
    const s = this.state.get(providerRef);
    if (s) s.status = kind;
    const event: WebhookEvent = {
      id: `evt_${++this.seq}_${randomBytes(4).toString("hex")}`, kind, providerRef, amountCentavos: s?.amount ?? 0, currency: "PHP", ...over,
    };
    return this.sign(JSON.stringify(event));
  }

  sign(body: string): { headers: Record<string, string>; rawBody: Buffer } {
    const rawBody = Buffer.from(body, "utf8");
    return { headers: { "x-sandbox-signature": createHmac("sha256", this.secret).update(rawBody).digest("hex") }, rawBody };
  }
}
