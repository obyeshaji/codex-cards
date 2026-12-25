#!/usr/bin/env node
// codex-cards: install, uninstall and check the card on macOS, Windows and Linux.
import { spawn, spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { delimiter, dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { BASE } from './card.mjs';
import { Codex } from './codex.mjs';
import { appDir, codexHome, discordPaths } from './paths.mjs';

// The Discord application the card appears under. Use your own with --app-id.
const APP_ID = '';

const SRC = dirname(fileURLToPath(import.meta.url));
const DIR = appDir();
const SETTINGS = join(DIR, 'settings.json');
const SCRIPT = join(DIR, 'card.mjs');
const PID = join(DIR, 'sync.pid');
const LABEL = 'codex-cards.sync';
const RUN_KEY = 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run';
const plist = join(homedir(), 'Library', 'LaunchAgents', `${LABEL}.plist`);
const unit = join(dirname(DIR), 'systemd', 'user', 'codex-cards.service');
const desktop = join(dirname(DIR), 'autostart', 'codex-cards.desktop');
const vbs = join(DIR, 'start.vbs');
const tilde = (p) => p.replace(homedir(), '~');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const quiet = (cmd, args) => spawnSync(cmd, args, { stdio: 'ignore', windowsHide: true }).status === 0;
const read = (p) => JSON.parse(readFileSync(p, 'utf8'));

// A path that survives Node upgrades: /opt/homebrew/bin/node, not .../Cellar/node/24.1.0/bin/node.
export function stableNode(env = process.env, exec = process.execPath) {
  if (process.platform === 'win32') return exec;
  const real = realpathSync(exec);
  for (const dir of (env.PATH || '').split(delimiter)) {
    const candidate = join(dir, 'node');
    if (!dir.startsWith('/') || /multishells|_npx|node_modules|\/tmp\//.test(dir)) continue;
    try { if (realpathSync(candidate) === real) return candidate; } catch { /* not here */ }
  }
  return exec;
}

const xml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export const plistFor = (node, script) => `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>${LABEL}</string>
  <key>ProgramArguments</key>
  <array><string>${xml(node)}</string><string>${xml(script)}</string><string>run</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>ProcessType</key><string>Background</string>
</dict>
</plist>
`;
const unitArg = (s) => `"${s.replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/%/g, '%%').replace(/\$/g, '$$$$')}"`;
export const unitFor = (node, script) => `[Unit]
Description=Codex Cards: animated Discord card for Codex

[Service]
ExecStart=${unitArg(node)} ${unitArg(script)} run
Restart=on-failure
RestartSec=30

[Install]
WantedBy=default.target
`;
const desktopArg = (s) => `"${s.replace(/(["`$\\])/g, '\\\\$1').replace(/%/g, '%%')}"`;
export const desktopFor = (node, script) => `[Desktop Entry]
Type=Application
Name=Codex Cards
Exec=${desktopArg(node)} ${desktopArg(script)} run
NoDisplay=true
`;
export const vbsFor = (node, script) => `CreateObject("WScript.Shell").Run """${node}"" ""${script}"" run", 0, False\r\n`;

function startNow() {
  spawn(process.execPath, [SCRIPT, 'run'], { detached: true, stdio: 'ignore', windowsHide: true }).unref();
}

function write(path, text, encoding) {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, text, encoding);
}

// Starts the sync now and at every login. Returns how, for the message.
function addAutostart(node) {
  if (process.platform === 'darwin') {
    write(plist, plistFor(node, SCRIPT));
    const domain = `gui/${process.getuid()}`;
    quiet('launchctl', ['bootout', `${domain}/${LABEL}`]);
    if (quiet('launchctl', ['bootstrap', domain, plist])) return 'login item';
  } else if (process.platform === 'win32') {
    write(vbs, '\uFEFF' + vbsFor(node, SCRIPT), 'utf16le'); // UTF-16 so any user name works
    const ok = quiet('reg', ['add', RUN_KEY, '/v', 'CodexCards', '/t', 'REG_SZ', '/d', `wscript.exe "${vbs}"`, '/f']);
    startNow();
    return ok ? 'startup entry' : null;
  } else {
    write(unit, unitFor(node, SCRIPT));
    if (quiet('systemctl', ['--user', 'daemon-reload']) && quiet('systemctl', ['--user', 'enable', 'codex-cards.service'])
      && quiet('systemctl', ['--user', 'restart', 'codex-cards.service'])) return 'systemd user service';
    rmSync(unit, { force: true });
    write(desktop, desktopFor(node, SCRIPT));
    startNow();
    return 'desktop autostart entry';
  }
  startNow();
  return null;
}

function removeAutostart() {
  if (process.platform === 'darwin') {
    if (existsSync(plist)) quiet('launchctl', ['bootout', `gui/${process.getuid()}/${LABEL}`]);
    rmSync(plist, { force: true });
  } else if (process.platform === 'win32') {
    quiet('reg', ['delete', RUN_KEY, '/v', 'CodexCards', '/f']);
    rmSync(vbs, { force: true });
  } else {
    if (existsSync(unit)) {
      quiet('systemctl', ['--user', 'disable', '--now', 'codex-cards.service']);
      rmSync(unit, { force: true });
      quiet('systemctl', ['--user', 'daemon-reload']);
    }
    rmSync(desktop, { force: true });
  }
}

