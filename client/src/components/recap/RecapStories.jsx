import React, { useEffect, useId, useState } from 'react';
import { FiDownload } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import TicketLookChoice from '@/components/pictures/TicketLookChoice';
// Utils
import { canShareImageSet, downloadImages, shareImageSet } from '@/utils/shareCard/shareImage';
import { keepTicketLook, keptTicketLook } from '@/utils/pictures/ticketLookChoice';
import { yoursOr } from '@/utils/map/mapOwnerWords';

/**
 * "Your year as stories" (10 Dec 2026, job 7), on the recap's share slide: one story-shaped
 * picture for each of its slides (utils/recap/recapStories.js), made on request, then shared
 * together through the share sheet where the browser takes several files, or saved one after
 * another. `options` are drawRecapStories' (the recap, the map, the shown design, the look
 * back's occasion, the map's close-up choice and the age); a new choice starts again (its
 * `key`). `shareText` goes with them. Each is drawn on the ticket chosen here, Navy, Cream or Admit
 * one (24 Dec 2026, the user's wish), remembered; a new ticket draws them again if they're made.
 * `options.whose` (utils/map/mapOwnerWords.js): a viewer's are the owner's year, "Riley’s year as
 * stories" (2 Jan 2027, the browser test run's finding 38); null, the map's own people's.
 */
function RecapStories({ options, shareText = '' }) {
  const headingId = useId();
  const whose = options?.whose ?? null;
  const owners = whose !== null;
  const yours = yoursOr(whose);
  const yoursLower = yoursOr(whose, { lower: true });
  const mine = owners ? yours : 'My';
  const [state, setState] = useState({ status: 'idle', stories: [], error: '' });
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState('');
  const [look, setLook] = useState(() => keptTicketLook('stories'));
  const { stories } = state;

  // Each picture's address goes when it does
  useEffect(
    () => () => {
      for (const story of stories) URL.revokeObjectURL(story.url);
    },
    [stories],
  );

  const make = async (ticket = look) => {
    setState({ status: 'making', stories: [], error: '' });
    setNote('');
    try {
      const { drawRecapStories } = await import('@/utils/recap/recapStories');
      const made = await drawRecapStories({ ...options, look: ticket });
      setState({ status: 'ready', stories: made.map((story) => ({ ...story, url: URL.createObjectURL(story.blob) })), error: '' });
    } catch (err) {
      setState({ status: 'error', stories: [], error: err?.message || 'The stories couldn’t be made.' });
    }
  };

  const chooseLook = (next) => {
    setLook(next);
    keepTicketLook('stories', next);
    // Made already: drawn again on the new ticket
    if (state.status === 'ready') make(next);
  };

  const share = async () => {
    setBusy(true);
    setNote('');
    try {
      await shareImageSet(stories, { title: `${mine} year in travel`, text: shareText.trim() });
    } catch {
      // The share sheet refused them: save them instead
      await downloadImages(stories);
      setNote('Saved to your downloads instead.');
    } finally {
      setBusy(false);
    }
  };
  const save = async () => {
    await downloadImages(stories);
    setNote(`Saved ${stories.length} pictures to your downloads.`);
  };

  return (
    <section aria-labelledby={headingId} className='grid gap-3 border-t-2 border-dashed border-poster-brown/50 pt-4' data-recap-stories={state.status}>
      <h4 id={headingId} className='font-semibold'>
        {yours} year as stories
      </h4>
      <p className='text-sm'>
        {owners
          ? `One tall picture for each slide, to post one after another in your story: ${yoursLower} places and counts and, on the photos’ one, three of ${yoursLower} year’s photos.`
          : 'One tall picture for each slide, to post one after another in your story: your places and counts and, on the photos’ one, three of your year’s photos.'}
      </p>
      <TicketLookChoice value={look} onChange={chooseLook} legend='Their ticket' />
      {state.status === 'ready' ? (
        <>
          <ul aria-label='Your stories' className='grid grid-cols-3 gap-2 sm:grid-cols-6'>
            {stories.map((story, i) => (
              <li key={story.kind}>
                <img
                  src={story.url}
                  alt={`Story ${i + 1} of ${stories.length}: ${story.label}`}
                  className='w-full border-2 border-photo-white shadow-paper'
                  data-recap-story={story.kind}
                />
              </li>
            ))}
          </ul>
          <div className='grid gap-2 sm:grid-cols-2'>
            {canShareImageSet(stories) ? (
              <Button busy={busy} onClick={share}>
                Share them
              </Button>
            ) : null}
            {/* "Save" with its icon, like the card's Save above (22 Dec 2026, the user's wish) */}
            <Button quiet={canShareImageSet(stories)} onClick={save} ariaLabel='Save your stories'>
              <FiDownload aria-hidden='true' className='size-4' />
              Save
            </Button>
          </div>
        </>
      ) : (
        // The container's whole width, as Share and Save above it (23 Dec 2026, the user's wish)
        <div className='grid' data-recap-stories-make=''>
          <Button busy={state.status === 'making'} onClick={() => make()}>
            Make my stories
          </Button>
        </div>
      )}
      {state.status === 'error' ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {state.error}
        </p>
      ) : null}
      {/* What's happening, for screen readers only (no words under the buttons, the same day) */}
      <p className='sr-only' aria-live='polite' data-recap-stories-note=''>
        {state.status === 'making' ? 'Making your stories…' : note}
      </p>
    </section>
  );
}

export default RecapStories;
