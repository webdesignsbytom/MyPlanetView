import sharp from 'sharp';
import path from 'node:path';
const f = process.argv[2];
const { data, info } = await sharp(f).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
let n = 0;
for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 200 && Math.max(data[i], data[i + 1], data[i + 2]) < 10) n++;
console.log(`${path.basename(f)} ${n} black pixels of ${info.width * info.height}`);
