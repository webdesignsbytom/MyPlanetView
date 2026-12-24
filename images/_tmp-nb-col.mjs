import sharp from 'sharp';
// prints the runs of colour down one column from y0: blue-ish (water side), brown (wood), other
const [f, xs, y0s] = process.argv.slice(2);
const { data, info } = await sharp(f).raw().toBuffer({ resolveWithObject: true });
const x = Number(xs); let prev = '', start = 0; const runs = [];
for (let y = Number(y0s); y < info.height; y++) {
  const i = (y * info.width + x) * info.channels;
  const [r, g, b, a] = [data[i], data[i + 1], data[i + 2], info.channels > 3 ? data[i + 3] : 255];
  const k = a < 128 ? 'empty' : b > r + 20 ? 'blue' : r > b + 30 ? 'brown' : 'other';
  if (k !== prev) { if (prev) runs.push(`${prev}:${y - start}`); prev = k; start = y; }
  if (k === 'empty' && runs.length > 1) break;
}
runs.push(`${prev}:${'end'}`);
console.log(f.split('/').pop(), 'x', x, runs.join(' '));
