// Twelve authored TypeScript fixtures. The design follows the public RAILS
// cancellation example. No checkout, third-party code or credentials are needed.
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import assert from 'node:assert/strict';

const modelTypes = `type Row = { status: string, version: number };
type Result = Row | 'changed' | null;
type Op = (row: Row) => Result;
`;
const translate = `  if (result === 'changed') throw new Error('conflict');`;
const save = 'repo.cancelIfUnchanged(row)';

function sources(style, writeInModel, resolveInModel) {
  const direct = style === 'direct';
  const bound = style === 'bound';
  const model = modelTypes + (direct
    ? (writeInModel
        ? `export function prepare(row: Row, repo: {cancelIfUnchanged: Op}) { return ${save}; }`
        : 'export function prepare(row: Row) { return row; }')
    : 'export function prepare(row: Row, step: Op) { return step(row); }')
    + (resolveInModel ? `
export function resolve(result: Result) {
${translate}
  return result;
}` : '') + '\n';
  const connect = `const step = ${writeInModel ? 'persist' : 'identity'};
const after = ${writeInModel ? 'identity' : 'persist'};`;
  const binding = bound ? `export function connect(persist, identity) {
  ${connect}
  return { step, after };
}
` : '';
  const start = direct
    ? (writeInModel ? 'const result = prepare(current, repo);'
        : 'const result = repo.cancelIfUnchanged(prepare(current));')
    : `const persist = row => ${save};
  const identity = row => row;
  ${bound ? 'const { step, after } = connect(persist, identity);' : connect}
  const result = after(prepare(current, step));`;
  const application = `import { prepare${resolveInModel ? ', resolve' : ''} } from './model.mts';
${bound ? "import { connect } from './binding.mts';" : ''}
export function cancel(current, repo) {
  if (current.status === 'cancelled') return current;
  ${start}
${resolveInModel ? '  resolve(result);' : translate}
  if (!result) throw new Error('missing');
  return result;
}
`;
  return { model, application, binding };
}

// Only these local synchronous fixtures have known, unmodified file names.
// Neither a missing stack nor an unrelated throw can identify an owner.
function origin(error) {
  const frames = error.stack?.split('\n').slice(1) ?? [];
  if (!frames.some(s => s.includes('/application.mts:'))) return '?';
  return frames.some(s => s.includes('/model.mts:')) ? 'M' : 'A';
}

function exercise(cancel, state, path) {
  const app = new DatabaseSync(path);
  const other = new DatabaseSync(path);
  try {
    app.exec('CREATE TABLE booking (status TEXT, version INTEGER)');
    app.prepare('INSERT INTO booking VALUES (?, 1)').run(state === 'repeat' ? 'cancelled' : 'booked');
    const read = db => db.prepare('SELECT status, version FROM booking').get() ?? null;
    const snapshot = read(app);
    // Force another connection to commit between the read and the attempted write.
    if (state === 'stale') other.exec('UPDATE booking SET version=2');
    if (state === 'gone') other.exec('DELETE FROM booking');
    const writes = [];
    const repo = {
      cancelIfUnchanged(row) {
        writes.push(origin(new Error()));
        const updated = app.prepare(
          "UPDATE booking SET status='cancelled', version=version+1 WHERE version=?"
        ).run(row.version).changes;
        const current = read(app);
        return updated || !current ? current : 'changed';
      }
    };
    let response;
    let conflict = '?';
    try {
      response = cancel(snapshot, repo);
    } catch (e) {
      if (!['missing', 'conflict'].includes(e.message)) throw e;
      response = e.message;
      if (response === 'conflict') conflict = origin(e);
    }
    return {
      public: { response, row: read(other), attempts: writes.length },
      write: writes[0] ?? '?', conflict
    };
  } finally {
    other.close();
    app.close();
  }
}

const root = await mkdtemp(join(tmpdir(), 'gal-placement-'));
try {
  const rows = [];
  for (const style of ['direct', 'inline', 'bound']) {
    for (const w of [false, true]) for (const c of [false, true]) {
      const dir = join(root, String(rows.length));
      await mkdir(dir);
      const files = sources(style, w, c);
      for (const [key, code] of Object.entries(files)) {
        if (code) await writeFile(join(dir, key+'.mts'), code, {flag:'wx'});
      }
      const { cancel } = await import(pathToFileURL(join(dir, 'application.mts')).href);
      const runs = {};
      for (const state of ['save', 'stale', 'gone', 'repeat']) {
        runs[state] = exercise(cancel, state, join(dir, state+'.db'));
      }
      assert.equal(runs.stale.public.response, 'conflict');
      rows.push({style, files, runs});
    }
  }
  console.log(JSON.stringify(rows));
} finally {
  await rm(root, {recursive: true, force: true});
}
