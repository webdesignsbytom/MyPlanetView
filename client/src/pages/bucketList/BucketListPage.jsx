import React, { useId, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
// Icons
import { FaArrowDown, FaArrowUp, FaCheck } from 'react-icons/fa';
// Constants
import { BUCKET_LIST_PAGE_URL, MAP_BUCKET_LIST_PAGE_URL, MAP_PAGE_URL, WELCOME_PAGE_URL, mapPath } from '@/utils/constants/routes';
// Hooks
import useBucketList from '@/hooks/useBucketList';
import useDefaultMap from '@/hooks/useDefaultMap';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import BucketItemForm from '@/components/bucketList/BucketItemForm';
import BucketProgress from '@/components/bucketList/BucketProgress';
// Utils
import { BUCKET_ITEMS_MAX } from '@/utils/bucketList/bucketRules';
import { bucketDoneWords, bucketPlaceWords } from '@/utils/bucketList/bucketWords';

const LINK = 'font-medium underline underline-offset-2';

/**
 * A map's bucket list, written and changed off the map (10 Dec 2026, the user's wish: "we need
 * a page not on the map for editing and creating it. then on the map you can fill in when you
 * complete something"): /maps/:mapId/bucket-list, and your own map's at /bucket-list (found as
 * /map finds it). The map's editors add things (what, where or anywhere, a landmark, a note),
 * change them, move them up and down and delete them (asked first); everyone on the map reads
 * it, with how far it is and what's done. Ticking off is on the map (its "Bucket list" stamp).
 */
function BucketListPage() {
  const { mapId: routeMapId } = useParams();
  const ownMap = !routeMapId;
  const defaultMap = useDefaultMap(ownMap);
  const mapId = routeMapId || defaultMap.mapId;
  const headingId = useId();
  const mustVerify = useMustVerifyEmail();
  const list = useBucketList(mapId, { enabled: Boolean(mapId) });
  const map = list.map;
  const canEdit = Boolean(map?.canEdit);
  const editable = canEdit && !mustVerify;
  const [editingId, setEditingId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState('');
  // Said to screen readers after a move or a delete
  const [said, setSaid] = useState('');
  const full = list.items.length >= BUCKET_ITEMS_MAX;
  const mapHref = ownMap ? MAP_PAGE_URL : mapPath(mapId || '');

  const run = async (itemId, work, words) => {
    setBusyId(itemId);
    setError('');
    try {
      await work();
      if (words) setSaid(words);
    } catch (err) {
      setError(err?.friendlyMessage || 'That didn’t work. Please try again.');
    } finally {
      setBusyId(null);
    }
  };

  const lookupError = ownMap && !map ? (defaultMap.noMap ? 'You don’t have a map yet.' : defaultMap.error) : null;
  const shownError = lookupError || list.error;
  const loading = !shownError && (list.loading || !mapId);

  return (
    <>
      <AppPageHead route={ownMap ? BUCKET_LIST_PAGE_URL : MAP_BUCKET_LIST_PAGE_URL} title={map ? `Bucket list: ${map.name}` : undefined} />
      <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': headingId }}>
        <PageTitleCard
          page='Bucket list'
          title='Bucket list'
          headingId={headingId}
          subtitle={
            map
              ? `The things to do on ${map.name}, big or small. Tick each one off on the map as you do it, with its photos and the spot where it happened.`
              : 'The things you want to do in your lifetime, ticked off on your map as you do them.'
          }
        />
        {shownError ? (
          <PaperCard>
            <InlineAlert>{shownError}</InlineAlert>
            {ownMap && defaultMap.noMap ? (
              <Link to={WELCOME_PAGE_URL} className={LINK}>
                Set up my map
              </Link>
            ) : null}
          </PaperCard>
        ) : loading ? (
          <div className='grid place-items-center py-10' role='status'>
            <LoadingSpinner md />
            <span className='sr-only'>Opening the bucket list…</span>
          </div>
        ) : (
          <>
            <p className='grid justify-items-start'>
              {/* The map opens with the bucket list's panel (MapExperience reads `openPanel`) */}
              <Link to={mapHref} state={{ openPanel: 'bucket' }} className={LINK} data-bucket-map-link=''>
                Back to the map, to tick things off
              </Link>
            </p>
            {canEdit ? (
              <PaperCard title='Add to the list' titleId={`${headingId}-add`}>
                {mustVerify ? (
                  <VerifyFirstNote action='write the bucket list' />
                ) : full ? (
                  <p className='text-sm'>The list has {BUCKET_ITEMS_MAX} things on it, the most it takes.</p>
                ) : (
                  <BucketItemForm splitUk={map.splitUk} onSave={(body) => list.add(body).then((item) => setSaid(`${item.title} added.`))} />
                )}
              </PaperCard>
            ) : null}

            <PaperCard title='The list' titleId={`${headingId}-list`}>
              <BucketProgress progress={list.progress} />
              <InlineAlert>{error}</InlineAlert>
              <p className='sr-only' role='status'>
                {said}
              </p>
              {list.items.length ? (
                <ol className='grid gap-3' data-bucket-list=''>
                  {list.items.map((item, index) => {
                    const place = bucketPlaceWords(item);
                    const doneWords = item.moment ? bucketDoneWords(item.moment) : '';
                    const busy = busyId === item.id;
                    return (
                      <li
                        key={item.id}
                        className='grid gap-3 rounded-md border border-poster-brown/40 px-4 py-3'
                        data-bucket-row={item.id}
                        data-bucket-done={item.done ? 'true' : 'false'}
                      >
                        {editingId === item.id ? (
                          <BucketItemForm
                            item={item}
                            splitUk={map.splitUk}
                            onSave={async (body) => {
                              await list.update(item.id, body);
                              setEditingId(null);
                              setSaid(`${body.title} saved.`);
                            }}
                            onCancel={() => setEditingId(null)}
                          />
                        ) : (
                          <>
                            <div className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3'>
                              <span
                                aria-hidden='true'
                                className={`grid size-8 place-items-center rounded-full border-2 text-sm font-semibold ${
                                  item.done ? 'border-poster-red-strong bg-poster-red-strong text-poster-cream' : 'border-poster-brown/60'
                                }`}
                              >
                                {item.done ? <FaCheck /> : index + 1}
                              </span>
                              <div className='grid gap-0.5'>
                                <p className='font-semibold [overflow-wrap:anywhere]'>
                                  {item.done ? <span className='sr-only'>Done: </span> : null}
                                  {item.title}
                                </p>
                                {place ? <p className='text-sm opacity-80'>{place}</p> : null}
                                {item.notes ? <p className='whitespace-pre-line text-sm'>{item.notes}</p> : null}
                                {item.done ? <p className='text-sm font-medium text-poster-red-deep'>Done{doneWords ? `: ${doneWords}` : ''}</p> : null}
                              </div>
                            </div>
                            {deletingId === item.id ? (
                              <div className='grid gap-2' role='group' aria-label={`Delete ${item.title}?`}>
                                <p className='text-sm'>
                                  Delete “{item.title}” from the list?{item.done ? ' Its tick goes too; its photos stay on the map.' : ''}
                                </p>
                                <div className='grid gap-2 sm:grid-cols-2'>
                                  <Button
                                    danger
                                    busy={busy}
                                    onClick={() =>
                                      run(
                                        item.id,
                                        async () => {
                                          await list.remove(item.id);
                                          setDeletingId(null);
                                        },
                                        `${item.title} deleted.`,
                                      )
                                    }
                                  >
                                    Delete it
                                  </Button>
                                  <Button quiet onClick={() => setDeletingId(null)}>
                                    Keep it
                                  </Button>
                                </div>
                              </div>
                            ) : editable ? (
                              <div className='grid grid-cols-2 gap-2 sm:grid-cols-[auto_auto_1fr_1fr]'>
                                <Button
                                  small
                                  quiet
                                  disabled={index === 0 || busy}
                                  ariaLabel={`Move ${item.title} up`}
                                  onClick={() => run(item.id, () => list.move(item.id, -1), `${item.title} moved up.`)}
                                >
                                  <FaArrowUp aria-hidden='true' className='self-center' />
                                </Button>
                                <Button
                                  small
                                  quiet
                                  disabled={index === list.items.length - 1 || busy}
                                  ariaLabel={`Move ${item.title} down`}
                                  onClick={() => run(item.id, () => list.move(item.id, 1), `${item.title} moved down.`)}
                                >
                                  <FaArrowDown aria-hidden='true' className='self-center' />
                                </Button>
                                <Button small quiet ariaLabel={`Change ${item.title}`} onClick={() => setEditingId(item.id)}>
                                  Change
                                </Button>
                                <Button small quiet ariaLabel={`Delete ${item.title}`} onClick={() => setDeletingId(item.id)}>
                                  Delete
                                </Button>
                              </div>
                            ) : null}
                          </>
                        )}
                      </li>
                    );
                  })}
                </ol>
              ) : (
                <p className='text-sm'>{canEdit ? 'Nothing on it yet: add the first thing above.' : 'Nothing on it yet.'}</p>
              )}
            </PaperCard>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default BucketListPage;
