import React, { useId, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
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
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import BucketItemForm from '@/components/bucketList/BucketItemForm';
import BoardingPass from '@/components/auth/BoardingPass';
import BucketHero from '@/components/bucketList/BucketHero';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import TicketsCard from '@/components/bucketList/cardOptions/TicketsCard';
import BucketListSection from '@/components/bucketList/BucketListSection';
// Utils
import { BUCKET_ITEMS_MAX } from '@/utils/bucketList/bucketRules';

const LINK = 'font-medium underline underline-offset-2';
// Everything under the hero is as wide as the numbers card (16 Dec 2026, the user's wish)
const CARDS_WIDTH = UNDER_HERO_WIDTH;

/**
 * A map's bucket list, written and changed off the map (10 Dec 2026, the user's wish: "we need
 * a page not on the map for editing and creating it. then on the map you can fill in when you
 * complete something"): /maps/:mapId/bucket-list, and your own map's at /bucket-list (found as
 * /map finds it). The map's editors add things (what, where or anywhere, a landmark, a note),
 * change them, move them up and down and delete them (asked first); everyone on the map reads
 * it, with how far it is and what's done. Ticking off is on the map (its "Bucket list" stamp),
 * and since 20 Dec 2026 (the user's wish) here too: a row's ring opens the same dialog.
 * Its top is the user's design (16 Dec 2026): BucketHero, then the numbers card (TicketsCard, the
 * design lab's Option 4: the numbers and the buttons), the form and the list under them, on the
 * cream paper of their picture in light mode, and the navy leather with the tickets, the add form
 * and the rows cream in dark mode (17 Dec 2026, the user's wish: its navy copy became dark mode,
 * and the way every page is drawn in it; styles/bucketList.css).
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
  // Said to screen readers once a thing is added
  const [added, setAdded] = useState('');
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
            {/* The numbers card: the design lab's Option 4 (16 Dec 2026, the user's wish), its tickets
                cream in dark mode */}
            <TicketsCard
              progress={list.progress}
              yours={canEdit}
              ownMap={ownMap}
              mapHref={mapHref}
              onAdd={canEdit ? () => goTo(addRef.current, { field: true }) : null}
              onShowList={() => goTo(listRef.current)}
            />
            {/* The form and the list as wide as the numbers card, the list straight on the page */}
            <div className={`grid gap-10 ${CARDS_WIDTH}`}>
              {canEdit ? (
                // The site's boarding pass, as the sign-in and sign-up pages' (16 Dec 2026, the
                // user's wish: the add form in the site's own look for forms)
                <section ref={addRef} aria-labelledby={`${headingId}-add`} data-bucket-add-pass=''>
                  <BoardingPass
                    kicker='Bucket list'
                    title='Add to the list'
                    headingId={`${headingId}-add`}
                    headingLevel={2}
                    subtitle='Something you’d love to do one day: a place to see, a thing to try. Tick it off here or on the map once it’s done.'
                    route={{ from: 'Someday', to: 'Done' }}
                    stub={['Next adventure', 'Class: Explorer', 'Gate: Anywhere']}
                    stamp={['One', 'day']}
                    widthClassName=''
                  >
                    <p className='sr-only' role='status'>
                      {added}
                    </p>
                    {mustVerify ? (
                      <VerifyFirstNote action='write the bucket list' />
                    ) : full ? (
                      <p className='text-sm'>The list has {BUCKET_ITEMS_MAX} things on it, the most it takes.</p>
                    ) : (
                      <BucketItemForm splitUk={map.splitUk} onSave={(body) => list.add(body).then((item) => setAdded(`${item.title} added.`))} />
                    )}
                  </BoardingPass>
                </section>
              ) : null}

              <BucketListSection
                ref={listRef}
                list={list}
                mapId={map?.id || mapId}
                canEdit={canEdit}
                editable={editable}
                splitUk={Boolean(map?.splitUk)}
                onAdd={canEdit ? () => goTo(addRef.current, { field: true }) : null}
                titleId={`${headingId}-list`}
              />
            </div>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default BucketListPage;
