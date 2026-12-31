// Drive the actual Blockbench web codecs in an isolated local Chromium session.
import { spawn } from 'node:child_process';
import { createReadStream } from 'node:fs';
import { mkdir, mkdtemp, readFile, realpath, rm, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { basename, dirname, extname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { parseArgs } from 'node:util';

const mime = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.gif': 'image/gif', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.wasm': 'application/wasm' };

async function serve(root) {
  const server = createServer(async (incoming, response) => {
    try {
      const url = new URL(incoming.url, 'http://127.0.0.1');
      const request = decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname);
      if (!/^\/(?:index\.html|favicon\.png|(?:dist|css|font|assets|lib)\/.*)$/.test(request)) {
        throw new Error('outside web app');
      }
      const file = await realpath(resolve(root, '.' + request));
      const inside = relative(root, file);
      if (inside === '..' || inside.startsWith('..' + sep) || isAbsolute(inside) || !(await stat(file)).isFile()) {
        throw new Error('outside web app');
      }
      response.setHeader('Content-Type', mime[extname(file)] ?? 'application/octet-stream');
      createReadStream(file).on('error', () => response.destroy()).pipe(response);
    } catch {
      response.statusCode = 404;
      response.end();
    }
  });
  await new Promise((ready, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', ready);
  });
  return server;
}

async function until(description, run, milliseconds, live = () => true) {
  const end = Date.now() + milliseconds;
  let issue;
  while (Date.now() < end && live()) {
    try {
      const value = await run();
      if (value) return value;
    } catch (error) {
      issue = error;
    }
    await delay(250);
  }
  throw new Error(description + (issue ? ': ' + issue.message : ''));
}

async function browserSession(application, profile, executable) {
  const browser = spawn(executable, [
    '--headless=new', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1',
    '--user-data-dir=' + profile, '--window-size=1280,840', '--no-first-run',
    '--disable-background-networking', '--enable-unsafe-swiftshader',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', application
  ], { windowsHide: true, stdio: ['ignore', 'ignore', 'ignore'] });
  let failed;
  browser.on('error', (error) => { failed = error; });
  try {
    const target = await until('Chromium DevTools target did not start', async () => {
      const firstLine = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split(/\r?\n/)[0];
      if (!/^[0-9]+$/.test(firstLine)) return null;
      const pages = await (await fetch('http://127.0.0.1:' + firstLine + '/json/list',
        { signal: AbortSignal.timeout(3000) })).json();
      const page = pages.find(({ url, type }) => type === 'page' && url === application);
      return page?.webSocketDebuggerUrl;
    }, 30000, () => !failed && browser.exitCode === null);
    const socket = new WebSocket(target);
    await new Promise((done, bad) => {
      const timeout = setTimeout(() => bad(new Error('DevTools connection timed out')), 5000);
      socket.addEventListener('open', () => { clearTimeout(timeout); done(); }, { once: true });
      socket.addEventListener('error', () => { clearTimeout(timeout); bad(new Error('DevTools connection error')); }, { once: true });
    });
    return { browser, socket };
  } catch (error) {
    browser.kill();
    throw failed ?? error;
  }
}

function commands(socket) {
  const awaiting = new Map();
  let sequence = 0;
  socket.addEventListener('message', ({ data }) => {
    const packet = JSON.parse(data);
    awaiting.get(packet.id)?.(packet.error ? new Error(packet.error.message) : null, packet.result);
  });
  socket.addEventListener('close', () => {
    for (const finish of awaiting.values()) finish(new Error('DevTools closed'));
  });
  return (method, params = {}) => new Promise((done, reject) => {
    const id = ++sequence;
    const timeout = setTimeout(() => finish(new Error('DevTools timed out: ' + method)), 20000);
    function finish(error, value) {
      clearTimeout(timeout);
      awaiting.delete(id);
      if (error) reject(error); else done(value);
    }
    awaiting.set(id, finish);
    socket.send(JSON.stringify({ id, method, params }));
  });
}

async function evaluate(cdp, expression) {
  const value = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (value.exceptionDetails) {
    throw new Error(value.exceptionDetails.exception?.description ?? value.exceptionDetails.text);
  }
  return value.result.value;
}

