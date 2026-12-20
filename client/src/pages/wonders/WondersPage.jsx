import React, { useEffect, useId, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
// Api
import { getPassport } from '@/api/travelApi';
// Constants
import { MAP_PAGE_URL, MAP_WONDERS_PAGE_URL, WELCOME_PAGE_URL, WONDERS_PAGE_URL, mapPassportPath, mapPath } from '@/utils/constants/routes';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
import useRememberLastMap from '@/hooks/useRememberLastMap';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import WonderEntry from '@/components/wonders/WonderEntry';
import WonderGrid from '@/components/wonders/WonderGrid';
import WondersCover from '@/components/wonders/WondersCover';
// Utils
import { DEFAULT_WONDER_SORT, WONDER_SORTS, isWonderSort, seenCountWords, seenWonders, sortSeen, stillToSee } from '@/utils/wonders/wonders';
import { wonderPapers } from '@/utils/wonders/scrapbook';
// Styles
import '@/styles/wonders.css';

// In from the page's edge as a card's words are, below lg (ground-inset)
const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';

/**
 * The wonders seen on a map (15 Dec 2026, the user's wishes: "a page with a list of the wonders
 * you have seen. The model as the main image. Some information about it. Then your photos", "a
 * page outside the map", "a ring binder scrap book kinda vibe", then "fine quality card pages"):
 * /maps/:mapId/wonders, and your own map's at /wonders (found as /map finds it); the passport page
 * links to it, nothing of it is in the book. Under an album's cover (WondersCover), every
 * landmark in the map's passport (a confirmed photo or a "been here" tick), each a scrapbook page
 * on one of four cards (WonderEntry, utils/wonders/scrapbook.js wonderPapers), in the order chosen
 * ("Sort by": the date first seen, the name, the country). Under them, every landmark still to see as a grey
 * tile (WonderGrid), the grid fetching its few shared sheets of pictures only as it's scrolled
 * to. Anyone who can open the map reads it, as they see its passport.
 */
function WondersPage() {
  const { mapId: routeMapId } = useParams();
  const ownMap = !routeMapId;
  const defaultMap = useDefaultMap(ownMap);
  const mapId = routeMapId || defaultMap.mapId;
  const headingId = useId();
  const seenHeadingId = useId();
  const toSeeHeadingId = useId();
  const sortId = useId();
  const [passport, setPassport] = useState(null);
  const [error, setError] = useState(null);
  const [sort, setSort] = useState(DEFAULT_WONDER_SORT);
  const { landmarks, loading: landmarksLoading, error: landmarksError } = useLandmarks(null);

  useEffect(() => {
    if (!mapId) return undefined;
    let cancelled = false;
    setPassport(null);
    setError(null);
    getPassport({ mapId })
      .then(({ passport: loaded }) => {
        if (!cancelled) setPassport(loaded);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err.response?.status === 404 ? 'This map doesn’t exist, or it hasn’t been shared with you.' : err.friendlyMessage || 'The wonders couldn’t be opened.');
      });
    return () => {
      cancelled = true;
    };
  }, [mapId]);

  const seen = useMemo(() => seenWonders(passport), [passport]);
  const sorted = useMemo(() => sortSeen(seen, sort), [seen, sort]);
  const papers = useMemo(() => wonderPapers(sorted), [sorted]);
  const landmarkById = useMemo(() => new Map(landmarks.map((landmark) => [landmark.id, landmark])), [landmarks]);
  const seenIds = useMemo(() => new Set(seen.map((wonder) => wonder.landmarkId)), [seen]);
  const toSee = useMemo(() => (passport ? stillToSee(landmarks, seenIds, sort) : []), [passport, landmarks, seenIds, sort]);

  const map = passport?.map || null;
  // The map whose wonders are open is the one every page with no map in its address opens
  useRememberLastMap(map?.id || null);
  const lookupError = ownMap && !passport ? (defaultMap.noMap ? 'You don’t have a map yet.' : defaultMap.error) : null;
  const shownError = lookupError || error;
  const mapHref = ownMap ? MAP_PAGE_URL : mapPath(mapId || '');

  return (
    <>
      <AppPageHead route={ownMap ? WONDERS_PAGE_URL : MAP_WONDERS_PAGE_URL} title={map ? `${map.name}: wonders` : undefined} />
      <AppPageShell width='max-w-5xl' mainProps={{ 'aria-labelledby': headingId, 'aria-busy': !passport && !shownError ? 'true' : undefined }}>
        <WondersCover
          headingId={headingId}
          seen={seen}
          landmarkById={landmarkById}
          subtitle={map ? `Every landmark seen on ${map.name}, a page each with its photos.` : 'Every landmark you’ve seen, a page each with your photos.'}
        >
          {passport ? (
            <p className='scrap-cover-count' data-wonders-count=''>
              {landmarks.length ? seenCountWords(seen.length, landmarks.length) : `${seen.length.toLocaleString('en-GB')} seen`}
            </p>
          ) : null}
          {mapId && !shownError ? (
            <p className='scrap-cover-links'>
              <Link to={mapPassportPath(mapId)} data-wonders-passport-link=''>
                Open the passport
              </Link>
              <Link to={mapHref}>Back to the map</Link>
            </p>
          ) : null}
        </WondersCover>

        {shownError ? (
          <PaperCard>
            <InlineAlert>{shownError}</InlineAlert>
            {ownMap && defaultMap.noMap ? (
              <Link to={WELCOME_PAGE_URL} className='btn-poster justify-self-start'>
                Set up my map
              </Link>
            ) : null}
          </PaperCard>
        ) : !passport ? (
          <div className='grid place-items-center py-10' role='status'>
            <LoadingSpinner md />
            <span className='sr-only'>Opening the wonders…</span>
          </div>
        ) : (
          <>
            {seen.length > 1 ? (
              <div className='grid justify-items-end'>
                <div className='w-full sm:w-56'>
                  <FormField id={sortId} label='Sort by' align='start'>
                    <PlainOptionSelect value={sort} onChange={(e) => isWonderSort(e.target.value) && setSort(e.target.value)} options={WONDER_SORTS} />
                  </FormField>
                </div>
              </div>
            ) : null}

            <section aria-labelledby={seenHeadingId} className='grid gap-6'>
              <h2 id={seenHeadingId} className={SECTION_HEADING}>
                Wonders you’ve seen
              </h2>
              {sorted.length ? (
                <ol className='scrap-book grid gap-12' data-wonders-seen=''>
                  {sorted.map((wonder, i) => (
                    <li key={wonder.landmarkId} className='scrap-slot'>
                      <WonderEntry wonder={wonder} landmark={landmarkById.get(wonder.landmarkId) || null} paper={papers[i].paper} flip={papers[i].flip} mapId={map.id} />
                    </li>
                  ))}
                </ol>
              ) : (
                <PaperCard>
                  <p data-wonders-empty=''>
                    No wonders yet. Tick a landmark “Been here” on a country’s ticket, or add a photo of one, and it gets its own page here.
                  </p>
                  <Link to={mapHref} className='btn-poster justify-self-start'>
                    Open the map
                  </Link>
                </PaperCard>
              )}
            </section>

            <section aria-labelledby={toSeeHeadingId} className='grid gap-6'>
              <h2 id={toSeeHeadingId} className={SECTION_HEADING}>
                Still to see{toSee.length ? ` (${toSee.length.toLocaleString('en-GB')})` : ''}
              </h2>
              {landmarksError ? (
                <PaperCard>
                  <InlineAlert>{landmarksError}</InlineAlert>
                </PaperCard>
              ) : landmarksLoading && !landmarks.length ? (
                <div className='grid place-items-center py-10' role='status'>
                  <LoadingSpinner md />
                  <span className='sr-only'>Loading the landmarks…</span>
                </div>
              ) : (
                <div className='scrap-book'>
                  <div className='scrap-poster poster-look'>
                    <WonderGrid landmarks={toSee} />
                  </div>
                </div>
              )}
            </section>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default WondersPage;
