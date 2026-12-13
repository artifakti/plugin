#!/usr/bin/env node
// Sends a visualization's folder to Artifakti: zips it (index.html at the top) and sends the zip
// to the one-use upload link that the upload_visualization or update_visualization tool gave.
// Only Node.js 18 or later, no packages.
//
//   node upload-folder.mjs <folder> "<upload link>"
//
// Hidden files and folders (such as .git and .DS_Store) and node_modules are left out. The site
// checks everything again and says what it left out.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { deflateRawSync } from "node:zlib";

const [folder, link] = process.argv.slice(2);
if (!folder || !link) {
  console.error('Usage: node upload-folder.mjs <folder> "<upload link>"');
  process.exit(2);
}
let url;
try {
  url = new URL(link);
} catch {
  console.error(`Not an address: ${link}`);
  process.exit(2);
}
if (url.protocol !== "https:" && url.hostname !== "localhost" && url.hostname !== "127.0.0.1") {
  console.error("The upload link must start with https://");
  process.exit(2);
}
if (!statSync(folder, { throwIfNoEntry: false })?.isDirectory()) {
  console.error(`Not a folder: ${folder}`);
  process.exit(2);
}

/** Every file in the folder, with its path inside it ("/" between folders, NFC). */
function listFiles(dir) {
  const files = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith(".") || entry.name === "node_modules") continue;
    const path = join(dir, entry.name);
    if (entry.isDirectory()) files.push(...listFiles(path));
    else if (entry.isFile()) files.push(path);
  }
  return files;
}

const crcTable = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});

function crc32(bytes) {
  let crc = 0xffffffff;
  for (const byte of bytes) crc = crcTable[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

/** A zip file of `files` (name and bytes), each one deflated, or stored if that's smaller. */
function zip(files) {
  const parts = [];
  const central = [];
  let offset = 0;
  for (const { name, bytes } of files) {
    const nameBytes = Buffer.from(name, "utf8");
    const packed = deflateRawSync(bytes);
    const stored = packed.length >= bytes.length;
    const data = stored ? bytes : packed;
    const crc = crc32(bytes);
    const header = Buffer.alloc(30);
    header.writeUInt32LE(0x04034b50, 0);
    header.writeUInt16LE(20, 4);
    header.writeUInt16LE(0x0800, 6); // UTF-8 names
    header.writeUInt16LE(stored ? 0 : 8, 8);
    header.writeUInt32LE(crc, 14);
    header.writeUInt32LE(data.length, 18);
    header.writeUInt32LE(bytes.length, 22);
    header.writeUInt16LE(nameBytes.length, 26);
    const entry = Buffer.alloc(46);
    entry.writeUInt32LE(0x02014b50, 0);
    entry.writeUInt16LE(20, 4);
    entry.writeUInt16LE(20, 6);
    entry.writeUInt16LE(0x0800, 8);
    entry.writeUInt16LE(stored ? 0 : 8, 10);
    entry.writeUInt32LE(crc, 16);
    entry.writeUInt32LE(data.length, 20);
    entry.writeUInt32LE(bytes.length, 24);
    entry.writeUInt16LE(nameBytes.length, 28);
    entry.writeUInt32LE(offset, 42);
    parts.push(header, nameBytes, data);
    central.push(entry, nameBytes);
    offset += header.length + nameBytes.length + data.length;
  }
  const centralSize = central.reduce((sum, part) => sum + part.length, 0);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(files.length, 8);
  end.writeUInt16LE(files.length, 10);
  end.writeUInt32LE(centralSize, 12);
  end.writeUInt32LE(offset, 16);
  return Buffer.concat([...parts, ...central, end]);
}

const files = listFiles(folder).map((path) => ({
  name: relative(folder, path).split(sep).join("/").normalize("NFC"),
  bytes: readFileSync(path),
}));
if (!files.some((file) => file.name === "index.html")) {
  console.error(`${folder} has no index.html at the top. Give the folder that has it.`);
  process.exit(1);
}

const body = zip(files);
console.log(
  `Sending ${files.length} files (${(body.length / 1024 / 1024).toFixed(1)} MB zipped)...`,
);
const response = await fetch(url, {
  method: "PUT",
  headers: { "Content-Type": "application/zip" },
  body,
});
const answer = await response.text();
console.log(answer);
process.exit(response.ok ? 0 : 1);
