// Accounts and sessions service (ENG-006a). TECHNICAL_ARCHITECTURE §13, D-ENG-019 (PROPOSED).
// Pure of HTTP: the API layer maps AuthError to status codes. Connects as hiraya_app.
import { randomUUID } from "node:crypto";
import type pg from "pg";
import { DUMMY_HASH_PROMISE, hashPassword, verifyPassword } from "./passwords.ts";
import {
  ACCESS_TTL_SECONDS, REFRESH_TTL_SECONDS, hashRefreshToken, newRefreshToken, signAccessToken, verifyAccessToken,
} from "./tokens.ts";
import { checkAppearance, checkGuestEmail, checkPassword, checkTamerName, normalizeEmail, type Appearance, type NameRules } from "./validation.ts";

export class AuthError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}

export interface AccountsConfig {
  accessSecret: string;
  nameRules: NameRules;
  /** Optional allowed option ids per appearance field (DES/ART content, R-ENG-005). */
  appearanceOptions?: Partial<Record<keyof Appearance, readonly string[]>>;
  /** Where a new Tamer starts. PLACEHOLDERS until DES defines the VS-1 region (Q-W-region); not game content. */
  start: { regionId: string; x: number; y: number };
  now?: () => Date;
}

export interface TokenPair { accessToken: string; refreshToken: string; accessExpiresIn: number }
export interface TamerView { id: string; name: string; appearance: Appearance; regionId: string; x: number; y: number }
export interface MeView { account: { id: string; email: string; verificationStatus: string }; tamer: TamerView | null }
export interface AuthContext { accountId: string; sessionId: string }

type Db = pg.Pool | pg.PoolClient;

export class AccountsService {
  private readonly pool: pg.Pool;
  private readonly cfg: AccountsConfig;
  private readonly now: () => Date;
  constructor(pool: pg.Pool, cfg: AccountsConfig) {
    this.pool = pool;
    this.cfg = cfg;
    this.now = cfg.now ?? (() => new Date());
  }

