import React, { useId, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
// Icons
import { FaArrowDown, FaArrowUp, FaCheck } from 'react-icons/fa';
// Constants
import { BUCKET_LIST_PAGE_URL, MAP_BUCKET_LIST_PAGE_URL, MAP_PAGE_URL, WELCOME_PAGE_URL, mapPath } from '@/utils/constants/routes';
// Hooks
import useBucketList from '@/hooks/useBucketList';
import useDefaultMap from '@/hooks/useDefaultMap';
import useRememberLastMap from '@/hooks/useRememberLastMap';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import usePrefersReducedMotion from '@/hooks/usePrefersReducedMotion';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import BucketItemForm from '@/components/bucketList/BucketItemForm';
import BucketHero from '@/components/bucketList/BucketHero';
import BucketStats from '@/components/bucketList/BucketStats';
// Utils
import { BUCKET_ITEMS_MAX } from '@/utils/bucketList/bucketRules';
import { bucketDoneWords, bucketPlaceWords } from '@/utils/bucketList/bucketWords';

const LINK = 'font-medium underline underline-offset-2';
// The page is wide for its hero and numbers card (the user's design, 16 Dec 2026); its other
// cards keep the width they had
const CARDS_WIDTH = 'w-full max-w-3xl justify-self-center';

/**
 * A map's bucket list, written and changed off the map (10 Dec 2026, the user's wish: "we need
 * a page not on the map for editing and creating it. then on the map you can fill in when you
 * complete something"): /maps/:mapId/bucket-list, and your own map's at /bucket-list (found as
 * /map finds it). The map's editors add things (what, where or anywhere, a landmark, a note),
 * change them, move them up and down and delete them (asked first); everyone on the map reads
 * it, with how far it is and what's done. Ticking off is on the map (its "Bucket list" stamp).
 * Its top is the user's design (16 Dec 2026): BucketHero, then BucketStats (the numbers and the
 * buttons), the form and the list under them.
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
  // The map whose list is open is the one every page with no map in its address opens
  useRememberLastMap(map?.id || null);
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
  const reducedMotion = usePrefersReducedMotion();
  const addRef = useRef(null);
  const listRef = useRef(null);

  // The stats card's "Add an experience" and "Manage list": down to that card, focus in it (the
  // form's first field, else its heading)
  const goTo = (card, { field = false } = {}) => {
    if (!card) return;
    card.scrollIntoView?.({ block: 'start', behavior: reducedMotion ? 'auto' : 'smooth' });
    let target = field ? card.querySelector('input, textarea, select') : null;
    if (!target) {
      target = card.querySelector('h2');
      target?.setAttribute('tabindex', '-1');
    }
    target?.focus({ preventScroll: true });
  };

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
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': headingId }}>
        <BucketHero headingId={headingId} />
        {shownError ? (
          <PaperCard className={CARDS_WIDTH}>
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
            <BucketStats
              progress={list.progress}
              yours={canEdit}
              ownMap={ownMap}
              mapHref={mapHref}
              onAdd={canEdit ? () => goTo(addRef.current, { field: true }) : null}
              onShowList={() => goTo(listRef.current)}
            />
            {/* The form and the list keep the page's old width: only its top is wide */}
            <div className={`grid gap-6 ${CARDS_WIDTH}`}>
              {canEdit ? (
                <PaperCard ref={addRef} title='Add to the list' titleId={`${headingId}-add`}>
                  {mustVerify ? (
                    <VerifyFirstNote action='write the bucket list' />
                  ) : full ? (
                    <p className='text-sm'>The list has {BUCKET_ITEMS_MAX} things on it, the most it takes.</p>
                  ) : (
                    <BucketItemForm splitUk={map.splitUk} onSave={(body) => list.add(body).then((item) => setSaid(`${item.title} added.`))} />
                  )}
                </PaperCard>
              ) : null}

              <PaperCard ref={listRef} title={canEdit ? 'Your bucket list' : 'The bucket list'} titleId={`${headingId}-list`}>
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
            </div>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default BucketListPage;
