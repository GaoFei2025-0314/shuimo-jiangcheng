const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');

test('the browser decoder restores Python-encoded architecture arrays', async () => {
  const root = join(__dirname, '..');
  const stone = [
    [32767, -32768, 1, -32768, 32767, 0, -32767, 32766, 256],
    [0, 2, 1, 1, 0, 2],
    [0, 128, 255],
    [0, 6]
  ];
  const plaster = [[-12, 34, 56, 78, 90, 12, 0, 33, -1], [0, 1, 2], [255, 255, 127]];
  const packed = JSON.parse(execFileSync('python3', ['-B', '-c', [
    'import json, sys',
    'from tools.blender.architecture_codec import encode_architecture',
    'json.dump(encode_architecture(json.load(sys.stdin)), sys.stdout)'
  ].join('\n')], {
    cwd: root, input: JSON.stringify({ gate: { stone, plaster }, tower: { plaster } }), encoding: 'utf8'
  }));
  const source = readFileSync(join(root, 'src/architecture-codec.js'), 'utf8');
  const unpack = compileFunction(`${source}\nreturn unpackArchitecture;`)();
  const decoded = await unpack(packed);
  const typedPlaster = [new Int16Array(plaster[0]), new Uint16Array(plaster[1]), new Uint8Array(plaster[2])];
  assert.deepEqual(decoded, {
    gate: {
      stone: [new Int16Array(stone[0]), new Uint16Array(stone[1]), new Uint8Array(stone[2]), new Uint32Array(stone[3])],
      plaster: typedPlaster
    },
    tower: { plaster: typedPlaster }
  });
});
