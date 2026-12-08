// Run a repeatable scenario inside a world created by this script.
import { randomUUID } from 'node:crypto';
import { copyFile, mkdir, readFile, readdir, realpath, stat, writeFile } from 'node:fs/promises';
import { basename, isAbsolute, relative, resolve, sep } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { parseArgs } from 'node:util';
import { isDeepStrictEqual } from 'node:util';
import { mctestRequest } from './adapters.mjs';

const methods = new Set(['status', 'snapshot', 'player', 'block', 'entities', 'screenshot',
  'command', 'window.resize', 'time.step', 'time.status', 'key', 'click', 'look', 'teleport']);
const mutating = new Set(['command', 'window.resize', 'time.step', 'key', 'click', 'look', 'teleport']);

function safePath(root, path) {
  const child = relative(root, path);
  return child && !isAbsolute(child) && child !== '..' && !child.startsWith('..' + sep);
}

function get(value, path) {
  if (!path) return value;
  if (typeof path !== 'string' || !path.startsWith('/')) throw new Error('Expected a JSON Pointer');
  for (const part of path.slice(1).split('/')) {
    const name = part.replace(/~1/g, '/').replace(/~0/g, '~');
    value = value && Object.hasOwn(value, name) ? value[name] : undefined;
  }
  return value;
}

function expect(result, rule) {
  const observed = get(result, rule.path);
  if (Object.hasOwn(rule, 'equals') && !isDeepStrictEqual(observed, rule.equals)) {
    throw new Error(rule.path + ' expected ' + JSON.stringify(rule.equals)
      + ' got ' + JSON.stringify(observed));
  }
  if (Object.hasOwn(rule, 'includes')) {
    if (typeof observed !== 'string' && !Array.isArray(observed)) throw new Error(rule.path + ' needs a string or array');
    if (!observed.includes(rule.includes)) throw new Error(rule.path + ' missing ' + JSON.stringify(rule.includes));
  }
  if (Object.hasOwn(rule, 'exists') && (observed !== undefined) !== rule.exists) {
    throw new Error(rule.path + ' existence differs from expectation');
  }
  return { path: rule.path, observed: observed ?? null };
}

async function artifactFiles(gameDir, rule) {
  if (typeof rule.directory !== 'string' || !/^\.[a-z0-9]+$/.test(rule.suffix)) {
    throw new Error('Expected an artifact directory and file extension');
  }
  const requested = resolve(gameDir, rule.directory);
  if (!safePath(gameDir, requested)) throw new Error('Artifact directory outside the test instance');
  const directory = await realpath(requested).catch(error => {
    if (error.code !== 'ENOENT') throw error;
    return null;
  });
  if (!directory) return [];
  if (!safePath(gameDir, directory)) throw new Error('Artifact directory resolves outside the test instance');
  const files = await readdir(directory, { withFileTypes: true });
  const selected = files.filter(file => file.isFile() && file.name.endsWith(rule.suffix));
  return Promise.all(selected.map(async file => {
    const path = resolve(directory, file.name);
    const info = await stat(path);
    return { path, bytes: info.size, changed: info.mtimeMs };
  }));
}

async function collectArtifact(gameDir, output, previous, rule) {
  for (let i = 0; i < 24; i++) {
    const files = await artifactFiles(gameDir, rule);
    const additions = files.filter(file => file.bytes > 0 &&
      !previous.some(old => old.path === file.path && old.changed === file.changed && old.bytes === file.bytes));
    if (additions.length) {
      for (const item of additions) await copyFile(item.path, resolve(output, basename(item.path)));
      return additions;
    }
    await delay(500);
  }
  throw new Error('No new ' + rule.suffix + ' artifact in ' + rule.directory);
}

async function ready(request, gameDir, seconds) {
  const deadline = Date.now() + seconds * 1000;
  let reason = '';
  while (Date.now() < deadline) {
    let state;
    try { state = await request('status', {}, 4000); }
    catch (error) { reason = error.message; }
    if (state?.ready) {
      if (state.minecraftVersion !== '1.21.1' || String(state.loader).toLowerCase() !== 'neoforge') {
        throw new Error('The control port is serving a different game version or loader');
      }
      if (await realpath(state.gameDir) !== gameDir) {
        throw new Error('The control port is serving another game directory');
      }
      if (state.state !== 'title' || state.singleplayer) {
        throw new Error('Start a fresh client at the title screen');
      }
      return state;
    }
    await delay(1000);
  }
  throw new Error('Timed out waiting for a ready client: ' + reason);
}

