import { createInterface } from 'node:readline';
const read = createInterface({ input: process.stdin });
read.on('line', (line) => {
  const { id, method, params } = JSON.parse(line);
  if (id === undefined) return;
  let result;
  if (method === 'initialize') {
    result = { protocolVersion: '2024-11-05', capabilities: { tools: {} }, serverInfo: { name: 'fixture', version: '1' } };
  } else if (method === 'tools/list') {
    result = { tools: [{ name: 'mc_get_class', inputSchema: { type: 'object' } }] };
  } else if (method === 'tools/call') {
    result = { content: [{ type: 'text', text: JSON.stringify(params.arguments) }] };
  }
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
});
