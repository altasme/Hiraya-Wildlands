// Password hashing (ENG-006a). argon2id from node:crypto, no dependency. Parameters = OWASP minimum
// (19 MiB, 2 passes, 1 lane) (D-ENG-019, PROPOSED). The stored string carries its own parameters,
// so they can be raised later and old hashes still verify.
import { argon2, randomBytes, timingSafeEqual } from "node:crypto";

const MEMORY_KIB = 19456;
const PASSES = 2;
const PARALLELISM = 1;
const TAG = 32;

function derive(password: string, salt: Buffer, m: number, t: number, p: number, tag: number): Promise<Buffer> {
  return new Promise((resolve, reject) => {
    argon2("argon2id", { message: Buffer.from(password, "utf8"), nonce: salt, parallelism: p, tagLength: tag, memory: m, passes: t },
      (err, key) => (err ? reject(err) : resolve(Buffer.from(key))));
  });
}

export async function hashPassword(password: string): Promise<string> {
  const salt = randomBytes(16);
  const key = await derive(password, salt, MEMORY_KIB, PASSES, PARALLELISM, TAG);
  return `argon2id$m=${MEMORY_KIB},t=${PASSES},p=${PARALLELISM}$${salt.toString("base64url")}$${key.toString("base64url")}`;
}

export async function verifyPassword(password: string, stored: string): Promise<boolean> {
  const m = /^argon2id\$m=(\d+),t=(\d+),p=(\d+)\$([\w-]+)\$([\w-]+)$/.exec(stored);
  if (!m) return false;
  const [, mem, t, p, salt, key] = m;
  const expected = Buffer.from(key!, "base64url");
  const actual = await derive(password, Buffer.from(salt!, "base64url"), Number(mem), Number(t), Number(p), expected.length);
  return actual.length === expected.length && timingSafeEqual(actual, expected);
}

/** A valid hash of a random password, used to spend the same time when the account does not exist. */
export const DUMMY_HASH_PROMISE: Promise<string> = hashPassword(randomBytes(16).toString("hex"));
