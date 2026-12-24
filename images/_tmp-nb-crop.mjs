import sharp from 'sharp';
const [f, out, x, y, w, h, k] = process.argv.slice(2);
const [l, t, cw, ch, s] = [x, y, w, h, k ?? 1].map(Number);
await sharp(f).extract({ left: l, top: t, width: cw, height: ch }).resize(cw * s, ch * s).png().toFile(out);
