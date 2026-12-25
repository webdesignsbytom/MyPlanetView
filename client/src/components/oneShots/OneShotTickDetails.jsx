import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaBinoculars, FaPen, FaShareAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { joinNames } from '@/utils/map/travellerNames';
import { ONE_SHOTS_NAME, ONE_SHOT_TICK_WORDS } from '@/utils/oneShots/oneShotWords';
import { oneShotTicket } from '@/utils/oneShots/oneShotTicket';

const LABEL = 'text-[0.7rem] font-semibold uppercase tracking-[0.15em] text-atlas-gold';
// A punch where the perforation meets the dialog's edge: the map's tickets' (CountryTicket), the
// page's ground with a gold rim
const PUNCH = 'absolute top-0 size-6 rounded-full border border-atlas-gold atlas-navy';

/**
 * A tick of Life's One Shots written out, in its dialog, as a ticket (22 Dec 2026, the user's pick
 * from the design lab, "Stamped ticket": "the ticket style from 4"; written out with no inputs since
 * 18 Dec 2026, the user's wish: "print the info and have a edit button"). Its route, each side only
 * when it has one: the day (`Seen` or `Done` over "13 Sept" and "2016") and the place (its code
 * over its name), binoculars between them; then who else was there (`travellerNames`, never the
 * map's own people, "With Sam and Jo") and its note in quotes. A perforation punched at both ends,
 * then the stub: "Life's One Shots" and a barcode with the ticket's number ("TZ·2016"), and the
 * buttons. `onEdit` (the owner and editors) adds "Edit", which swaps the form in, and "Take it off"
 * (`onRemove`, which says what went wrong by throwing). `focusEdit` puts the focus on "Edit" as it
 * shows, coming back from the form. `onShare` (the map's editors, never a share link) adds
 * "Share", a picture of this one (19 Dec 2026, the user's wish). Its photos are the bar under the
 * dialog's photo (OneShotPhotoBar).
 */
function OneShotTickDetails({ list, tick, travellerNames = [], onEdit = null, onRemove = null, onShare = null, focusEdit = false }) {
  const editRef = useRef(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const { day, place, number } = oneShotTicket(tick);
  const verb = ONE_SHOT_TICK_WORDS[list] || ONE_SHOT_TICK_WORDS.WILDLIFE;

  useEffect(() => {
    if (focusEdit) editRef.current?.focus();
  }, [focusEdit]);

  const remove = async () => {
    setBusy(true);
    setError('');
    try {
      await onRemove();
    } catch (err) {
      setError(err?.friendlyMessage || 'That couldn’t be taken off. Please try again.');
      setBusy(false);
    }
  };

  const written = day || place || travellerNames.length || tick.notes;
  return (
    <div className='grid gap-4' data-one-shot-details=''>
      {written ? (
        <div className='grid gap-4 pt-1 text-center'>
          {day || place ? (
            <dl className={`relative grid gap-x-14 ${day && place ? 'grid-cols-2' : ''}`} data-one-shot-route=''>
              {day ? (
                <div className='grid content-start gap-0.5' data-one-shot-detail='when'>
                  <dt className={LABEL}>{verb}</dt>
                  <dd className='font-atlas text-2xl font-bold'>{day.big}</dd>
                  {day.small ? <dd className='text-sm text-atlas-muted'>{day.small}</dd> : null}
                </div>
              ) : null}
              {place ? (
                <div className='grid content-start gap-0.5' data-one-shot-detail='where'>
                  <dt className={LABEL}>
                    Where
                    {/* Between the two sides, in the middle of the route */}
                    {day ? <FaBinoculars aria-hidden='true' className='absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 text-xl text-atlas-gold' /> : null}
                  </dt>
                  <dd className='font-atlas text-2xl font-bold'>{place.code}</dd>
                  <dd className='text-sm text-atlas-muted [overflow-wrap:anywhere]'>{place.name}</dd>
                </div>
              ) : null}
            </dl>
          ) : null}
          {travellerNames.length ? (
            <p className='text-sm [overflow-wrap:anywhere]' data-one-shot-detail='who'>
              {`With ${joinNames(travellerNames)}`}
            </p>
          ) : null}
          {tick.notes ? (
            <p className='whitespace-pre-line italic [overflow-wrap:anywhere]' data-one-shot-detail='note'>
              {`“${tick.notes}”`}
            </p>
          ) : null}
        </div>
      ) : null}

      {/* The perforation, across the whole dialog, punched at both ends. Its punches are clipped by
          its own row, never by the dialog's body, which scrolls: there they'd stick out past its
          sides and give it a sideways scroll (22 Dec 2026, the user's report) */}
      <div aria-hidden='true' className='relative -mx-5 grid h-6 items-center overflow-hidden px-5' data-one-shot-perforation=''>
        <span className='border-t-2 border-dashed border-atlas-gold-muted/70' />
        <span className={`${PUNCH} -left-3`} />
        <span className={`${PUNCH} -right-3`} />
      </div>

      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4' data-one-shot-stub-line=''>
        <p className={LABEL}>{ONE_SHOTS_NAME}</p>
        <div aria-hidden='true' className='grid justify-items-end gap-1'>
          <span className='atlas-barcode h-8 w-16' />
          {number ? (
            <span className='text-[0.6rem] tracking-[0.2em] text-atlas-muted' data-one-shot-number=''>
              {number}
            </span>
          ) : null}
        </div>
      </div>

      {onEdit || onShare ? (
        <>
          <InlineAlert>{error}</InlineAlert>
          {/* One under another on a phone, side by side where there's room */}
          <div className={`grid gap-2 ${onEdit && onRemove && onShare ? 'sm:grid-cols-3' : 'sm:grid-cols-2'}`} data-one-shot-actions=''>
            {onEdit ? (
              <Button ref={editRef} onClick={onEdit}>
                <FaPen aria-hidden='true' className='self-center text-sm' />
                <span>Edit</span>
              </Button>
            ) : null}
            {onShare ? (
              <Button quiet onClick={onShare}>
                <FaShareAlt aria-hidden='true' className='self-center text-sm' />
                <span>Share</span>
              </Button>
            ) : null}
            {onEdit && onRemove ? (
              <Button quiet busy={busy} onClick={remove}>
                Take it off
              </Button>
            ) : null}
          </div>
        </>
      ) : null}
    </div>
  );
}

export default OneShotTickDetails;
