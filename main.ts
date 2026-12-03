// Frost Front Page v2 — entrypoint.
// Copies the pre-rendered entry.png (drawn at build time by render.py)
// into the output directory and validates it before writing.
// Node standard library only; no network.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const MAX_BYTES = 1024 * 1024;
const MAX_DIM = 1024;

function readU32(buf: Buffer, off: number): number {
  return buf.readUInt32BE(off);
}

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer, start: number, end: number): number {
  let c = 0xffffffff;
  for (let i = start; i < end; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function checkPng(buf: Buffer): void {
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 33) throw new Error("entry.png too short to be a PNG");
  for (let i = 0; i < magic.length; i++) {
    if (buf[i] !== magic[i]) throw new Error("entry.png lacks the PNG signature");
  }
  const ihdrLen = readU32(buf, 8);
  const ihdrType = buf.toString("ascii", 12, 16);
  if (ihdrType !== "IHDR" || ihdrLen !== 13) throw new Error("entry.png first chunk is not IHDR");
  const width = readU32(buf, 16);
  const height = readU32(buf, 20);
  if (width === 0 || height === 0 || width > MAX_DIM || height > MAX_DIM) {
    throw new Error(`entry.png dimensions ${width}x${height} exceed ${MAX_DIM}x${MAX_DIM}`);
  }
  if (buf.length > MAX_BYTES) throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB cap`);
  // IHDR CRC covers chunk type + data (bytes 12..29); stored CRC follows.
  if (crc32(buf, 12, 29) !== readU32(buf, 29)) throw new Error("entry.png IHDR checksum mismatch");
  // Walk the chunks: each must fit, and the file must end with IEND.
  let off = 8;
  let sawIend = false;
  while (off + 8 <= buf.length) {
    const len = readU32(buf, off);
    const type = buf.toString("ascii", off + 4, off + 8);
    if (off + 12 + len > buf.length) throw new Error(`entry.png chunk ${type} overruns the file`);
    if (crc32(buf, off + 4, off + 8 + len) !== readU32(buf, off + 8 + len)) {
      throw new Error(`entry.png chunk ${type} checksum mismatch`);
    }
    off += 12 + len;
    if (type === "IEND") {
      sawIend = true;
      break;
    }
  }
  if (!sawIend || off !== buf.length) throw new Error("entry.png does not end with a complete IEND chunk");
}

const png = readFileSync(join(here, "entry.png"));
checkPng(png);
// The grader mounts /output: create it if needed, never remove it.
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "entry.png"), png);
console.log(`entry.png written: ${png.length} bytes`);
