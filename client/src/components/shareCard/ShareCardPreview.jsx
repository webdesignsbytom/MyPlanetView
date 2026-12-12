import React, { useEffect, useId, useState } from 'react';
// Components
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import TextAreaInput from '@/components/ui/TextAreaInput';
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { canShareImages, downloadImage, shareImage } from '@/utils/shareCard/shareImage';
import { cardMapKind } from '@/utils/shareCard/cardMapView';
import { FORMAT_CHOICES, keepCardFormat, keptCardFormat, storyCardFileName } from '@/utils/shareCard/cardFormatChoice';

// Words to go with a picture are kept to a post's length
const WORDS_MAX = 500;

// A share card, made and shown (utils/shareCard/): drawn in the browser when it's shown,
// then handed to the share sheet (Instagram, WhatsApp…) where the browser can, or saved.
// `card`: drawShareCard's options plus `fileName` and `shareText` (keep the object the
// same between renders: a new one draws it again). In ShareCardDialog, the award's share
// dialog and the year recap. Shown as the post will look (25 Nov 2026, the user's wish: "a
// preview of the post"): the picture with its words under it, which can be changed and are
// sent with it, or copied (Instagram leaves out words handed to it, so they're pasted there).
// "Post" or "Story" chooses its shape (drawShareCard's `format`), and the picture shared or saved
// is the one chosen.
function ShareCardPreview({ card }) {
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
  const copyWords = async () => {
    try {
      await navigator.clipboard.writeText(words.trim());
      setNote('The words are copied: paste them under your post.');
    } catch {
      setNote('They couldn’t be copied here: select them and copy them yourself.');
    }
  };

  return (
    <div className='grid gap-3'>
      <fieldset className='grid gap-2' data-card-format-choice>
        <legend className='text-sm font-semibold'>Shape</legend>
        <div className='grid grid-cols-[repeat(auto-fit,minmax(11rem,1fr))] gap-x-6 gap-y-2'>
          {FORMAT_CHOICES.map((choice) => (
            <RadioInput
              key={choice.id}
              id={`${uid}-${choice.id}`}
              name={`${uid}-format`}
              value={choice.id}
              checked={format === choice.id}
              onChange={() => chooseFormat(choice.id)}
              label={
                <span className='text-sm'>
                  <span className='font-semibold'>{choice.label}</span> <span className='opacity-80'>({choice.hint})</span>
                </span>
              }
            />
          ))}
        </div>
      </fieldset>
      {/* The post: the picture, then its words, as one card */}
      <section aria-label='Preview of your post' data-post-preview className='mx-auto grid w-full max-w-sm border-2 border-poster-brown bg-paper-cream shadow-paper'>
        {picture.url ? (
          <img
            src={picture.url}
            alt={`Your share card: ${card.title}, ${(card.stats || []).map((stat) => `${stat.value} ${stat.label}`).join(', ')}`}
            // A story no taller than most of the screen, so its words box stays in view
            className={format === 'story' ? 'mx-auto max-h-[60vh] w-auto' : 'w-full'}
            data-share-card
            data-card-format={format}
            // The map it shows: world, crop or country (a card's close-up, utils/shareCard/cardMapView.js)
            data-map-view={cardMapKind(card)}
          />
        ) : picture.error ? (
          <p role='alert' className='p-3 text-sm font-medium text-status-critical'>
            {picture.error}
          </p>
        ) : (
          <p className='p-3 text-sm' aria-live='polite'>
            Making your picture…
          </p>
        )}
        <FormField id={wordsId} label='Words to go with it' align='start' className='grid gap-y-1 border-t-2 border-poster-brown p-3'>
          <TextAreaInput value={words} onChange={(e) => setWords(e.target.value)} rows={3} maxLength={WORDS_MAX} />
        </FormField>
      </section>
      <div className='grid gap-2 sm:grid-cols-2'>
        {sharable ? (
          <Button busy={busy} disabled={!picture.blob} onClick={share}>
            Share
          </Button>
        ) : null}
        <Button quiet={sharable} disabled={!picture.blob} onClick={save}>
          Save the picture
        </Button>
        {/* Under the other two where there's a Share, else beside Save */}
        <div className={`grid ${sharable ? 'sm:col-span-2' : ''}`}>
          <Button quiet disabled={!words.trim()} onClick={copyWords}>
            Copy the words
          </Button>
        </div>
      </div>
      <p className='text-sm' aria-live='polite'>
        {note}
      </p>
    </div>
  );
}

export default ShareCardPreview;
