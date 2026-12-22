// The biggest box of a shape (`ratio`, width over height) that fits in a room ({ width, height }),
// or null while the room has no size: the year recap's share picture filling its column
// (ShareCardPreview `split`).
export function fitFrame(room, ratio) {
  if (!room.width || !room.height || !ratio) return null;
  const height = Math.min(room.height, room.width / ratio);
  return { width: height * ratio, height };
}
