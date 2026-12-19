import React, { useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCheck, FaClipboardCheck, FaPen, FaTrashAlt } from 'react-icons/fa';
// Hooks
import useBucketList from '@/hooks/useBucketList';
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

const HEADING = 'font-travel text-lg uppercase leading-tight tracking-wide text-colour9';

/**
 * The map's bucket list (10 Dec 2026, the user's wish; docs/API.md "Bucket list"), a map panel:
 * how far it is and its next badge, the things still to do in the list's order, each ticked off
 * here by the map's editors (`canEdit`; BucketTickDialog, its own form: the story, when, the
 * trip, who, photos, where and a pin on the exact spot), then the things done, each opening its card
 * (BucketDoneDialog: its photos, "Share a picture", change it, take it off). Each has small round
 * buttons on its right for the editors (15 Dec 2026, the user's wish: "a tick and bin icons on
 * them to complete or delete. deleting should have a are you sure modal pop up over the top"): a
 * thing to do its tick and its bin, a thing done its bin, which asks first (ConfirmModal, in the
 * middle of the screen) and deletes it from the list (a done one's tick with it, its photos
 * staying on the map). The list itself is written and changed on its own page (`listHref`). `uploader` lets a tick upload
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
              <span className='grid justify-items-start phone:justify-items-center' data-bucket-edit-row=''>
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
            <section className='grid gap-2' aria-labelledby='bucket-todo'>
              <h3
                id='bucket-todo'
                ref={(el) => {
                  headings.current.todo = el;
                }}
                tabIndex={-1}
                className={`${HEADING} focus:outline-none`}
              >
                Still to do
              </h3>
              <ul className='grid gap-2'>
                {todo.map((item) => {
                  const place = bucketPlaceWords(item);
                  return (
                    <li
                      key={item.id}
                      className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-md border border-poster-brown/40 px-3 py-2'
                      data-bucket-item={item.id}
                      data-bucket-done='false'
                    >
                      <span className='grid gap-0.5'>
                        <span className='font-semibold [overflow-wrap:anywhere]'>{item.title}</span>
                        {place ? <span className='text-xs opacity-80'>{place}</span> : null}
                      </span>
                      {editable ? (
                        <span className='grid grid-flow-col items-center gap-2' data-bucket-actions=''>
                          <MapIconButton quiet small label={`Tick off ${item.title}`} onClick={() => setTicking(item)} data-bucket-tick={item.id}>
                            <FaCheck aria-hidden='true' />
                          </MapIconButton>
                          {bin(item)}
                        </span>
                      ) : null}
                    </li>
                  );
                })}
              </ul>
            </section>
          ) : null}

          {done.length ? (
            <section className='grid gap-2' aria-labelledby='bucket-done'>
              <h3
                id='bucket-done'
                ref={(el) => {
                  headings.current.done = el;
                }}
                tabIndex={-1}
                className={`${HEADING} focus:outline-none`}
              >
                Done
              </h3>
              <ul className='grid gap-2'>
                {done.map((item) => {
                  const photo = (item.moment?.photos || [])[0] || null;
                  const words = item.moment ? bucketDoneWords(item.moment) : '';
                  const body = (
                    <>
                      <span className='grid size-12 place-items-center overflow-hidden rounded-sm border-2 border-poster-cream bg-poster-red-strong text-poster-cream shadow-paper'>
                        {photo?.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : <FaCheck aria-hidden='true' />}
                      </span>
                      <span className='grid gap-0.5 text-left'>
                        <span className='font-semibold [overflow-wrap:anywhere]'>
                          <span className='sr-only'>Done: </span>
                          {item.title}
                        </span>
                        {words ? <span className='text-xs opacity-80'>{words}</span> : null}
                      </span>
                    </>
                  );
                  return (
                    // The bin inside the row's box, as on the things still to do. The row lights up
                    // as a whole under the pointer (17 Dec 2026, the user's report: only the part
                    // left of the bin did, leaving a dark gap under it): the open button fills the
                    // whole row, both columns, with room on its right for the bin, which sits over it
                    <li
                      key={item.id}
                      className={`grid grid-cols-[minmax(0,1fr)_auto] items-center rounded-md border border-poster-red/40 bg-poster-paper/40 ${item.moment ? 'hover:bg-poster-paper' : ''}`}
                      data-bucket-item={item.id}
                      data-bucket-done='true'
                    >
                      {item.moment ? (
                        <button
                          type='button'
                          onClick={() => setOpenId(item.id)}
                          className={`col-span-full row-start-1 grid w-full grid-cols-[auto_minmax(0,1fr)] items-center gap-3 rounded-md py-2 pl-3 ${editable ? 'pr-14' : 'pr-3'}`}
                          data-bucket-open={item.id}
                        >
                          {body}
                        </button>
                      ) : (
                        <span className={`col-span-full row-start-1 grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 py-2 pl-3 ${editable ? 'pr-14' : 'pr-3'}`}>
                          {body}
                        </span>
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