async function run(options) {
  const gameDir = await realpath(options['game-dir']);
  const output = resolve(options.out);
  const config = JSON.parse(await readFile(options.scenario, 'utf8'));
  if (!Array.isArray(config.steps) || !config.steps.length || config.steps.length > 60) {
    throw new Error('Specify between 1 and 60 scenario steps');
  }
  const ids = new Set();
  for (const step of config.steps) {
    if (!/^[a-z0-9-]{1,60}$/.test(step.id) || !methods.has(step.method) || ids.has(step.id)) {
      throw new Error('Duplicate id or unsupported scenario step: ' + step.id);
    }
    ids.add(step.id);
  }
  await mkdir(output, { recursive: false });
  const request = (method, params = {}, time = 12000) => mctestRequest(options.port, method, params, time);
  const report = { schemaVersion: 1, version: '1.21.1', status: 'fail', steps: [] };
  let attached = false;
  let created = false;
  try {
    const startup = await ready(request, gameDir, Number(options.wait));
    attached = true;
    report.startup = startup;
    const mods = new Set(startup.mods?.map(mod => mod.id));
    for (const id of config.requireMods ?? []) {
      if (!mods.has(id)) throw new Error('Required runtime mod absent: ' + id);
    }
    const artifactRules = config.artifacts ?? [];
    const previousArtifacts = await Promise.all(artifactRules.map(rule => artifactFiles(gameDir, rule)));
    report.world = await request('world.create', {
      name: 'mqdk-' + randomUUID().slice(0, 12), seed: String(config.seed ?? 617),
      gamemode: 'creative', flat: true, structures: false, difficulty: 'peaceful',
      cheats: true, timeoutMs: 120000
    }, 130000);
    created = true;
    const active = await request('status');
    if (active.state !== 'in-world' || !active.singleplayer) throw new Error('Expected integrated server');
    for (const step of config.steps) {
      const start = performance.now();
      if (mutating.has(step.method)) {
        const state = await request('status');
        if (state.state !== 'in-world' || !state.singleplayer) throw new Error('Scenario lost its test world');
      }
      if (step.delayMs) {
        if (!Number.isSafeInteger(step.delayMs) || step.delayMs < 0 || step.delayMs > 15000) {
          throw new Error('Step delay must be 0–15000 ms');
        }
        await delay(step.delayMs);
      }
      const params = step.method === 'screenshot' ? { name: step.id, inline: false } : step.params ?? {};
      const result = await request(step.method, params);
      const entry = { id: step.id, method: step.method, milliseconds: Math.round(performance.now() - start) };
      report.steps.push(entry);
      if (step.method === 'screenshot') {
        const shot = await realpath(result.path);
        const screenshots = await realpath(resolve(gameDir, 'mctest', 'screenshots'));
        if (!safePath(screenshots, shot) || !(await stat(shot)).isFile()) {
          throw new Error('Screenshot outside the owning game directory');
        }
        await copyFile(shot, resolve(output, step.id + '-' + basename(shot)));
      }
      await writeFile(resolve(output, step.id + '.json'), JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
      entry.observed = (step.expect ?? []).map(rule => expect(result, rule));
    }
    report.artifacts = [];
    for (const [index, rule] of artifactRules.entries()) {
      report.artifacts.push(...await collectArtifact(gameDir, output, previousArtifacts[index], rule));
    }
    report.status = 'pass';
  } catch (error) {
    report.error = error.message;
  } finally {
    try {
      if (created) await request('world.leave', { timeoutMs: 45000 }, 55000);
    } catch (error) {
      report.cleanupError = error.message;
    }
    if (attached && options.quit) {
      try { await request('quit', {}, 15000); }
      catch (error) { report.cleanupError ??= error.message; }
    }
    if (report.cleanupError) report.status = 'fail';
    await writeFile(resolve(output, 'report.json'), JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  }
  console.log(JSON.stringify({ status: report.status, steps: report.steps.length,
    output, error: report.error, cleanupError: report.cleanupError }));
  return report.status === 'pass' ? 0 : 1;
}

const { values } = parseArgs({ options: {
  scenario: { type: 'string' }, 'game-dir': { type: 'string' }, out: { type: 'string' },
  port: { type: 'string', default: '25599' }, wait: { type: 'string', default: '180' }, quit: { type: 'boolean' }
}});
if (!values.scenario || !values['game-dir'] || !values.out || !(Number(values.wait) > 0)) {
  console.error('Use --scenario FILE --game-dir ISOLATED_DIRECTORY --out NEW_DIRECTORY [--port PORT] [--quit]');
  process.exitCode = 1;
} else {
  run(values).then(code => { process.exitCode = code; })
    .catch(error => { console.error(error.message); process.exitCode = 1; });
}