  async register(emailRaw: unknown, passwordRaw: unknown, guest = false): Promise<TokenPair & { accountId: string }> {
    const email = normalizeEmail(emailRaw);
    checkGuestEmail(email, guest);
    const password = checkPassword(passwordRaw, email);
    const hash = await hashPassword(password);
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      let id: string;
      try {
        id = (await client.query<{ id: string }>("INSERT INTO accounts (email, password_hash, is_guest) VALUES ($1, $2, $3) RETURNING id", [email, hash, guest])).rows[0]!.id;
      } catch (err) {
        if ((err as { code?: string }).code === "23505") throw new AuthError("email_taken", 409, "that email is already registered");
        throw err;
      }
      const tokens = await this.openSession(client, id);
      await client.query("COMMIT");
      return { ...tokens, accountId: id };
    } catch (err) {
      await client.query("ROLLBACK").catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async login(emailRaw: unknown, passwordRaw: unknown): Promise<TokenPair & { accountId: string }> {
    const bad = new AuthError("invalid_credentials", 401, "wrong email or password");
    if (typeof emailRaw !== "string" || typeof passwordRaw !== "string" || passwordRaw.length > 128) throw bad;
    const email = emailRaw.trim().toLowerCase();
    const r = await this.pool.query<{ id: string; password_hash: string; status: string }>(
      "SELECT id, password_hash, status FROM accounts WHERE email = $1", [email]);
    const row = r.rows[0];
    // Same work whether or not the account exists, so response time does not reveal registered emails.
    const ok = await verifyPassword(passwordRaw, row ? row.password_hash : await DUMMY_HASH_PROMISE);
    if (!row || !ok) throw bad;
    if (row.status !== "active") throw new AuthError("account_unavailable", 403, "this account cannot sign in");
    const client = await this.pool.connect();
    try {
      return { ...(await this.openSession(client, row.id)), accountId: row.id };
    } finally {
      client.release();
    }
  }

  /**
   * Rotates the refresh token. Presenting an already-used (revoked) token is treated as theft: every session of
   * that account is revoked (D-ENG-019).
   */
  async refresh(refreshToken: unknown): Promise<TokenPair> {
    const bad = new AuthError("invalid_refresh_token", 401, "sign in again");
    if (typeof refreshToken !== "string" || refreshToken.length > 200) throw bad;
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      const r = await client.query<{ id: string; account_id: string; revoked_at: Date | null; expires_at: Date; status: string }>(
        `SELECT s.id, s.account_id, s.revoked_at, s.expires_at, a.status FROM sessions s JOIN accounts a ON a.id = s.account_id
         WHERE s.token_hash = $1 FOR UPDATE OF s`, [hashRefreshToken(refreshToken)]);
      const s = r.rows[0];
      if (!s) throw bad;
      if (s.revoked_at) {
        await client.query("UPDATE sessions SET revoked_at = now() WHERE account_id = $1 AND revoked_at IS NULL", [s.account_id]);
        await client.query("COMMIT");
        throw bad;
      }
      if (s.expires_at <= this.now() || s.status !== "active") {
        await client.query("ROLLBACK");
        throw bad;
      }
      await client.query("UPDATE sessions SET revoked_at = now() WHERE id = $1", [s.id]);
      const tokens = await this.openSession(client, s.account_id);
      await client.query("COMMIT");
      return tokens;
    } catch (err) {
      await client.query("ROLLBACK").catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async logout(ctx: AuthContext): Promise<void> {
    await this.pool.query("UPDATE sessions SET revoked_at = now() WHERE id = $1 AND revoked_at IS NULL", [ctx.sessionId]);
  }

  /** Verifies the access token AND that its session is still live (so logout takes effect at once). */
  async authenticate(accessToken: string | null): Promise<AuthContext> {
    const bad = new AuthError("unauthorized", 401, "missing or invalid access token");
    if (!accessToken) throw bad;
    const claims = verifyAccessToken(accessToken, this.cfg.accessSecret, Math.floor(this.now().getTime() / 1000));
    if (!claims) throw bad;
    const r = await this.pool.query(
      `SELECT 1 FROM sessions s JOIN accounts a ON a.id = s.account_id
       WHERE s.id = $1 AND s.account_id = $2 AND s.revoked_at IS NULL AND s.expires_at > $3 AND a.status = 'active'`,
      [claims.sid, claims.aid, this.now()]);
    if (r.rowCount === 0) throw bad;
    return { accountId: claims.aid, sessionId: claims.sid };
  }

  async me(ctx: AuthContext): Promise<MeView> {
    const a = await this.pool.query<{ id: string; email: string; verification_status: string }>(
      "SELECT id, email, verification_status FROM accounts WHERE id = $1", [ctx.accountId]);
    const t = await this.pool.query<TamerRow>("SELECT id, name, appearance, region_id, pos_x, pos_y FROM tamers WHERE account_id = $1", [ctx.accountId]);
    const acc = a.rows[0]!;
    return {
      account: { id: acc.id, email: acc.email, verificationStatus: acc.verification_status },
      tamer: t.rows[0] ? toTamer(t.rows[0]) : null,
    };
  }

  async nameAvailable(nameRaw: unknown): Promise<boolean> {
    const name = checkTamerName(nameRaw, this.cfg.nameRules);
    return (await this.pool.query("SELECT 1 FROM tamers WHERE name = $1", [name])).rowCount === 0;
  }

  async createTamer(ctx: AuthContext, nameRaw: unknown, appearanceRaw: unknown): Promise<TamerView> {
    const name = checkTamerName(nameRaw, this.cfg.nameRules);
    const appearance = checkAppearance(appearanceRaw, this.cfg.appearanceOptions);
    try {
      const r = await this.pool.query<TamerRow>(
        `INSERT INTO tamers (account_id, name, appearance, region_id, pos_x, pos_y) VALUES ($1, $2, $3, $4, $5, $6)
         RETURNING id, name, appearance, region_id, pos_x, pos_y`,
        [ctx.accountId, name, JSON.stringify(appearance), this.cfg.start.regionId, this.cfg.start.x, this.cfg.start.y]);
      return toTamer(r.rows[0]!);
    } catch (err) {
      const e = err as { code?: string; constraint?: string };
      if (e.code === "23505") {
        if (e.constraint?.includes("account_id")) throw new AuthError("tamer_exists", 409, "this account already has a Tamer");
        throw new AuthError("name_taken", 409, "that name is taken");
      }
      throw err;
    }
  }

  private async openSession(db: Db, accountId: string): Promise<TokenPair> {
    const { token, hash } = newRefreshToken();
    const t = this.now();
    const sid = randomUUID();
    await db.query("INSERT INTO sessions (id, account_id, token_hash, expires_at) VALUES ($1, $2, $3, $4)",
      [sid, accountId, hash, new Date(t.getTime() + REFRESH_TTL_SECONDS * 1000)]);
    const exp = Math.floor(t.getTime() / 1000) + ACCESS_TTL_SECONDS;
    return { accessToken: signAccessToken({ sid, aid: accountId, exp }, this.cfg.accessSecret), refreshToken: token, accessExpiresIn: ACCESS_TTL_SECONDS };
  }
}

interface TamerRow { id: string; name: string; appearance: Appearance; region_id: string; pos_x: number; pos_y: number }
const toTamer = (r: TamerRow): TamerView => ({ id: r.id, name: r.name, appearance: r.appearance, regionId: r.region_id, x: r.pos_x, y: r.pos_y });
