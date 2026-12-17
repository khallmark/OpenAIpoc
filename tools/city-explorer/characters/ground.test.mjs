import assert from "node:assert/strict";
import { createGroundCharacter } from "./ground.js";

for (const suit of ["xcom2", "xcom3", "xcom4"]) {
  const rig = createGroundCharacter(suit);
  const sample = (pose) => {
    const points = new Set();
    rig.update(pose, (a, b, c, rgb) => {
      assert(Number.isInteger(rgb) && rgb >= 0 && rgb <= 0xffffff);
      points.add(a).add(b).add(c);
    });
    return [...points];
  };
  const idle = sample({});
  const height = Math.max(...idle.map((p) => p[2]));
  assert(height >= 14 && height <= 16, suit);
  const moved = sample({ x: 41, y: 19, z: 20, yaw: Math.PI / 2 });
  idle.forEach(([x, y, z], i) => {
    const [a, b, c] = moved[i];
    assert(Math.hypot(a - 41 + y, b - 19 - x, c - 20 - z) < 1e-6);
  });

  // Follow one supporting boot from heel strike to toe-off at constant speed.
  const travel = 40 * Math.sin(0.67) * (15 / 53) * Math.sqrt(8 / 3);
  const planted = [];
  for (let i = 0; i <= 32; i++) {
    const points = sample({ phase: Math.PI * (0.5 + i / 16), swing: 0.67 });
    assert(Math.abs(Math.min(...points.map((p) => p[2]))) < 1e-6);
    assert(
      points.some(([x, y, z]) => Math.hypot(x - 3.5, y - 1.2, z - 8.9) < 0.5),
    );
    if (i <= 16) {
      const sole = points.filter(([, y, z]) => y < 0 && z < 1e-6);
      planted.push(Math.min(...sole.map(([x]) => x)) + (travel * i) / 16);
    }
  }
  assert(Math.max(...planted) - Math.min(...planted) < 1e-6, suit);
  assert.deepEqual(sample({}), idle);

  // Simulate losing part 9524 on plan 0, building 27, seed 7. The rig must
  // follow the height supplied by Ground even at a frozen phase.
  const position = { x: 1620, y: 108, phase: 1.7, swing: 0.67 };
  const supported = sample({ ...position, z: 51 });
  const lower = sample({ ...position, z: 31 });
  supported.forEach(([x, y, z], i) => {
    const [a, b, c] = lower[i];
    assert(Math.hypot(a - x, b - y, c - z + 20) < 1e-6);
  });
  assert.deepEqual(sample({ ...position, z: 51 }), supported);
  rig.dispose();
}