async function previewTextures(cdp, resources) {
  const root = await realpath(resources);
  const textures = await evaluate(cdp, 'Texture.all.map(({uuid, namespace, folder, name}) => ({uuid, namespace, folder, name}))');
  const loaded = {};
  const missing = [];
  const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  for (const texture of textures) {
    const candidate = join(root, 'assets', texture.namespace || 'minecraft', 'textures', texture.folder, texture.name);
    const path = await realpath(candidate).catch(error => {
      if (error.code !== 'ENOENT') throw error;
      return null;
    });
    if (!path) { missing.push(texture.name); continue; }
    const inside = relative(root, path);
    if (!inside || inside === '..' || inside.startsWith('..' + sep) || isAbsolute(inside)) {
      throw new Error('Texture outside resource root: ' + texture.name);
    }
    const info = await stat(path);
    if (!info.isFile() || info.size > 8 * 1024 * 1024) throw new Error('Invalid texture file: ' + texture.name);
    const png = await readFile(path);
    if (!png.subarray(0, 8).equals(signature)) throw new Error('Expected PNG: ' + texture.name);
    loaded[texture.uuid] = 'data:image/png;base64,' + png.toString('base64');
  }
  await evaluate(cdp, '(async (loaded) => { for (const texture of Texture.all) {'
    + ' if (loaded[texture.uuid]) { texture.fromDataURL(loaded[texture.uuid]); await texture.img.decode(); } } })('
    + JSON.stringify(loaded) + ')');
  return { loaded: Object.keys(loaded).length, missing };
}

function convert(model, sourceType, target, animation, pose) {
  const codecs = window.Codecs;
  const input = { name: 'mqdk-model', path: '', content: model };
  const bedrock = Object.hasOwn(model, 'minecraft:geometry');
  if (sourceType === '.bbmodel') {
    codecs.project.load(model, input);
  } else if (model.mqdkRig === 1) {
    window.newProject('bedrock');
    const project = window.Project;
    project.geometry_name = model.name;
    project.texture_width = project.texture_height = 64;
    project.box_uv = true;
    const groups = new Map();
    for (const [name, parent, origin, from, size, uv_offset] of model.parts) {
      if (groups.has(name) || (parent !== null && !groups.has(parent))) throw Error('Invalid hierarchy');
      const group = new window.Group({ name, origin }).addTo(groups.get(parent) ?? 'root').init();
      groups.set(name, group);
      const to = from.map((p, i) => p + size[i]);
      new window.Cube({ name, from, to, uv_offset, box_uv: true }).addTo(group).init();
    }
    animation = model.clip;
  } else if (bedrock) {
    codecs.bedrock.load(model, input);
  } else {
    codecs.java_block.load(model, input);
  }
  const detected = window.Format.id;
  const animationCodec = window.AnimationCodec.codecs.bedrock;
  const isRig = detected === 'bedrock';
  if ((target === 'bedrock' || target === 'animation' || animation) && !isRig) {
    throw new Error('A Blockbench Bedrock Entity rig is required');
  }
  if (animation) animationCodec.loadFile({ json: animation, path: '' });
  if (pose) {
    const group = window.Group.all.find(g => g.name === pose.bone);
    const clip = window.Animation.all.find(a => a.name === pose.clip);
    const key = clip?.animators[group?.uuid]?.rotation.find(k => k.time === pose.time);
    if (!isRig || !key || !['x','y','z'].includes(pose.axis) || !Number.isFinite(pose.degrees))
      throw Error('Unknown rotation key or invalid pose');
    key.data_points[0][pose.axis] = String(pose.degrees);
  }
  if (target === 'java') {
    if (detected !== 'java_block') throw new Error('A Java Block/Item project is required');
    window.Project.java_block_version = '1.21.1';
    const incompatible = window.Cube.all.some(cube => cube.rotation.filter(angle => angle !== 0).length > 1);
    if (incompatible) throw new Error('Multiple rotation axes cannot be exported to Minecraft 1.21.1');
  }
  // Serialize JSON as an object only after the upstream codec has built it.
  let data;
  if (target === 'animation') {
    const clips = window.Animation.all;
    if (!clips.length) throw new Error('The rig has no animations to export');
    data = animationCodec.compileFile(clips);
  } else {
    const codec = { java: codecs.java_block, bedrock: codecs.bedrock, bbmodel: codecs.project }[target];
    data = codec.compile({ raw: true });
  }
  return { data: typeof data === 'string' ? data : JSON.stringify(data, null, 2),
    format: detected, cubes: window.Cube.all.length, clips: window.Animation.all.length,
    applicationVersion: window.Blockbench.version };
}

