import React, { useId, useLayoutEffect, useRef, useState } from 'react';
// Icons
import { FaHistory, FaPlus } from 'react-icons/fa';
import { IoClose } from 'react-icons/io5';
// Components
import MomentCard from './MomentCard';
import MomentForm from './MomentForm';
import Button from '@/components/common/Button';
import ListLoading from '@/components/common/ListLoading';
import PlaneArrow from '@/components/common/PlaneArrow';
import MapActionButton from '@/components/map/MapActionButton';
import MapIconButton from '@/components/map/MapIconButton';

/**
 * Moments in date order, a page at a time (`list` is a useMomentPage), with "Add a
 * moment", Edit and Delete for editors (`canEdit`); a bucket list tick's only with `canEditTicks`
 * too, as the list is the map owner's alone (1 Jan 2027, the user's decision). The add and edit forms open in place;
 * `form` is what MomentForm needs besides the moment (the map, a fixed country or trip,
 * the trips and travellers to choose from, the photos on offer, the offers to mark the
 * country and add a baby). `onChanged` runs after every save or delete (the map's marks
 * count them). `inPanel`: a map panel's buttons. `header` (a country's ticket: its
 * "Moments" heading): drawn first, with "Add a moment" level with it and the empty line on
 * its right on large screens (18 Nov 2026, the user's wish); below that, at the top of the list.
 * A new moment's form always opens at the top of the list, above the moments (15 Dec 2026).
 * `collapsed` (with a header whose button folds the section; 23 Nov 2026, the user's wish):
 * only the header shows. Everything else stays mounted, hidden, so a form half filled in
 * keeps its words; `bodyId` names what's hidden, for the button's `aria-controls`.
 * In a map panel with a header (a country's ticket), "Add a moment" is a round blue button with a
 * plus, beside the heading on every screen (15 Dec 2026, the user's wish). Pressed, it turns
 * into a red cross that closes the new moment's form, so one opened by mistake closes where it
 * was opened, without scrolling down to its Cancel (the same day, the user's wish); one button,
 * so focus stays on it.
 * `groupMoments(moments)` (a trip's page, 23 Nov 2026: day by day) returns
 * `[{ key, title, where, moments }]`, each drawn under its own heading, a level above the
 * moments' (`headingLevel`), or null for one plain list.
 * `plainPhotos` (a country's ticket; 16 Dec 2026, the user's wish): the moments' photos with no
 * cream frame (MomentCard).
 */
