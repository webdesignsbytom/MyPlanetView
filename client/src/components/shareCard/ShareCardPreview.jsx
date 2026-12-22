import React, { useEffect, useId, useRef, useState } from 'react';
import { FiDownload, FiEdit2, FiShare } from 'react-icons/fi';
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Components
import Button from '@/components/common/Button';
import MapIconButton from '@/components/map/MapIconButton';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TextAreaInput from '@/components/ui/TextAreaInput';
// Utils
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { MAP_STYLES, cardDesigns, drawTicketCard, mapStyleById } from '@/utils/shareCard/ticketCards';
import { designsKeptFirst, keepCardDesign, keptCardDesign } from '@/utils/shareCard/cardDesignChoice';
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
// With the map style's dropdown under Post and Story, 3rem less
const FRAME_HEIGHT_MAP = 'h-[clamp(11rem,calc(100dvh-37rem),20rem)]';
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

// The map styles a design with a map can take (the share card lab's, ticketCards.js), its own first
const MAP_STYLE_OPTIONS = [{ value: '', label: 'Map: the design’s own' }, ...MAP_STYLES.map((style) => ({ value: style.id, label: `Map: ${style.name}` }))];

// The designs a card can be shared in (ticketCards.js), the one kept for its kind first, worked out
// once for each card so they don't move round as one is chosen; and the map style kept with it
function designChoice(card) {
  const kept = keptCardDesign(card.kind);
  return { card, designs: designsKeptFirst(cardDesigns(card), kept.design), at: 0, mapStyle: mapStyleById(kept.mapStyle) ? kept.mapStyle : '' };
}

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
// Its designs (22 Dec 2026, the user's wish: "people will have the option of which one they
// share… they can pick a map style from the maps at the top of the page if a share card has a map
// on it"): a card with a `kind` (cardOptions.js) comes in the share card lab's ticket designs,
// shown one at a time with arrows on the picture's sides to go through them ("we dont need a
// redesign of the container just have the images change with left and right arrows"), and under
// Post and Story the map style's dropdown when the design has a map. The design and map style
// chosen are kept for that kind of card (cardDesignChoice.js), its design offered first next time.
function ShareCardPreview({ card, split = false, options = null, children = null }) {
  const uid = useId();
  const mapStyleId = useId();
  const [choice, setChoice] = useState(() => designChoice(card));
  if (choice.card !== card) setChoice(designChoice(card));
  const design = choice.designs[choice.at] ?? null;
  const designId = design?.id ?? null;
  const mapStyle = design?.map ? choice.mapStyle : '';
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
  // Nothing to share or save until the new picture is drawn (never the old one under its name)
  const clearPicture = () => {
    setPicture({ blob: null, url: '', error: '' });
    setNote('');
  };
  const chooseFormat = (next) => {
    if (next === format) return;
    clearPicture();
    setFormat(next);
    keepCardFormat(next);
  };
  // The next or last design, round from the end to the start
  const step = (way) => {
    const count = choice.designs.length;
    const at = (choice.at + way + count) % count;
    clearPicture();
    setChoice({ ...choice, at });
    keepCardDesign(card.kind, { design: choice.designs[at].id, mapStyle: choice.mapStyle || null });
  };
  const chooseMapStyle = (next) => {
    if (next === choice.mapStyle) return;
    clearPicture();
    setChoice({ ...choice, mapStyle: next });
    keepCardDesign(card.kind, { design: designId, mapStyle: next || null });
  };

  useEffect(() => {
    let cancelled = false;
    let url = '';
    (designId ? drawTicketCard({ ...card, design: designId, format, mapStyle: mapStyle || null }) : drawShareCard({ ...card, format }))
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
  }, [card, format, designId, mapStyle]);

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
      className={`relative grid max-w-full place-items-center overflow-hidden rounded-lg bg-atlas-raised shadow-[0_10px_28px_var(--atlas-shadow)] ${split ? SPLIT_PHONE : design?.map ? FRAME_HEIGHT_MAP : FRAME_HEIGHT} ${FRAME_SHAPE[format]} ${split ? `${SPLIT_FIT} ${SPLIT_FIT_WIDTH[format]}` : ''}`}
      data-share-frame={format}
    >
      {picture.url ? (
        <img
          src={picture.url}
          alt={`Your share card: ${card.title}, ${(card.stats || []).map((stat) => `${stat.value} ${stat.label}`).join(', ')}`}
          className='size-full object-contain'
          data-share-card
          data-card-format={format}
          data-card-design={designId ?? undefined}
          data-card-map-style={designId ? mapStyle || 'own' : undefined}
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
      {/* The designs, one at a time: the arrows on the picture's sides, the site's photo arrows */}
      {choice.designs.length > 1 ? (
        <>
          <span className='absolute top-1/2 left-1.5 z-10 grid -translate-y-1/2' data-card-design-arrow='back'>
            <MapIconButton quiet small label='Previous design' onClick={() => step(-1)}>
              <IoChevronBack aria-hidden='true' />
            </MapIconButton>
          </span>
          <span className='absolute top-1/2 right-1.5 z-10 grid -translate-y-1/2' data-card-design-arrow='next'>
            <MapIconButton quiet small label='Next design' onClick={() => step(1)}>
              <IoChevronForward aria-hidden='true' />
            </MapIconButton>
          </span>
          <p className='sr-only' aria-live='polite' data-card-design-name=''>
            {`Design ${choice.at + 1} of ${choice.designs.length}: ${design.name}`}
          </p>
        </>
      ) : null}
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
        {/* The map style, when the design has a map */}
        {design?.map ? (
          <div className='grid w-full max-w-72' data-card-map-style-choice=''>
            <label htmlFor={mapStyleId} className='sr-only'>
              Map style
            </label>
            <PlainOptionSelect id={mapStyleId} value={choice.mapStyle} onChange={(e) => chooseMapStyle(e.target.value)} options={MAP_STYLE_OPTIONS} />
          </div>
        ) : null}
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
