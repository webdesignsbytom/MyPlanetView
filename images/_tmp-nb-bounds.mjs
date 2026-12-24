import sharp from 'sharp';
const f = process.argv[2];
const { data, info } = await sharp(f).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
let [x0, y0, x1, y1] = [1e9, 1e9, -1, -1];
for (let y = 0; y < info.height; y++) for (let x = 0; x < info.width; x++) if (data[(y * info.width + x) * 4 + 3] > 20) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
console.log(`${info.width}x${info.height} x ${x0}-${x1} (${x1 - x0 + 1}) y ${y0}-${y1} (${y1 - y0 + 1})`);
