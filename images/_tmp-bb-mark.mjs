import sharp from 'sharp';
const [, , src, out, x0, y0, w, h] = process.argv;
const { data, info } = await sharp(src).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 250 && data[i] < 12 && data[i + 1] < 12 && data[i + 2] < 12) { data[i] = 255; data[i + 1] = 0; data[i + 2] = 255; }
await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } }).extract({ left: +x0, top: +y0, width: +w, height: +h }).resize(+w * 3, +h * 3, { kernel: 'nearest' }).png().toFile(out);
