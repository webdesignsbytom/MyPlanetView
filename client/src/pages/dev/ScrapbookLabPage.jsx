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
import SwitchInput from '@/components/ui/SwitchInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import ScrapbookBookPicker from '@/components/scrapbook/ScrapbookBookPicker';
import ScrapbookCountryPage from '@/components/scrapbook/ScrapbookCountryPage';
import ScrapbookCover from '@/components/scrapbook/ScrapbookCover';
import ScrapbookEntry from '@/components/scrapbook/ScrapbookEntry';
// Utils
import { countryName } from '@/utils/map/countries';
import { postersFor } from '@/utils/map/posterData';
import { scrapbookPages } from '@/utils/scrapbook/countryPages';
import { SCRAPBOOK_DESIGNS } from '@/utils/scrapbook/scrapbookDesigns';
import { momentNoteWords, seenCountWords, seenSights, sortSeen } from '@/utils/scrapbook/sights';
// Styles
import '@/styles/scrapbook.css';
import '@/styles/scrapbook-country.css';

// In from the page's edge as a card's words are, below lg (ground-inset), as on the scrapbook
const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';
// Each page in both its arrangements
const ARRANGEMENTS = [
  [false, 'One way'],
  [true, 'The other way'],
];

// Words for the notes until some are typed: the country's moments, else a sample
function sampleNote(page) {
  const moments = (page?.stamps || []).flatMap((stamp) => stamp.moments || []).map(momentNoteWords).filter(Boolean);
  if (moments.length) return moments.slice(0, 5).join('\n');
  return 'Landed on a grey morning and loved it straight away.\nWalked everywhere, ate far too much,\nand took a photo of everything.';
}

/**
 * Dev server only (24 Dec 2026, the user's wishes: "a new dev page to work on designs. there are 2
 * types of design. scrapbook cover. and the pages", then "we have page for each country", "create
 * 4 differnet style for ... a page ... a blank page will just be whatever the style is with the
 * images and names removed", "i love the front cover. we need a better page (the pages can be
 * bigger then the cover, who cares)", then "4 cover designs and 4 page designs and then have the
 * page designs have different arrangements"): the four books (utils/scrapbook/scrapbookDesigns.js),
 * each its cover, one country's page (chosen at the top, with its notes typed there; filled or
 * blank) and a landmark's page from that country, each page in both its arrangements, and the
 * picker the scrapbook shows before a book is chosen. Filled from your own map, as /scrapbook finds
 * it (signed in, or mock mode). No tests, as the design lab (the user's word).
 */
