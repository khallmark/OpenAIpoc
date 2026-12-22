// Coordinates match the 60-unit square turnaround plates. Positive Z faces the viewer.
export function alienRigs({ joint, oval, spike, ridgeLine, surface }) {
  const { sin, cos, PI } = Math;
  const sides = [-1, 1];

  function jaws(parent, r, skin, teeth) {
    const lower = joint(parent, "Mandible", 0, 0, 0);
    oval(parent, surface(0x290d21), 0, 0, 0, r, 0.72 * r, 1.3);
    for (const s of sides) {
      const bone = s < 0 ? lower : parent;
      for (let i = -4; i <= 4; i++) {
        const x = i * r * 0.2,
          y = s * r * (0.64 - 0.019 * i * i);
        oval(bone, skin, x, y, 0, r * 0.24, r * 0.19, 1.6);
        spike(
          bone,
          teeth,
          [x, y, 1],
          [x * 0.91, y - s * r * 0.37, 1.6],
          r * 0.084,
        );
      }
    }
    return lower;
  }

  function walker(kind) {
    return ({ hips, chest, head, limbs }, maps) => {
      const mega = kind === "mega",
        psi = kind === "psi",
        pop = kind === "popper";
      const hide = surface(
          mega ? 0x754130 : psi ? 0x9bb94a : pop ? 0x259a9e : 0xad67b2,
          maps.dermis,
        ),
        edge = surface(
          mega ? 0xce924a : psi ? 0x71863d : pop ? 0x215976 : 0x7b4689,
          maps.hide,
        ),
        vein = surface(
          mega ? 0x943965 : psi ? 0xcb5c38 : pop ? 0xd99498 : 0x56466b,
          maps.chitin,
        ),
        pit = surface(0x260f24),
        ivory = surface(0xedd4ad);
      const width = mega ? 14 : psi ? 11 : pop ? 10 : 6;
      const link = mega ? 7 : psi ? 6 : pop ? 7 : 11;
      const radius = mega ? 6.9 : psi ? 5.7 : pop ? 2.7 : 2.55;
      chest.position.y = 0;
      oval(hips, edge, 0, 1, 0, width * 0.95, radius + 2, width * 0.78);
      oval(
        chest,
        hide,
        0,
        mega ? 10 : psi ? 9 : pop ? 5 : 8,
        0,
        width,
        mega ? 14 : psi ? 12 : pop ? 9 : 10,
        width * 0.88,
      );
      head.position.set(0, mega ? 17 : psi ? 8 : pop ? 7 : 14, pop ? 7 : 0);
      let jaw;
      if (mega) {
        oval(head, edge, 0, 0, 3, 10, 7.5, 11);
        for (let i = -3; i <= 3; i++)
          oval(head, ivory, i * 1.1, 1, 13, 0.53, 1.31, 0.83);
      } else if (psi) {
        oval(head, vein, 0, 0, 9, 3.7, 4.9, 1.7);
        oval(head, pit, 0, 0, 10, 2.2, 3.6, 1.1);
        for (let i = 0; i < 19; i++) {
          const a = i * 2.4,
            y = i * 0.87 - 5,
            r = 10.7 * Math.sqrt(1 - ((y - 1) / 12) ** 2);
          oval(head, edge, sin(a) * r, y, cos(a) * r * 0.9, 1.3, 1.8, 1.34);
          oval(
            head,
            pit,
            sin(a) * (r + 0.7),
            y,
            cos(a) * (r * 0.9 + 0.7),
            0.72,
            1.17,
            0.8,
          );
        }
      } else if (pop) {
        oval(head, hide, 0, 0, 4, 7, 6.6, 11);
        oval(head, hide, 0, -2, 12, 6.6, 6, 6);
        jaw = jaws(joint(head, "Mouth", 0, -3, 16.8), 5.6, vein, ivory);
        for (const s of sides)
          oval(head, surface(0xf5af37), s * 4, 1.5, 15, 1.2, 1.4, 1.5);
      } else {
        oval(head, hide, 0, 2, 0, 3.9, 6, 4);
        oval(head, hide, 0, 6, 4, 3.6, 3.65, 8).rotation.x = -0.24;
        oval(head, edge, 0, 7.65, 11, 4.35, 4.1, 2);
        oval(head, pit, 0, 7.7, 12.5, 3.42, 3.32, 1.14);
      }
      for (const { s, arm, forearm, hand, thigh, shin, foot } of limbs) {
        thigh.position.set(s * width * 0.58, 0, 0);
        shin.position.y = foot.position.y = -link;
        for (const bone of [thigh, shin]) {
          oval(
            bone,
            hide,
            0,
            -link * 0.47,
            0,
            radius,
            link * 0.65 + radius * 0.45,
            radius * 1.08,
          );
          oval(
            bone,
            edge,
            0,
            0,
            0.63,
            radius * 1.07,
            radius * 0.89,
            radius * 1.11,
          );
        }
        oval(foot, hide, 0, 0, 1.3, radius * 1.09, 2.56, radius + 2.4);
        for (let i = -1; i <= 1; i++)
          oval(
            foot,
            psi || mega ? vein : edge,
            i * radius * 0.68,
            -0.45,
            radius + 2,
            radius * 0.44,
            1.8,
            2.43,
          );
        if (pop) {
          ridgeLine(head, vein, 0.47, [
            [s * 2, 6, 0],
            [s * 6.6, 2, 5],
            [s * 5.4, 3, 11],
            [s * 6, 0, 13],
          ]);
          continue;
        }
        arm.position.set(s * width * 0.9, mega ? 13 : psi ? 11 : 12, 0);
        forearm.position.y = psi ? -5 : -8;
        hand.position.y = psi ? -4 : -7;
        if (mega) {
          oval(arm, hide, 0, 0, 0, 6.3, 10, 11);
          for (let i = 0; i < 2; i++) {
            oval(arm, edge, 0, 4 - i * 6, 5, 5.66, 4.92, 11);
            spike(arm, ivory, [0, 4 - i * 6, 13], [0, 3 - i * 6, 23], 3.8);
          }
          ridgeLine(arm, vein, 1, [
            [0, 6, 7],
            [s * 4, 10, 0],
            [s * 6, 6, -6],
            [s * 5, 0, -8],
            [0, -7, -5],
          ]);
          for (const bone of [forearm, shin])
            for (let j = 0; j < 3; j++) {
              oval(bone, vein, s * 4, -j * 2.8, 4, 2.18, 1.64, 3.66);
              oval(bone, pit, s * 4, -j * 2.8, 7, 1.32, 1.11, 1.1);
            }
        } else {
          const r = psi ? 4.32 : 2.38;
          oval(arm, hide, 0, -2.6, 0, r, 5.65, r);
          oval(forearm, hide, 0, -2, 0, r * 0.91, 5.1, r * 0.95);
          for (let j = -1; j <= 1; j++)
            oval(
              hand,
              psi ? vein : edge,
              0,
              -1.4,
              j * r * 0.61,
              r * 0.43,
              2.81,
              r * 0.43,
            );
        }
        for (let i = 0; i < 3; i++)
          ridgeLine(chest, vein, 0.36, [
            [0, 4 + i * 3, width * 0.78],
            [s * width * 0.63, 5 + i * 3, width * 0.61],
            [s * width, 7 + i * 2, 0],
            [s * width * 0.64, 6 + i * 3, -width * 0.7],
            [0, 5 + i * 3, -width * 0.84],
          ]);
      }
      return (t, a, portrait) => {
        const stride = sin(t) * a,
          base = mega ? -6 : psi ? -4 : pop ? -1 : 0;
        hips.position.set(
          0.76 * a * cos(t),
          base + 2 * link * (cos(stride) - 1),
          0,
        );
        chest.rotation.y = stride * 0.24;
        head.rotation.set(
          pop
            ? 0.17 + 0.17 * stride
            : portrait && !mega && !psi
              ? -0.15
              : 0.06 * stride,
          -stride * 0.4,
          0,
        );
        if (jaw) jaw.rotation.x = -a * (0.45 + 0.38 * sin(t * 2));
        for (const { s, arm, forearm, thigh, shin, foot } of limbs) {
          const bend = Math.max(0, s * cos(t)) * a;
          thigh.rotation.set(
            -s * stride - 0.53 * bend,
            0,
            s * (portrait ? 0.19 : 0.06),
          );
          shin.rotation.x = 1.08 * bend;
          foot.rotation.set(s * stride - 0.36 * bend, s * 0.17, 0);
          arm.rotation.set(
            s * stride * 0.61,
            0,
            s * (mega ? 0.06 : psi ? 0.94 : portrait ? 0.54 : 0.24),
          );
          forearm.rotation.x = -0.22 - 0.3 * bend;
        }
      };
    };
  }

  function worm(short) {
    return ({ hips }, maps) => {
      const body = surface(short ? 0x8e813e : 0xb47e86, maps.chitin),
        lip = surface(short ? 0xae4034 : 0x845761, maps.hide);
      const count = short ? 8 : 14,
        step = short ? 4.35 : 3.1;
      const root = joint(hips, "Crown", 0, 0, short ? 14 : 20);
      const rings = [];
      for (let i = 0; i < count; i++) {
        const r = short ? 9.7 - 0.16 * (i - 3) ** 2 : 5.1 - 0.22 * i;
        const ring = joint(
          rings.at(-1) ?? root,
          "Segment " + i,
          0,
          0,
          i ? -step : 0,
        );
        rings.push(ring);
        oval(ring, body, 0, 0, 0, r, r * 0.91, step * 1.22);
        for (const s of sides)
          oval(ring, lip, s * r * 0.68, r * 0.57, 0, r * 0.27, r * 0.27, 1.86);
      }
      const face = joint(root, "Mouth", 0, 0, short ? 4 : 3);
      const jaw = jaws(face, short ? 8 : 4.65, lip, surface(0xe1d2ad));
      return (t, a, portrait) => {
        hips.position.set(0, portrait ? 2 : 0, 0);
        hips.rotation.x = portrait && !short ? 0.58 : 0;
        root.position.x = a * 3 * sin(t);
        rings.forEach((bone, i) => {
          bone.rotation.y = a * (short ? 0.19 : 0.32) * sin(t - i * 0.71);
          bone.rotation.x = a * 0.1 * cos(t - i * 0.64);
          bone.scale.z = 1 + 0.042 * a * cos(t - i * 0.74);
        });
        jaw.rotation.x = -0.25 * a * (1 + sin(t));
      };
    };
  }

  function queen({ hips }, maps) {
    const hide = surface(0x89952e, maps.dermis),
      edge = surface(0xb6bc4c, maps.hide);
    oval(hips, hide, 0, 0, -9, 9, 8, 16);
    for (let i = 0; i < 7; i++)
      oval(hips, edge, 0, 3, -5 - i * 2.94, 8 - i * 0.64, 6 - i * 0.47, 4);
    const head = joint(hips, "Crown", 0, 0, 0);
    oval(head, hide, 0, 0, 0, 9.4, 8.2, 9);
    const tentacles = [];
    for (let i = 0; i < 6; i++) {
      const theta = (i * PI) / 3,
        chain = [];
      for (let j = 0; j < 7; j++) {
        const link = joint(
          chain.at(-1) ?? head,
          `Tendril ${i}:${j}`,
          j ? 0 : 6 * cos(theta),
          j ? 0 : 5 * sin(theta),
          j ? 3.2 : 4,
        );
        const r = j === 6 ? 1.53 : 1.28 - 0.051 * j;
        oval(link, j === 6 ? edge : hide, 0, 0, 1.6, r, r, 2.36);
        chain.push(link);
      }
      tentacles.push(chain);
    }
    return (t, a, portrait) => {
      head.rotation.y = 0.16 * a * sin(t);
      tentacles.forEach((chain, i) =>
        chain.forEach((bone, j) => {
          const angle = (i * PI) / 3,
            wave = t - j * 0.57 + i;
          const spread = j === 0 ? 0.53 : j > 3 ? -0.22 : 0.01;
          bone.rotation.set(
            -sin(angle) * spread + 0.18 * a * sin(wave) + (portrait ? 0.04 : 0),
            cos(angle) * spread + 0.26 * a * cos(wave),
            0,
          );
        }),
      );
    };
  }

  function colony({ hips }, maps) {
    const gel = surface(0x269638, maps.dermis, 48),
      cell = surface(0x76e752, maps.hide),
      nucleus = surface(0xed72cc);
    oval(hips, gel, 0, 0, 0, 17, 3.7, 14);
    const lobes = [];
    for (let i = 0; i < 18; i++) {
      const angle = (i * PI) / 9,
        lobe = joint(hips, "Lobe " + i, 0, 0, 0);
      lobe.rotation.y = angle;
      oval(lobe, gel, 0, 0, 13, 4.3, 2.97, 9);
      oval(lobe, i % 4 === 0 ? nucleus : cell, 0, 2.51, 12, 1.29, 1, 1.35);
      ridgeLine(lobe, cell, 0.27, [
        [0, 3.77, 0],
        [1.1, 3.41, 6],
        [0, 3, 12],
        [1.6, 2.43, 17],
      ]);
      lobes.push(lobe);
    }
    return (t, a, portrait) => {
      hips.rotation.x = portrait ? 0.36 : 0;
      hips.position.y = portrait ? -7 : 0;
      lobes.forEach((bone, i) => {
        bone.scale.z = 1 + (0.09 + 0.24 * a) * sin(t + i * 2.11);
        bone.rotation.x = 0.08 * a * cos(t + i);
      });
    };
  }

  function nursery(egg, reverse) {
    return ({ hips }, maps) => {
      const skin = surface(egg ? 0xcd647f : 0xa15335, maps.chitin),
        rim = surface(egg ? 0x8b3756 : 0xe3af64, maps.hide);
      const pod = joint(hips, "Sac", 0, -6, -3);
      oval(pod, skin, 0, 0, 0, 10, 7.7, 18);
      for (let i = -2; i <= 2; i++)
        oval(
          pod,
          skin,
          0,
          0.8,
          i * 5,
          10.5 - i * i * 0.65,
          7.73 - i * i * 0.43,
          5,
        );
      const stalk = [];
      for (let i = 0; i < 6; i++) {
        const bone = joint(
          stalk.at(-1) ?? hips,
          "Stem " + i,
          0,
          i ? 4 : -6,
          i ? 0 : 14,
        );
        oval(
          bone,
          egg ? skin : rim,
          0,
          2,
          0,
          egg ? 2.35 : 4.3,
          3.57,
          egg ? 2.35 : 4.8,
        );
        stalk.push(bone);
      }
      const crown = stalk.at(-1);
      if (egg) oval(crown, skin, 0, 4, 0, 4, 6.8, 2.9);
      else oval(crown, rim, 0, 0, 0, 7.2, 7.34, 8.5);
      const arms = [];
      for (const s of sides) {
        ridgeLine(pod, rim, 0.54, [
          [0, 1, -19],
          [s * 8, 5, -9],
          [s * 10, 3, 0],
          [s * 7, 5, 9],
          [0, 4, 16],
        ]);
        if (!egg) {
          const arm = joint(stalk[2], "Claw " + s, s * 3, 0, 0);
          oval(arm, rim, 0, -5, 0, 1.56, 6.82, 1.59);
          for (const k of [-1, 0, 1])
            spike(arm, rim, [0, -10, 0], [k * 2, -15, 1], 0.81);
          arms.push(arm);
        }
      }
      return (t, a, portrait) => {
        const side = reverse ? -1 : 1;
        pod.scale.y = 1 + 0.15 * a * sin(t);
        hips.rotation.y = 0;
        stalk.forEach((bone, i) => {
          bone.rotation.set(
            (egg ? -0.27 : -0.09) + a * 0.1 * sin(t - 0.51 * i),
            0,
            side * (0.041 + 0.08 * a * cos(t - i * 0.42)),
          );
        });
        arms.forEach(
          (arm, i) =>
            (arm.rotation.z = (i ? 1 : -1) * (0.51 + 0.55 * a * sin(t + i))),
        );
      };
    };
  }
  function overspawn({ hips, chest, head, limbs }, maps) {
    const skin = surface(0xca7224, maps.dermis),
      ridge = surface(0xa14919, maps.hide),
      horn = surface(0xffdf96, maps.chitin),
      hollow = surface(0x371322),
      feelers = [];
    chest.position.y = 0;
    oval(hips, ridge, 0, 0, 0, 10, 7, 8);
    oval(chest, skin, 0, 6, 0, 11, 12, 9);
    oval(chest, skin, 0, 11, 0, 13, 8, 10);
    head.position.set(0, 13, 8);
    oval(head, ridge, 0, 0, 0, 5, 5, 3);
    oval(head, hollow, 0, 0, 1.5, 3.6, 3.9, 2);
    for (const { s, thigh, shin, foot, arm, forearm, hand } of limbs) {
      for (let i = -4; i <= 4; i++) {
        const x = s * (3.7 - i * i * 0.105);
        spike(head, horn, [x, i * 0.82, 2.6], [x * 0.69, i * 0.72, 3.7], 0.39);
      }
      const stalk = joint(chest, "Sensory stalk", s * 5, 16, 1);
      feelers.push(stalk);
      ridgeLine(stalk, ridge, 0.57, [
        [0, 0, 0],
        [s * 1.2, 4, 0.2],
        [s * 1.3, 7, 1],
        [s, 9, 2],
      ]);
      oval(stalk, skin, s, 9, 2, 1, 1.45, 1);
      for (const t of sides)
        spike(stalk, horn, [s + 0.45 * t, 9, 2], [s + 0.65 * t, 12, 2.4], 0.44);
      arm.position.set(s * 10, 12, 1);
      forearm.position.set(s * 5, 3, 1);
      hand.position.set(s, 5, 1);
      oval(arm, skin, s * 2, 1, 0, 5, 4.2, 4.7);
      oval(forearm, ridge, 0, 1.5, 0, 3.6, 4.9, 3.8);
      for (let i = 0; i < 3; i++)
        oval(
          forearm,
          skin,
          s * 0.4,
          2.3 + i,
          0.5,
          3.6 - i * 0.21,
          0.84,
          3.6 - i * 0.2,
        );
      for (const t of sides) {
        oval(hand, ridge, t * 1.4, 0, 0, 1.9, 2, 2.2);
        spike(hand, horn, [t * 1.5, 0, 0], [t * 2, 5.6, 1.7], 1.85);
      }
      // Two forward prongs on each side, separate from the raised pincers.
      for (const y of [6, 12]) {
        const bar = joint(chest, "Frontal spur", s * 6, y, 6);
        oval(bar, skin, 0, 0, 3, 3.4, 3.1, 6.8);
        oval(bar, ridge, 0, 0, 8, 2.35, 2.3, 2.4);
        for (const t of sides)
          spike(
            bar,
            horn,
            [t * 0.9, 0, 9],
            [t * 1.3, y === 6 ? -2 : 2, 13],
            1.22,
          );
      }
      thigh.position.set(s * 5.6, 0, 0);
      shin.position.set(0, -7, 0);
      foot.position.set(0, -8, 0);
      for (const bone of [thigh, shin]) {
        oval(bone, skin, 0, -3, 0, 4.95, 7, 5.7);
        for (let i = 0; i < 3; i++)
          oval(
            bone,
            ridge,
            0,
            -1 - i * 1.65,
            0,
            5.08 - 0.12 * i,
            1.29,
            5.86 - 0.12 * i,
          );
      }
      oval(foot, skin, 0, 0, 1.5, 5.6, 3.9, 7.8);
      for (let i = -1; i <= 1; i++)
        spike(foot, horn, [i * 3, -1, 5], [i * 4, -3, 11 - Math.abs(i)], 1.85);
      for (let i = 0; i < 5; i++)
        ridgeLine(chest, ridge, 0.46, [
          [s * 3, 1 + i * 2, -7],
          [s * 8, 2 + i * 2, -5],
          [s * 10, 4 + i * 2, 0],
          [s * 7, 2 + i * 2, 6],
        ]);
    }
    return (t, swing, portrait) => {
      const a = swing / 0.28;
      hips.position.y = -5 + 0.32 * a * cos(2 * t);
      chest.rotation.y = 0.09 * a * sin(t);
      head.rotation.x = portrait ? -0.2 : -0.1 - 0.14 * a * cos(t);
      limbs.forEach(({ s, arm, forearm, hand, thigh, shin, foot }, i) => {
        const wave = s * a * sin(t),
          lift = Math.max(0, s * cos(t)) * swing;
        arm.rotation.x = portrait ? -0.1 : 1.1 + 0.46 * wave;
        forearm.rotation.z = s * (portrait ? 0.12 : 0.32 + 0.22 * wave);
        hand.rotation.x = 0.25 * wave;
        feelers[i].rotation.z = s * (-0.14 + 0.09 * wave);
        thigh.rotation.x = -s * swing * sin(t) - lift;
        shin.rotation.x = 2 * lift;
        foot.rotation.x = -thigh.rotation.x - shin.rotation.x;
      });
    };
  }
  return {
    over: overspawn,
    mega: walker("mega"),
    psi: walker("psi"),
    spitr: walker("spitr"),
    popper: walker("popper"),
    multi: worm(true),
    hypr: worm(false),
    queen,
    micro: colony,
    mwegg1: nursery(true, false),
    mwegg2: nursery(true, true),
    chrys1: nursery(false, false),
    chrys2: nursery(false, true),
  };
}
