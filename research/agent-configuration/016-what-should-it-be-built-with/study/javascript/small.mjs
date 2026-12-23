// The part of `gal scan` that costs time: walk a folder, read the settings files and the skills' headers, print a line for each file.
import { readdirSync, readFileSync, writeSync } from 'node:fs'
import { parse } from 'smol-toml'

const SKIP = new Set(['node_modules', '.git', 'dist', 'target'])
const root = process.argv[2]
const files = []

function walk(folder, name, depth) {
  let entries
  try { entries = readdirSync(folder, { withFileTypes: true }) } catch { return }
  entries.sort((a, b) => (a.name < b.name ? -1 : 1))
  for (const entry of entries) {
    if (files.length === 5000) return
    const path = name ? `${name}/${entry.name}` : entry.name
    if (entry.isFile()) files.push(path)
    else if (entry.isDirectory() && depth < 8 && !SKIP.has(entry.name)) walk(`${folder}/${entry.name}`, path, depth + 1)
  }
}

function skill(text) {
  if (!text.startsWith('---\n')) return 'no name'
  const header = text.slice(4).split('\n---', 1)[0]
  const has = (key) => header.split('\n').some((line) => line.startsWith(key) && line.slice(key.length).trim())
  return !has('name:') ? 'no name' : has('description:') ? 'ok' : 'no description'
}

function answer(path) {
  const read = () => readFileSync(`${root}/${path}`, 'utf8')
  try {
    if (path.endsWith('.json')) JSON.parse(read())
    else if (path.endsWith('.toml')) parse(read())
    else return path.split('/').pop() === 'SKILL.md' ? skill(read()) : '-'
  } catch { return "can't be read" }
  return 'ok'
}

walk(root, '', 0)
writeSync(1, files.map((path) => `${path}\t${answer(path)}\n`).join(''))
