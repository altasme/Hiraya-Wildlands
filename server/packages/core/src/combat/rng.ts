// Seeded named RNG streams (ENG-008). xoshiro128** (Blackman/Vigna), each stream seeded from the battle seed and
// its name through splitmix32. State is four uint32 per stream and lives inside BattleState, so a battle resumes
// and replays exactly (TECHNICAL_ARCHITECTURE §5). Integer math only.
import { RNG_STREAMS, type Rng, type RngState } from "./types.ts";

function splitmix32(a: number): () => number {
  let s = a >>> 0;
  return () => {
    s = (s + 0x9e3779b9) >>> 0;
    let z = s;
    z = Math.imul(z ^ (z >>> 16), 0x85ebca6b) >>> 0;
    z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35) >>> 0;
    return (z ^ (z >>> 16)) >>> 0;
  };
}

function nameHash(name: string): number {
  let h = 0x811c9dc5;   // FNV-1a
  for (let i = 0; i < name.length; i++) h = Math.imul(h ^ name.charCodeAt(i), 0x01000193) >>> 0;
  return h;
}

export function seedStreams(seed: number): RngState {
  const out: RngState = {};
  for (const name of RNG_STREAMS) {
    const sm = splitmix32((seed >>> 0) ^ nameHash(name));
    out[name] = [sm(), sm(), sm(), sm()];
  }
  return out;
}

const rotl = (x: number, k: number): number => ((x << k) | (x >>> (32 - k))) >>> 0;

function nextU32(s: [number, number, number, number]): number {
  const result = Math.imul(rotl(Math.imul(s[1], 5) >>> 0, 7), 9) >>> 0;
  const t = (s[1] << 9) >>> 0;
  s[2] = (s[2] ^ s[0]) >>> 0;
  s[3] = (s[3] ^ s[1]) >>> 0;
  s[1] = (s[1] ^ s[2]) >>> 0;
  s[0] = (s[0] ^ s[3]) >>> 0;
  s[2] = (s[2] ^ t) >>> 0;
  s[3] = rotl(s[3], 11);
  return result;
}

/** An Rng that advances the stream positions held in `state` (mutates it). */
export function stateRng(state: RngState): Rng {
  return {
    roll(stream, n) {
      const s = state[stream];
      if (!s) throw new Error(`unknown RNG stream ${stream}`);
      if (!Number.isInteger(n) || n < 1 || n > 0x1_0000_0000) throw new Error(`roll(${n}): n must be an integer in 1..2^32`);
      const limit = 0x1_0000_0000 - (0x1_0000_0000 % n);   // rejection sampling: no modulo bias
      let x = nextU32(s);
      while (x >= limit) x = nextU32(s);
      return x % n;
    },
  };
}