function alive(pidFile) {
  try { return process.kill(Number.parseInt(readFileSync(pidFile, 'utf8'), 10), 0); } catch (e) { return e.code === 'EPERM'; }
}
const running = () => alive(PID);

async function stop() {
  let pid = 0;
  try { pid = Number(readFileSync(PID, 'utf8')); } catch { /* not running */ }
  rmSync(PID, { force: true }); // the card clears itself and stops when this is gone
  for (let i = 0; pid && i < 40; i++) { try { process.kill(pid, 0); } catch { return; } await sleep(250); }
}

async function install(flags) {
  let saved = {};
  try { saved = read(SETTINGS); } catch { /* first install */ }
  const at = flags.indexOf('--app-id');
  const appId = (at >= 0 ? flags[at + 1] : saved.appId || APP_ID) || '';
  if (!/^\d{17,20}$/.test(appId)) throw new Error('Add your Discord application ID: node codex-cards install --app-id 123456789012345678');
  const home = codexHome();
  if (!existsSync(home)) throw new Error(`Codex has not been used on this computer yet (looked in ${tilde(home)}). Run it once, then try again.`);
  removeAutostart();
  await stop();
  mkdirSync(DIR, { recursive: true });
  for (const f of ['card.mjs', 'codex.mjs', 'discord.mjs', 'paths.mjs']) copyFileSync(join(SRC, f), join(DIR, f));
  const discord = process.env.CODEX_CARDS_DISCORD || undefined;
  writeFileSync(SETTINGS, `${JSON.stringify({ appId, codexHome: home, discord }, null, 2)}\n`);
  let how = 'started for now only';
  if (flags.includes('--no-autostart')) startNow();
  else how = addAutostart(stableNode()) || 'started, but could not be added to login';
  for (let i = 0; i < 40 && !running(); i++) await sleep(250);
  if (!running()) throw new Error('Installed, but the card did not start. Run: node codex-cards status');
  console.log(`Installed (${how}). Use Codex with the Discord desktop app open to see your card.`);
}

async function uninstall() {
  removeAutostart();
  await stop();
  rmSync(DIR, { recursive: true, force: true });
  console.log('Removed.');
}

async function status() {
  let ok = true;
  const line = (good, label, hint = '') => { ok &&= good; console.log(`${good ? 'ok  ' : 'FAIL'}  ${label}${good || !hint ? '' : `\n      ${hint}`}`); };
  console.log(`codex-cards ${read(join(SRC, '..', 'package.json')).version}, Node ${process.versions.node}, ${process.platform} ${process.arch}`);
  let settings = {};
  try { settings = read(SETTINGS); } catch { /* reported next */ }
  line(Boolean(settings.appId), 'installed', 'Run the install command.');
  line(running(), 'card is running', 'Run the install command again.');
  const home = settings.codexHome || codexHome();
  line(existsSync(join(home, 'sessions')), `Codex sessions found (${tilde(home)})`, 'Use Codex once, then check again.');
  let problem = '';
  try { problem = readFileSync(join(DIR, 'sync.log'), 'utf8').trim(); } catch { /* none */ }
  line(running() && !problem && (Boolean(settings.discord) || discordPaths().length > 0), 'connected to Discord', problem || 'Open the Discord desktop app.');
  let reach = false;
  try { reach = (await fetch(`${BASE}/typing.gif`, { method: 'HEAD', signal: AbortSignal.timeout(8000) })).ok; } catch { /* offline */ }
  line(reach, 'images are reachable', 'cdn.jsdelivr.net may be blocked on this network.');
  const view = new Codex(home).look();
  console.log(`      Codex is ${view ? (view.status === 'working' ? `working (${view.activity})` : view.status) : 'quiet, so no card is showing'}`);
  if (!ok) process.exitCode = 1;
}

async function main() {
  const [command, ...flags] = process.argv.slice(2);
  if (Number(process.versions.node.split('.')[0]) < 18) throw new Error('Node 18 or newer is required.');
  if (command === 'install') return install(flags);
  if (command === 'uninstall') return uninstall();
  if (command === 'status') return status();
  console.log(`An animated Discord card for Codex.

  node codex-cards install                  put Codex on your Discord profile
  node codex-cards install --no-autostart   same, but only until you log out
  node codex-cards install --app-id <id>    use your own Discord application
  node codex-cards status                   check that everything is working
  node codex-cards uninstall                remove it`);
  if (command && !/^(-h|--help|help)$/.test(command)) process.exitCode = 1;
}

// True for `node src/cli.mjs`, for `node path/to/codex-cards`, and through npm's links.
const started = process.argv[1] && existsSync(process.argv[1]) ? realpathSync(process.argv[1]) : '';
if (started && [started, join(started, 'src', 'cli.mjs')].some((f) => pathToFileURL(f).href === import.meta.url)) {
  main().catch((e) => { console.error(`Error: ${e.message}`); process.exit(1); });
}
