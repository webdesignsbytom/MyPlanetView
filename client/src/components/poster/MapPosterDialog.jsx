import React, { useEffect, useId, useState } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaPrint } from 'react-icons/fa';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import CheckboxInput from '@/components/ui/CheckboxInput';
import PrintPartnerOffers from '@/components/photos/PrintPartnerOffers';
import IconStamp from '@/components/common/IconStamp';
import TicketLookChoice from '@/components/pictures/TicketLookChoice';
// Utils
import {
  CUSTOM_CM_MAX,
  CUSTOM_CM_MIN,
  CUSTOM_SIZE,
  POSTER_SIZES,
  WALLPAPER_SIZES,
  parseCustomSize,
  posterFilePart,
  posterPng,
  posterSize,
  printablePixels,
  sizeShape,
} from '@/utils/poster/posterSizes';
import { ticketMapOf, ticketMapPictureCanvas } from '@/utils/pictures/ticketPictures';
import { keepTicketLook, keptTicketLook } from '@/utils/pictures/ticketLookChoice';
import { MAP_STYLES, mapStyleById } from '@/utils/shareCard/ticketCards';
import { downloadImage } from '@/utils/shareCard/shareImage';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';

// The preview's longer side in pixels (the poster's shape, drawn small)
const PREVIEW_WIDTH = 1200;
const PREVIEW_DELAY_MS = 350;
const SIZE_OPTIONS = [
  ...POSTER_SIZES.map((s) => ({ value: s.id, label: s.label })),
  { value: CUSTOM_SIZE, label: 'Custom size' },
  ...WALLPAPER_SIZES.map((s) => ({ value: s.id, label: s.label })),
];
// What a wallpaper is for, under the sizes
const WALLPAPER_NOTES = {
  phone: 'Sized for a phone’s screen, the words kept clear of the clock and the buttons: set it as your lock screen or home screen in your phone’s settings.',
  desktop: 'Sized for a computer’s screen (4K, which smaller screens scale down from): set it as your desktop background in your computer’s settings.',
};
// The map styles the ticket's world can take (the share cards'), its own first
const MAP_STYLE_OPTIONS = [{ value: '', label: 'The ticket’s own' }, ...MAP_STYLES.map((style) => ({ value: style.id, label: style.name }))];
// A side in the custom size's boxes: "42", "29.7"
const cmText = (mm) => String(Math.round(mm) / 10);

// What's drawn: the ticket, the map's places and numbers under the title typed in, `pixels` big
const drawPicture = ({ poster, title, look, mapStyle, wallpaper, showNames }, pixels) =>
  ticketMapPictureCanvas({ look, map: ticketMapOf(poster, title), wallpaper, names: showNames, mapStyle: mapStyleById(mapStyle), subtitle: poster.subtitle, ...pixels });

/** The preview's pixels for a size's shape: its longer side PREVIEW_WIDTH. */
function previewPixels([w, h]) {
  if (w >= h) return { width: PREVIEW_WIDTH, height: Math.round((PREVIEW_WIDTH * h) / w) };
  return { width: Math.round((PREVIEW_WIDTH * w) / h), height: PREVIEW_WIDTH };
}

/**
 * Your map as a printed poster (22 Nov 2026, the user's wish; utils/poster/): a preview, the
 * paper size (or a custom one, either way round: 27 Nov 2026, the user's wish), the ticket it's
 * drawn on (Navy, Cream or Admit one, remembered: 24 Dec 2026, the user's wish, "ship them to the
 * live side replacing the old ones"; utils/pictures/ticketPictures.js) and its map's style (the
 * share cards'), the title and whether the countries' names go on the poster's stub, then the print-ready PNG (300 dpi, saying so in the file)
 * to take to any print shop, and the print partners' offers. Or a wallpaper, a phone's or a
 * computer's (10 Dec 2026, job 7), at a screen's pixels with no print partners. From the
 * statistics panel; never on share links. Portalled. `poster` is mapPosterOptions(map).
 * On phones it's the statistics panel's own box (Modal `fill`), as it opens from there and
 * scrolls anyway (14 Dec 2026, the user's wish: it was a little smaller). While a new preview
 * draws, the old one stays, dimmed, with a spinner over it (the same day, the user's wish: a
 * new look took a moment with no sign of it): the preview remembers what it was drawn for
 * (`key`), so it's redrawing whenever the choices no longer match.
 */
