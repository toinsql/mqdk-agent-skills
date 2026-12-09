// Optional local bridges for NeoForge 1.21.1 QA. Run with Node 22+.
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const clientMethods = new Set(['status', 'snapshot', 'player', 'screenshot', 'world.list']);
const serverMethods = new Set(['status', 'players', 'player', 'block', 'entities']);

async function mctest(side, port, method, args) {
  const methods = side === 'client' ? clientMethods : side === 'server' ? serverMethods : null;
  if (!methods?.has(method) || !/^\d+$/.test(port) || Number(port) < 1 || Number(port) > 65535) {
    throw new Error('Choose a documented read-only method for client/server and a local port');
  }
  return mctestRequest(port, method, args);
}

export async function mctestRequest(port, method, args, timeoutMs = 12000) {
  if (!/^\d+$/.test(String(port)) || Number(port) < 1 || Number(port) > 65535) {
    throw new Error('Invalid MCTest loopback port');
  }
  const socket = new WebSocket('ws://127.0.0.1:' + port + '/');
  try {
    return await new Promise((resolve, reject) => {
      const finish = (error, value) => {
        clearTimeout(timeout);
        if (error) reject(error); else resolve(value);
      };
      const timeout = setTimeout(() => finish(new Error('MCTest timeout: ' + method)), timeoutMs);
      socket.addEventListener('open', () => {
        socket.send(JSON.stringify({ id: 1, method, params: args }));
      });
      socket.addEventListener('error', () => finish(new Error('MCTest connection failed')));
      socket.addEventListener('close', () => finish(new Error('MCTest closed the connection')));
      socket.addEventListener('message', (message) => {
        try {
          const reply = JSON.parse(message.data);
          if (reply.id !== 1) return;
          finish(reply.error ? new Error(reply.error.message) : null, reply.result);
        } catch (error) {
          finish(error);
        }
      });
    });
  } finally {
    if (socket.readyState < WebSocket.CLOSING) socket.close();
  }
}

async function mcdev(executable, argv, tool, params) {
  if (!['tools', 'mc_get_class', 'mc_search'].includes(tool)) {
    throw new Error('MCDev adapter supports discovery and static lookups');
  }
  if (tool !== 'tools') {
    if (params.version && params.version !== '1.21.1') throw new Error('Expected Minecraft 1.21.1');
    params = { ...params, version: '1.21.1' };
  }
  const process = spawn(executable, argv, { shell: false, stdio: ['pipe', 'pipe', 'inherit'] });
  const lines = createInterface({ input: process.stdout });
  const pending = new Map();
  let count = 0;
  let unavailable;
  function fail(error) {
    unavailable = error;
    for (const handler of pending.values()) handler(error);
  }
  process.on('error', fail);
  process.stdin.on('error', fail);
  process.on('exit', (code) => fail(new Error('MCP exited with code ' + code)));
  lines.on('line', (line) => {
    try {
      const reply = JSON.parse(line);
      pending.get(reply.id)?.(reply.error ? new Error(reply.error.message) : null, reply.result);
    } catch {
      // MCP launchers can write banners before their JSON messages.
    }
  });
  function send(method, args, id) {
    process.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params: args, id }) + '\n');
  }
  function request(method, args) {
    if (unavailable) return Promise.reject(unavailable);
    const id = ++count;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => pending.get(id)?.(new Error('MCP request timed out: ' + method)),
        method === 'initialize' ? 120000 : 30000);
      pending.set(id, (error, value) => {
        clearTimeout(timer);
        pending.delete(id);
        if (error) reject(error); else resolve(value);
      });
      send(method, args, id);
    });
  }
  try {
    await request('initialize', {
      protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'mqdk', version: '0.1.0' }
    });
    send('notifications/initialized', {});
    const inventory = [];
    let cursor;
    do {
      const page = await request('tools/list', cursor ? { cursor } : {});
      inventory.push(...page.tools);
      cursor = page.nextCursor;
    } while (cursor && inventory.length < 200);
    if (tool === 'tools') return inventory.filter(({ name }) => ['mc_get_class', 'mc_search'].includes(name));
    if (!inventory.some(({ name }) => name === tool)) throw new Error('MCDev did not expose ' + tool);
    const result = await request('tools/call', { name: tool, arguments: params });
    if (result.isError) throw new Error(JSON.stringify(result.content).slice(0, 1200));
    return result;
  } finally {
    lines.close();
    process.stdin.end();
    process.kill();
  }
}

async function main() {
  const [, , backend, ...args] = process.argv;
  let evidence;
  let result;
  if (backend === 'mctest' && args.length === 5) {
    const [side, port, method, params, output] = args;
    evidence = output;
    result = await mctest(side, port, method, JSON.parse(params));
    // The MCP tool returns a thumbnail as well as the path of the full capture.
    if (method === 'screenshot' && result && typeof result === 'object') {
      result = Object.fromEntries(Object.entries(result).filter(([, value]) =>
        typeof value !== 'string' || value.length < 2500));
    }
  } else if (backend === 'mcdev' && args.length >= 4) {
    const [tool, params, output, executable, ...argv] = args;
    evidence = output;
    result = await mcdev(executable, argv, tool, JSON.parse(params));
  } else {
    throw new Error('Usage: adapters.mjs mctest SIDE PORT METHOD PARAMS_JSON OUTPUT | mcdev TOOL PARAMS_JSON OUTPUT EXECUTABLE [args...]');
  }
  if (result === undefined) throw new Error('Tool returned no result');
  writeFileSync(evidence, JSON.stringify(result, null, 2) + '\n', { encoding: 'utf8', flag: 'wx' });
  console.log('Captured ' + backend + ' evidence: ' + evidence);
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  main().catch((error) => { console.error(error.message); process.exitCode = 1; });
}
