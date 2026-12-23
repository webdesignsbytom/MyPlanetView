import sharp from 'sharp';
const { data, info } = await sharp(process.argv[2]).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const cells = {};
for (let y = 0; y < info.height; y++) for (let x = 0; x < info.width; x++) {
  const i = (y * info.width + x) * 4;
  if (data[i + 3] > 250 && data[i] < 12 && data[i + 1] < 12 && data[i + 2] < 12) { const k = `${Math.floor(x / 32) * 32},${Math.floor(y / 32) * 32}`; cells[k] = (cells[k] || 0) + 1; }
}
console.log(Object.entries(cells).sort((a, b) => b[1] - a[1]).slice(0, 15).map(([k, v]) => `${k}:${v}`).join('  '));
