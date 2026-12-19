import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaPen, FaShareAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import OneShotOwnPhotos from './OneShotOwnPhotos';
// Utils
import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';
import { ONE_SHOT_WHO_LEGENDS } from '@/utils/oneShots/oneShotWords';

const LABEL = 'text-sm font-medium';

/**
 * A tick of Life's One Shots written out, in its dialog (18 Dec 2026, the user's wish: "if they
 * have already marked it as seen and added dates on and locations. we can hide all the inputs.
 * print the info and have a edit button"): when and where side by side, as the form has them,
 * who else was there (`travellerNames`, never the map's own people) and its note, each only when
 * it has one, then its own photos (OneShotOwnPhotos: `photos`, the one `shown` at the top,
 * `onShow`; with none, `onEdit` offers to add some). `onEdit` (the owner and editors) adds "Edit",
 * which swaps the form in, and "Take it off" (`onRemove`, which says what went wrong by throwing). `focusEdit` puts the focus on "Edit"
 * as it shows, coming back from the form. `onShare` (the map's editors, never a share link) adds
 * "Share", a picture of this one (19 Dec 2026, the user's wish: it was the panel's, of them all).
 */
function OneShotTickDetails({ list, tick, travellerNames = [], photos = [], shown = 0, onShow, onEdit = null, onRemove = null, onShare = null, focusEdit = false }) {
  const editRef = useRef(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const when = tick.seenOn ? formatMomentDate({ happenedOn: tick.seenOn, datePrecision: tick.datePrecision }) : '';
  const where = tick.countryCode ? countryName(tick.countryCode) : '';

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

  const rows = [
    when ? { key: 'when', label: 'When', value: when } : null,
    where ? { key: 'where', label: 'Where', value: where } : null,
    travellerNames.length ? { key: 'who', label: ONE_SHOT_WHO_LEGENDS[list], value: travellerNames.join(', '), wide: true } : null,
    tick.notes ? { key: 'note', label: 'A note', value: tick.notes, wide: true } : null,
  ].filter(Boolean);

  return (
    <div className='grid gap-4' data-one-shot-details=''>
      {rows.length ? (
        <dl className='grid grid-cols-2 gap-x-3 gap-y-4'>
          {rows.map((row) => (
            <div key={row.key} className={`grid content-start gap-1 ${row.wide ? 'col-span-2' : ''}`} data-one-shot-detail={row.key}>
              <dt className={LABEL}>{row.label}</dt>
              <dd className='whitespace-pre-line [overflow-wrap:anywhere]'>{row.value}</dd>
            </div>
          ))}
        </dl>
      ) : null}
      <OneShotOwnPhotos photos={photos} shown={shown} onShow={onShow} onAdd={onEdit} />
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
