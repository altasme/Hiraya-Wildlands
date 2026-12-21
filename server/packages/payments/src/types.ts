// Payments package interfaces (ENG-007). TECHNICAL_ARCHITECTURE §9. A provider is an adapter: it never decides
// prices or what the player receives; the server does.
export type ProviderStatus = "pending" | "paid" | "failed" | "expired" | "refunded";

export interface CheckoutRequest { purchaseId: string; accountId: string; skuId: string; amountCentavos: number; currency: "PHP" }
export interface Checkout { providerRef: string; checkoutUrl: string; expiresAt: Date }

export type WebhookKind = "paid" | "failed" | "expired" | "refunded";
export interface WebhookEvent { id: string; kind: WebhookKind; providerRef: string; amountCentavos: number; currency: string }

export interface PaymentProvider {
  readonly id: string;
  createCheckout(p: CheckoutRequest): Promise<Checkout>;
  /** Returns null when the signature is wrong or the body is not a valid event. */
  verifyWebhook(headers: Record<string, string>, rawBody: Buffer): WebhookEvent | null;
  getStatus(providerRef: string): Promise<ProviderStatus>;
  refund(providerRef: string, amountCentavos: number): Promise<{ refunded: boolean }>;
}

/** What the game side must tell the payments code about Beast content (data/beasts is not written yet). */
export interface SpeciesInfo { rarity: string; hp: number; apMax: number }
export interface GameCatalog {
  speciesInfo(speciesId: string): SpeciesInfo | null;
  /** Species a player may pick as their purchased starter (GDD §4.6, D-23 PROPOSED). */
  starterSpecies(): readonly string[];
}
/** Default until DES delivers Beast data: starter and taming purchases are refused as not configured. */
export const NO_BEAST_DATA: GameCatalog = { speciesInfo: () => null, starterSpecies: () => [] };
