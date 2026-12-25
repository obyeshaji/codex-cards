// Where things live on each system.
import { homedir, tmpdir } from 'node:os';
import { existsSync } from 'node:fs';
import { join } from 'node:path';

export function appDir(platform = process.platform, env = process.env, home = homedir()) {
  if (platform === 'win32') return join(env.APPDATA || join(home, 'AppData', 'Roaming'), 'codex-cards');
  if (platform === 'darwin') return join(home, 'Library', 'Application Support', 'codex-cards');
  return join(env.XDG_CONFIG_HOME || join(home, '.config'), 'codex-cards');
}

export const codexHome = () => process.env.CODEX_HOME || join(homedir(), '.codex');

// Discord's local connection: a named pipe on Windows, a socket file elsewhere.
export function discordPaths(platform = process.platform, env = process.env) {
  const numbers = [...Array(10).keys()];
  if (platform === 'win32') return numbers.map((i) => `\\\\?\\pipe\\discord-ipc-${i}`);
  const roots = [...new Set([env.XDG_RUNTIME_DIR, env.TMPDIR, tmpdir(), '/tmp'].filter(Boolean))];
  const dirs = roots.flatMap((r) => [r, join(r, 'app', 'com.discordapp.Discord'), join(r, 'snap.discord')]);
  return dirs.flatMap((d) => numbers.map((i) => join(d, `discord-ipc-${i}`))).filter(existsSync);
}
