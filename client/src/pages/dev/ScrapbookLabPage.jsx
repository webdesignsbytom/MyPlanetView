import React, { useEffect, useId, useMemo, useState } from 'react';
// Api
import { getPassport } from '@/api/travelApi';
// Constants
import { DEV_SCRAPBOOK_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
import useLandmarks from '@/hooks/useLandmarks';
// Icons
import { FaLandmark } from 'react-icons/fa';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PageLoading from '@/components/common/PageLoading';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import ScrapbookCover from '@/components/scrapbook/ScrapbookCover';
import ScrapbookEntry from '@/components/scrapbook/ScrapbookEntry';
// Utils
import { seenCountWords, seenSights, sortSeen } from '@/utils/scrapbook/sights';
import { modelForLandmark } from '@/utils/map/celebrationModels';
// Styles
import '@/styles/scrapbook.css';

// In from the page's edge as a card's words are, below lg (ground-inset), as on the scrapbook
const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';

// One look, the rose postcard, its parts laid out four ways (styles/scrapbook.css data-layout)
const LAYOUTS = Object.freeze([
  {
    id: '1',
    layout: null,
    flip: true,
    name: 'Today’s',
    about: 'The name across the top, the map scrap beside the model, the postcard across the page, then the photos and the moments.',
  },
  {
    id: '2',
    layout: '2',
    flip: false,
    name: 'Postcard down the side',
    about: 'The postcard down the right beside the model, the map scrap and the moments, the photos across the foot. The name on the left.',
  },
  {
    id: '3',
    layout: '3',
    flip: false,
    name: 'Photos first',
    about: 'The photos straight under the name, then the postcard down the left beside the model, the map scrap and the moments. The name on the right.',
  },
  {
    id: '4',
    layout: '4',
    flip: false,
    name: 'Model in the middle',
    about: 'The model in the middle with the map scrap and the moments either side, then the postcard and the photos across the page.',
  },
]);

/**
 * Dev server only (24 Dec 2026, the user's wish: "a new dev page to work on designs. there are 2
 * types of design. scrapbook cover. and the pages", "one nice look page design, that we can move
 * stuff around on to create 3 or 4 different views", fixed layouts): the scrapbook's cover, and
 * one landmark's page (chosen at the top of the pages) in the rose postcard look laid out each
 * way in LAYOUTS. Filled from your own map, as /scrapbook finds it (signed in, or mock mode).
 * No tests, as the design lab (the user's word).
 */
function ScrapbookLabPage() {
  const pageHelmet = helmetData[DEV_SCRAPBOOK_LAB_PAGE_URL];
  const headingId = useId();
  const coverId = useId();
  const coverTitleId = useId();
  const pagesId = useId();
  const pickId = useId();
  const defaultMap = useDefaultMap(true);
  const mapId = defaultMap.mapId;
  const [passport, setPassport] = useState(null);
  const [error, setError] = useState(null);
  const [chosen, setChosen] = useState('');
  const { landmarks } = useLandmarks(null);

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
        if (!cancelled) setError(err.friendlyMessage || 'Your map’s scrapbook couldn’t be opened.');
      });
    return () => {
      cancelled = true;
    };
  }, [mapId]);

  const seen = useMemo(() => sortSeen(seenSights(passport)), [passport]);
  const landmarkById = useMemo(() => new Map(landmarks.map((landmark) => [landmark.id, landmark])), [landmarks]);
  const options = useMemo(() => seen.map((sight) => ({ value: sight.landmarkId, label: sight.name })), [seen]);
  // The landmark chosen, else the first with a model and photos to show off every part
  const sight =
    seen.find((s) => s.landmarkId === chosen) ||
    seen.find((s) => s.photoCount && modelForLandmark(landmarkById.get(s.landmarkId) || null)) ||
    seen[0] ||
    null;
  const map = passport?.map || null;
  const shownError = defaultMap.noMap ? 'Sign in with a map (or use mock mode) to fill the lab.' : defaultMap.error || error;

  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_SCRAPBOOK_LAB_PAGE_URL} />
      <AppPageShell width='max-w-5xl' mainProps={{ 'aria-labelledby': headingId, 'data-scrapbook-lab': '' }}>
        <div className='grid gap-2'>
          <h1 id={headingId} className='ground-inset font-atlas text-3xl text-ground-title'>
            Scrapbook lab
          </h1>
          <p className='ground-inset max-w-3xl'>
            The scrapbook’s cover and its pages, to design with: one look, the rose postcard, its parts laid out four ways.
            {map ? ` Filled from ${map.name}.` : ''}
          </p>
        </div>

        {shownError ? (
          <PaperCard>
            <InlineAlert>{shownError}</InlineAlert>
          </PaperCard>
        ) : !passport ? (
          <PageLoading icon={<FaLandmark />} title='Opening the scrapbook…' />
        ) : (
          <>
            <section aria-labelledby={coverId} className='grid gap-6'>
              <h2 id={coverId} className={SECTION_HEADING}>
                Cover
              </h2>
              <ScrapbookCover
                headingId={coverTitleId}
                titleAs='h3'
                seen={seen}
                landmarkById={landmarkById}
                subtitle={`Every landmark seen on ${map.name}, a page each with its photos.`}
              >
                <p className='scrap-cover-count'>
                  {landmarks.length ? seenCountWords(seen.length, landmarks.length) : `${seen.length.toLocaleString('en-GB')} seen`}
                </p>
              </ScrapbookCover>
            </section>

            <section aria-labelledby={pagesId} className='grid gap-6'>
              <h2 id={pagesId} className={SECTION_HEADING}>
                Pages
              </h2>
              {sight ? (
                <>
                  <div className='w-full sm:w-72'>
                    <FormField id={pickId} label='Landmark' align='start'>
                      <PlainOptionSelect value={sight.landmarkId} onChange={(e) => setChosen(e.target.value)} options={options} />
                    </FormField>
                  </div>
                  <ol className='scrap-book grid gap-16'>
                    {LAYOUTS.map((layout) => (
                      <li key={layout.id} className='grid gap-4' data-lab-layout={layout.id}>
                        <div className='grid gap-1'>
                          <h3 className='ground-inset font-atlas text-xl text-ground-title'>
                            Layout {layout.id}: {layout.name}
                          </h3>
                          <p className='ground-inset max-w-3xl text-sm'>{layout.about}</p>
                        </div>
                        <ScrapbookEntry
                          sight={sight}
                          landmark={landmarkById.get(sight.landmarkId) || null}
                          paper='postcard'
                          flip={layout.flip}
                          layout={layout.layout}
                          mapId={map.id}
                        />
                      </li>
                    ))}
                  </ol>
                </>
              ) : (
                <PaperCard>
                  <p>No landmarks seen on this map yet, so there are no pages to lay out.</p>
                </PaperCard>
              )}
            </section>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default ScrapbookLabPage;
