import sharp from 'sharp'
const [file, out, l, t, w, h, scale] = process.argv.slice(2)
await sharp(file).extract({ left: +l, top: +t, width: +w, height: +h }).resize(Math.round(+w * (+scale || 2))).png().toFile(out)
