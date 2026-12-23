// Counts opaque, near-black pixels in each picture given (the coplanar black patches).
import sharp from 'sharp';
for (const file of process.argv.slice(2)) {
  const { data, info } = await sharp(file).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  let black = 0;
  for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 250 && data[i] < 12 && data[i + 1] < 12 && data[i + 2] < 12) black++;
  console.log(file.split('/').pop(), black, 'black pixels of', info.width * info.height);
}