function MapPosterDialog({ poster, onClose }) {
  const uid = useId();
  const [sizeId, setSizeId] = useState('A3');
  const [custom, setCustom] = useState({ width: '', height: '' });
  const [look, setLook] = useState(() => keptTicketLook('poster'));
  const [mapStyle, setMapStyle] = useState('');
  const [title, setTitle] = useState(poster.title || '');
  const [showNames, setShowNames] = useState(true);
  const [preview, setPreview] = useState({ url: '', error: '', key: '' });
  const [making, setMaking] = useState(false);
  const [status, setStatus] = useState({ text: '', error: false });

  // The paper: a listed size, the custom one typed in (null while it isn't a size), or a wallpaper
  const customChoice = sizeId === CUSTOM_SIZE ? parseCustomSize(custom.width, custom.height) : null;
  const size = customChoice ? (customChoice.size ?? null) : posterSize(sizeId);
  const sizeKey = size ? sizeShape(size).join('x') : '';
  const wallpaper = size?.wallpaper ?? null;
  // What the preview is drawn for: when the choices change, the shown one is out of date until
  // the new one is drawn (none is drawn for a custom size that isn't one)
  const previewKey = [sizeKey, wallpaper, look, mapStyle, title, showNames].join('|');
  const redrawing = Boolean(sizeKey) && Boolean(preview.url) && preview.key !== previewKey;

  const chooseLook = (next) => {
    setLook(next);
    keepTicketLook('poster', next);
  };
  const chooseSize = (next) => {
    // A custom size starts as the size chosen before it
    // (a paper's; after a wallpaper, A3)
    if (next === CUSTOM_SIZE && sizeId !== CUSTOM_SIZE && !custom.width && !custom.height) {
      const [w, h] = posterSize(sizeId).mm ?? posterSize('A3').mm;
      setCustom({ width: cmText(w), height: cmText(h) });
    }
    setSizeId(next);
  };

  // The preview, drawn small a moment after the last change
  useEffect(() => {
    if (!sizeKey) return undefined;
    let cancelled = false;
    const timer = window.setTimeout(async () => {
      try {
        const canvas = await drawPicture({ poster, title, look, mapStyle, wallpaper, showNames }, previewPixels(sizeKey.split('x').map(Number)));
        const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
        if (cancelled || !blob) return;
        setPreview({ url: URL.createObjectURL(blob), error: '', key: previewKey });
      } catch {
        if (!cancelled) setPreview({ url: '', error: 'The preview couldn’t be drawn.', key: previewKey });
      }
    }, PREVIEW_DELAY_MS);
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [poster, sizeKey, wallpaper, look, mapStyle, title, showNames, previewKey]);

  // A preview's file goes once the next one replaces it (the old one stays on show, under the
  // spinner, until then), or when the dialog closes
  useEffect(
    () => () => {
      if (preview.url) URL.revokeObjectURL(preview.url);
    },
    [preview.url],
  );

  const download = async () => {
    if (!size) return;
    setMaking(true);
    setStatus({
      text: wallpaper ? 'Drawing your wallpaper at full size… this takes a moment.' : 'Drawing your poster at print size… a big file, so this takes a few seconds.',
      error: false,
    });
    // Let the message show before the browser gets busy
    await new Promise((resolve) => window.setTimeout(resolve, 50));
    try {
      const pixels = printablePixels(size);
      if (!pixels) throw new Error(`This browser can’t draw a ${wallpaper ? 'wallpaper' : 'poster'} that big: try a smaller size, or a computer.`);
      const canvas = await drawPicture({ poster, title, look, mapStyle, wallpaper, showNames }, { width: pixels.width, height: pixels.height });
      const blob = await posterPng(canvas, pixels.dpi);
      canvas.width = 0;
      canvas.height = 0;
      downloadImage(blob, `${poster.fileBase}-${wallpaper ? '' : 'poster-'}${posterFilePart(size)}.png`);
      trackKeepsakeMade('poster');
      const measured = `${pixels.width.toLocaleString('en-GB')} × ${pixels.height.toLocaleString('en-GB')} pixels`;
      if (wallpaper) {
        setStatus({ text: `Saved: ${measured}, for a ${wallpaper === 'phone' ? 'phone’s' : 'computer’s'} screen.`, error: false });
      } else {
        const quality = pixels.dpi < 300 ? `${pixels.dpi} dpi (the most this browser can draw)` : '300 dpi';
        setStatus({ text: `Saved: ${measured}, ${size.label} at ${quality}.`, error: false });
      }
    } catch (err) {
      setStatus({ text: err?.message || 'The poster couldn’t be made. Please try again.', error: true });
    } finally {
      setMaking(false);
    }
  };

  return createPortal(
    <Modal title='A poster of your map' onClose={onClose} fill>
      <div className='grid gap-4'>
        <p className='text-sm'>
          Your map at print size, ready for any print shop or photo printer, or as a wallpaper for your phone or computer: your countries
          coloured in, your map’s name and its numbers.
        </p>
        {preview.url ? (
          // The picture and, while the next one draws, the spinner over its middle, in one cell
          <div className='grid justify-items-center' aria-busy={redrawing} data-poster-preview-box>
            {/* As wide as the dialog, a tall custom size no taller than most of the screen */}
            <img
              src={preview.url}
              alt={`The poster: ${title || 'your map'}, with your countries coloured in`}
              className={`col-start-1 row-start-1 max-h-[70vh] max-w-full border-2 border-poster-brown shadow-paper transition-opacity ${redrawing ? 'opacity-60' : ''}`}
              data-poster-preview
            />
            {redrawing ? (
              // The panels' loading stamp, the poster's printer, turning over the old poster, which
              // is the box it waits in
              <div role='status' className='col-start-1 row-start-1 grid w-20 place-self-center' data-poster-redrawing>
                <IconStamp icon={<FaPrint />} busy />
                <span className='sr-only'>Drawing the new preview…</span>
              </div>
            ) : null}
          </div>
        ) : preview.error ? (
          <p role='alert' className='text-sm font-medium text-status-critical'>
            {preview.error}
          </p>
        ) : (
          <p className='text-sm' aria-live='polite'>
            Drawing the preview…
          </p>
        )}

        <div className='grid gap-3 sm:grid-cols-2'>
          <FormField id={`${uid}-size`} label='Size' align='start'>
            <PlainOptionSelect value={sizeId} onChange={(e) => chooseSize(e.target.value)} options={SIZE_OPTIONS} />
          </FormField>
          <FormField id={`${uid}-map-style`} label='Map style' align='start'>
            <PlainOptionSelect value={mapStyle} onChange={(e) => setMapStyle(e.target.value)} options={MAP_STYLE_OPTIONS} />
          </FormField>
        </div>
        <TicketLookChoice value={look} onChange={chooseLook} />
        {sizeId === CUSTOM_SIZE ? (
          <fieldset className='grid gap-2' data-poster-custom-size>
            <legend className='sr-only'>Custom size</legend>
            <div className='grid grid-cols-2 gap-3'>
              <FormField id={`${uid}-width`} label='Width (cm)' align='start' error={Boolean(customChoice.error)}>
                <TextInput
                  value={custom.width}
                  onChange={(e) => setCustom((was) => ({ ...was, width: e.target.value.slice(0, 6) }))}
                  inputMode='decimal'
                  autoComplete='off'
                  ariaDescribedBy={`${uid}-custom-note`}
                />
              </FormField>
              <FormField id={`${uid}-height`} label='Height (cm)' align='start' error={Boolean(customChoice.error)}>
                <TextInput
                  value={custom.height}
                  onChange={(e) => setCustom((was) => ({ ...was, height: e.target.value.slice(0, 6) }))}
                  inputMode='decimal'
                  autoComplete='off'
                  ariaDescribedBy={`${uid}-custom-note`}
                />
              </FormField>
            </div>
            <p id={`${uid}-custom-note`} aria-live='polite' className={`text-sm ${customChoice.error ? 'font-medium text-status-critical' : ''}`}>
              {customChoice.error || `Any size from ${CUSTOM_CM_MIN} to ${CUSTOM_CM_MAX} cm a side, wide or tall.`}
            </p>
          </fieldset>
        ) : null}
        {wallpaper ? (
          <p className='text-sm' data-poster-wallpaper-note={wallpaper}>
            {WALLPAPER_NOTES[wallpaper]}
          </p>
        ) : null}
        <FormField id={`${uid}-title`} label='Title' align='start'>
          <TextInput value={title} onChange={(e) => setTitle(e.target.value.slice(0, 80))} maxLength={80} autoComplete='off' />
        </FormField>
        {/* The wallpapers always name them (the phone's) or show the numbers (the computer's) */}
        {wallpaper ? null : (
          <CheckboxInput id={`${uid}-names`} checked={showNames} onChange={(e) => setShowNames(e.target.checked)} label='Name the countries on the ticket' />
        )}

        <Button busy={making} disabled={!size} onClick={download}>
          {wallpaper ? 'Download the wallpaper' : 'Download the poster'}
        </Button>
        <p aria-live='polite' className={`text-sm ${status.error ? 'font-medium text-status-critical' : ''}`} data-poster-status>
          {status.text}
        </p>

        {wallpaper ? null : (
          <PrintPartnerOffers
            title='Have it printed'
            lead='Upload the poster on the printer’s site, choose the same paper size, and order there.'
            fallback='Any print shop or photo printer’s website takes this file: upload it and choose the same paper size.'
          />
        )}
      </div>
    </Modal>,
    document.body,
  );
}

export default MapPosterDialog;
