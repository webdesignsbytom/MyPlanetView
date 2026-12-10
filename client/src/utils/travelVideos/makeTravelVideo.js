// Making one of the travel videos (job 8): its scene from the map (the reveal from the map's
// visits and strings, the slideshow from a sample of its photos, the passport as a viewer sees
// it), drawn frame by frame on a canvas and encoded (encodeVideo.js). The dialog loads this
// lazily, with the drawing, as its own chunk; Mediabunny comes after, only to encode.
import { getPassport, getPhotoPage } from '@/api/travelApi';
import { placePoster } from '@/utils/postcards/postcardArt';
import { loadImage } from '@/utils/postcards/drawPostcard';
import { photoAsBlob } from '@/utils/postcards/uploadPostcardPicture';
import { newShuffleSeed } from '@/utils/photos/slideshow';
import { cardCanvas } from '@/utils/shareCard/drawShareCard';
import { passportPainter } from './drawPassport';
import { revealPainter } from './drawReveal';
import { slideshowPainter } from './drawSlideshow';
import { encodeVideo } from './encodeVideo';
import { VIDEO_LAYOUT } from './videoDrawing';
import {
  VIDEO_FPS,
  frameCount,
  passportPlan,
  revealPlaces,
  revealStrings,
  revealTimeline,
  slideshowPlan,
  videoFileName,
  videoPhotos,
} from './videoRules';

export const NO_PLACES_MESSAGE = 'Mark a country visited first: the video shows your map filling in.';
export const NO_PHOTOS_MESSAGE = 'Add some photos first: the video plays them.';
export const NO_PAGES_MESSAGE = 'Your passport has no pages yet: mark a country visited first.';

// The slideshow's sample: two shuffled pages from the whole map, then put in the order taken
const SAMPLE_PAGES = 2;
const SAMPLE_PAGE_SIZE = 60;

const time = (photo) => (photo.takenAt ? Date.parse(photo.takenAt) : Number.POSITIVE_INFINITY);
/** Photos in the order taken, undated last. */
export const inOrderTaken = (photos) => [...photos].sort((a, b) => time(a) - time(b));

/** A sample of the map's photos from all its years, in the order taken, never a hidden one. */
export async function samplePhotos(mapId, { getPage = getPhotoPage, seed = newShuffleSeed() } = {}) {
  const photos = [];
  let cursor;
  for (let i = 0; i < SAMPLE_PAGES; i++) {
    const page = await getPage({ mapId, order: 'shuffle', seed, display: true, limit: SAMPLE_PAGE_SIZE, cursor });
    photos.push(...(page?.photos || []));
    cursor = page?.nextCursor;
    if (!cursor) break;
  }
  return inOrderTaken(videoPhotos(photos));
}

// A photo as a picture the canvas can draw (fetched with CORS: the bucket's links are another site's)
async function photoPicture(photo) {
  try {
    const blob = await photoAsBlob(photo.displayUrl || photo.thumbUrl);
    return await createImageBitmap(blob);
  } catch {
    return null;
  }
}

// Each picture loaded side by side, three at a time -> Map key -> picture (none that failed)
async function loadAll(items, keyOf, load) {
  const loaded = new Map();
  for (let i = 0; i < items.length; i += 3) {
    const batch = items.slice(i, i + 3);
    const pictures = await Promise.all(batch.map(load));
    batch.forEach((item, j) => {
      if (pictures[j]) loaded.set(keyOf(item), pictures[j]);
    });
  }
  return loaded;
}

/**
 * A video's scene, ready to draw: `{ painter, seconds }`. `seconds` asks for a length (the tests').
 * Throws with a message to show when there's nothing to make it from.
 */
export async function videoScene(kind, { map, design = null, showStrings = true, seconds, onStage } = {}) {
  if (kind === 'slideshow') {
    onStage?.('photos');
    const sample = await samplePhotos(map.id);
    if (!sample.length) throw new Error(NO_PHOTOS_MESSAGE);
    // The photos it picks, loaded; one that won't load is left out and it picks again (three tries)
    const pictures = new Map();
    const failed = new Set();
    let plan = slideshowPlan(sample, { seconds });
    for (let round = 0; round < 3 && !plan.photos.every((photo) => pictures.has(photo.id)); round++) {
      const wanted = plan.photos.filter((photo) => !pictures.has(photo.id));
      const loaded = await loadAll(wanted, (photo) => photo.id, photoPicture);
      wanted.forEach((photo) => (loaded.has(photo.id) ? pictures.set(photo.id, loaded.get(photo.id)) : failed.add(photo.id)));
      plan = slideshowPlan(sample.filter((photo) => !failed.has(photo.id)), { seconds });
    }
    const shown = plan.photos.filter((photo) => pictures.has(photo.id));
    if (!shown.length) throw new Error('Your photos couldn’t be loaded. Please try again.');
    const final = shown.length === plan.photos.length ? plan : slideshowPlan(shown, { seconds });
    const codes = [...new Set(final.photos.map((photo) => photo.countryCode).filter(Boolean))];
    const posters = await loadAll(codes, (code) => code, (code) => loadImage(placePoster(code)?.url));
    return { painter: await slideshowPainter({ map, design, plan: final, pictures, posters }), seconds: final.seconds };
  }
  if (kind === 'passport') {
    onStage?.('passport');
    const { passport } = await getPassport({ mapId: map.id }, { asViewer: true });
    const plan = passportPlan(passport, { seconds });
    if (!plan.pages.length) throw new Error(NO_PAGES_MESSAGE);
    return { painter: await passportPainter({ passport, plan }), seconds: plan.seconds };
  }
  const places = revealPlaces(map.visits, { splitUk: Boolean(map.splitUk) });
  if (!places.length) throw new Error(NO_PLACES_MESSAGE);
  const timeline = revealTimeline(places, { seconds });
  const strings = showStrings ? revealStrings(map.strings, timeline) : [];
  return { painter: await revealPainter({ map, design, timeline, strings, continents: map.stats?.continents ?? null }), seconds: timeline.seconds };
}

/**
 * Make a video: `kind` 'reveal', 'slideshow' or 'passport' of `map` (as the map page has it; never
 * a share link's). `onProgress({ stage, share })`: 'photos' or 'passport' while its data loads, then
 * 'drawing' from 0 to 1. -> `{ blob, fileName, type, webm, seconds }`
 */
export async function makeTravelVideo(kind, { map, design = null, showStrings = true, seconds, onProgress, signal } = {}) {
  const scene = await videoScene(kind, { map, design, showStrings, seconds, onStage: (stage) => onProgress?.({ stage, share: 0 }) });
  const { canvas, ctx } = cardCanvas(VIDEO_LAYOUT);
  const fps = VIDEO_FPS;
  const made = await encodeVideo({
    canvas,
    fps,
    frames: frameCount(scene.seconds, fps),
    drawFrame: (i) => scene.painter.draw(ctx, i / fps),
    onProgress: (share) => onProgress?.({ stage: 'drawing', share }),
    signal,
  });
  return { ...made, fileName: videoFileName(kind, made.extension), seconds: scene.seconds };
}
