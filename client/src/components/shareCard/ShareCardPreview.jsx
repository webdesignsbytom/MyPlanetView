import React, { useEffect, useId, useRef, useState } from 'react';
import { FiDownload, FiEdit2, FiShare } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import TextAreaInput from '@/components/ui/TextAreaInput';
// Utils
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { canShareImages, downloadImage, shareImage } from '@/utils/shareCard/shareImage';
import { cardMapKind } from '@/utils/shareCard/cardMapView';
import { fitFrame } from '@/utils/shareCard/fitFrame';
import { FORMAT_CHOICES, keepCardFormat, keptCardFormat, storyCardFileName } from '@/utils/shareCard/cardFormatChoice';

// Words to go with a picture are kept to a post's length
const WORDS_MAX = 500;

// The picture's frame: the same height whatever its shape and whether it's drawn yet, so nothing
// moves as it arrives (a post 4:5, a story 9:16, as drawShareCard draws them). 20rem, less on a
// short screen, so the dialog's other parts (about 34rem with its room round it) fit under it
// without scrolling: a phone's screen has it whole (the user's picture: a phone, nothing to scroll)
const FRAME_HEIGHT = 'h-[clamp(11rem,calc(100dvh-34rem),20rem)]';
const FRAME_SHAPE = { post: 'aspect-[4/5]', story: 'aspect-[9/16]' };
// Split, on a wide screen it fills its column (22 Dec 2026, the user's wish: "lets fill the space
// available"): as big as the room above Post and Story holds in its shape, measured (fitFrame), in
// the middle of that room; 20rem tall until it's measured
const FRAME_RATIO = { post: 4 / 5, story: 9 / 16 };
const SPLIT_FIT = 'md:absolute md:top-1/2 md:left-1/2 md:-translate-x-1/2 md:-translate-y-1/2 md:h-[var(--fit-h,20rem)]';
const SPLIT_FIT_WIDTH = { post: 'md:w-[var(--fit-w,16rem)]', story: 'md:w-[var(--fit-w,11.25rem)]' };
// Split, on a phone the picture is as wide as the dialog, as tall as its shape makes it (the same
// day, the user's wish: "this image should be full width on phones")
const SPLIT_PHONE = 'w-full h-auto';


// Post and Story: the site's choice buttons, the blue one and the chosen one burgundy (a radio
// hidden in each, so it's a real choice for the keyboard and screen readers), small
const SHAPE_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]';
const SHAPE_FOCUS =
  'has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-atlas-gold-bright';

