import { T, bounds, openGLB } from "./stage.js";

export const routines = [["swing", "Counter swing"], ["shuffle", "Heel shuffle"], ["robot", "Robot freeze"],
  ["victory", "Victory bounce"], ["salute", "Hive salute"], ["breakbeat", "Break crew"], ["power", "Power moves"]];

// A prop has no skeleton. Turn the whole assembly about its own centre,
// including any equipment mounted on it. The clip's distances are in diameters.
function rigid(clip, box) {
  const center = box.getCenter(new T.Vector3()), diameter = box.getSize(new T.Vector3()).length();
  const tracks = clip.tracks.map((track) => {
    const copy = track.clone();
    copy.name = track.name.slice(track.name.indexOf("."));
    return copy;
  });
  const move = tracks.find((t) => t.name === ".position"), turn = tracks.find((t) => t.name === ".quaternion");
  for (let i = 0; i < move.times.length; i++) {
    const q = new T.Quaternion().fromArray(turn.values, i * 4);
    new T.Vector3().fromArray(move.values, i * 3).multiplyScalar(diameter)
      .add(center).sub(center.clone().applyQuaternion(q)).toArray(move.values, i * 3);
  }
  return new T.AnimationClip(clip.name, clip.duration, tracks);
}

export async function dances(model, legs = model.info.id) {
  const { rig, body, id } = model.info;
  const skirt = ["upper-class-female", "civilian-female-2"].includes(legs);
  const key = body || (skirt ? `skirt-${legs}` : rig === "own" ? id : rig || "rigid");
  const { animations } = await openGLB(key, new URL("dances/", import.meta.url).href);
  if (!routines.every(([name]) => animations.some((c) => c.name === name))) throw Error(`Incomplete dances for ${key}`);
  if (rig) return animations;
  const box = bounds(model.root);
  return animations.map((clip) => rigid(clip, box));
}