function ScrapbookLabPage() {
  const pageHelmet = helmetData[DEV_SCRAPBOOK_LAB_PAGE_URL];
  const headingId = useId();
  const coverTitleId = useId();
  const pagesId = useId();
  const pickerId = useId();
  const pickId = useId();
  const blankId = useId();
  const noteId = useId();
  const defaultMap = useDefaultMap(true);
  const mapId = defaultMap.mapId;
  const [passport, setPassport] = useState(null);
  const [error, setError] = useState(null);
  const [chosen, setChosen] = useState('');
  const [blank, setBlank] = useState(false);
  const [notes, setNotes] = useState({});
  const [picked, setPicked] = useState(null);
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
  const pages = useMemo(() => passport?.pages || [], [passport]);
  const bookPages = useMemo(() => scrapbookPages(passport, 'date'), [passport]);
  const options = useMemo(() => pages.map((page) => ({ value: page.countryCode, label: countryName(page.countryCode) })), [pages]);
  // The country chosen, else the first with a poster and stamps to show off every part
  const page =
    pages.find((p) => p.countryCode === chosen) ||
    pages.find((p) => p.stamps?.length && postersFor(p.countryCode).length) ||
    pages[0] ||
    null;
  const code = page?.countryCode || null;
  const note = code && code in notes ? notes[code] : sampleNote(page);

  // The country's page as the scrapbook makes it, and its first landmark's
  const countryPage = bookPages.find((p) => p.kind === 'country' && p.countryCode === code) || null;
  const sight = countryPage?.sights[0] || bookPages.find((p) => p.kind === 'sight') || null;

  const map = passport?.map || null;
  const shownError = defaultMap.noMap ? 'Sign in with a map (or use mock mode) to fill the lab.' : defaultMap.error || error;

  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_SCRAPBOOK_LAB_PAGE_URL} />
      <AppPageShell width='max-w-7xl' mainProps={{ 'aria-labelledby': headingId, 'data-scrapbook-lab': '' }}>
        <div className='grid gap-2'>
          <h1 id={headingId} className='ground-inset font-atlas text-3xl text-ground-title'>
            Scrapbook lab
          </h1>
          <p className='ground-inset max-w-3xl'>
            The four books to pick from: each its cover, a country’s page and a landmark’s, every page both ways round, and the picker.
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
            <section aria-labelledby={pagesId} className='grid gap-6'>
              <h2 id={pagesId} className={SECTION_HEADING}>
                Books
              </h2>
              {countryPage ? (
                <>
                  <PaperCard>
                    <div className='grid gap-6 md:grid-cols-[18rem_minmax(0,1fr)]'>
                      <div className='grid content-start gap-5'>
                        <FormField id={pickId} label='Country' align='start'>
                          <PlainOptionSelect value={code} onChange={(e) => setChosen(e.target.value)} options={options} />
                        </FormField>
                        <SwitchInput id={blankId} checked={blank} onChange={(e) => setBlank(e.target.checked)} label='Blank page' />
                      </div>
                      <FormField id={noteId} label='Notes' align='start'>
                        <TextAreaInput value={note} onChange={(e) => setNotes((was) => ({ ...was, [code]: e.target.value }))} rows={4} />
                      </FormField>
                    </div>
                  </PaperCard>
                  <ol className='grid gap-24'>
                    {SCRAPBOOK_DESIGNS.map((design, i) => (
                      <li key={design.id} className='scrap-book grid gap-10' data-scrap-design={design.id} data-lab-design={design.id}>
                        <div className='grid gap-1'>
                          <h3 className='ground-inset font-atlas text-2xl text-ground-title'>
                            Book {i + 1}: {design.name}
                          </h3>
                          <p className='ground-inset max-w-3xl text-sm'>{design.about}</p>
                        </div>
                        <ScrapbookCover
                          headingId={`${coverTitleId}-${design.id}`}
                          titleAs='h4'
                          design={design.id}
                          seen={seen}
                          landmarkById={landmarkById}
                          subtitle={`Every country and landmark seen on ${map.name}, a page each with its photos.`}
                        >
                          <p className='scrap-cover-count'>
                            {landmarks.length ? seenCountWords(seen.length, landmarks.length) : `${seen.length.toLocaleString('en-GB')} seen`}
                          </p>
                        </ScrapbookCover>
                        {ARRANGEMENTS.map(([flip, words]) => (
                          <div key={`country-${code}-${words}`} className='grid gap-3'>
                            <p className='ground-inset text-sm font-semibold uppercase tracking-wide'>
                              {countryName(code)}’s page: {words.toLowerCase()}
                            </p>
                            <ScrapbookCountryPage design={design} page={countryPage} mapId={mapId} note={note} blank={blank} flip={flip} titleAs='h4' />
                          </div>
                        ))}
                        {sight
                          ? ARRANGEMENTS.map(([flip, words]) => (
                              <div key={`sight-${sight.landmarkId}-${words}`} className='grid gap-3'>
                                <p className='ground-inset text-sm font-semibold uppercase tracking-wide'>
                                  {sight.name}’s page: {words.toLowerCase()}
                                </p>
                                <ScrapbookEntry sight={sight} landmark={landmarkById.get(sight.landmarkId) || null} paper={design.paper} flip={flip} mapId={mapId} />
                              </div>
                            ))
                          : null}
                      </li>
                    ))}
                  </ol>
                </>
              ) : (
                <PaperCard>
                  <p>No countries been to on this map yet, so there are no pages to design.</p>
                </PaperCard>
              )}
            </section>

            <section aria-labelledby={pickerId} className='grid gap-6'>
              <h2 id={pickerId} className={SECTION_HEADING}>
                Book picker
              </h2>
              <ScrapbookBookPicker chosen={picked} onChoose={setPicked} onClose={picked ? () => setPicked(null) : null} />
            </section>
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default ScrapbookLabPage;
