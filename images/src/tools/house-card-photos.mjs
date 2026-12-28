// The small travel photos on the Business and First Class adverts (client/src/utils/plans/
// houseCards.js; 29 Dec 2026, the user's wish: "there should be lots of little images all angled
// slightly"): the site's own destination photos (client/src/assets/home/<id>.jpg, credited in
// client/src/utils/home/destinations.js), none of them on a live page, each cut to 3:2 at 300 × 200
// (round what draws the eye, for the ones further from 3:2), as an AVIF and a WebP.
//
// From the repo root (reads no env file):
//   node images/src/tools/house-card-photos.mjs
// It writes client/src/assets/houseCards/photos/<id>-300.avif and .webp.
import sharp from 'sharp';
import { mkdir } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const inDir = resolve(root, 'client/src/assets/home');
const outDir = resolve(root, 'client/src/assets/houseCards/photos');
// The Carpathians, Al Alam Palace, Seongsan Ilchulbong, Apia, Haleakalā, the Suriname rainforest,
// Aït Benhaddou and Mont Saint-Michel for Business (near 3:2, so the cut takes little); Mount
// Bromo, Chichén Itzá, the Giza Plateau and Aoraki for First Class
const IDS = ['804', '512', '410', '882', '840', '740', '504', '250', '360', '484', '818', '554'];

await mkdir(outDir, { recursive: true });
for (const id of IDS) {
  const photo = sharp(resolve(inDir, `${id}.jpg`)).resize(300, 200, { fit: 'cover', position: 'attention' });
  await photo.clone().avif({ quality: 60, chromaSubsampling: '4:2:0' }).toFile(resolve(outDir, `${id}-300.avif`));
  await photo.clone().webp({ quality: 82 }).toFile(resolve(outDir, `${id}-300.webp`));
  console.log(`${id}: done`);
}
