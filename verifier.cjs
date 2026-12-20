/* Reconstruct the watch display using only the pixels and element addresses in the BIN. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const repo = path.resolve(process.argv[2]);
const out = path.resolve(process.argv[3] || __dirname);
const { readLayoutHeaders, findCorosBitmapBlocks, decodeCorosBitmapFrame, decodeCorosLayout } = require(path.join(repo, 'dist-electron/corosBinLayout.js'));
const { encodePng, decodePng } = require(path.join(repo, 'dist-electron/watchfaceCompiler/png.js'));
const data = fs.readFileSync(path.join(out, 'pace-pro.bin'));
const headers = readLayoutHeaders(data);
assert.deepEqual(headers.map(h => h.mode), ['normal', 'aod']);
const blocks = findCorosBitmapBlocks(data, Math.max(...headers.map(h => h.offset + h.length)));
const layout = decodeCorosLayout(data, blocks);
assert.deepEqual(layout.warnings, []);
const frames = blocks.map(block => Array.from({length: block.frameCount}, (_, i) => decodeCorosBitmapFrame(data, block, i)));
const clock = ['time.hour_high','time.hour_low','time.minute_high','time.minute_low'];

function render(mode, time, date) {
  const elements = layout.modes.find(m => m.mode === mode).elements;
  function get(id) {
    const item = elements.find(e => e.id === id && e.active);
    assert(item, id);
    return item;
  }
  const bg = get('background').asset.group;
  const pixels = Buffer.from(frames[bg][0]);
  const {width, height} = blocks[bg];
  assert.equal(width, 416);
  function paint(group, digit, x, y) {
    const block = blocks[group];
    assert.equal(block.frameCount, 10);
    assert(x >= 0 && y >= 0 && x + block.width <= width && y + block.height <= height);
    const glyph = frames[group][Number(digit)];
    for (let row = 0; row < block.height; row++) {
      for (let col = 0; col < block.width; col++) {
        const pos = (row * block.width + col) * 4;
        const dest = ((y + row) * width + x + col) * 4;
        const alpha = glyph[pos+3] / 255;
        for (let c = 0; c < 3; c++) pixels[dest+c] = Math.round(glyph[pos+c]*alpha + pixels[dest+c]*(1-alpha));
      }
    }
  }
  for (const [i, id] of clock.entries()) {
    const el = get(id);
    paint(el.asset.group, time[i], el.position.x, el.position.y);
  }
  if (mode === 'normal') {
    for (const [part, digits] of [['month', date.slice(0,2)], ['day', date.slice(2)]]) {
      const field = get('date.english.' + part);
      const group = field.asset.group;
      const rect = field.rect;
      for (const lang of ['french','spanish']) {
        const localized = get('date.' + lang + '.' + part);
        assert.equal(localized.asset.group, group);
        assert.deepEqual(localized.rect, rect);
      }
      const x = Math.round((rect.x0+rect.x1 - 2*blocks[group].width)/2);
      const y = Math.round((rect.y0+rect.y1 - blocks[group].height)/2);
      for (const [i, digit] of Array.from(digits).entries()) paint(group, digit, x+i*blocks[group].width, y);
    }
  }
  return {width, height, data:pixels};
}

for (const [mode, reference] of [['normal','actif'], ['aod','veille']]) {
  const rendered = render(mode, '1008', '1203');
  const expected = decodePng(fs.readFileSync(path.join(out,'qa', reference + '.png')));
  assert.equal(expected.width, rendered.width);
  let error = 0;
  let lit = 0;
  for (let i=0; i<rendered.data.length; i+=4) {
    for(let c=0; c<3; c++) error += Math.abs(expected.data[i+c] - rendered.data[i+c]);
    if (rendered.data[i]+rendered.data[i+1]+rendered.data[i+2] > 28) lit++;
  }
  const area = rendered.width*rendered.height;
  assert(error/(3*area) < 14, 'Compiled rendering diverges from the artwork');
  if (mode === 'aod') assert(lit/area < 0.1);
  fs.writeFileSync(path.join(out,'qa', 'binaire-' + reference + '.png'),encodePng(rendered));
  console.log(mode, 'mean RGB error', (error/(3*area)).toFixed(2), 'lit pixels', (100*lit/area).toFixed(2)+'%');
  const before = render(mode, '2359', '0228');
  const after = render(mode, '0000', '0229');
  assert(!before.data.equals(after.data));
  const dayChange = render(mode, '0000', '0301');
  assert.equal(after.data.equals(dayChange.data), mode === 'aod');
  if (mode === 'normal') fs.writeFileSync(path.join(out,'qa','binaire-minuit.png'),encodePng(after));
}
