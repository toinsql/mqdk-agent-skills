// Run a repeatable scenario inside a world created by this script.
import { randomUUID } from 'node:crypto';
import { copyFile, mkdir, readFile, readdir, realpath, stat, writeFile } from 'node:fs/promises';
import { basename, isAbsolute, relative, resolve, sep } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { parseArgs } from 'node:util';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';
import { mctestRequest } from './adapters.mjs';

const methods = new Set(['status', 'snapshot', 'player', 'block', 'entities', 'screenshot',
  'command', 'window.resize', 'time.step', 'time.status', 'key', 'click', 'clickWidget', 'look', 'teleport',
  'keybind', 'selectSlot', 'closeScreen', 'reloadResources', 'clickSlot', 'useOn', 'useItem', 'breakBlock',
  'world.reopen', 'quickMoveItem']);
const mutating = new Set(['command', 'window.resize', 'time.step', 'key', 'click', 'clickWidget', 'look', 'teleport',
  'keybind', 'selectSlot', 'closeScreen', 'reloadResources', 'clickSlot', 'useOn', 'useItem', 'breakBlock',
  'world.reopen', 'quickMoveItem']);

function worldSettings(world = {}) {
  const { flat = true, structures = false, gamemode = 'creative', difficulty = 'peaceful' } = world;
  if (typeof flat !== 'boolean' || typeof structures !== 'boolean'
      || !['creative', 'survival', 'adventure'].includes(gamemode)
      || !['peaceful', 'easy', 'normal', 'hard'].includes(difficulty)) {
    throw new Error('Invalid scenario world parameters');
  }
  return { flat, structures, gamemode, difficulty };
}

async function quickMoveItem(request, params) {
  const { item, menu, slots } = params;
  if (typeof item !== 'string' || !/^[a-z0-9_.-]+:[a-z0-9_./-]+$/.test(item)
      || typeof menu !== 'string' || !Number.isSafeInteger(slots) || slots < 1 || slots > 108) {
    throw new Error('Specify item, menu class and number of source slots');
  }
  const { container, screen } = await request('snapshot');
  if (container?.menuClass !== menu) {
    throw new Error('Expected source menu ' + menu + '; observed ' + (container?.menuClass ?? screen?.simpleName ?? 'none'));
  }
  const matches = container.slots.filter(row => row.index < slots && row.active && row.item === item);
  if (!matches.length) throw new Error('Missing source item ' + item);
  for (const row of matches) {
    await request('clickSlot', { index: row.index, clickType: 'QUICK_MOVE' });
  }
  return { slots: matches.map(row => row.index), item, count: matches.reduce((sum, row) => sum + row.count, 0) };
}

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
  const names = rule.files ?? [];
  if (!Array.isArray(names) || names.some(name => typeof name !== 'string' ||
    !/^[a-zA-Z0-9_-]+\.[a-z0-9]+$/.test(name) || !name.endsWith(rule.suffix))) {
    throw new Error('Expected simple artifact names matching ' + rule.suffix);
  }
  for (let i = 0; i < 24; i++) {
    const files = await artifactFiles(gameDir, rule);
    const additions = files.filter(file => file.bytes > 0 &&
      !previous.some(old => old.path === file.path && old.changed === file.changed && old.bytes === file.bytes));
    if (additions.length && names.every(name => additions.some(item => basename(item.path) === name))) {
      const selected = names.length ? additions.filter(item => names.includes(basename(item.path))) : additions;
      for (const item of selected) await copyFile(item.path, resolve(output, basename(item.path)));
      return selected;
    }
    await delay(500);
  }
  throw new Error('Missing new artifact(s) in ' + rule.directory + ': ' + (names.join(', ') || rule.suffix));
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

async function waitForSnapshot(request, step, params) {
  const deadline = Date.now() + step.expectWithinMs;
  let result = await request('snapshot', params, step.expectWithinMs);
  while (Date.now() < deadline) {
    try {
      for (const rule of step.expect) expect(result, rule);
      break;
    } catch {
      if (deadline - Date.now() <= 150) break;
      await delay(150);
      result = await request('snapshot', params, Math.max(1, deadline - Date.now()));
    }
  }
  return result;
}

export async function run(options, beforeStep) {
  const gameDir = await realpath(options['game-dir']);
  const output = resolve(options.out);
  const config = JSON.parse(await readFile(options.scenario, 'utf8'));
  const world = worldSettings(config.world);
  if (!Array.isArray(config.steps) || !config.steps.length || config.steps.length > 60) {
    throw new Error('Specify between 1 and 60 scenario steps');
  }
  const ids = new Set();
  for (const step of config.steps) {
    if (!/^[a-z0-9-]{1,60}$/.test(step.id) || !methods.has(step.method) || ids.has(step.id)) {
      throw new Error('Duplicate id or unsupported scenario step: ' + step.id);
    }
    if (step.expectWithinMs !== undefined && (step.method !== 'snapshot' ||
      !Number.isSafeInteger(step.expectWithinMs) || step.expectWithinMs < 1 ||
      step.expectWithinMs > 10000 || !Array.isArray(step.expect) || !step.expect.length)) {
      throw new Error('expectWithinMs requires a snapshot, assertions and a 1–10000 ms window');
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
      ...world, cheats: true, timeoutMs: 120000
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
      await beforeStep?.(step, gameDir);
      let result;
      if (step.method === 'world.reopen') {
        const { levelId } = report.world;
        if (typeof levelId !== 'string' || !/^mqdk-[0-9a-f-]{12}$/.test(levelId)) {
          throw new Error('Scenario has no owned save to reopen');
        }
        const left = await request('world.leave', { timeoutMs: 45000 }, 55000);
        if (!left.left) throw new Error('Owned world did not close and save');
        result = await request('world.join', { name: levelId, timeoutMs: 120000 }, 130000);
        const reopened = await request('status');
        if (result.levelId !== levelId || reopened.state !== 'in-world' || !reopened.singleplayer) {
          throw new Error('Scenario could not reopen its own world');
        }
      } else if (step.method === 'quickMoveItem') {
        result = await quickMoveItem(request, params);
      } else if (step.expectWithinMs) {
        result = await waitForSnapshot(request, step, params);
      } else {
        result = await request(step.method, params, step.method === 'reloadResources' ? 60000 : 12000);
      }
      if (step.method === 'reloadResources') {
        const deadline = Date.now() + 15000;
        let state = await request('status');
        while (state.state === 'loading' && state.singleplayer && Date.now() < deadline) {
          await delay(150);
          state = await request('status');
        }
        if (state.state !== 'in-world' || !state.singleplayer) {
          throw new Error('Resource reload did not return to the test world');
        }
      }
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

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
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
}
