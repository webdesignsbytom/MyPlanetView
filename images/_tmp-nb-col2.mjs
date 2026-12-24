import sharp from 'sharp';
const [f, xs, y0s, y1s] = process.argv.slice(2);
const { data, info } = await sharp(f).raw().toBuffer({ resolveWithObject: true });
const x = Number(xs); const out = [];
for (let y = Number(y0s); y < Number(y1s); y++) {
  const i = (y * info.width + x) * info.channels;
  out.push(`${y}:${data[i]},${data[i + 1]},${data[i + 2]}`);
}
console.log(out.join(' '));
