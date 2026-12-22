// Input rules (ENG-006a). GDD §3.2: Tamer name unique, 3-16 characters, profanity-filtered (TR).
// Characters, password length and appearance shape are PROPOSED (D-ENG-019).
export class ValidationError extends Error {
  readonly field: string;
  readonly code: string;
  constructor(field: string, code: string, message: string) {
    super(message);
    this.field = field;
    this.code = code;
  }
}

export function normalizeEmail(raw: unknown): string {
  if (typeof raw !== "string") throw new ValidationError("email", "invalid_email", "email must be a string");
  const e = raw.trim().toLowerCase();
  if (e.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) throw new ValidationError("email", "invalid_email", "enter a valid email address");
  return e;
}

/** Email domain of throwaway browser-prototype accounts (D-ENG-067). Only a registration that declares itself a guest may use it; a normal signup may not. */
export const GUEST_EMAIL_DOMAIN = "guest.hiraya.test";

/** A guest registration must use the guest domain; a normal one must not. The flag grants nothing: it only labels the account (accounts.is_guest). */
export function checkGuestEmail(email: string, guest: boolean): void {
  const isGuestDomain = email.endsWith("@" + GUEST_EMAIL_DOMAIN);
  if (isGuestDomain && !guest) throw new ValidationError("email", "email_reserved", "that email domain is reserved");
  if (guest && !isGuestDomain) throw new ValidationError("email", "invalid_email", "a guest registration must use the guest email domain");
}

export function checkPassword(raw: unknown, email: string): string {
  if (typeof raw !== "string") throw new ValidationError("password", "invalid_password", "password must be a string");
  if (raw.length < 8) throw new ValidationError("password", "password_too_short", "password must be at least 8 characters");
  if (raw.length > 128) throw new ValidationError("password", "password_too_long", "password must be at most 128 characters");
  if (raw.toLowerCase() === email) throw new ValidationError("password", "password_is_email", "password must not be your email");
  return raw;
}

const LEET: Record<string, string> = { "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "_": "" };
/** Lowercase, undo common letter swaps, drop separators: used only for the blocked-term check. */
export function foldForFilter(s: string): string {
  return [...s.toLowerCase()].map((ch) => LEET[ch] ?? ch).join("");
}

export interface NameRules { blockedTerms: readonly string[] }

export function checkTamerName(raw: unknown, rules: NameRules): string {
  if (typeof raw !== "string") throw new ValidationError("name", "invalid_name", "name must be a string");
  const name = raw.trim();
  if (name.length < 3 || name.length > 16) throw new ValidationError("name", "name_length", "name must be 3 to 16 characters");
  if (!/^[A-Za-z0-9_]+$/.test(name)) throw new ValidationError("name", "name_characters", "use letters, numbers and underscore only");
  if (/^[0-9_]+$/.test(name)) throw new ValidationError("name", "name_characters", "name needs at least one letter");
  const folded = foldForFilter(name);
  if (rules.blockedTerms.some((t) => t && folded.includes(foldForFilter(t)))) {
    throw new ValidationError("name", "name_not_allowed", "that name is not allowed");
  }
  return name;
}

export const APPEARANCE_KEYS = ["body_type", "skin_tone", "hair_style", "hair_color", "outfit"] as const;
export type Appearance = Record<(typeof APPEARANCE_KEYS)[number], string>;

/**
 * The five GDD §3.2 options, each a stable string id. The option lists are DES/ART content and do not exist yet
 * (R-ENG-005), so with no `allowed` map any well-formed id is accepted; with one, ids must be in it.
 */
export function checkAppearance(raw: unknown, allowed?: Partial<Record<keyof Appearance, readonly string[]>>): Appearance {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) throw new ValidationError("appearance", "invalid_appearance", "appearance must be an object");
  const o = raw as Record<string, unknown>;
  const extra = Object.keys(o).filter((k) => !(APPEARANCE_KEYS as readonly string[]).includes(k));
  if (extra.length) throw new ValidationError("appearance", "invalid_appearance", `unknown appearance field: ${extra[0]}`);
  const out = {} as Appearance;
  for (const k of APPEARANCE_KEYS) {
    const v = o[k];
    if (typeof v !== "string" || !/^[a-z0-9_]{1,40}$/.test(v)) throw new ValidationError("appearance", "invalid_appearance", `${k} must be a stable id such as "hair_ph_01"`);
    if (allowed?.[k] && !allowed[k]!.includes(v)) throw new ValidationError("appearance", "invalid_appearance", `${k} "${v}" is not an available option`);
    out[k] = v;
  }
  return out;
}
