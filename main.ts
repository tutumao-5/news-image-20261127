// news-image-20261127 entry (Node 22, standard library only).
//
// The front page for Friday 27 November 2026 was rendered in advance and
// ships beside this file as entry.png; this program copies it into the
// grader's output directory. The grader runs with no network and runs the
// program twice, so the copy must be byte-identical every run: a plain file
// copy of a fixed shipped PNG guarantees that.
//
// Before copying, the program checks the shipped file against the gate:
// a whole PNG, at most 1 MiB, at most 1024 by 1024 pixels. After copying it
// re-reads the written file and confirms the bytes match the shipped file.
//
// Local check:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { createHash } from 'node:crypto';
import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const SHIPPED = new URL('./entry.png', import.meta.url);
const DEST = join(OUT_DIR, 'entry.png');

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function sha256Hex(data: Buffer): string {
  return createHash('sha256').update(data).digest('hex');
}

// CRC-32 (IEEE) over a buffer, table built once. Node's standard library
// has no CRC, so the table is computed here.
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(data: Buffer): number {
  let c = 0xffffffff;
  for (const byte of data) c = CRC_TABLE[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

// Walk every PNG chunk and check its stored CRC against the computed one,
// so a file with a damaged chunk is rejected instead of copied.
function checkChunks(png: Buffer): void {
  let off = 8;
  while (off + 12 <= png.length) {
    const len = png.readUInt32BE(off);
    const type = png.toString('ascii', off + 4, off + 8);
    if (off + 12 + len > png.length) {
      throw new Error(`entry.png chunk ${type} is truncated`);
    }
    const stored = png.readUInt32BE(off + 8 + len);
    const computed = crc32(png.subarray(off + 4, off + 8 + len));
    if (stored !== computed) {
      throw new Error(`entry.png chunk ${type} fails its CRC check`);
    }
    off += 12 + len;
    if (type === 'IEND') {
      if (off !== png.length) throw new Error('entry.png has bytes after IEND');
      return;
    }
  }
  throw new Error('entry.png has no IEND chunk');
}

function gateCheck(png: Buffer): [number, number] {
  if (!png.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error('entry.png is not a PNG (bad signature)');
  }
  if (png.length > MAX_BYTES) {
    throw new Error(`entry.png is ${png.length} bytes, over the 1 MiB gate`);
  }
  if (png.length < 33 || png.toString('ascii', 12, 16) !== 'IHDR') {
    throw new Error('entry.png has no IHDR chunk');
  }
  const w = png.readUInt32BE(16);
  const h = png.readUInt32BE(20);
  if (w > MAX_SIDE || h > MAX_SIDE) {
    throw new Error(`entry.png is ${w}x${h}, over the 1024x1024 gate`);
  }
  // Whole PNG: the file must end with a complete IEND chunk (12 bytes:
  // zero length, the ASCII tag, and its CRC), and every chunk must pass
  // its CRC check.
  if (png.length < 45 || png.toString('ascii', png.length - 8, png.length - 4) !== 'IEND') {
    throw new Error('entry.png is truncated (no IEND chunk at the end)');
  }
  checkChunks(png);
  return [w, h];
}

// Gate check on the shipped file before copying: whole PNG, at most 1 MiB,
// at most 1024 by 1024 pixels.
const shipped = readFileSync(SHIPPED);
const [width, height] = gateCheck(shipped);

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SHIPPED, DEST);

// Second, independent verification pass: re-read the written file, run the
// gate over its own bytes as well as its size on disk, and confirm the
// written bytes match the shipped file exactly.
const written = readFileSync(DEST);
const onDisk = statSync(DEST).size;
if (onDisk !== shipped.length || !written.equals(shipped)) {
  throw new Error('output entry.png differs from the shipped entry.png');
}
gateCheck(written);
console.log(`wrote ${DEST} (${width}x${height}, ${written.length} bytes, sha256 ${sha256Hex(written)})`);
