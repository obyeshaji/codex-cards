// A tiny client for Discord's local Rich Presence connection. No dependencies.
// Each message is an 8-byte header (type, length) followed by JSON.
import { randomUUID } from 'node:crypto';
import { connect } from 'node:net';

const HELLO = 0, FRAME = 1, CLOSE = 2, PING = 3, PONG = 4;

export function encode(type, data) {
  const body = Buffer.from(JSON.stringify(data));
  const head = Buffer.alloc(8);
  head.writeUInt32LE(type, 0);
  head.writeUInt32LE(body.length, 4);
  return Buffer.concat([head, body]);
}

export function decoder(onMessage) {
  let buffer = Buffer.alloc(0);
  return (chunk) => {
    buffer = Buffer.concat([buffer, chunk]);
    while (buffer.length >= 8 && buffer.length >= 8 + buffer.readUInt32LE(4)) {
      const end = 8 + buffer.readUInt32LE(4);
      let data = null;
      try { data = JSON.parse(buffer.subarray(8, end).toString()); } catch { /* ignore a damaged message */ }
      onMessage(buffer.readUInt32LE(0), data);
      buffer = buffer.subarray(end);
    }
  };
}

// Resolves once Discord accepts the connection.
function open(path, appId, onError, onClose) {
  return new Promise((resolve, reject) => {
    const socket = connect(path);
    const timer = setTimeout(() => socket.destroy(new Error('Discord did not answer')), 5000);
    let ready = false;
    socket.on('connect', () => socket.write(encode(HELLO, { v: 1, client_id: appId })));
    socket.on('data', decoder((type, data) => {
      if (type === PING) socket.write(encode(PONG, data));
      else if (type === CLOSE) socket.destroy(new Error(data?.message || 'Discord closed the connection'));
      else if (data?.evt === 'READY') { ready = true; clearTimeout(timer); resolve(socket); }
      else if (data?.evt === 'ERROR') onError(data.data?.message || 'Discord rejected the card');
    }));
    socket.on('error', (e) => { if (!ready) reject(e); });
    socket.on('close', () => { clearTimeout(timer); if (ready) onClose(); else reject(new Error('Discord closed the connection')); });
  });
}

export class Discord {
  constructor(appId, paths) { Object.assign(this, { appId, paths, socket: null, error: '' }); }

  async connect() {
    if (this.socket) return true;
    this.error = 'Discord is not open';
    for (const path of this.paths()) {
      try {
        this.socket = await open(path, this.appId, (m) => { this.error = m; }, () => { this.socket = null; });
        this.error = '';
        return true;
      } catch (e) { if (!/ENOENT|ECONNREFUSED/.test(e.code)) this.error = e.message; }
    }
    return false;
  }

  // Pass null to clear the card.
  show(activity) {
    this.socket?.write(encode(FRAME, { cmd: 'SET_ACTIVITY', args: { pid: process.pid, activity }, nonce: randomUUID() }));
  }
}
