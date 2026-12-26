// The published site packs the .bin files of the characters with gzip. A local folder holds
// them as they are.
export async function unpack(response) {
  const data = await response.arrayBuffer(), [a, b, c] = new Uint8Array(data);
  if (a !== 0x1f || b !== 0x8b || c !== 8) return data;
  return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}
