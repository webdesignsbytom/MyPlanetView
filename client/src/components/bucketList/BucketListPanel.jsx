import React, { useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCalendarCheck, FaCheck, FaClipboardCheck, FaHourglassHalf, FaMapMarkerAlt, FaPen, FaTrashAlt } from 'react-icons/fa';
// Hooks
import useBucketList from '@/hooks/useBucketList';
// Styles: the slim ticket's (the stub, its perforation and notches)
import '@/styles/stubTicket.css';
// Components
import MapPanel from '@/components/map/MapPanel';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import MapIconButton from '@/components/map/MapIconButton';
import InlineAlert from '@/components/common/InlineAlert';
import ConfirmModal from '@/components/modals/ConfirmModal';
import BucketProgress from './BucketProgress';
import BucketTickDialog from './BucketTickDialog';
import BucketDoneDialog from './BucketDoneDialog';
// Utils
import { mapActionClass } from '@/utils/map/mapActionClass';
import { bucketDoneWords, bucketPlaceWords } from '@/utils/bucketList/bucketWords';

// Each thing a slim ticket (21 Dec 2026, the user's wish: the rows "need some better styling. The
// dont quite match our theme"), as the trip page's "Seen on this trip" and a challenge's
// leaderboard: the stub on the left, behind a dashed perforation punched at both ends
const TICKET = 'stub-ticket stub-ticket-slim relative grid overflow-hidden';
const NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';
const WORDS = 'grid min-w-0 content-center gap-1 py-3 pl-4 text-left';

/**
 * A part's heading, as the trip page's "Seen on this trip": its icon in a gold ring, its name in
 * gold capitals with how many (for the eye: the list says it), then a gold rule. Focused when a
 * thing in it is deleted (`headingRef`).
 */
function PartHeading({ id, headingRef, icon, count, children }) {
  return (
    <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
      <h3
        id={id}
        ref={headingRef}
        tabIndex={-1}
        className='grid grid-flow-col items-center justify-start gap-2.5 text-sm font-bold uppercase tracking-xl text-atlas-gold focus:outline-none'
        data-bucket-part-heading=''
      >
        <span aria-hidden='true' className='grid size-8 place-items-center rounded-full border border-atlas-gold'>
          {icon}
        </span>
        {children}
        <span aria-hidden='true' className='font-normal'>
          · {count}
        </span>
      </h3>
      <span aria-hidden='true' className='atlas-rule h-px' />
    </div>
  );
}

/**
 * A thing's stub: still to do, an empty dashed ring; done, its first photo reaching the ticket's
 * dashed line with no frame and a seal with a tick on it, else a tilted gold rubber stamp
 * with a tick. For the eye: the row's words say whether it's done.
 */
