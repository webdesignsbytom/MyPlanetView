import React, { useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
// Api
import { getPassport, updateMap } from '@/api/travelApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, MAP_SCRAPBOOK_PAGE_URL, WELCOME_PAGE_URL, SCRAPBOOK_PAGE_URL, mapPassportPath, mapPath, mapScrapbookPath } from '@/utils/constants/routes';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
import useRememberLastMap from '@/hooks/useRememberLastMap';
import useLandmarks from '@/hooks/useLandmarks';
// Icons
import { FaLandmark } from 'react-icons/fa';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PageLoading from '@/components/common/PageLoading';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import ScrapbookEntry from '@/components/scrapbook/ScrapbookEntry';
import ScrapbookGrid from '@/components/scrapbook/ScrapbookGrid';
import ScrapbookCover from '@/components/scrapbook/ScrapbookCover';
import ScrapbookCard from '@/components/scrapbook/ScrapbookCard';
import ScrapbookViewer from '@/components/scrapbook/ScrapbookViewer';
import ScrapbookBookPicker from '@/components/scrapbook/ScrapbookBookPicker';
import ScrapbookCountryCard from '@/components/scrapbook/ScrapbookCountryCard';
import ScrapbookCountryPage from '@/components/scrapbook/ScrapbookCountryPage';
import TextInput from '@/components/ui/TextInput';
import PassportMapPicker from '@/components/passport/PassportMapPicker';
// Utils
import { myMaps } from '@/utils/map/mapListCache';
import { rememberLastMap } from '@/utils/map/lastMap';
import { DEFAULT_SCRAPBOOK_SORT, SCRAPBOOK_SORTS, isScrapbookSort, matchesSearch, seenCountWords, seenSights, stillToSee } from '@/utils/scrapbook/sights';
import { scrapbookPages } from '@/utils/scrapbook/countryPages';
import { pageArrangements, scrapbookDesign } from '@/utils/scrapbook/scrapbookDesigns';
// Styles
import '@/styles/scrapbook.css';
import '@/styles/scrapbook-country.css';

// In from the page's edge as a card's words are, below lg (ground-inset)
const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';

/**
 * The scrapbook of the landmarks seen on a map (15 Dec 2026, the user's wishes: "a page with a list of the wonders
 * you have seen. The model as the main image. Some information about it. Then your photos", "a
 * page outside the map", "a ring binder scrap book kinda vibe", then "fine quality card pages"):
 * /maps/:mapId/scrapbook, and your own map's at /scrapbook (found as /map finds it); the passport page
 * links to it, nothing of it is in the book. Under an album's cover (ScrapbookCover), every
 * landmark in the map's passport (a confirmed photo or a "been here" tick), each a scrapbook page
 * in its book's paper (ScrapbookEntry; the book: below), in the order chosen
 * ("Sort by": the date first seen, the name, the country). Under them, every landmark still to see as a grey
 * tile (ScrapbookGrid), the grid fetching its few shared sheets of pictures only as it's scrolled
 * to. Anyone who can open the map reads it, as they see its passport. "Switch scrapbook" on the
 * cover (24 Dec 2026, the user's wish: another map's without going back to the map) moves to any
 * map you can open, as the passport's "Switch passport" does: on /scrapbook in place, remembered
 * as the last map, on a map's own address to that map's scrapbook. The pages are little cards
 * first (24 Dec 2026, the user's wish: 120 full pages made the page "huge, slow to load and hard
 * to navigate"), with a search over them (utils/scrapbook/sights.js matchesSearch); a card opens
 * its page in the cards' place (ScrapbookViewer), Previous and Next turning through the cards as
 * searched and sorted, "Back to all pages" back to the cards, its card focused.
 *
 * The scrapbook is one book (24 Dec 2026, the user's wishes: "we have page for each country", "4
 * differnet book options where all the pages are the same style but have alternate between ...
 * slightly different layouts"): the map's book (`map.scrapbookDesign`,
 * utils/scrapbook/scrapbookDesigns.js) draws the cover, a page for each country on the passport
 * (ScrapbookCountryPage, its card first: ScrapbookCountryCard) and then one for each landmark seen
 * there (utils/scrapbook/countryPages.js scrapbookPages), every page in its paper, laid out one way
 * then the other in turn; the search, the sort and the page bar are drawn in it too
 * (`data-scrap-design`, styles/scrapbook.css). Before a book is picked, whoever can choose it (the
 * owner and co-owners, as the passport's colour) is shown the four with a page of each
 * (ScrapbookBookPicker), and can change it later ("Change the book"); anyone else sees the first.
 */
function ScrapbookPage() {
  const { mapId: routeMapId } = useParams();
  const ownMap = !routeMapId;
  const { user } = useAuth();
  const userId = user?.id || null;
  const navigate = useNavigate();
  const defaultMap = useDefaultMap(ownMap);
  // Every map you can open, for the picker (useDefaultMap's list, the one request)
  const [maps, setMaps] = useState(() => (userId ? (myMaps.peek?.(userId) ?? null) : null));
  useEffect(() => {
    if (!userId) return undefined;
    let cancelled = false;
    myMaps.load(userId).then(
      (list) => {
        if (!cancelled) setMaps(list);
      },
      () => {}, // the picker isn't shown; the page says why itself (useDefaultMap)
    );
    return () => {
      cancelled = true;
    };
  }, [userId]);
  // /scrapbook: the map chosen here, else your map as every page finds it
  const [chosen, setChosen] = useState(null);
  const mapId = routeMapId || chosen || defaultMap.mapId;
  const headingId = useId();
  const seenHeadingId = useId();
  const toSeeHeadingId = useId();
  const sortId = useId();
  const [passport, setPassport] = useState(null);
  const [error, setError] = useState(null);
  const [sort, setSort] = useState(DEFAULT_SCRAPBOOK_SORT);
  const searchId = useId();
  const [query, setQuery] = useState('');
  // The page open (its landmark's id), else the cards
  const [openId, setOpenId] = useState(null);
  // The card to give focus back to once the cards are drawn again
  const backTo = useRef(null);
  const { landmarks, loading: landmarksLoading, error: landmarksError } = useLandmarks(null);
  // The book picker: open again by "Change the book"; the book being saved, and why it wasn't
  const [picking, setPicking] = useState(false);
  const [savingBook, setSavingBook] = useState(null);
  const [bookError, setBookError] = useState('');

  useEffect(() => {
    if (!mapId) return undefined;
    let cancelled = false;
    setPassport(null);
    setError(null);
    setOpenId(null);
    setQuery('');
    setPicking(false);
    setBookError('');
    getPassport({ mapId })
      .then(({ passport: loaded }) => {
        if (!cancelled) setPassport(loaded);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err.response?.status === 404 ? 'This map doesn’t exist, or it hasn’t been shared with you.' : err.friendlyMessage || 'The scrapbook couldn’t be opened.');
      });
    return () => {
      cancelled = true;
    };
  }, [mapId]);

  const seen = useMemo(() => seenSights(passport), [passport]);
  // Every page: a country's, then its landmarks'
  const pages = useMemo(() => scrapbookPages(passport, sort), [passport, sort]);
  // Each page laid out one way or the other in turn (by the whole book, so a search never changes a page's look)
  const flipById = useMemo(() => {
    const flips = pageArrangements(pages.length);
    return new Map(pages.map((page, i) => [page.id, flips[i]]));
  }, [pages]);
  // The cards as searched, and the pages Previous and Next step through
  const shown = useMemo(() => pages.filter((page) => matchesSearch(page, query)), [pages, query]);
  const openIndex = openId ? shown.findIndex((page) => page.id === openId) : -1;
  const landmarkById = useMemo(() => new Map(landmarks.map((landmark) => [landmark.id, landmark])), [landmarks]);
  const seenIds = useMemo(() => new Set(seen.map((sight) => sight.landmarkId)), [seen]);
  const toSee = useMemo(() => (passport ? stillToSee(landmarks, seenIds, sort) : []), [passport, landmarks, seenIds, sort]);

  const map = passport?.map || null;
  const book = scrapbookDesign(map?.scrapbookDesign);
  const canChooseBook = Boolean(map?.canChooseScrapbook);
  // The first visit of whoever can choose the book, or "Change the book"
  const showPicker = Boolean(passport) && canChooseBook && (!map?.scrapbookDesign || picking);
  // The map whose sights are open is the one every page with no map in its address opens
  useRememberLastMap(map?.id || null);
  const lookupError = ownMap && !passport ? (defaultMap.noMap ? 'You don’t have a map yet.' : defaultMap.error) : null;
  const shownError = lookupError || error;
  const mapHref = ownMap ? MAP_PAGE_URL : mapPath(mapId || '');
  // Another map's scrapbook: remembered as the last map, and on a map's own address its own
  const chooseMap = useCallback(
    (id) => {
      if (id === mapId) return;
      rememberLastMap(userId, id);
      if (routeMapId) navigate(mapScrapbookPath(id));
      else setChosen(id);
    },
    [mapId, userId, routeMapId, navigate],
  );

  const chooseBook = useCallback(
    (value) => {
      if (!map) return;
      if (value === map.scrapbookDesign) {
        setPicking(false);
        return;
      }
      const forMap = map.id;
      setSavingBook(value);
      setBookError('');
      updateMap(forMap, { scrapbookDesign: value })
        .then(() => {
          setPassport((prev) => (prev?.map?.id === forMap ? { ...prev, map: { ...prev.map, scrapbookDesign: value } } : prev));
          setPicking(false);
        })
        .catch((err) => setBookError(err.friendlyMessage || 'The book couldn’t be saved. Try again.'))
        .finally(() => setSavingBook(null));
    },
    [map],
  );
  // The picker gone (a book picked, or "Keep this book"): back to the top, as the picker is long
  // and the book opens from its cover; focus there too, as the button pressed has gone
  const wasPicking = useRef(false);
  useEffect(() => {
    if (wasPicking.current && !showPicker) {
      window.scrollTo(0, 0);
      document.getElementById('main-content')?.focus({ preventScroll: true });
    }
    wasPicking.current = showPicker;
  }, [showPicker]);

  const openPage = useCallback((id) => setOpenId(id), []);
  const turnTo = useCallback((i) => setOpenId(shown[i]?.id ?? null), [shown]);
  const backToCards = useCallback(() => {
    backTo.current = openId;
    setOpenId(null);
  }, [openId]);
  // Back at the cards: the card of the page last open, in view and focused
  useEffect(() => {
    if (openId || !backTo.current) return;
    const id = backTo.current;
    backTo.current = null;
    const card = [...document.querySelectorAll('[data-scrapbook-card]')].find((el) => el.getAttribute('data-scrapbook-card') === id);
    card?.scrollIntoView?.({ block: 'center' });
    card?.focus({ preventScroll: true });
  }, [openId]);
  const renderPage = useCallback(
    (page) => {
      const flip = flipById.get(page.id) || false;
      if (page.kind === 'country') return <ScrapbookCountryPage design={book} page={page} mapId={mapId} flip={flip} />;
      return <ScrapbookEntry sight={page} landmark={landmarkById.get(page.landmarkId) || null} paper={book.paper} flip={flip} mapId={mapId} />;
    },
    [flipById, book, landmarkById, mapId],
  );

  return (
    <>
      <AppPageHead route={ownMap ? SCRAPBOOK_PAGE_URL : MAP_SCRAPBOOK_PAGE_URL} title={map ? `${map.name}: scrapbook` : undefined} />
      <AppPageShell width='max-w-7xl' mainProps={{ 'aria-labelledby': headingId, 'aria-busy': !passport && !shownError ? 'true' : undefined }}>
        <ScrapbookCover
          headingId={headingId}
          seen={seen}
          landmarkById={landmarkById}
          design={book.id}
          subtitle={
            map
              ? `Every country and landmark seen on ${map.name}, a page each with its photos.`
              : 'Every country and landmark you’ve seen, a page each with your photos.'
          }
        >
          {passport ? (
            <p className='scrap-cover-count' data-scrapbook-count=''>
              {landmarks.length ? seenCountWords(seen.length, landmarks.length) : `${seen.length.toLocaleString('en-GB')} seen`}
            </p>
          ) : null}
          {mapId && !shownError ? (
            <p className='scrap-cover-links'>
              <Link to={mapPassportPath(mapId)} data-scrapbook-passport-link=''>
                Open the passport
              </Link>
              <Link to={mapHref}>Back to the map</Link>
            </p>
          ) : null}
          <PassportMapPicker maps={maps} mapId={mapId} onChoose={chooseMap} label='Switch scrapbook' />
        </ScrapbookCover>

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
          <PageLoading icon={<FaLandmark />} title='Opening the scrapbook…' />
        ) : showPicker ? (
          <ScrapbookBookPicker
            chosen={map?.scrapbookDesign || null}
            saving={savingBook}
            error={bookError}
            onChoose={chooseBook}
            onClose={map?.scrapbookDesign ? () => setPicking(false) : null}
          />
        ) : openIndex >= 0 ? (
          <div className='scrap-book grid' data-scrap-design={book.id}>
            <ScrapbookViewer pages={shown} index={openIndex} onIndex={turnTo} onBack={backToCards} renderPage={renderPage} />
          </div>
        ) : (
          <>
            {pages.length > 1 ? (
              <div className='scrap-book scrap-controls grid gap-4 sm:grid-cols-[minmax(0,1fr)_14rem] sm:items-end' data-scrap-design={book.id}>
                <FormField id={searchId} label='Search your pages' align='start'>
                  <TextInput
                    id={searchId}
                    type='search'
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder='A country or a landmark'
                    autoComplete='off'
                    spellCheck={false}
                  />
                </FormField>
                <FormField id={sortId} label='Sort by' align='start'>
                  <PlainOptionSelect value={sort} onChange={(e) => isScrapbookSort(e.target.value) && setSort(e.target.value)} options={SCRAPBOOK_SORTS} />
                </FormField>
              </div>
            ) : null}

            <section aria-labelledby={seenHeadingId} className='grid gap-6' data-scrap-design={book.id}>
              <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-3'>
                <h2 id={seenHeadingId} className={SECTION_HEADING}>
                  Your pages
                </h2>
                {canChooseBook ? (
                  <button type='button' className='btn-paper' onClick={() => setPicking(true)} data-scrap-change-book=''>
                    Change the book
                  </button>
                ) : null}
              </div>
              {query.trim() ? (
                <p role='status' className='ground-inset' data-scrapbook-found={shown.length}>
                  {shown.length ? `${shown.length.toLocaleString('en-GB')} of ${pages.length.toLocaleString('en-GB')} pages` : `No pages match “${query.trim()}”.`}
                </p>
              ) : null}
              {pages.length ? (
                <ul className='scrap-book scrap-cards' data-scrap-design={book.id} data-scrapbook-seen=''>
                  {shown.map((page) => (
                    <li key={page.id} data-scrap-card-kind={page.kind}>
                      {page.kind === 'country' ? (
                        <ScrapbookCountryCard page={page} onOpen={openPage} />
                      ) : (
                        <ScrapbookCard sight={page} landmark={landmarkById.get(page.landmarkId) || null} onOpen={openPage} />
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <PaperCard>
                  <p data-scrapbook-empty=''>
                    No pages yet. Mark a country you’ve been to on the map and it gets a page here, with a page for each landmark you see there.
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
                <PageLoading shape='card' icon={<FaLandmark />} title='Loading the landmarks…' />
              ) : (
                <div className='scrap-book'>
                  <div className='scrap-poster poster-look'>
                    <ScrapbookGrid landmarks={toSee} />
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

export default ScrapbookPage;
