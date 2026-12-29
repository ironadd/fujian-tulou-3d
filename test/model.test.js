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
