// Turns what Codex is doing into a Discord card, and keeps it up to date.
// `codex-cards install` copies this folder's .mjs files and runs `card.mjs run`.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Codex } from './codex.mjs';
import { Discord } from './discord.mjs';
import { discordPaths } from './paths.mjs';

export const BASE = 'https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs';
const POLL_MS = 2000;
const MIN_HOLD_MS = Number(process.env.CODEX_CARDS_HOLD_MS) || 12_000; // shortest time one scene stays up
const MAX_HOLD_MS = 30_000; // then swap to another scene for the same activity
const STAT_MS = 10_000;
const RESEND_MS = 60_000;

// activity: [text, animation]
export const SCENES = {
  thinking: [['Pondering', 'pondering'], ['Brainstorming', 'brainstorming'], ['Stargazing', 'stargazing']],
  write: [['Typing away', 'typing'], ['Building', 'building'], ['Welding code', 'welding'], ['Growing code', 'gardening']],
  read: [['Reading up', 'reading'], ['Exploring', 'exploring']],
  search: [['On the case', 'sleuthing']],
  run: [['Running commands', 'treadmill'], ['At the controls', 'controls'], ['Spinning things up', 'spinning']],
  test: [['Checking the list', 'testing']],
  web: [['Surfing the web', 'surfing'], ['Sailing the web', 'sailing']],
  agents: [['Leading the team', 'conducting']],
  image: [['Painting', 'painting']],
  other: [['Tinkering', 'tinkering'], ['Juggling tools', 'juggling']],
  compacting: [['Packing it down', 'packing']],
  waiting: [['Has a question', 'waiting']],
  shipped: [['Special delivery', 'shipping']],
  idle: [['Napping', 'napping']],
};

export function pick(key, previous, rand = Math.random) {
  const fresh = SCENES[key].filter(([text]) => text !== previous);
  const from = fresh.length ? fresh : SCENES[key];
  return from[Math.floor(rand() * from.length)];
}

// gpt-6.3-astra -> GPT-6.3 Astra
export function modelName(id = '') {
  const [family, version, ...rest] = String(id).split('/').pop().split('-');
  if (family.toLowerCase() !== 'gpt' || !version) return id ? String(id) : 'Codex';
  return [`GPT-${version}`, ...rest.map((w) => w[0].toUpperCase() + w.slice(1))].join(' ');
}

export function short(n) {
  for (const [size, unit] of [[1e9, 'B'], [1e6, 'M'], [1e3, 'K']]) if (n >= size) return `${(n / size).toFixed(n < size * 100 ? 1 : 0).replace(/\.0$/, '')}${unit}`;
  return String(n);
}

export function card(view, [text, image], now) {
  const stats = [`${short(view.tokens)} tokens today`, `${short(view.tools)} tool ${view.tools === 1 ? 'call' : 'calls'} today`];
  const model = modelName(view.model);
  return {
    name: 'Codex', type: 0, instance: false,
    details: (view.status === 'idle' ? text : `${text} with ${model}`).slice(0, 128),
    state: stats[Math.floor(now / STAT_MS) % stats.length],
    timestamps: { start: view.since },
    assets: { large_image: `${BASE}/${image}.gif`, large_text: model.padEnd(2) },
  };
}

// Keeps a scene up long enough to enjoy, then follows Codex to the next one.
export function director(rand = Math.random) {
  let key = null, scene = null, at = 0;
  return (view, now) => {
    const next = view.status === 'working' ? view.activity : view.status;
    const age = now - at;
    const only = next === key && SCENES[next].length === 1;
    if (!scene || (next !== key && age >= MIN_HOLD_MS) || (age >= MAX_HOLD_MS && !only)) {
      scene = pick(next, scene?.[0], rand); key = next; at = now;
    }
    return scene;
  };
}

async function run(dir) {
  const settings = JSON.parse(readFileSync(join(dir, 'settings.json'), 'utf8'));
  const pidFile = join(dir, 'sync.pid');
  writeFileSync(pidFile, String(process.pid));
  // One copy at a time: a newer copy takes over this file, and uninstall deletes it.
  const current = () => { try { return readFileSync(pidFile, 'utf8') === String(process.pid); } catch (e) { return e.code !== 'ENOENT'; } };
  const codex = new Codex(settings.codexHome);
  const discord = new Discord(settings.appId, () => (settings.discord ? [settings.discord] : discordPaths()));
  const direct = director();
  // Clear the card on the way out, including when the system stops us.
  const leave = () => { discord.show(null); setTimeout(() => process.exit(0), 200); };
  for (const signal of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(signal, leave);
  let sent = '', sentAt = 0, noted = null;
  for (;;) {
    if (!current()) return leave();
    try {
      const now = Date.now();
      const connected = Boolean(discord.socket);
      if (await discord.connect()) {
        if (!connected) sent = '';
        const view = codex.look(now);
        const activity = view && card(view, direct(view, now), now);
        const text = JSON.stringify(activity);
        if (text !== sent || (activity && now - sentAt > RESEND_MS)) { discord.show(activity); sent = text; sentAt = now; }
      }
    } catch (e) { discord.error = e.message; }
    if (discord.error !== noted) { noted = discord.error; try { writeFileSync(join(dir, 'sync.log'), noted); } catch { /* status will say less */ } }
    await new Promise((r) => setTimeout(r, POLL_MS));
  }
}

if (process.argv[2] === 'run') run(dirname(fileURLToPath(import.meta.url)));
