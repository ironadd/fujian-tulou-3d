import { Group } from 'three';

// The compressed GLB recenters each leaf. Only the two root nodes are leaves.
// GLTFLoader also names their material submeshes after the door.
export function restoreHinges(model) {
  const leaves = model.children.filter((node) => node.name.startsWith('Door'));
  if (leaves.length !== 2 || leaves[0].position.x * leaves[1].position.x >= 0) {
    throw new Error('Expected two opposite door leaves');
  }
  return leaves.map((leaf) => {
    const pivot = new Group();
    pivot.name = 'Hinge_' + leaf.name;
    pivot.position.set(Math.sign(leaf.position.x) * 1.268, 0.134, 21.99);
    model.add(pivot);
    pivot.attach(leaf);
    return pivot;
  });
}

export function positionDoors(doors, angle) {
  for (const hinge of doors) hinge.rotation.y = angle * Math.sign(hinge.position.x);
}
