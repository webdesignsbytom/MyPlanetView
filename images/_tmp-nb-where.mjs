// Where the opaque near-black pixels are: counts in a 8x8 grid of cells.
import sharp from 'sharp';
const file = process.argv[2];
const { data, info } = await sharp(file).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const n = 8, cw = info.width / n, ch = info.height / n, cells = Array.from({ length: n }, () => Array(n).fill(0));
for (let y = 0; y < info.height; y++) for (let x = 0; x < info.width; x++) {
  const i = (y * info.width + x) * 4;
  if (data[i + 3] > 250 && data[i] < 12 && data[i + 1] < 12 && data[i + 2] < 12) cells[Math.floor(y / ch)][Math.floor(x / cw)]++;
}
for (const row of cells) console.log(row.map((c) => String(c).padStart(5)).join(''));