function MomentList({
  list,
  form,
  canEdit = false,
  canEditTicks = false,
  headingLevel = 4,
  travellers = [],
  trips = null,
  showCountry = false,
  onOpenPhoto,
  onChanged,
  emptyText = 'No moments yet.',
  inPanel = false,
  header = null,
  collapsed = false,
  bodyId,
  groupMoments = null,
  plainPhotos = false,
}) {
  const [adding, setAdding] = useState(false);
  const addingId = useId();
  // The round button's box, and where it was on the screen when pressed: opening the form can
  // move it (on a phone the ticket's stub steps aside and the words above re-wrap), so the
  // ticket's content is scrolled back by the difference and the cross stands where the plus was
  // (15 Dec 2026, the user's wish)
  const roundRef = useRef(null);
  const pressedAt = useRef(null);
  useLayoutEffect(() => {
    const box = roundRef.current;
    const before = pressedAt.current;
    pressedAt.current = null;
    if (!box || before == null) return;
    const moved = box.getBoundingClientRect().top - before;
    const scroller = box.closest('[data-ticket-scroll]');
    if (scroller && Math.abs(moved) >= 0.5) scroller.scrollTop += moved;
  }, [adding]);
  const [editingId, setEditingId] = useState(null);
  const [savedId, setSavedId] = useState(null);
  const Action = inPanel ? MapActionButton : Button;
  const { moments, loading, error, nextCursor } = list;
  // With a header, from lg (not on phones): two columns, the header and the empty line on
  // the left, the button on the right in the first row; everything else across both
  const beside = Boolean(header) && canEdit;
  // The round plus, beside the heading at every size
  const round = beside && inPanel;
  const across = round ? 'col-span-2' : beside ? 'lg:nophone:col-span-2' : '';
  const empty =
    !moments.length && !loading && !error ? (
      <p className='text-sm opacity-80' hidden={collapsed}>
        {emptyText}
      </p>
    ) : null;

  const saved = (moment) => {
    list.saved(moment);
    setAdding(false);
    setEditingId(null);
    setSavedId(moment.id);
    onChanged?.();
  };
  const deleted = (momentId) => {
    list.removed(momentId);
    onChanged?.();
  };

  const groups = moments.length && groupMoments ? groupMoments(moments) : null;
  const GroupHeading = `h${Math.max(2, headingLevel - 1)}`;
  const renderMoment = (moment) =>
    editingId === moment.id ? (
      <li key={moment.id}>
        <section aria-label={`Edit ${moment.title}`} className='paper-aged grid border-2 border-dashed border-poster-brown/60 p-3'>
          <MomentForm {...form} moment={moment} onSaved={saved} onCancel={() => setEditingId(null)} />
        </section>
      </li>
    ) : (
      <MomentCard
        key={moment.id}
        moment={moment}
        headingLevel={headingLevel}
        travellers={travellers}
        trips={trips}
        showCountry={showCountry}
        canEdit={canEdit && (canEditTicks || !moment.bucketItemId)}
        focusTitle={savedId === moment.id}
        onEdit={() => {
          setAdding(false);
          setEditingId(moment.id);
        }}
        onDeleted={deleted}
        onOpenPhoto={onOpenPhoto}
        plainPhotos={plainPhotos}
      />
    );

  return (
    <div
      className={`grid gap-3 ${round ? 'grid-cols-[minmax(0,1fr)_auto] gap-x-4' : beside ? 'lg:nophone:grid-cols-[minmax(0,1fr)_auto] lg:nophone:gap-x-4' : ''}`}
    >
      {header ? (
        <div className={`grid gap-2 ${round ? 'col-start-1 row-start-1' : beside ? 'lg:nophone:col-start-1 lg:nophone:row-start-1' : ''}`}>
          {header}
          {empty}
        </div>
      ) : null}
      {/* `contents`: its children are this grid's own items, as without it; `hidden` beats it */}
      <div id={bodyId} className='contents' hidden={collapsed} data-moments-body=''>
        {error ? (
          <p role='alert' className={`text-sm text-status-critical ${across}`}>
            {error}
          </p>
        ) : null}

        {/* Adding one: its button and its form at the top of the list, never under a long one
            (15 Dec 2026, the user's wish: "it opens the create container at the bottom of the
            list of moments so i have to scroll all the way down") */}
        {/* The round plus, or while the form is open the red cross that closes it */}
        {canEdit && round ? (
          <div ref={roundRef} className='col-start-2 row-start-1 grid self-start'>
            <MapIconButton
              quiet={!adding}
              danger={adding}
              label={adding ? 'Cancel the new moment' : 'Add a moment'}
              expanded={adding}
              controls={adding ? addingId : undefined}
              onClick={() => {
                pressedAt.current = roundRef.current?.getBoundingClientRect().top ?? null;
                setEditingId(null);
                setAdding((on) => !on);
              }}
              data-add-moment={adding ? 'cancel' : ''}
            >
              {adding ? <IoClose aria-hidden='true' /> : <FaPlus aria-hidden='true' />}
            </MapIconButton>
          </div>
        ) : null}
        {canEdit ? (
          adding ? (
            <section id={addingId} aria-label='Add a moment' className={`paper-aged grid border-2 border-dashed border-poster-brown/60 p-3 ${across}`} data-moment-adding=''>
              <MomentForm {...form} onSaved={saved} onCancel={() => setAdding(false)} />
            </section>
          ) : round ? null : (
            <div
              className={`grid ${inPanel ? 'justify-items-start phone:justify-items-stretch' : 'justify-items-start'} ${
                beside ? 'lg:nophone:col-start-2 lg:nophone:row-start-1 lg:nophone:self-center' : ''
              }`}
            >
              <Action
                onClick={() => {
                  setEditingId(null);
                  setAdding(true);
                }}
              >
                Add a moment
              </Action>
            </div>
          )
        ) : null}

        {groups ? (
          <ol className={`grid gap-4 ${across}`} data-moment-days=''>
            {groups.map((group) => (
              <li key={group.key} className='grid gap-2' data-moment-day={group.key}>
                <div className='grid gap-0.5 border-b-2 border-dashed border-poster-brown/40 pb-1'>
                  <GroupHeading className='font-travel text-lg leading-tight text-poster-red-deep'>{group.title}</GroupHeading>
                  {group.where ? (
                    <p className='text-sm opacity-80'>
                      {/* A day of travel: its places with the plane arrow between them, "to" in words */}
                      {group.where.map((place, i) => (
                        <React.Fragment key={place}>
                          {i ? (
                            <>
                              {' '}
                              <PlaneArrow className='inline align-middle' />
                              <span className='sr-only'>to</span>{' '}
                            </>
                          ) : null}
                          {place}
                        </React.Fragment>
                      ))}
                    </p>
                  ) : null}
                </div>
                <ul className='grid gap-2'>{group.moments.map(renderMoment)}</ul>
              </li>
            ))}
          </ol>
        ) : moments.length ? (
          <ul className={`grid gap-2 ${across}`}>{moments.map(renderMoment)}</ul>
        ) : header ? null : (
          empty
        )}
        {/* The moments' own loading stamp, the timeline's icon in its turning ring (19 Dec 2026,
            the user's wish: never a plain spinner) */}
        {loading ? <ListLoading icon={<FaHistory />} words='Loading moments…' className={across} data-list-loading='moments' /> : null}
        {nextCursor && !loading ? (
          <button type='button' onClick={list.loadMore} className={`justify-self-start text-sm font-medium underline underline-offset-2 ${across}`}>
            Show more moments
          </button>
        ) : null}
      </div>
    </div>
  );
}

export default MomentList;
