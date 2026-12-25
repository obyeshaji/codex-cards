// Installs for real, writes a fake Codex session, and checks what a stand-in Discord receives.
// It installs a login item for the current user, so it only runs in CI or in a throwaway
// home folder (CODEX_CARDS_E2E=1).
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, realpathSync } from 'node:fs';
import { createServer } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SCENES } from '../src/card.mjs';
import { decoder, encode } from '../src/discord.mjs';
import { appDir } from '../src/paths.mjs';

if (!process.env.CI && !process.env.CODEX_CARDS_E2E) { console.log('SKIP e2e: set CODEX_CARDS_E2E=1 with a throwaway HOME'); process.exit(0); }
const flags = process.argv.slice(2);
const work = mkdtempSync(join(realpathSync(tmpdir()), 'cc-'));
const pipe = process.platform === 'win32' ? `\\\\?\\pipe\\codex-cards-${process.pid}` : join(work, 'discord');
process.env.CODEX_HOME = join(work, 'codex home');
process.env.CODEX_CARDS_DISCORD = pipe;
const cli = fileURLToPath(new URL('../src/cli.mjs', import.meta.url));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const run = (...args) => {
  const r = spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });
  console.log(`$ codex-cards ${args.join(' ')}\n${(r.stdout + r.stderr).trimEnd()}`);
  return r;
};

// The stand-in for Discord.
let shown, hello, sockets = new Set(), received = '';
const serve = () => createServer((s) => {
  sockets.add(s); s.on('close', () => sockets.delete(s)); s.on('error', () => {});
  s.on('data', decoder((type, data) => {
    received += JSON.stringify(data);
    if (type === 0) { hello = data; s.write(encode(1, { cmd: 'DISPATCH', evt: 'READY', data: {} })); }
    if (data?.cmd === 'SET_ACTIVITY') { shown = data.args.activity; s.write(encode(1, { cmd: 'SET_ACTIVITY', nonce: data.nonce, data: {} })); }
  }));
});
let server = serve();
await new Promise((r) => server.listen(pipe, r));

async function until(label, check) {
  for (let i = 0; i < 80; i++) { if (check()) { console.log(`ok    ${label}`); return; } await sleep(250); }
  run('status');
  assert.fail(`never happened: ${label}; last card: ${JSON.stringify(shown)}`);
}
const shows = (key, label = key) => until(`${label} -> ${key}`, () => SCENES[key].some(([text, image]) => {
  if (!shown?.assets.large_image.endsWith(`/${image}.gif`)) return false;
  assert(shown.details.startsWith(text), 'text and image must match');
  return true;
}));

const day = join(process.env.CODEX_HOME, 'sessions', '2026', '01', '01');
const log = (type, payload) => appendFileSync(join(day, 'rollout-test.jsonl'), `${JSON.stringify({ timestamp: new Date().toISOString(), type, payload })}\n`);
const event = (payload) => log('event_msg', payload);
const item = (i) => event({ type: 'item_completed', item: i });

assert.equal(run('install', '--app-id', '123456789012345678').status, 1, 'must refuse before Codex has been used');
mkdirSync(day, { recursive: true });
log('session_meta', { cwd: '/secret-project' });
log('turn_context', { model: 'gpt-6.3-astra', cwd: '/secret-project' });
event({ type: 'task_started' });
item({ type: 'UserMessage', content: 'secret-message' });
assert.equal(run('install', '--app-id', 'nope').status, 1, 'must refuse a bad ID');
assert.equal(run('install', '--app-id', '123456789012345678', ...flags).status, 0);
await shows('thinking', 'task started');
assert.equal(hello.client_id, '123456789012345678');
assert.match(shown.details, /with GPT-6\.3 Astra$/);
item({ type: 'FileChange', changes: { 'secret-file.js': {} } });
await shows('write', 'file edited');
item({ type: 'Extension', kind: 'web.search', query: 'secret-search' });
event({ type: 'token_count', info: { total_token_usage: { total_tokens: 1500 }, last_token_usage: { total_tokens: 1500 } } });
event({ type: 'token_count', info: { total_token_usage: { total_tokens: 1500 }, last_token_usage: { total_tokens: 1500 } } });
await shows('web', 'web search');
await until('tokens are counted once', () => shown.state === '1.5K tokens today');

// Discord restarts.
await new Promise((r) => { server.close(r); for (const s of sockets) s.destroy(); });
shown = undefined;
server = serve();
await new Promise((r) => server.listen(pipe, r));
await until('comes back after Discord restarts', () => shown);

item({ type: 'CommandExecution', status: 'completed', command: ['git', 'commit', '-m', 'secret-commit'], parsed_cmd: [{ type: 'unknown' }] });
await shows('shipped', 'commit');
assert.equal(run('install', ...flags).status, 0, 'installing again keeps the ID');
await until('one copy running', () => sockets.size === 1);
const status = run('status').stdout;
assert.match(status, /ok {4}card is running/);
assert.match(status, /ok {4}connected to Discord/);
const pid = Number(readFileSync(join(appDir(), 'sync.pid'), 'utf8'));
assert.equal(run('uninstall').status, 0);
await until('card is cleared', () => shown === null || shown === undefined);
assert(!existsSync(appDir()));
assert.throws(() => process.kill(pid, 0), 'the card must have stopped');
assert.doesNotMatch(received, /secret/, 'nothing private may reach Discord');
console.log(`PASS e2e on ${process.platform}`);
process.exit(0);
