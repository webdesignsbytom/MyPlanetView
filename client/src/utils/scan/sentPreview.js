// The photo scan's preview of the photos it uploaded (22 Dec 2026, the user's wish: "a small
// preview of all the images that they just uploaded ... not from the bucket but the ones they
// added locally"): each one's small copy, which the upload made anyway (uploadPhoto's `thumb`,
// 400 px), shown from the browser's memory, so nothing is fetched. A country keeps at most
// PREVIEW_PER_COUNTRY of them; the rest are counted, so a big folder holds little memory.

export const PREVIEW_PER_COUNTRY = 24;

/** No photos yet, for `mapId`'s uploads. */
export const emptyPreview = (mapId = null) => ({ mapId, order: [], byCode: {} });

/**
 * The preview with one more photo uploaded (`{ code, key, thumb }`, runScanUpload's `onSent`):
 * its small copy kept, by the address `makeUrl(thumb)` gives (URL.createObjectURL), while its
 * country shows fewer than PREVIEW_PER_COUNTRY, else only counted. Countries in the order their
 * first photo went. Never changes `preview`.
 */
export function addSent(preview, { code, key, thumb }, makeUrl) {
  const was = preview.byCode[code] ?? { count: 0, photos: [] };
  const keep = Boolean(thumb) && was.photos.length < PREVIEW_PER_COUNTRY;
  const entry = { count: was.count + 1, photos: keep ? [...was.photos, { key, url: makeUrl(thumb) }] : was.photos };
  return {
    ...preview,
    order: preview.byCode[code] ? preview.order : [...preview.order, code],
    byCode: { ...preview.byCode, [code]: entry },
  };
}

/** Every address the preview made, so they can be let go (URL.revokeObjectURL). */
export const previewUrls = (preview) => Object.values(preview.byCode).flatMap((entry) => entry.photos.map((photo) => photo.url));
