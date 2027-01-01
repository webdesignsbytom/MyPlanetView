// Api
import client from '@/api/client';
import { PRESIGN_UPLOAD_API, CONFIRM_UPLOAD_API } from '@/utils/constants/apiRoutes';
import { putFile } from '@/utils/photos/putFile';
import { decode, encode } from '@/utils/photos/makePhotoCopies';

// Every picture is drawn again before it's sent (1 Jan 2027): an avatar is public, and a phone
// photo's hidden data says where it was taken (often someone's home). Drawing it onto a canvas
// leaves all of that behind, as the trip photos' copies do. The longest edge each is drawn at:
export const PICTURE_EDGE = Object.freeze({ avatar: 1024, contact: 1600 });

/** A picture drawn again at most `maxEdge` across: `{ blob, contentType }` (WebP, or JPEG). */
export async function redrawPicture(file, maxEdge) {
  const bitmap = await decode(file);
  try {
    const { blob, contentType } = await encode(bitmap, maxEdge, 0.85);
    return { blob, contentType };
  } finally {
    bitmap.close?.();
  }
}

// Presign, upload, then confirm a file via /media-services (avatars, contact images), a
// picture as its redrawn copy (redrawPicture). The upload URL is signed for the declared
// Content-Type and byte size, so the PUT sends exactly that type and the same file
// (docs/API.md, "Generic uploads").
export async function presignAndUpload({
  resource,        // e.g. 'avatar', 'contact'
  file,            // File/Blob
  filename,        // suggested original filename (string)
  contentType,     // optional override; default file.type
  onProgress,      // optional (pct:number) => void
}) {
  if (!file) throw new Error('No file provided');
  if (!resource) throw new Error('Missing resource prefix');

  // A picture goes as its redrawn copy, with nothing hidden in it
  const picture = PICTURE_EDGE[resource] ? await redrawPicture(file, PICTURE_EDGE[resource]) : null;
  const body = picture ? picture.blob : file;
  const mime = picture ? picture.contentType : contentType || file.type || 'application/octet-stream';
  const bytes = body.size;

  // 1) ask server for a signed PUT URL
  const presignResp = await client.post(
    PRESIGN_UPLOAD_API,
    {
      resource,
      filename: filename || file.name || undefined,
      contentType: mime,
      bytes,
    },
    true // AUTHENTICATED
  );

  // The site's usual reply, { status, data } (audit 2, 22 Dec 2026)
  const { url, key, maxBytes, publicUrl } = presignResp?.data?.data || {};
  if (!url || !key) throw new Error('Presign failed: url/key not returned');

  // 2) upload the file directly (no cookies), exactly as declared
  const reportPercent = onProgress
    ? (loaded) => onProgress(bytes ? Math.round((loaded / bytes) * 100) : 100)
    : undefined;
  await putFile(url, body, mime, reportPercent, bytes);

  // 3) the server checks the real type and size in the bucket
  const confirmResp = await client.post(CONFIRM_UPLOAD_API, { key }, true);
  const confirmedBytes = confirmResp?.data?.data?.bytes ?? bytes;

  return {
    key,
    mimeType: mime,
    sizeBytes: confirmedBytes,
    publicUrl: publicUrl || null,
    maxBytes: maxBytes ?? null,
  };
}
