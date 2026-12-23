// Which level of detail to draw. 0 is the full model. Every viewer uses this rule,
// and the native renderer has to give the same answer for the same camera.

export const VISIBLE = 0.75; // An error of this many device pixels may show.
export const HOLD = 1.15; // A simpler level must beat that by this much, so a view at the limit does not flicker.

/** `errors` lists the largest error of each level in model units, 0 first and
 *  rising. `scale` is device pixels per model unit where the model stands, and
 *  `last` the level it had before. Returns the level to draw now. */
export function choose(errors, scale, last) {
  const best = (limit) => {
    let level = 0;
    for (let k = 1; k < errors.length; k++) if (errors[k] * scale <= limit) level = k;
    return level;
  };
  const finest = best(VISIBLE);
  if (!(scale < Infinity)) return 0;
  if (last === undefined || finest <= last) return finest;
  return Math.max(Math.min(last, errors.length - 1), best(VISIBLE / HOLD));
}

/** Device pixels per unit at a distance from a perspective camera. `focal` is
 *  half the view's height in device pixels over the tangent of half its angle.
 *  Closer than one unit counts as one, where the near plane is. */
export const perspective = (focal, distance) => focal / Math.max(distance, 1);