function Stub({ done = false, photo = null }) {
  const picture = done && photo?.thumbUrl;
  return (
    <span
      aria-hidden='true'
      className={`stub-ticket-stub relative grid border-r-2 border-dashed ${picture ? 'py-1 pl-1' : 'place-items-center py-3'}`}
      data-bucket-stub={done ? 'done' : 'todo'}
    >
      {picture ? (
        <span className='relative block min-h-16 overflow-hidden rounded-l-[7px] bg-atlas-deep' data-bucket-done-photo=''>
          <img src={photo.thumbUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
          {/* At its foot on the left, clear of the perforation's punched notches */}
          <span className='atlas-seal absolute bottom-1 left-1 grid size-5 place-items-center text-[0.6rem]'>
            <FaCheck />
          </span>
        </span>
      ) : done ? (
        <span className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold' data-bucket-stub-mark='done'>
          <FaCheck />
        </span>
      ) : (
        <span className='size-9 rounded-full border-2 border-dashed border-atlas-gold-muted' data-bucket-stub-mark='todo' />
      )}
      <span className={`${NOTCH} -top-2.5`} />
      <span className={`${NOTCH} -bottom-2.5`} />
    </span>
  );
}

/** A thing's name, and under it where it is or when and where it was done, after a gold icon. */
function ThingWords({ title, line, icon, done = false }) {
  return (
    <>
      <span className='font-semibold leading-snug [overflow-wrap:anywhere]'>
        {done ? <span className='sr-only'>Done: </span> : null}
        {title}
      </span>
      {line ? (
        <span className='grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-1.5 text-sm'>
          <span aria-hidden='true' className='translate-y-0.5 text-xs text-atlas-gold'>
            {icon}
          </span>
          <span className='opacity-85'>{line}</span>
        </span>
      ) : null}
    </>
  );
}

/**
 * The map's bucket list (10 Dec 2026, the user's wish; docs/API.md "Bucket list"), a map panel:
 * how far it is and its next badge, the things still to do in the list's order, each ticked off
 * here by the map's owner alone (`canEdit`; 1 Jan 2027, the user's decision; BucketTickDialog, its own form: the story, when, the
 * trip, who, photos, where and a pin on the exact spot), then the things done, each opening its card
 * (BucketDoneDialog: its photos, "Share a picture", change it, take it off). Each has small round
 * buttons on its right for the owner (15 Dec 2026, the user's wish: "a tick and bin icons on
 * them to complete or delete. deleting should have a are you sure modal pop up over the top"): a
 * thing to do its tick and its bin, a thing done its bin, which asks first (ConfirmModal, in the
 * middle of the screen) and deletes it from the list (a done one's tick with it, its photos
 * staying on the map). Each thing is a slim ticket (21 Dec 2026, the user's wish: the rows didn't
 * match the theme): its stub (an empty ring, or a thing done's photo or tick stamp) behind a
 * punched perforation, its name and where or when, then its buttons; each part headed as the trip
 * page's "Seen on this trip". The list itself is written and changed on its own page (`listHref`). `uploader` lets a tick upload
 * its photos; `visitStatusOf(code)` and `onMarkVisit(status, code)` offer to mark a country with
 * no status. `onTicked(answer, mark)` hears a tick saved (`{ moment, item, progress }`, and the
 * country to mark, `{ status, code }` or null: the map page celebrates first, then marks it);
 * `onChanged()` a tick changed or taken off; `onShare(item, progress)` makes its picture (the
 * map's own people, never a share link).
 */
function BucketListPanel({
  mapId,
  canEdit = false,
  locked = false,
  travellers = [],
  trips = null,
  photoSource,
  uploader = null,
  listHref,
  visitStatusOf,
  onTicked,
  onChanged,
  onShare = null,
  onClose,
}) {
  const list = useBucketList(mapId);
  const [ticking, setTicking] = useState(null);
  const [openId, setOpenId] = useState(null);
  // The thing whose bin was pressed, asked about; and what a delete that failed said
  const [deleting, setDeleting] = useState(null);
  const [deleteError, setDeleteError] = useState('');
  // Where focus goes once a thing is deleted (its bin goes with it): its part's heading
  const headings = useRef({});
  // A country to mark visited, chosen in the tick's form: marked once the tick is celebrated
  const markRef = useRef(null);
  const todo = list.items.filter((item) => !item.done);
  const done = list.items.filter((item) => item.done);
  const open = openId ? list.items.find((item) => item.id === openId && item.moment) || null : null;
  const form = { mapId, trips, travellers, photoSource, uploader };
  const editable = canEdit && !locked;

  const remove = async (item) => {
    setDeleteError('');
    try {
      await list.remove(item.id);
      onChanged?.();
      // Its part's heading, or the other's when it was the last there
      const heading = headings.current[item.done ? 'done' : 'todo'] || headings.current[item.done ? 'todo' : 'done'];
      heading?.focus();
    } catch (err) {
      setDeleteError(err?.friendlyMessage || `${item.title} couldn’t be deleted. Please try again.`);
    }
  };
  const bin = (item) => (
    <MapIconButton danger small label={`Delete ${item.title}`} onClick={() => setDeleting(item)} data-bucket-delete={item.id}>
      <FaTrashAlt aria-hidden='true' />
    </MapIconButton>
  );

  return (
    <MapPanel title='Bucket list' onClose={onClose} fill={!list.items.length}>
      {list.loading ? (
        <PanelEmptyState busy icon={<FaClipboardCheck />} title='Opening the bucket list…' />
      ) : !list.items.length ? (
        <PanelEmptyState
          icon={<FaClipboardCheck />}
          title={canEdit ? 'Write your bucket list' : 'No bucket list yet'}
          text={
            canEdit
              ? 'The things you want to do in your lifetime, big or small: swim with dolphins, climb a mountain, see the northern lights. Then tick each one off here as you do it.'
              : 'Nothing’s on this map’s bucket list yet.'
          }
        >
          {canEdit && listHref ? (
            <Link to={listHref} className={mapActionClass()} data-bucket-write=''>
              <FaPen aria-hidden='true' className='self-center' />
              <span>Write the list</span>
            </Link>
          ) : null}
        </PanelEmptyState>
      ) : (
        <div className='grid gap-5' data-bucket-panel=''>
          <div className='grid gap-3'>
            <BucketProgress progress={list.progress} />
            {listHref ? (
              <span className='grid justify-items-center' data-bucket-edit-row=''>
                <Link to={listHref} className={mapActionClass({ quiet: true })} data-bucket-edit-link=''>
                  <FaPen aria-hidden='true' className='self-center' />
                  <span>{canEdit ? 'Add or edit bucket list' : 'See the whole list'}</span>
                </Link>
              </span>
            ) : null}
            {canEdit && locked ? <VerifyFirstNote action='tick things off the bucket list' /> : null}
          </div>
          <InlineAlert>{list.error}</InlineAlert>
          <InlineAlert>{deleteError}</InlineAlert>

          {todo.length ? (
            <section className='grid gap-3' aria-labelledby='bucket-todo'>
              <PartHeading
                id='bucket-todo'
                headingRef={(el) => {
                  headings.current.todo = el;
                }}
                icon={<FaHourglassHalf />}
                count={todo.length}
              >
                Still to do
              </PartHeading>
              <ul className='grid gap-3'>
                {todo.map((item) => (
                  <li
                    key={item.id}
                    className={`${TICKET} grid-cols-[4.5rem_minmax(0,1fr)_auto]`}
                    data-bucket-item={item.id}
                    data-bucket-done='false'
                  >
                    <Stub />
                    <span className={`${WORDS} ${editable ? 'pr-2' : 'pr-4'}`}>
                      <ThingWords title={item.title} line={bucketPlaceWords(item)} icon={<FaMapMarkerAlt />} />
                    </span>
                    {editable ? (
                      <span className='grid grid-flow-col items-center gap-2 pr-3' data-bucket-actions=''>
                        <MapIconButton quiet small label={`Tick off ${item.title}`} onClick={() => setTicking(item)} data-bucket-tick={item.id}>
                          <FaCheck aria-hidden='true' />
                        </MapIconButton>
                        {bin(item)}
                      </span>
                    ) : null}
                  </li>
                ))}
              </ul>
            </section>
          ) : null}

          {done.length ? (
            <section className='grid gap-3' aria-labelledby='bucket-done'>
              <PartHeading
                id='bucket-done'
                headingRef={(el) => {
                  headings.current.done = el;
                }}
                icon={<FaCheck />}
                count={done.length}
              >
                Done
              </PartHeading>
              <ul className='grid gap-3'>
                {done.map((item) => {
                  const photo = (item.moment?.photos || [])[0] || null;
                  const body = (
                    <>
                      <Stub done photo={photo} />
                      <span className={WORDS}>
                        <ThingWords title={item.title} line={item.moment ? bucketDoneWords(item.moment) : ''} icon={<FaCalendarCheck />} done />
                      </span>
                    </>
                  );
                  const fill = `col-span-full row-start-1 grid w-full grid-cols-[4.5rem_minmax(0,1fr)] ${editable ? 'pr-14' : 'pr-3'}`;
                  return (
                    // The bin inside the ticket, as on the things still to do. The ticket lights up
                    // as a whole under the pointer (17 Dec 2026, the user's report: only the part
                    // left of the bin did, leaving a dark gap under it): the open button fills the
                    // whole ticket, with room on its right for the bin, which sits over it, and
                    // the ticket a shade lighter while it's pointed at (`stub-ticket-link`)
                    <li
                      key={item.id}
                      className={`${TICKET} grid-cols-[minmax(0,1fr)_auto] items-center ${item.moment ? 'stub-ticket-link' : ''}`}
                      data-bucket-item={item.id}
                      data-bucket-done='true'
                    >
                      {item.moment ? (
                        <button
                          type='button'
                          onClick={() => setOpenId(item.id)}
                          className={`${fill} self-stretch rounded-[11px] focus-visible:outline-offset-[-3px]`}
                          data-bucket-open={item.id}
                          data-ticket-open=''
                        >
                          {body}
                        </button>
                      ) : (
                        <span className={`${fill} self-stretch`}>{body}</span>
                      )}
                      {editable ? <span className='col-start-2 row-start-1 mr-3 grid'>{bin(item)}</span> : null}
                    </li>
                  );
                })}
              </ul>
            </section>
          ) : null}
        </div>
      )}

      {ticking ? (
        <BucketTickDialog
          key={ticking.id}
          item={ticking}
          travellers={travellers}
          trips={trips}
          photoSource={photoSource}
          uploader={uploader}
          visitStatusOf={visitStatusOf}
          onMarkVisit={(status, code) => {
            markRef.current = { status, code };
          }}
          onTick={list.tick}
          onTicked={(answer) => {
            setTicking(null);
            const mark = markRef.current;
            markRef.current = null;
            onTicked?.(answer, mark);
          }}
          onClose={() => {
            markRef.current = null;
            setTicking(null);
          }}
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
      {open ? (
        <BucketDoneDialog
          key={open.id}
          item={open}
          travellers={travellers}
          canEdit={canEdit}
          locked={locked}
          form={form}
          onShare={onShare ? (item) => onShare(item, list.progress) : null}
          onChanged={async () => {
            await list.reload();
            onChanged?.();
          }}
          onUntick={async (itemId) => {
            await list.untick(itemId);
            setOpenId(null);
            onChanged?.();
          }}
          onClose={() => setOpenId(null)}
        />
      ) : null}
    </MapPanel>
  );
}

export default BucketListPanel;
