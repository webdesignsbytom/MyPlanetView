import { useCallback, useEffect, useRef, useState } from 'react';
import { decode, isHeic } from '@/utils/photos/makePhotoCopies';
import { makeCanvas } from '@/utils/shop/shopDrawing';

// The previews draw from a copy this big on its longer side (the print file from the photo itself)
export const PREVIEW_EDGE = 1600;

const isPicture = (file) =>
  Boolean(file) && (/^image\//.test(file.type || '') || /\.(jpe?g|png|webp|gif|avif|bmp)$/i.test(file.name || ''));

function smallCopy(bitmap) {
  const scale = Math.min(1, PREVIEW_EDGE / Math.max(bitmap.width, bitmap.height));
  const canvas = makeCanvas(bitmap.width * scale, bitmap.height * scale);
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return canvas;
}

/**
 * The buyer's photo for the print shop, read in the browser and never sent until it's made into
 * a print file: `picture` `{ id, full, small, width, height }` (`full` the photo itself, `small`
 * the previews' copy), `choose(file)`, `busy`, `error`.
 */
export default function useShopPicture() {
  const [state, setState] = useState({ picture: null, busy: false, error: '' });
  const current = useRef(null);
  const count = useRef(0);

  useEffect(
    () => () => {
      current.current?.full?.close?.();
    },
    [],
  );

  const choose = useCallback(async (file) => {
    if (!file) return;
    if (isHeic(file)) {
      setState((was) => ({ ...was, error: 'That photo is an iPhone HEIC file. Please save it as a JPEG first.' }));
      return;
    }
    if (!isPicture(file)) {
      setState((was) => ({ ...was, error: 'Please choose a photo: a JPEG, PNG or WebP.' }));
      return;
    }
    setState((was) => ({ ...was, busy: true, error: '' }));
    try {
      const full = await decode(file);
      count.current += 1;
      const picture = { id: count.current, full, small: smallCopy(full), width: full.width, height: full.height };
      current.current?.full?.close?.();
      current.current = picture;
      setState({ picture, busy: false, error: '' });
    } catch (err) {
      setState((was) => ({ ...was, busy: false, error: err.message || 'That photo couldn’t be read. Please choose another.' }));
    }
  }, []);

  return { ...state, choose };
}
