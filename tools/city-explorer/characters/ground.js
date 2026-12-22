import * as T from "./three.module.min.js";
import { armourRig } from "./studies.js";

// Study coordinates are projected pixels, Y up, facing +Z. Ground's vertical
// unit projects 1.633 times as far as a horizontal unit before camera tilt.
const vertical = 15 / 53;
const horizontal = vertical * Math.sqrt(8 / 3);
const down = new T.Vector3(0, -1, 0);

// Keep the palm at Ground's attachment point even as the torso bobs and turns.
function hold(shoulder, elbow, wrist) {
  const target = new T.Vector3(
    -1.2 / horizontal,
    8.9 / vertical - 27,
    3.5 / horizontal,
  );
  shoulder.parent.worldToLocal(target).sub(shoulder.position);
  const upper = -elbow.position.y,
    lower = 1 - wrist.position.y;
  const distance = target.length();
  const along = (upper ** 2 - lower ** 2 + distance ** 2) / (2 * distance);
  const axis = target.normalize();
  const bend = new T.Vector3(-1, -1, 0).projectOnPlane(axis).normalize();
  const joint = bend
    .multiplyScalar(Math.sqrt(Math.max(0, upper ** 2 - along ** 2)))
    .addScaledVector(axis, along);
  shoulder.quaternion.setFromUnitVectors(down, joint.clone().normalize());
  const forearm = axis.multiplyScalar(distance).sub(joint).normalize();
  elbow.quaternion
    .setFromUnitVectors(down, forearm)
    .premultiply(shoulder.quaternion.clone().invert());
  wrist.quaternion.identity();
}

// At map scale retain each shaped plate, but sample fewer radial segments.
function simplify(g) {
  const p = g.parameters;
  if (g.type === "SphereGeometry") return new T.SphereGeometry(p.radius, 6, 4);
  if (g.type === "CylinderGeometry")
    return new T.CylinderGeometry(p.radiusTop, p.radiusBottom, p.height, 8);
  if (g.type === "ConeGeometry")
    return new T.ConeGeometry(p.radius, p.height, 6);
  if (g.type === "TubeGeometry")
    return new T.TubeGeometry(p.path, 8, p.radius, 4);
  return g;
}

export function createGroundCharacter(name) {
  const rig = armourRig(name);
  const [shoulder, elbow, wrist] = ["shoulder", "elbow", "wrist"].map((part) =>
    rig.scene.getObjectByName(`Right ${part}`),
  );
  const parts = [];
  rig.scene.traverse((mesh) => {
    if (!mesh.isMesh) return;
    const geometry = simplify(mesh.geometry);
    if (geometry !== mesh.geometry) {
      mesh.geometry.dispose();
      mesh.geometry = geometry;
    }
    parts.push({ mesh, color: mesh.material.color.getHex() });
  });

  function update(
    { x = 0, y = 0, z = 0, yaw = 0, phase = 0, swing = 0 },
    triangle,
  ) {
    rig.update(phase, swing, 0, false);
    hold(shoulder, elbow, wrist);
    rig.scene.updateMatrixWorld();
    const c = Math.cos(yaw) * horizontal,
      s = Math.sin(yaw) * horizontal;
    const p = new T.Vector3();
    for (const { mesh, color } of parts) {
      const positions = mesh.geometry.attributes.position;
      const vertices = Array.from({ length: positions.count }, (_, i) => {
        p.fromBufferAttribute(positions, i).applyMatrix4(mesh.matrixWorld);
        return [
          x + c * p.z + s * p.x,
          y + s * p.z - c * p.x,
          z + vertical * (p.y + 27),
        ];
      });
      const index = mesh.geometry.index.array;
      // Ground's positive lateral axis is the agent's right, so reverse winding.
      for (let i = 0; i < index.length; i += 3)
        triangle(
          vertices[index[i]],
          vertices[index[i + 2]],
          vertices[index[i + 1]],
          color,
        );
    }
  }
  return { update, dispose: rig.dispose };
}
