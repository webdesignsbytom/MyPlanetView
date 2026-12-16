import React, { forwardRef, useRef, useState } from 'react';
// Components
import InlineAlert from '@/components/common/InlineAlert';
import ConfirmModal from '@/components/modals/ConfirmModal';
import BucketItemForm from './BucketItemForm';
import BucketRow from './BucketRow';
// Utils
import { BUCKET_FILTERS, emptyFilterWords, filterCounts, itemsShown } from '@/utils/bucketList/bucketRows';

/**
 * The bucket list page's list (16 Dec 2026, the user's design): no card round it, straight on
 * the page's cream (the user's wish: "dont have the list items inside that container"), "Your
 * bucket list" in navy with "All", "To do" and "Completed" (each with its count,
 * data-bucket-filter: the site's raised quiet buttons, the chosen one gold) on its right, then a BucketRow per thing shown. For the map's editors
 * (`editable`), each row moves up and down (in "All" only, as the order is the whole list's),
 * changes in place (BucketItemForm, on the atlas card as the add form's) and is deleted after
 * asking (ConfirmModal, in the middle of the screen; a done one's tick goes too, its photos stay
 * on the map), the focus then on the heading. `list` is useBucketList's; `canEdit` whether the
 * caller writes the list (its words); `splitUk` the map's places.
 */
// The filters: the site's raised quiet button (btn-paper), so they stand out on the ivory (the
// user's wish), the one chosen gold as the numbers card's "Add an experience", the same size
const FILTER_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.95rem] [--btn-pad-y:0.3rem] [--btn-size:1rem]';
const PILL = 'grid place-items-center rounded-full border px-[0.95rem] py-[0.3rem] text-[0.9rem] font-bold leading-5 tracking-[0.01em] shadow-[0_2px_5px_var(--atlas-shadow)]';
const FILTER_ON = `${PILL} border-atlas-gold bg-linear-to-b from-atlas-gold-bright to-atlas-gold text-atlas-deep`;

// Each look's heading and filters (the page's `look`): on the cream page a navy heading and the
// raised navy buttons; on the navy page (the colours flipped, 16 Dec 2026, the user's wish) a
// gold-cream heading and cream pills, so they stand out on the navy as the navy ones on the cream
const SECTION_LOOKS = {
  paper: { words: 'text-atlas-deep', heading: '', off: `btn-paper ${FILTER_SIZE}` },
  navy: {
    words: 'text-atlas-cream',
    heading: 'text-atlas-title',
    off: `${PILL} border-atlas-gold-muted bg-linear-to-b from-atlas-paper to-(--bucket-paper-shade) text-atlas-deep hover:border-atlas-gold`,
  },
};

const BucketListSection = forwardRef(function BucketListSection(
  { list, canEdit = false, editable = false, splitUk = false, titleId, className = '', look = 'paper' },
  ref,
) {
  const { words, heading, off: FILTER_OFF } = SECTION_LOOKS[look] || SECTION_LOOKS.paper;
  const [filter, setFilter] = useState('all');
  const [editingId, setEditingId] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState('');
  // Said to screen readers after a change, a move or a delete
  const [said, setSaid] = useState('');
  const headingRef = useRef(null);
  const counts = filterCounts(list.items);
  const shown = itemsShown(list.items, filter);
  const whole = filter === 'all';

  const run = async (itemId, work, words) => {
    setBusyId(itemId);
    setError('');
    try {
      await work();
      if (words) setSaid(words);
      return true;
    } catch (err) {
      setError(err?.friendlyMessage || 'That didn’t work. Please try again.');
      return false;
    } finally {
      setBusyId(null);
    }
  };

  const remove = async (item) => {
    if (await run(item.id, () => list.remove(item.id), `${item.title} deleted.`)) headingRef.current?.focus();
  };

  return (
    <section ref={ref} aria-labelledby={titleId} className={`bucket-section grid content-start gap-4 ${words} ${className}`} data-bucket-section=''>
      <header className='grid items-center gap-x-4 gap-y-3 sm:grid-cols-[minmax(0,1fr)_auto]'>
        <h2 ref={headingRef} id={titleId} tabIndex={-1} className={`text-3xl font-bold leading-tight focus:outline-none sm:text-4xl ${heading}`}>
          {canEdit ? 'Your bucket list' : 'The bucket list'}
        </h2>
        {list.items.length ? (
          <div role='group' aria-label='Show' className='grid grid-flow-col justify-start gap-2 sm:justify-end'>
            {BUCKET_FILTERS.map(({ id, label }) => (
              <button
                key={id}
                type='button'
                className={filter === id ? FILTER_ON : FILTER_OFF}
                aria-pressed={filter === id}
                onClick={() => setFilter(id)}
                data-bucket-filter={id}
              >
                {label} ({counts[id]})
              </button>
            ))}
          </div>
        ) : null}
      </header>
      <InlineAlert>{error}</InlineAlert>
      <p className='sr-only' role='status'>
        {said}
      </p>
      {shown.length ? (
        <ol className='grid gap-1.5' data-bucket-list={filter}>
          {shown.map((item) => {
            const at = list.items.indexOf(item);
            const editing = editingId === item.id;
            return (
              <li
                key={item.id}
                className={editing ? 'atlas-card px-6 py-6 text-atlas-cream sm:px-8' : 'bucket-row'}
                data-bucket-row={item.id}
                data-bucket-done={item.done ? 'true' : 'false'}
              >
                {editing ? (
                  <BucketItemForm
                    item={item}
                    splitUk={splitUk}
                    onSave={async (body) => {
                      await list.update(item.id, body);
                      setEditingId(null);
                      setSaid(`${body.title} saved.`);
                    }}
                    onCancel={() => setEditingId(null)}
                  />
                ) : (
                  <BucketRow
                    item={item}
                    editable={editable}
                    canMove={whole}
                    first={at === 0}
                    last={at === list.items.length - 1}
                    busy={busyId === item.id}
                    onMove={(by) => run(item.id, () => list.move(item.id, by), `${item.title} moved ${by < 0 ? 'up' : 'down'}.`)}
                    onEdit={() => setEditingId(item.id)}
                    onDelete={() => setDeleting(item)}
                  />
                )}
              </li>
            );
          })}
        </ol>
      ) : (
        <p data-bucket-empty={filter}>
          {list.items.length ? emptyFilterWords(filter) : canEdit ? 'Nothing on it yet: add the first thing above.' : 'Nothing on it yet.'}
        </p>
      )}
      {deleting ? (
        <ConfirmModal
          portal
          danger
          header='Delete this from the list?'
          message={
            deleting.done
              ? `“${deleting.title}” will be deleted from your bucket list, and its tick with it. Its photos stay on the map. It can’t be brought back.`
              : `“${deleting.title}” will be deleted from your bucket list. It can’t be brought back.`
          }
          confirmLabel='Delete'
          onConfirm={() => remove(deleting)}
          onClose={() => setDeleting(null)}
        />
      ) : null}
    </section>
  );
});

export default BucketListSection;
