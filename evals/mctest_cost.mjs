// Drive the regular scenario and compare equivalent read calls at one checkpoint.
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { mctestRequest } from '../.agents/skills/mc-quality-assurance/scripts/adapters.mjs';
import { run } from '../.agents/skills/mc-quality-assurance/scripts/mctest_scenario.mjs';

const { values } = parseArgs({ options: {
  scenario: { type: 'string' }, 'game-dir': { type: 'string' }, out: { type: 'string' },
  port: { type: 'string' }, wait: { type: 'string' }, quit: { type: 'boolean' },
  mcp: { type: 'string' }, checkpoint: { type: 'string', default: 'fire-shot' },
}});
const bytes = value => Buffer.byteLength(JSON.stringify(value));
const timed = async callback => {
  const start = performance.now();
  const value = await callback();
  return { value, ms: Math.round(performance.now() - start) };
};

async function measure(values) {
  const child = spawn(process.execPath, [resolve(values.mcp)], {
    stdio: ['pipe', 'pipe', 'inherit'], env: { ...process.env, MCTEST_PORT: values.port },
  });
  const lines = createInterface({ input: child.stdout });
  const pending = new Map();
  let id = 0;
  lines.on('line', line => {
    try {
      const reply = JSON.parse(line);
      const target = pending.get(reply.id);
      if (target) target(reply);
    } catch {
      // Stdio is owned by this bridge. Ignore banners outside the protocol.
    }
  });
  function request(method, params) {
    const key = ++id;
    return new Promise((result, reject) => {
      const timer = setTimeout(() => {
        pending.delete(key);
        reject(new Error('MCP timed out on ' + method));
      }, 20000);
      pending.set(key, reply => {
        clearTimeout(timer);
        pending.delete(key);
        if (reply.error || reply.result?.isError) reject(new Error(method + ' failed'));
        else result(reply.result);
      });
      child.stdin.write(JSON.stringify({ id: key, jsonrpc: '2.0', method, params }) + '\n');
    });
  }
  child.stdin.on('error', error => { if (error.code !== 'EPIPE') console.error(error.message); });
  try {
    const negotiation = await timed(() => request('initialize', {
      protocolVersion: '2025-03-26', capabilities: {}, clientInfo: { name: 'mqdk-benchmark', version: '1.0.0' },
    }));
    child.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');
    const tools = await request('tools/list', {});
    const measurements = [];
    for (const [index, method] of ['snapshot', 'player', 'snapshot', 'player'].entries()) {
      const tool = 'mc_' + method;
      if (!tools.tools.some(entry => entry.name === tool)) throw new Error('Missing registered ' + tool);
      const mcp = () => timed(() => request('tools/call', { name: tool, arguments: {} }));
      const direct = () => timed(() => mctestRequest(values.port, method, {}));
      const [first, second] = index % 2 ? [mcp, direct] : [direct, mcp];
      const one = await first();
      const two = await second();
      const [raw, wrapped] = index % 2 ? [two, one] : [one, two];
      const body = JSON.parse(wrapped.value.content.find(row => row.type === 'text').text);
      const field = method === 'snapshot' ? 'guiScale' : 'food';
      if (body[field] !== raw.value[field]) throw new Error('MCP and direct RPC disagree on ' + field);
      measurements.push({ method, field, sample: body[field], direct_bytes: bytes(raw.value),
        direct_ms: raw.ms, mcp_bytes: bytes(wrapped.value), mcp_ms: wrapped.ms });
    }
    return { initialize_ms: negotiation.ms, initialize_bytes: bytes(negotiation.value),
      tools_list_bytes: bytes(tools), tools_count: tools.tools.length, measurements };
  } finally {
    child.stdin.end();
    child.kill();
    lines.close();
  }
}

let sampled = false;
process.exitCode = await run(values, async step => {
  if (step.id !== values.checkpoint) return;
  sampled = true;
  await writeFile(resolve(values.out, 'mcp-cost.json'), JSON.stringify(await measure(values), null, 2), { flag: 'wx' });
});
if (!sampled) {
  console.error('Scenario did not run the requested MCP checkpoint');
  process.exitCode = 1;
}
