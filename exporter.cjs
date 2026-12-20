/* Use CorosLink's own export service and package version in a temporary Electron application. */
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const { createRequire } = require('node:module');
const { pathToFileURL } = require('node:url');
const { createHash } = require('node:crypto');
const { spawnSync } = require('node:child_process');

async function launch() {
  const checkout = path.resolve(process.argv[2]);
  const manifest = JSON.parse(await fs.readFile(path.join(checkout, 'package.json'), 'utf8'));
  const runner = await fs.mkdtemp(path.join(os.tmpdir(), 'norulab-coros-export-'));
  await fs.writeFile(path.join(runner, 'package.json'), JSON.stringify({
    name: manifest.name, version: manifest.version, main: 'main.cjs'
  }));
  await fs.writeFile(path.join(runner, 'main.cjs'), 'require(' + JSON.stringify(__filename) + ');');
  const electron = createRequire(path.join(checkout, 'package.json'))('electron');
  const result = spawnSync(electron, [runner, ...process.argv.slice(2)], {stdio: 'inherit'});
  if (result.error) throw result.error;
  process.exitCode = result.status ?? 1;
}

async function main() {
  const { app } = require('electron');
  const checkout = path.resolve(process.argv[2]);
  const out = path.resolve(process.argv[3] || __dirname);
  const localRequire = createRequire(path.join(checkout, 'package.json'));
  const load = (name) => localRequire('./dist-electron/' + name);
  const userData = await fs.mkdtemp(path.join(os.tmpdir(), 'norulab-coros-profile-'));
  app.setPath('userData', userData);
  await app.whenReady();
  const wf = load('corosWatchfaceService.js');
  const { CorosWatchfaceCompiler } = load('corosWatchfaceCompiler.js');
  const { getWatchfaceTarget } = load('watchfaceTargets.js');
  const { readLayoutHeaders, findCorosBitmapBlocks, decodeCorosLayout } = load('corosBinLayout.js');
  const { createServer } = await import(pathToFileURL(path.join(checkout, 'node_modules/vite/dist/node/index.js')).href);
  const original = path.join(out, 'pace-pro.dat');
  const dat = await localRequire('unzipper').Open.file(original);
  async function artwork(filename) {
    const file = dat.files.find(entry => entry.path === 'watchface_800x800/' + filename);
    const data = await file.buffer();
    return { dataUrl: 'data:image/png;base64,' + data.toString('base64'), width: 800, height: 800 };
  }
  const vite = await createServer({ root: checkout, server: { middlewareMode: true, hmr: false, watch: null },
    optimizeDeps: { noDiscovery: true, include: [] }, logLevel: 'error' });
  let design;
  try {
    const { makeDefaultDesign, isTemplateBackgroundUntouched } = await vite.ssrLoadModule('/src/watchfaces/watchfaceBackground.ts');
    const { materializeLegacyAodDesign } = await vite.ssrLoadModule('/src/watchfaces/watchfaceDisplayModes.ts');
    design = makeDefaultDesign();
    design.artwork = await artwork('background.png');
    design.modeDesigns = { aod: materializeLegacyAodDesign(design, await artwork('backgroundaod.png')) };
    assert(isTemplateBackgroundUntouched(design, design.artwork.dataUrl));
  } finally { await vite.close(); }

  const source = await wf.selectCorosWatchfaceArchive(original);
  const preview = await dat.files.find(entry => entry.path === 'watchface_800x800/thmb.png').buffer();
  assert.equal(preview.readUInt32BE(16), 800);
  assert.equal(preview.readUInt32BE(20), 800);
  const target = getWatchfaceTarget('pace-pro');
  const name = JSON.parse(await fs.readFile(path.join(__dirname,'assets',path.basename(out),'layout.json'),'utf8')).name;
  const file = path.join(out, path.basename(out)+'-PACE-Pro.zip');
  await wf.exportCorosWatchfaceProject({
    sourceArchiveId: source.archiveId, firmwareType: target.firmwareType, name, design,
    previewDataUrl: 'data:image/png;base64,' + preview.toString('base64')
  }, file);
  const envelope = await localRequire('unzipper').Open.file(file);
  const stamp = JSON.parse(await envelope.files.find(e => e.path === 'coroslink-project.json').buffer()).exportedBy;
  assert.equal(stamp.app, 'CorosLink');
  assert.equal(stamp.version, localRequire('./package.json').version);
  for (const name of ['starter.dat','preview.png']) {
    const body = await envelope.files.find(e => e.path === name).buffer();
    assert.equal(stamp.sha256[name], createHash('sha256').update(body).digest('hex'));
  }
  const project = await wf.readCorosWatchfaceProjectPackage(file);
  assert.equal(project.manifest.sourceTemplateId, '2609181');
  assert.equal(project.manifest.name, name);
  assert.equal(project.manifest.firmwareType, target.firmwareType);
  assert.equal(project.manifest.design.artwork.dataUrl, design.artwork.dataUrl);
  assert.equal(project.manifest.design.modeDesigns.aod.artwork.dataUrl, design.modeDesigns.aod.artwork.dataUrl);
  assert(project.starterArchive.equals(await fs.readFile(original)), 'The portable DAT changed during export');
  const reopened = await wf.selectCorosWatchfaceArchive(file);
  const details = await wf.describeCorosWatchfaceTemplate(reopened.archiveId);
  assert.deepEqual(details.resolutions.map(r => r.width).sort((a,b) => a-b), [416,800]);
  for (const r of details.resolutions) {
    assert.equal(r.config.time_hour_high_font, 'time');
    assert.equal(r.config.french_date_day_font, 'calendar');
    assert.equal(r.aodConfig.time_minute_low_font, 'ambient_time');
  }

  const compiler = new CorosWatchfaceCompiler(path.join(userData, 'compiler'));
  const result = await compiler.compile(original, name, target);
  assert.equal(result.model, 'pace-pro');
  const bytes = await fs.readFile(result.filePath);
  const headers = readLayoutHeaders(bytes);
  const blocks = findCorosBitmapBlocks(bytes, Math.max(...headers.map(h => h.offset + h.length)));
  const layout = decodeCorosLayout(bytes, blocks);
  assert.deepEqual(result.warnings, []);
  assert.deepEqual(layout.warnings, []);
  for (const mode of layout.modes) {
    assert.equal(mode.elements.filter(e => e.id.startsWith('time.') && e.active).length, 4);
  }
  await fs.writeFile(path.join(out, 'pace-pro.bin'), bytes);
  await fs.writeFile(path.join(out, 'qa/compilation.json'), JSON.stringify({
    modele: result.model, octets: bytes.length,
    identifiant_local: result.faceId, format: bytes.toString('ascii', 0, 4), avertissements: result.warnings,
    groupes_images: blocks.map(({width,height,frameCount}) => [width,height,frameCount]),
    modes: layout.modes.map(m => m.elements.filter(e => e.active).map(e => e.id))
  }, null, 2) + '\n');
  console.log(result.model, bytes.length, bytes.toString('ascii', 0, 4), result.warnings, layout.modes.length);
}
if (process.versions.electron) {
  const { app } = require('electron');
  main().then(() => app.exit(0), error => { console.error(error); app.exit(1); });
} else {
  launch().catch(error => { console.error(error); process.exitCode = 1; });
}
