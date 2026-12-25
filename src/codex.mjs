// Follows Codex by reading the session logs it already writes. It keeps only the kind
// of each event, the model name and token counts: never messages, commands or file names.
import { closeSync, openSync, readdirSync, readSync, statSync } from 'node:fs';
import { StringDecoder } from 'node:string_decoder';
import { join } from 'node:path';

const DAY = 24 * 60 * 60_000;

const TEST = /\b(pytest|jest|vitest|playwright|(npm|pnpm|yarn|bun|cargo|go|swift|make|dotnet|mvn|gradle)( run)? test)\b/;
const SHIP = /\bgit\s+(commit|push)\b|\bgh\s+pr\s+create\b/;

// What a shell command was for. The text is checked here and thrown away.
export function command(item) {
  const text = Array.isArray(item.command) ? item.command.join(' ') : String(item.command ?? '');
  if (TEST.test(text)) return 'test';
  const kinds = (item.parsed_cmd || []).map((c) => c?.type);
  if (kinds.length && kinds.every((k) => k === 'search' || k === 'list_files')) return 'search';
  if (kinds.length && kinds.every((k) => k !== 'unknown')) return 'read';
  if (/(^|\s|["'])(curl|wget)\s/.test(text)) return 'web';
  return 'run';
}

const tool = (name = '') => {
  if (/apply_patch|write|edit/i.test(name)) return 'write';
  if (/spawn_agent|send_message$|followup_task|list_agents|send_input|wait_agent/.test(name)) return 'agents';
  if (/image/i.test(name)) return /view/i.test(name) ? 'read' : 'image';
  if (/web|browser|chrome|playwright/i.test(name)) return 'web';
  if (/^(exec|shell|local_shell|exec_command|write_stdin)$/.test(name)) return 'run';
  if (/^(wait|sleep|update_plan)$|user/.test(name)) return null;
  return 'other';
};

// One log line -> a small change, or null. `finished` marks real tool use, for counting.
export function read(line) {
  let entry;
  try { entry = JSON.parse(line); } catch { return null; }
  const p = entry?.payload;
  if (!p || typeof p !== 'object') return null;
  const at = Date.parse(entry.timestamp) || 0;
  if (entry.type === 'turn_context') return { at, model: p.model };
  if (entry.type === 'response_item') {
    if (/^(function_call|custom_tool_call|local_shell_call)$/.test(p.type)) {
      if (/request_user_input/.test(p.name)) return { at, status: 'waiting' };
      const activity = tool(p.name ?? 'shell');
      return activity && { at, status: 'working', activity };
    }
    if (p.type === 'web_search_call') return { at, status: 'working', activity: 'web' };
    return null;
  }
  if (entry.type !== 'event_msg') return null;
  if (p.type === 'task_started') return { at, status: 'thinking', started: true };
  if (p.type === 'task_complete' || p.type === 'turn_aborted') return { at, status: 'idle' };
  if (p.type === 'context_compacted') return { at, status: 'compacting' };
  if (/approval_request$|^request_user_input/.test(p.type)) return { at, status: 'waiting' };
  if (p.type === 'token_count' && p.info) return { at, total: p.info.total_token_usage?.total_tokens || 0, used: p.info.last_token_usage?.total_tokens || 0 };
  const done = (activity, more) => activity && { at, status: 'working', activity, finished: true, ...more };
  if (p.type === 'exec_command_end') return done(command(p), { shipped: p.exit_code === 0 && SHIP.test(String(p.command)) });
  if (p.type === 'patch_apply_end') return done('write');
  if (p.type !== 'item_completed') return null;
  const item = p.item || {};
  switch (item.type) {
    case 'Reasoning': return { at, status: 'thinking' };
    case 'CommandExecution': return done(command(item), { shipped: item.status === 'completed' && SHIP.test([item.command].flat().join(' ')) });
    case 'FileChange': return done('write');
    case 'McpToolCall': return done(tool(`${item.server} ${item.tool}`) || 'other');
    case 'SubAgentActivity': return done('agents');
    case 'ImageView': return done('read');
    case 'ImageGeneration': return done('image');
    case 'WebSearch': return done('web');
    case 'Extension': return /^web/.test(item.kind) ? done('web') : /image/.test(item.kind) ? done('image') : null;
    case 'ContextCompaction': return { at, status: 'compacting' };
    default: return null;
  }
}

const startOfDay = (now) => new Date(now).setHours(0, 0, 0, 0);

export class Codex {
  constructor(home) { this.dir = join(home, 'sessions'); this.files = new Map(); this.day = 0; this.tokens = 0; this.tools = 0; }

  // Logs changed in the last day. Compressed ones are finished, so they are skipped.
  list(now) {
    const found = [];
    const walk = (dir) => {
      let entries = [];
      try { entries = readdirSync(dir, { withFileTypes: true }); } catch { return; }
      for (const e of entries) {
        const path = join(dir, e.name);
        if (e.isDirectory()) walk(path);
        else if (e.name.endsWith('.jsonl')) { try { if (now - statSync(path).mtimeMs < DAY) found.push(path); } catch { /* just moved */ } }
      }
    };
    walk(this.dir);
    return found;
  }

  follow(path) {
    let file = this.files.get(path);
    if (!file) this.files.set(path, (file = { offset: 0, rest: '', text: new StringDecoder('utf8'), at: 0, status: 'idle', activity: 'run', total: 0 }));
    const size = statSync(path).size;
    if (size < file.offset) Object.assign(file, { offset: 0, rest: '', text: new StringDecoder('utf8') });
    if (size === file.offset) return;
    const fd = openSync(path, 'r');
    try {
      const chunk = Buffer.alloc(1 << 20);
      while (file.offset < size) {
        const n = readSync(fd, chunk, 0, Math.min(chunk.length, size - file.offset), file.offset);
        if (!n) break;
        file.offset += n;
        const lines = (file.rest + file.text.write(chunk.subarray(0, n))).split('\n');
        file.rest = lines.pop();
        for (const line of lines) { const change = read(line); if (change) this.apply(file, change); }
      }
    } finally { closeSync(fd); }
  }

  apply(file, c) {
    if (c.model) file.model = c.model;
    const today = c.at >= this.day;
    if (c.total !== undefined) { // the same count can be logged twice
      if (c.total !== file.total && today) this.tokens += c.used;
      file.total = c.total;
      return;
    }
    if (!c.status) return;
    if (c.started && (!file.since || c.at - file.at > 30 * 60_000)) file.since = c.at;
    if (c.finished && today) this.tools++;
    if (c.activity) Object.assign(file, { activity: c.activity, toolAt: c.at });
    if (c.shipped) file.shippedAt = c.at;
    Object.assign(file, { status: c.status, at: c.at });
  }

  // The session to show, or null when Codex has been quiet for a while.
  look(now = Date.now(), keepIdle = 30 * 60_000) {
    if (startOfDay(now) !== this.day) { this.day = startOfDay(now); this.tokens = this.tools = 0; this.files.clear(); }
    const paths = this.list(now);
    for (const path of paths) { try { this.follow(path); } catch { /* moved or locked; try again next time */ } }
    const busy = (f) => f.status !== 'idle' && now - f.at < 10 * 60_000;
    const [top] = [...this.files.values()].filter((f) => f.at).sort((a, b) => busy(b) - busy(a) || b.at - a.at);
    if (!top || now - top.at > keepIdle) return null;
    let status = busy(top) ? top.status : 'idle';
    if (status === 'thinking' && now - (top.toolAt || 0) < 15_000) status = 'working'; // brief thoughts between tools
    if (now - (top.shippedAt || 0) < 45_000) status = 'shipped';
    return { status, activity: top.activity, model: top.model, since: top.since || top.at, tokens: this.tokens, tools: this.tools };
  }
}
