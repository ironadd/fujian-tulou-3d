import test from 'node:test';
import assert from 'node:assert/strict';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';

test('preview has separate door hinges, roof, UVs and complete materials', async () => {
  await MeshoptDecoder.ready;
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
  const root = (await io.read('public/Hean.glb')).getRoot();
  const doors = root.listNodes().filter((n) => n.getName().startsWith('Door'));
  assert.equal(doors.length, 2);
  assert.ok(doors[0].getTranslation()[0] * doors[1].getTranslation()[0] < 0);
  assert.ok(root.listNodes().some((n) => n.getName().includes('Great_roof')));
  assert.equal(root.listTextures().length, 24);
  for (const tex of root.listTextures()) assert.ok(tex.getImage().length > 0);
  for (const mesh of root.listMeshes())
    for (const p of mesh.listPrimitives()) {
      assert.ok(p.getMaterial() && p.getAttribute('TEXCOORD_0'));
    }
});

import { readFile } from 'node:fs/promises';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Box3 } from 'three';
import { restoreHinges, positionDoors } from '../src/hinges.js';

test('both complete leaves close across the opening and reopen without moving the portal', async () => {
  // Load the actual binary mesh and transforms without needing a browser image decoder.
  const data = await readFile('public/Hean.glb');
  const end = 20 + data.readUInt32LE(12);
  const json = JSON.parse(data.subarray(20, end).toString());
  json.materials = json.materials.map(({ name }) => ({ name }));
  const chunk = Buffer.from(JSON.stringify(json).padEnd(end - 20));
  assert.equal(chunk.length, end - 20);
  chunk.copy(data, 20);
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset, data.byteOffset + data.length), '');
  const portal = scene.children.find((m) => m.name.includes('South_gate'));
  const bounds = (o) => new Box3().setFromObject(o, true);
  const before = bounds(portal);
  const doors = restoreHinges(scene);
  const initial = doors.map(bounds);
  for (const b of initial) assert.ok(b.max.x < -1 || b.min.x > 1);
  positionDoors(doors, Math.PI / 2);
  const [left, right] = doors.map(bounds).sort((a, b) => a.min.x - b.min.x);
  const gap = right.min.x - left.max.x;
  assert.ok(gap > 0 && gap < 0.04, 'closed gap ' + gap);
  for (const b of [left, right]) assert.ok(b.min.z > 21.90 && b.max.z < 22.16, JSON.stringify(b));
  assert.ok(before.equals(bounds(portal)));
  positionDoors(doors, 0);
  doors.forEach((d, i) => assert.ok(initial[i].equals(bounds(d))));
});


