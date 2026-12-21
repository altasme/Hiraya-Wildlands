// Minimal PNG reader for validate_assets (ENG-012): header facts and, when needed, the alpha channel. No dependencies.
import { inflateSync } from "node:zlib";

export interface PngInfo { width: number; height: number; bitDepth: number; colorType: number; interlace: number }
const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

export function readPngInfo(buf: Buffer): PngInfo | { error: string } {
  if (buf.length < 33 || !buf.subarray(0, 8).equals(SIGNATURE)) return { error: "not a PNG file" };
  if (buf.toString("ascii", 12, 16) !== "IHDR") return { error: "PNG has no IHDR chunk first" };
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), bitDepth: buf[24]!, colorType: buf[25]!, interlace: buf[28]! };
}

/** Alpha channel (width*height bytes) of an 8-bit RGBA, non-interlaced PNG. Returns an error string otherwise. */
export function readAlpha(buf: Buffer): { width: number; height: number; alpha: Uint8Array } | { error: string } {
  const info = readPngInfo(buf);
  if ("error" in info) return info;
  if (info.bitDepth !== 8 || info.colorType !== 6) return { error: "alpha needs 8-bit RGBA" };
  if (info.interlace !== 0) return { error: "interlaced PNG" };
  const parts: Buffer[] = [];
  for (let p = 8; p + 8 <= buf.length;) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString("ascii", p + 4, p + 8);
    if (type === "IDAT") parts.push(buf.subarray(p + 8, p + 8 + len));
    if (type === "IEND") break;
    p += 12 + len;
  }
  let raw: Buffer;
  try { raw = inflateSync(Buffer.concat(parts)); } catch { return { error: "corrupt PNG data" }; }
  const { width, height } = info;
  const stride = width * 4;
  if (raw.length !== (stride + 1) * height) return { error: "PNG data has the wrong length" };
  const px = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++) {
    const f = raw[y * (stride + 1)]!;
    const src = y * (stride + 1) + 1, dst = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= 4 ? px[dst + x - 4]! : 0;
      const b = y > 0 ? px[dst - stride + x]! : 0;
      const c = x >= 4 && y > 0 ? px[dst - stride + x - 4]! : 0;
      const v = raw[src + x]!;
      let r: number;
      switch (f) {
        case 0: r = v; break;
        case 1: r = v + a; break;
        case 2: r = v + b; break;
        case 3: r = v + ((a + b) >> 1); break;
        case 4: { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); r = v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c); break; }
        default: return { error: `bad PNG filter ${f}` };
      }
      px[dst + x] = r & 255;
    }
  }
  const alpha = new Uint8Array(width * height);
  for (let i = 0; i < alpha.length; i++) alpha[i] = px[i * 4 + 3]!;
  return { width, height, alpha };
}

/** True if every pixel within `margin` px of the edge is fully transparent. */
export function borderIsTransparent(a: { width: number; height: number; alpha: Uint8Array }, margin: number): boolean {
  for (let y = 0; y < a.height; y++) {
    for (let x = 0; x < a.width; x++) {
      if (x >= margin && x < a.width - margin && y >= margin && y < a.height - margin) { x = a.width - margin - 1; continue; }
      if (a.alpha[y * a.width + x] !== 0) return false;
    }
  }
  return true;
}