async function main() {
  const { values } = parseArgs({ options: {
    app: { type: 'string' }, chromium: { type: 'string' }, input: { type: 'string' }, pose: { type: 'string' },
    output: { type: 'string' }, format: { type: 'string', default: 'java' },
    screenshot: { type: 'string' }, textures: { type: 'string' }, animation: { type: 'string' }
  }});
  if (!values.app || !values.chromium || !values.input || !values.output
    || !['java', 'bbmodel', 'bedrock', 'animation'].includes(values.format)) {
    throw new Error('Use --app BLOCKBENCH_CHECKOUT --chromium EXECUTABLE --input FILE --output FILE [--format java|bbmodel|bedrock|animation] [--animation FILE] [--screenshot PNG --textures RESOURCE_ROOT]');
  }
  const app = await realpath(values.app);
  const metadata = JSON.parse(await readFile(join(app, 'package.json'), 'utf8'));
  if (metadata.name !== 'Blockbench' || metadata.version !== '5.2.4') throw new Error('Expected Blockbench 5.2.4');
  await stat(join(app, 'dist', 'bundle.js'));
  const source = extname(values.input).toLowerCase();
  if (!['.json', '.bbmodel'].includes(source)) throw new Error('Input needs Java/Bedrock model JSON or BBModel');
  const model = JSON.parse(await readFile(values.input, 'utf8'));
  const animation = values.animation ? JSON.parse(await readFile(values.animation, 'utf8')) : null;
  const profile = await mkdtemp(join(tmpdir(), 'mqdk-bb-'));
  let active;
  const server = await serve(app);
  try {
    const url = 'http://127.0.0.1:' + server.address().port + '/';
    active = await browserSession(url, profile, await realpath(values.chromium));
    const cdp = commands(active.socket);
    await until('Blockbench codecs did not initialize',
      () => evaluate(cdp, 'Boolean(window.Codecs?.java_block && window.Codecs?.project && window.Codecs?.bedrock && window.AnimationCodec?.codecs?.bedrock && window.Blockbench?.version)'), 45000);
    const result = await evaluate(cdp, '(' + convert.toString() + ')('
      + [model, source, values.format, animation, values.pose ? JSON.parse(await readFile(values.pose, 'utf8')) : null]
        .map(item => JSON.stringify(item)).join(',') + ')');
    const output = resolve(values.output);
    await mkdir(dirname(output), { recursive: true });
    await writeFile(output, result.data.trimEnd() + '\n', { flag: 'wx' });
    const preview = values.screenshot && values.textures ? await previewTextures(cdp, values.textures) : null;
    if (values.screenshot) {
      await evaluate(cdp, 'new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))');
      const image = await cdp('Page.captureScreenshot', { format: 'png' });
      await writeFile(resolve(values.screenshot), Buffer.from(image.data, 'base64'), { flag: 'wx' });
    }
    const { data, ...summary } = result;
    console.log(JSON.stringify({ ...summary, output, ...(preview ? { preview } : {}) }));
  } finally {
    if (active) {
      const exited = new Promise(resolveExit => {
        if (active.browser.exitCode !== null || active.browser.signalCode !== null) resolveExit();
        else active.browser.once('close', resolveExit);
      });
      active.socket.close();
      active.browser.kill();
      await Promise.race([exited, delay(3000)]);
    }
    server.closeAllConnections();
    server.close();
    // Chromium child processes can hold profile files momentarily after shutdown.
    if (dirname(resolve(profile)) === resolve(tmpdir()) && basename(profile).startsWith('mqdk-bb-')) {
      await rm(profile, { recursive: true, force: true, maxRetries: 6, retryDelay: 300 }).catch(() => {});
    }
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
