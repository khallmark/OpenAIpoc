// Accepts "02F12", "02F12-02F19", "02F12-19" and lists of those.
export function tags(text) {
    const found = [];
    for (const [, set, layer, first, , , last] of (text ?? '').matchAll(/(\d\d)([GLRF])(\d+)(?:\s*[-\u2013]\s*(?:(\d\d)([GLRF]))?(\d+))?/g))
        for (let n = Number(first); n <= Number(last ?? first) && n-first < 200; n++) found.push(`${set}${layer}${n}`);
    return found;
}
