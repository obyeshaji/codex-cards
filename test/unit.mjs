import assert from 'node:assert/strict';
import { existsSync, readdirSync } from 'node:fs';
import { SCENES, card, director, modelName, pick, short } from '../src/card.mjs';
import { read } from '../src/codex.mjs';
import { decoder, encode } from '../src/discord.mjs';
import { desktopFor, plistFor, stableNode, unitFor, vbsFor } from '../src/cli.mjs';
import { appDir } from '../src/paths.mjs';

const line = (type, payload) => JSON.stringify({ timestamp: '2026-01-02T03:04:05Z', type, payload });
const item = (i) => read(line('event_msg', { type: 'item_completed', item: i }));
const ran = (command, ...kinds) => item({ type: 'CommandExecution', status: 'completed', command: ['sh', '-c', command], parsed_cmd: kinds.map((type) => ({ type })) });
const cases = [
  [ran('npm test', 'unknown'), 'test'], [ran('cat a', 'read'), 'read'], [ran('rg x', 'search'), 'search'], [ran('ls', 'list_files'), 'search'],
  [ran('node a.js', 'unknown'), 'run'], [ran('curl http://x', 'unknown'), 'web'], [item({ type: 'FileChange' }), 'write'],
  [item({ type: 'McpToolCall', server: 'mail', tool: 'search' }), 'other'], [item({ type: 'McpToolCall', server: 'playwright', tool: 'click' }), 'web'],
  [item({ type: 'SubAgentActivity' }), 'agents'], [item({ type: 'Extension', kind: 'web.search' }), 'web'], [item({ type: 'ImageGeneration' }), 'image'],
  [read(line('response_item', { type: 'custom_tool_call', name: 'exec' })), 'run'], [read(line('response_item', { type: 'function_call', name: 'spawn_agent' })), 'agents'],
  [read(line('response_item', { type: 'function_call', name: 'apply_patch' })), 'write'], [read(line('event_msg', { type: 'exec_command_end', command: ['cat', 'a'], parsed_cmd: [{ type: 'read' }] })), 'read'],
];
for (const [change, want] of cases) { assert.equal(change?.activity, want); assert(SCENES[want]); }
assert.equal(ran('git commit -m secret', 'unknown').shipped, true);
assert.equal(ran('git status', 'unknown').shipped, false);
assert.equal(read(line('response_item', { type: 'function_call', name: 'request_user_input' })).status, 'waiting');
assert.equal(read('{broken'), null);
assert.equal(read(line('response_item', { type: 'message', content: 'secret' })), null);

const images = new Set(Object.values(SCENES).flat().map((s) => s[1]));
for (const i of images) assert(existsSync(new URL(`../gifs/${i}.gif`, import.meta.url)), `missing ${i}.gif`);
assert.equal(readdirSync(new URL('../gifs', import.meta.url)).length, images.size);
for (let i = 0; i < 100; i++) assert.notEqual(pick('write', 'Building')[0], 'Building');

assert.equal(modelName('gpt-6.3-astra'), 'GPT-6.3 Astra');
assert.equal(modelName(undefined), 'Codex');
assert.deepEqual([999, 1500, 25_400_000, 1.2e9].map(short), ['999', '1.5K', '25.4M', '1.2B']);

// A scene holds for 12 seconds, then follows Codex; the text and image always belong together.
const direct = director();
const view = (status, activity) => ({ status, activity, model: 'gpt-6.3-astra', since: 1, tokens: 5, tools: 1 });
const first = direct(view('working', 'write'), 100_000);
assert(SCENES.write.includes(first));
assert.equal(direct(view('working', 'web'), 105_000), first);
const second = direct(view('working', 'web'), 113_000);
assert(SCENES.web.includes(second));
const shown = card(view('working', 'web'), second, 0);
assert.equal(shown.details, `${second[0]} with GPT-6.3 Astra`);
assert(shown.assets.large_image.endsWith(`/${second[1]}.gif`));

// Discord messages survive being split into tiny pieces.
const got = [];
const push = decoder((type, data) => got.push([type, data]));
for (const byte of Buffer.concat([encode(1, { a: 'é' }), encode(3, null)])) push(Buffer.from([byte]));
assert.deepEqual(got, [[1, { a: 'é' }], [3, null]]);

// Paths with spaces, ampersands, percents and accents survive each startup format.
assert.match(plistFor('/a & b/node', '/x'), /<string>\/a &amp; b\/node<\/string>/);
assert.match(unitFor('/a b/100%/node', '/x y'), /ExecStart="\/a b\/100%%\/node" "\/x y" run/);
assert.match(desktopFor('/a b/node', '/x y'), /Exec="\/a b\/node" "\/x y" run/);
assert.match(vbsFor('C:\\Program Files\\node.exe', 'C:\\José\\s.mjs'), /"""C:\\Program Files\\node\.exe"" ""C:\\José\\s\.mjs"" run"/);
assert(existsSync(stableNode()));
assert.equal(appDir('win32', { APPDATA: '/r' }, '/h').replace(/\\/g, '/'), '/r/codex-cards');
console.log(`PASS unit: ${cases.length} activity cases, ${images.size} animations`);
