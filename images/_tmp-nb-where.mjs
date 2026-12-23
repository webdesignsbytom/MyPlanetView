// Where the opaque near-black pixels of a picture lie: their bounding box and a coarse 8x8 histogram.
import sharp from 'sharp';
const { data, info } = await sharp(process.argv[2]).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const grid = Array.from({ length: 8 }, () => Array(8).fill(0));
let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
for (let i = 0; i < data.length; i += 4) {
  if (data[i + 3] > 250 && data[i] < 12 && data[i + 1] < 12 && data[i + 2] < 12) {
    const p = i / 4, x = p % info.width, y = Math.floor(p / info.width);
    grid[Math.floor(y * 8 / info.height)][Math.floor(x * 8 / info.width)]++;
    x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
  }
}
console.log('box', x0, y0, x1, y1);
for (const row of grid) console.log(row.join('\t'));
