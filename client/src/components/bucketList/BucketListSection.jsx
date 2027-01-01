import React, { forwardRef, useLayoutEffect, useRef, useState } from 'react';
// Hooks
import useBucketTickMap from '@/hooks/useBucketTickMap';
// Components
import InlineAlert from '@/components/common/InlineAlert';
import ConfirmModal from '@/components/modals/ConfirmModal';
import BucketEmptyTicket from './BucketEmptyTicket';
import BucketItemForm from './BucketItemForm';
import BucketRow from './BucketRow';
import BucketPageTick from './BucketPageTick';
// Utils
import { BUCKET_FILTERS, emptyFilterWords, filterCounts, itemsShown } from '@/utils/bucketList/bucketRows';
import { BUCKET_FILTER_OFF, BUCKET_FILTER_ON } from '@/utils/layout/tabStyles';

/**
 * The bucket list page's list (16 Dec 2026, the user's design): no card round it, straight on
 * the page's ground (the user's wish: "dont have the list items inside that container"), "Your
 * bucket list" in the ground's colours with "All", "To do" and "Completed" (each with its count,
 * data-bucket-filter) on its right (both centred, one under the other, on a phone), then a BucketRow per thing shown. For the map's owner
 * (`editable`), each row moves up and down (in "All" only, as the order is the whole list's),
 * changes in place (BucketItemForm, on the atlas card as the add form's) and is deleted after
 * asking (ConfirmModal, in the middle of the screen; a done one's tick goes too, its photos stay
 * on the map), the focus then on the heading. `list` is useBucketList's; `canEdit` whether the
 * caller writes the list (its words); `splitUk` the map's places. With nothing on it, an empty
 * ticket (BucketEmptyTicket), whose "Create" is `onAdd` (the page's, to its form). Since 20 Dec
 * 2026 (the user's wish: "i should be able to click the circle on the left to mark it as done. and
 * a modal will open like on the map page to add any images or info") the editors tick a thing off
 * here too: its ring opens the map's "Tick it off" dialog (BucketPageTick), with what it needs of
 * the map (`mapId`; useBucketTickMap) read in the background as the list shows, so it opens at
 * once. Once ticked, the row is done, said to screen readers, the focus on the list's heading.
 */
// The filters: the site's raised quiet button (btn-paper) on light mode's ivory (the user's wish:
// they stand out on it), cream pills on dark mode's navy (its navy copy's, 16 Dec 2026), the one
// chosen gold as the numbers card's "Add an experience", the same size (their classes in
// utils/layout/tabStyles.js, which the design lab's "Tabs" draws too; styles/bucketList.css)
const FILTER_OFF = BUCKET_FILTER_OFF;

const BucketListSection = forwardRef(function BucketListSection({ list, mapId = null, canEdit = false, editable = false, splitUk = false, onAdd = null, titleId, className = '' }, ref) {
  const [filter, setFilter] = useState('all');
  const [editingId, setEditingId] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState('');
  // Said to screen readers after a change, a move or a delete
  const [said, setSaid] = useState('');
  const headingRef = useRef(null);
  // The thing whose ring was pressed, being ticked off
  const [ticking, setTicking] = useState(null);
  const counts = filterCounts(list.items);
  // What the tick's dialog needs of the map, read while something's still to do
  const tickMap = useBucketTickMap(mapId, { enabled: Boolean(editable && mapId && counts.todo > 0) });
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

  // After "Move up" or "Move down", focus stays on the same arrow of the thing moved, in its new
  // place (2 Jan 2027, the browser test run's finding 18: it went back to the top of the page,
  // because the arrow was disabled while the move saved, and a focused button that is disabled
  // loses focus). Once at the top or bottom that arrow is disabled, so focus goes to its other
  // arrow, else to the row itself. Set by the press, done in the commit that shows the new order
  // (the order changes at once, before the save), before the browser can let go of focus
  const listRef = useRef(null);
  const moveFocusRef = useRef(null);
  useLayoutEffect(() => {
    const wanted = moveFocusRef.current;
    if (!wanted) return;
    moveFocusRef.current = null;
    const row = [...(listRef.current?.children ?? [])].find((li) => li.dataset.bucketRow === wanted.id);
    if (!row) return;
    const arrow = (way) => {
      const button = row.querySelector(`[data-bucket-move="${way}"]`);
      return button && !button.disabled ? button : null;
    };
    const [same, other] = wanted.step < 0 ? ['up', 'down'] : ['down', 'up'];
    const target = arrow(same) || arrow(other);
    if (target) target.focus();
    else {
      row.setAttribute('tabindex', '-1');
      row.focus();
    }
  });
  const move = (item, step) => {
    if (busyId === item.id) return;
    moveFocusRef.current = { id: item.id, step };
    run(item.id, () => list.move(item.id, step), `${item.title} moved ${step < 0 ? 'up' : 'down'}.`);
  };

  return (
    <section ref={ref} aria-labelledby={titleId} className={`bucket-section grid content-start gap-4 text-ground-ink ${className}`} data-bucket-section=''>
      <header className='grid items-center gap-x-4 gap-y-3 sm:grid-cols-[minmax(0,1fr)_auto]'>
        {/* In as a card's words are below lg (ground-inset); its filters keep the row's width. Both
            in the middle on a phone (20 Dec 2026, the user's wish), heading left and filters right from sm */}
        <h2 ref={headingRef} id={titleId} tabIndex={-1} className='ground-inset text-center text-3xl font-bold leading-tight text-ground-title focus:outline-none sm:text-left sm:text-4xl'>
          {canEdit ? 'Your bucket list' : 'The bucket list'}
        </h2>
        {list.items.length ? (
          <div role='group' aria-label='Show' className='grid grid-flow-col justify-center gap-2 sm:justify-end' data-bucket-filters=''>
            {BUCKET_FILTERS.map(({ id, label }) => (
              <button
                key={id}
                type='button'
                className={filter === id ? BUCKET_FILTER_ON : FILTER_OFF}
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
        <ol ref={listRef} className='grid gap-3' data-bucket-list={filter}>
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
                    onMove={(by) => move(item, by)}
                    onEdit={() => setEditingId(item.id)}
                    onDelete={() => setDeleting(item)}
                    onTick={editable && mapId ? () => setTicking(item) : null}
                  />
                )}
              </li>
            );
          })}
        </ol>
      ) : list.items.length ? (
        <p data-bucket-empty={filter}>{emptyFilterWords(filter)}</p>
      ) : (
        <BucketEmptyTicket onAdd={canEdit ? onAdd : null} />
      )}
      {ticking ? (
        <BucketPageTick
          key={ticking.id}
          item={ticking}
          mapId={mapId}
          mapData={tickMap}
          onTick={list.tick}
          onTicked={() => {
            setSaid(`${ticking.title} ticked off.`);
            setTicking(null);
            headingRef.current?.focus();
          }}
          onClose={() => setTicking(null)}
        />
      ) : null}
      {deleting ? (
        <ConfirmModal
          portal
          danger
          header='Delete this from the list?'
          message={
            deleting.done
              ? `${deleting.title} will be deleted from your bucket list, and its tick with it. Its photos stay on the map. It can’t be brought back.`
              : `${deleting.title} will be deleted from your bucket list. It can’t be brought back.`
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