// A share card, made and shown (utils/shareCard/): drawn in the browser when it's shown,
// then handed to the share sheet (Instagram, WhatsApp…) where the browser can, or saved.
// `card`: drawShareCard's options plus `fileName` and `shareText` (keep the object the
// same between renders: a new one draws it again). In ShareCardDialog, the award's share
// dialog and the year recap. Shown as the post will look (25 Nov 2026, the user's wish: "a
// preview of the post"): the picture, its shape, and its words, which can be changed and are
// sent with it. "Post" or "Story" chooses its shape (drawShareCard's `format`), and the picture
// shared or saved is the one chosen. Laid out as the user designed it (19 Dec 2026, from a picture
// of a phone's share sheet: "something like this but in our site theme"): the picture in a
// gold-edged frame, Post and Story side by side under it with nothing more said, the words with a
// pencil, then Share across the card and "Save picture" under it, so it all fits a phone's screen.
// ("Copy words" went the same day, the user's wish.) `split` (the year recap's share slide, 22 Dec
// 2026, the user's wish): Share and Save side by side, and on a wide screen the picture and its
// shape on the left, everything else on the right: `options` at its top (the recap's map choice;
// above the picture without `split`), the words, the buttons, then `children` (its stories).
function ShareCardPreview({ card, split = false, options = null, children = null }) {
  const uid = useId();
  // Never pre-rendered (a dialog's), so the visit's choice is read as it opens
  const [format, setFormat] = useState(keptCardFormat);
  const [picture, setPicture] = useState({ blob: null, url: '', error: '' });
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState('');
  const [words, setWords] = useState(card.shareText || '');
  // A new card starts with its own words
  const [wordsFor, setWordsFor] = useState(card);
  if (wordsFor !== card) {
    setWordsFor(card);
    setWords(card.shareText || '');
  }
  const wordsId = useId();
  const sharable = canShareImages();
  const slotRef = useRef(null);
  const frameRef = useRef(null);

  // Split: the picture's size from its room, kept up as the room changes (written straight onto
  // the frame, used on a wide screen only)
  useEffect(() => {
    const slot = slotRef.current;
    const frame = frameRef.current;
    if (!split || !slot || !frame || typeof ResizeObserver === 'undefined') return undefined;
    const observer = new ResizeObserver(() => {
      const fit = fitFrame({ width: slot.clientWidth, height: slot.clientHeight }, FRAME_RATIO[format]);
      if (!fit) return;
      frame.style.setProperty('--fit-w', `${fit.width}px`);
      frame.style.setProperty('--fit-h', `${fit.height}px`);
    });
    observer.observe(slot);
    return () => observer.disconnect();
  }, [split, format]);

  const fileName = format === 'story' ? storyCardFileName(card.fileName) : card.fileName;
  const chooseFormat = (next) => {
    if (next === format) return;
    // Nothing to share or save until the new shape is drawn (never the old one under its name)
    setPicture({ blob: null, url: '', error: '' });
    setNote('');
    setFormat(next);
    keepCardFormat(next);
  };

  useEffect(() => {
    let cancelled = false;
    let url = '';
    drawShareCard({ ...card, format })
      .then((blob) => {
        if (cancelled) return;
        url = URL.createObjectURL(blob);
        setPicture({ blob, url, error: '' });
      })
      .catch((err) => {
        if (!cancelled) setPicture({ blob: null, url: '', error: err?.message || 'The picture couldn’t be made.' });
      });
    return () => {
      cancelled = true;
      if (url) URL.revokeObjectURL(url);
    };
  }, [card, format]);

  const share = async () => {
    setBusy(true);
    setNote('');
    try {
      await shareImage(picture.blob, { fileName, title: card.title, text: words.trim(), contentType: format === 'story' ? 'story' : 'card' });
    } catch {
      // The share sheet refused (an old browser): save it instead
      downloadImage(picture.blob, fileName);
      setNote('Saved to your downloads instead.');
    } finally {
      setBusy(false);
    }
  };
  const save = () => {
    downloadImage(picture.blob, fileName);
    setNote('Saved to your downloads.');
  };

  // Split (the year recap's), "Save" with its icon like the stories' Save beside it, still
  // "Save picture" to a screen reader (22 Dec 2026, the user's wish)
  const saveLabel = (
    <>
      <FiDownload aria-hidden='true' className='size-4' />
      {split ? 'Save' : 'Save picture'}
    </>
  );
  const saveName = split ? 'Save picture' : undefined;

  // The picture, in a frame of its shape
  const frame = (
    <div
      ref={frameRef}
      className={`relative grid max-w-full place-items-center overflow-hidden rounded-lg bg-atlas-raised shadow-[0_10px_28px_var(--atlas-shadow)] ${split ? SPLIT_PHONE : FRAME_HEIGHT} ${FRAME_SHAPE[format]} ${split ? `${SPLIT_FIT} ${SPLIT_FIT_WIDTH[format]}` : ''}`}
      data-share-frame={format}
    >
      {picture.url ? (
        <img
          src={picture.url}
          alt={`Your share card: ${card.title}, ${(card.stats || []).map((stat) => `${stat.value} ${stat.label}`).join(', ')}`}
          className='size-full object-contain'
          data-share-card
          data-card-format={format}
          // The map it shows: world, crop or country (a card's close-up, utils/shareCard/cardMapView.js)
          data-map-view={cardMapKind(card)}
        />
      ) : picture.error ? (
        <p role='alert' className='p-3 text-center text-sm font-medium text-status-critical'>
          {picture.error}
        </p>
      ) : (
        <p className='p-3 text-center text-sm text-atlas-muted' aria-live='polite'>
          Making your picture…
        </p>
      )}
    </div>
  );

  // The words, with a pencil to say they can be changed
  const wordsBox = (
    <div className='relative grid w-full'>
      <label htmlFor={wordsId} className='sr-only'>
        Words to go with it
      </label>
      <TextAreaInput
        id={wordsId}
        value={words}
        onChange={(e) => setWords(e.target.value)}
        rows={2}
        maxLength={WORDS_MAX}
        placeholder='Words to go with it'
        resize='resize-none'
        // As tall as its words (two lines to start with, a few more at most) where the browser can
        className='min-h-15 max-h-32 pr-10 text-sm [field-sizing:content]'
      />
      <FiEdit2 aria-hidden='true' className='pointer-events-none absolute top-3 right-3 size-4 text-atlas-gold' data-words-pencil='' />
    </div>
  );

  // Share and Save: one under the other, Save the small blue one; side by side when `split`, the
  // same size as buttons in a row are
  const inRow = split && sharable;
  const actions = (
    <div className={`grid gap-2 ${inRow ? 'grid-cols-2' : ''}`} data-share-actions=''>
      {sharable ? (
        <Button busy={busy} disabled={!picture.blob} onClick={share}>
          <FiShare aria-hidden='true' className='size-4' />
          Share
        </Button>
      ) : (
        <Button disabled={!picture.blob} onClick={save} ariaLabel={saveName}>
          {saveLabel}
        </Button>
      )}
      {/* Under Share (or beside it), the blue one, where there's a share sheet */}
      {sharable ? (
        <Button quiet small={!inRow} disabled={!picture.blob} onClick={save} ariaLabel={saveName}>
          {saveLabel}
        </Button>
      ) : null}
      {/* What happened ("Saved to your downloads."): split, for screen readers only (no words
          under the buttons, the user's wish) */}
      <p className={split ? 'sr-only' : 'col-span-full text-center text-sm'} aria-live='polite' data-share-note=''>
        {note}
      </p>
    </div>
  );

  return (
    <div
      // Split, on a wide screen as tall as the room it's given (the recap's slide), the picture's
      // column with it; on a phone its parts at the top
      className={`grid gap-4 ${split ? 'content-start md:grid-cols-[18rem_minmax(0,1fr)] md:content-stretch md:gap-x-6' : ''}`}
      data-share-picture=''
      data-share-split={split ? '' : undefined}
    >
      {split ? null : options}
      {/* The post: the picture, its shape and its words (`split`: the words go on the right) */}
      <section
        aria-label='Preview of your post'
        data-post-preview
        className={`grid justify-items-center gap-4 ${split ? 'md:grid-rows-[minmax(20rem,1fr)_auto]' : ''}`}
      >
        {split ? (
          <div ref={slotRef} className='grid w-full justify-items-center md:relative' data-share-slot=''>
            {frame}
          </div>
        ) : (
          frame
        )}
        <fieldset className='grid w-full max-w-72' data-card-format-choice>
          <legend className='sr-only'>Shape</legend>
          <div className='grid w-full grid-cols-2 gap-2'>
            {FORMAT_CHOICES.map((choice) => {
              const on = format === choice.id;
              return (
                <label key={choice.id} className={`relative ${SHAPE_SIZE} ${SHAPE_FOCUS} ${on ? 'btn-poster' : 'btn-paper'}`} data-card-format-option={choice.id}>
                  <input
                    type='radio'
                    className='sr-only'
                    id={`${uid}-${choice.id}`}
                    name={`${uid}-format`}
                    value={choice.id}
                    checked={on}
                    onChange={() => chooseFormat(choice.id)}
                  />
                  {choice.label}
                </label>
              );
            })}
          </div>
        </fieldset>
        {split ? null : wordsBox}
      </section>
      {split ? (
        <div className='grid content-start gap-4' data-share-side=''>
          {options}
          {wordsBox}
          {actions}
          {children}
        </div>
      ) : (
        <>
          {actions}
          {children}
        </>
      )}
    </div>
  );
}

export default ShareCardPreview;
