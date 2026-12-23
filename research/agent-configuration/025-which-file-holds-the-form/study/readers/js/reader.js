// Reads lines {"format", "text"} and prints what a JavaScript reader makes of each text.
import { createInterface } from "node:readline";
import { load } from "js-yaml";
import { parse as jsonc } from "jsonc-parser";
import { parse as toml } from "smol-toml";
import { parse as yaml } from "yaml";
const readers = { TOML: { "smol-toml": toml }, JSON: { "JSON.parse": JSON.parse }, "JSON with Comments": { "jsonc-parser": (t) => { const wrong = [], v = jsonc(t, wrong); if (wrong.length) throw wrong; return v; } }, YAML: { "js-yaml": (t) => load(t), yaml: (t) => yaml(t) } };
const plain = (k, v) => (typeof v === "bigint" ? Number(v) : typeof v === "number" && !Number.isFinite(v) ? { number: String(v) } : v);
function date(v) { if (v instanceof Date) return { date: true }; if (Array.isArray(v)) return v.map(date); if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, date(x)])); return v; }
for await (const line of createInterface({ input: process.stdin })) {
  const { format, text } = JSON.parse(line), out = {};
  for (const [name, read] of Object.entries(readers[format])) { try { out[name] = { value: date(read(text)) ?? null }; } catch { out[name] = { refused: true }; } }
  console.log(JSON.stringify(out, plain));
}
