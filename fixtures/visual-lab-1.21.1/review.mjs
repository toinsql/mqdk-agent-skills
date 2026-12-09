import { copyFile, readFile, realpath, rename, rm } from 'node:fs/promises';
import { randomUUID } from 'node:crypto';
import { resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';

const { values } = parseArgs({ options: {
  'game-dir': { type: 'string' }, out: { type: 'string' },
  port: { type: 'string', default: '25599' }, wait: { type: 'string', default: '180' },
  runner: { type: 'string' },
}});

const local = route => new URL(route, import.meta.url);
try {
  if (!values['game-dir'] || !values.out) throw new Error('Specify --game-dir and --out');
  const marker = await readFile(resolve(values['game-dir'], 'mqdk-art-review'), 'utf8');
  if (marker.trim() !== 'mqdkart-review-v1') throw new Error('Use a new game directory created by make_samples.py prepare');
  const runner = values.runner
    ? pathToFileURL(resolve(values.runner))
    : local('../../.agents/skills/mc-quality-assurance/scripts/mctest_scenario.mjs');
  const { run } = await import(runner);
  const guide = fileURLToPath(local('src/main/resources/assets/mqdkart/textures/item/alloy.png'));
  const scenario = fileURLToPath(local('review.json'));
  process.exitCode = await run({ ...values, scenario, quit: true }, async (step, game) => {
    if (step.id !== 'reload-guided') return;
    const live = resolve(game, 'resourcepacks/mqdk-review/assets/mqdkart/textures/item/alloy.png');
    if (await realpath(live) !== live) throw new Error('The active comparison texture must be a local regular file');
    const pending = live + '.' + randomUUID();
    try {
      await copyFile(guide, pending);
      await rename(pending, live);
    } finally {
      await rm(pending, { force: true });
    }
  });
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}

