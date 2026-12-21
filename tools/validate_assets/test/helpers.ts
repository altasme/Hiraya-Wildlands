import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { crc32, deflateSync } from "node:zlib";
import { afterEach } from "vitest";

export const DATA = join(import.meta.dirname, "..", "..", "..", "data");

function chunk(type: string, data: Buffer): Buffer {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type, "ascii"), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body) >>> 0);
  return Buffer.concat([len, body, crc]);
}
/** An RGBA PNG; `alpha(x, y)` gives each pixel's alpha (default fully opaque inside a transparent 4 px border). */
export function png(w: number, h: number, opts: { alpha?: (x: number, y: number) => number; colorType?: number; filter?: number } = {}): Buffer {
  const colorType = opts.colorType ?? 6;
  const bpp = colorType === 6 ? 4 : 3;
  const alpha = opts.alpha ?? ((x, y) => (x >= 4 && y >= 4 && x < w - 4 && y < h - 4 ? 255 : 0));
  const filter = opts.filter ?? 0;
  const rows: Buffer[] = [];
  const prev = Buffer.alloc(w * bpp);
  let last = prev;
  for (let y = 0; y < h; y++) {
    const row = Buffer.alloc(w * bpp);
    for (let x = 0; x < w; x++) { row[x * bpp] = 200; row[x * bpp + 1] = (x * 7) & 255; row[x * bpp + 2] = (y * 3) & 255; if (bpp === 4) row[x * bpp + 3] = alpha(x, y); }
    const enc = Buffer.alloc(w * bpp);
    for (let i = 0; i < row.length; i++) {
      const a = i >= bpp ? row[i - bpp]! : 0, b = last[i]!;
      enc[i] = filter === 1 ? row[i]! - a : filter === 2 ? row[i]! - b : filter === 3 ? row[i]! - ((a + b) >> 1) : row[i]!;
    }
    rows.push(Buffer.concat([Buffer.from([filter]), enc]));
    last = row;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = colorType; ihdr[12] = 0;
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(Buffer.concat(rows))), chunk("IEND", Buffer.alloc(0))]);
}

const dirs: string[] = [];
afterEach(() => { for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true }); });

/** A temp assets folder; `files` maps relative path to content. */
export function assetsDir(files: Record<string, Buffer | string>): string {
  const dir = mkdtempSync(join(tmpdir(), "hw-assets-"));
  dirs.push(dir);
  for (const [rel, content] of Object.entries(files)) {
    const p = join(dir, rel);
    mkdirSync(dirname(p), { recursive: true });
    writeFileSync(p, content);
  }
  return dir;
}
