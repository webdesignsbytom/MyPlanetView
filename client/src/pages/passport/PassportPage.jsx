import React, { Suspense, lazy, useCallback, useEffect, useId, useMemo, useState } from 'react';
import { Link, generatePath, useLocation, useNavigate, useParams } from 'react-router-dom';
// Api
import { getPassport, updateMap } from '@/api/travelApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useDefaultMap, { pickDefaultMap } from '@/hooks/useDefaultMap';
import useRememberLastMap from '@/hooks/useRememberLastMap';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Constants
import {
  MAP_PAGE_URL,
  MAP_PASSPORT_PAGE_URL,
  PASSPORT_PAGE_URL,
  SHARED_PAGE_URL,
  SHARED_PASSPORT_PAGE_URL,
  WELCOME_PAGE_URL,
  mapPassportPath,
  mapPath,
  mapScrapbookPath,
} from '@/utils/constants/routes';
// Utils
import { myMaps } from '@/utils/map/mapListCache';
import { rememberLastMap } from '@/utils/map/lastMap';
import { NAVY_PILL, NAVY_PILL_ICON } from '@/utils/layout/navyPill';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PassportLoading from '@/components/passport/PassportLoading';
import PassportBook from '@/components/passport/PassportBook';
import PassportCoverPicker from '@/components/passport/PassportCoverPicker';
import PassportDetailsCard from '@/components/passport/PassportDetailsCard';
import PassportPetsCard from '@/components/passport/PassportPetsCard';
import PassportMapPicker from '@/components/passport/PassportMapPicker';
import PassportHero from '@/components/passport/PassportHero';
import { BinocularsIcon, MapIcon } from '@/components/bucketList/bucketIcons';

// Opened from a stamp, and only then fetched
const PhotoViewer = lazy(() => import('@/components/photos/PhotoViewer'));
// A traveller's photo and signature (25 Nov 2026), fetched when one is opened
const TravellerPhotoDialog = lazy(() => import('@/components/passport/TravellerPhotoDialog'));
const TravellerSignatureDialog = lazy(() => import('@/components/passport/TravellerSignatureDialog'));

/**
 * A map's passport (docs/API.md, "Passport"): /maps/:mapId/passport for anyone with a role
 * on the map, /shared/:code/passport through a map's share link (read only, whoever opens
 * it). Nobody picks a stamp's photo here (24 Nov 2026, the user's wish): each shows its
 * earliest, or one picked before then.
 * One passport per map, everyone on it in the one book (29 Nov 2026, the user's decision: "you
 * dont get individual passports for everyone in the family map, they all share one"), each
 * traveller on a page of their own, parents first (PassportBook). "Whose passport" (21 Nov 2026)
 * went with it.
 * Opened from a celebration's "Open passport" (24 Nov 2026, the user's wish), the link's state
 * names the place (`openAt`): the book opens from its cover straight to that place's page.
 * The map's editors give each traveller a passport photo and a signature on the travellers page
 * (25 Nov 2026, the user's wish: TravellerPhotoDialog, TravellerSignatureDialog); never through
 * a share link, and an unverified address is told why it can't yet. The owner and co-owners
 * choose the cover's colour (26 Nov 2026, the user's wish: PassportCoverPicker) and its lettering,
 * gold or silver (27 Nov 2026, the user's wish) under the book,
 * shown at once and put back if it can't be saved; never through a share link. The map's editors
 * change each traveller's details under the book (27 Nov 2026, the user's wish: PassportDetailsCard):
 * shown at once, and the passport read again when a birthplace changed (it can bring a page).
 * /passport (3 Dec 2026, the user's wish: the site bar's "Passport" when signed in, in Pricing's
 * place) is your own map's, found as /map finds it (useDefaultMap); since 14 Dec 2026 (the
 * user's wish: "if i have a map selected from the map page, that should be the passport that
 * shows up first") the map you last had open on the map page instead, while it's still one you
 * can open (utils/map/lastMap.js). "Switch passport" (PassportMapPicker; the same day, the
 * user's wish: a solo map and a couple's) moves to any map you can open: on /passport in place,
 * remembered as the last map, on a map's own address to that map's passport. Never through a
 * share link. Whichever map's passport opens is remembered as the last map (16 Dec 2026, the
 * user's wish: one map site wide), so /map and the other pages open it too.
 * The map's pets (1 Jan 2027, the user's wish: "Add a pet to the passport") have pages of their
 * own after the travellers' (PassportPetPage), and the map's editors add, change and take them
 * off under the book (PassportPetsCard), each pet's photo in the travellers' photo dialog; never
 * through a share link, and an unverified address is told why it can't yet.
 */
function PassportPage() {
  const { mapId: routeMapId, code } = useParams();
  const shareCode = code || null;
  const ownMap = !routeMapId && !shareCode;
  const { user } = useAuth();
  const userId = user?.id || null;
  const navigate = useNavigate();
  const defaultMap = useDefaultMap(ownMap);
  // Every map you can open: for the picker, and to check the last map opened is still yours
  // (useDefaultMap's list, the one request: myMaps hands both the same answer)
  const [maps, setMaps] = useState(() => (shareCode || !userId ? null : (myMaps.peek?.(userId) ?? null)));
  useEffect(() => {
    if (shareCode || !userId) return undefined;
    let cancelled = false;
    myMaps.load(userId).then(
      (list) => {
        if (!cancelled) setMaps(list);
      },
      () => {}, // the picker isn't shown; /passport says why itself (useDefaultMap)
    );
    return () => {
      cancelled = true;
    };
  }, [shareCode, userId]);
  // /passport: the map chosen here, else your map as every page finds it (useDefaultMap: the map
  // you last had open, while the list still has it, else your default map)
  const [chosen, setChosen] = useState(null);
  const ownPick = chosen || defaultMap.mapId;
  const mapId = routeMapId || ownPick;
  const openAt = useLocation().state?.openAt ?? null;
  const headingId = useId();
  const linesId = useId();
  const [passport, setPassport] = useState(null);
  const [error, setError] = useState(null);
  const [photoId, setPhotoId] = useState(null);
  // A traveller's photo or signature being changed, or a pet's photo: { kind: 'photo'|'signature'|'petPhoto', traveller }
  const [editing, setEditing] = useState(null);
  const mustVerifyEmail = useMustVerifyEmail();
  const [cover, setCover] = useState({ busy: false, error: '' });
  // Goes up to read the passport again (a traveller's new birthplace can bring a page)
  const [version, setVersion] = useState(0);

  // Another map: start afresh
  useEffect(() => {
    setPassport(null);
  }, [mapId, shareCode]);

  useEffect(() => {
    // /passport: not until your map is known
    if (!shareCode && !mapId) return undefined;
    let cancelled = false;
    setError(null);
    getPassport(shareCode ? { shareCode } : { mapId })
      .then(({ passport: loaded }) => {
        if (!cancelled) setPassport(loaded);
      })
      .catch((err) => {
        if (cancelled) return;
        setPassport(null);
        if (err.response?.status !== 404) setError(err.friendlyMessage || 'The passport could not be opened.');
        else if (shareCode) setError('This link doesn’t work. It may have been reset, or sharing may have been turned off.');
        else setError('This map doesn’t exist, or it hasn’t been shared with you.');
      });
    return () => {
      cancelled = true;
    };
  }, [mapId, shareCode, version]);

  // The map whose passport is open is the one every page with no map in its address opens
  useRememberLastMap(passport && !shareCode ? passport.map.id : null);

  const openPhoto = useCallback((id) => setPhotoId(id), []);
  const canEditTravellers = Boolean(passport?.map.canEdit) && !shareCode;
  const travellerEdit = useMemo(
    () =>
      canEditTravellers
        ? {
            onEditPhoto: (traveller) => setEditing({ kind: 'photo', traveller }),
            onEditSignature: (traveller) => setEditing({ kind: 'signature', traveller }),
            locked: mustVerifyEmail,
          }
        : null,
    [canEditTravellers, mustVerifyEmail],
  );
  // A pet's photo from its page in the book, as a traveller's (1 Jan 2027)
  const petEdit = useMemo(
    () => (canEditTravellers ? { onEditPhoto: (pet) => setEditing({ kind: 'petPhoto', traveller: pet }), locked: mustVerifyEmail } : null),
    [canEditTravellers, mustVerifyEmail],
  );
  // The cover's colour or lettering (`field`: passportColour, passportLettering): on the book at
  // once, saved on the map, put back if it can't be
  const chooseCover = useCallback(
    async (field, value) => {
      const before = passport?.map[field] ?? null;
      const setValue = (next) => setPassport((current) => (current ? { ...current, map: { ...current.map, [field]: next } } : current));
      setValue(value);
      setCover({ busy: true, error: '' });
      try {
        await updateMap(passport.map.id, { [field]: value });
        setCover({ busy: false, error: '' });
      } catch (err) {
        setValue(before);
        setCover({ busy: false, error: err?.friendlyMessage || 'The cover couldn’t be saved.' });
      }
    },
    [passport],
  );

  // The traveller as saved, in the book at once
  const travellerSaved = useCallback((saved) => {
    const merge = (list) => list.map((t) => (t.id === saved.id ? { ...t, ...saved } : t));
    setPassport((current) => (current ? { ...current, travellers: merge(current.travellers) } : current));
  }, []);
  // The pets as saved (the pets card's list, or one pet's new photo), in the book at once
  const petsChanged = useCallback((pets) => setPassport((current) => (current ? { ...current, pets } : current)), []);
  const petSaved = useCallback(
    (saved) => setPassport((current) => (current ? { ...current, pets: (current.pets ?? []).map((p) => (p.id === saved.id ? saved : p)) } : current)),
    [],
  );
  // The details card's saves: in the book at once; a new birthplace, the passport read again
  const detailsSaved = useCallback(
    (saved, { birthplaceChanged }) => {
      for (const traveller of saved) travellerSaved(traveller);
      if (birthplaceChanged) setVersion((v) => v + 1);
    },
    [travellerSaved],
  );
  // Another map's passport: remembered as the last map, and on a map's own address its own
  const chooseMap = useCallback(
    (id) => {
      if (id === mapId) return;
      rememberLastMap(userId, id);
      if (routeMapId) navigate(mapPassportPath(id));
      else setChosen(id);
    },
    [mapId, userId, routeMapId, navigate],
  );
  // Back to the map the passport is of: /map for your main map
  const mainMapId = maps ? pickDefaultMap(maps)?.id || null : null;
  const ownBack = ownPick && mainMapId && ownPick !== mainMapId ? mapPath(ownPick) : MAP_PAGE_URL;
  const backTo = shareCode ? generatePath(SHARED_PAGE_URL, { code: shareCode }) : routeMapId ? mapPath(routeMapId) : ownBack;
  // /passport: the map list's own trouble, or no map at all; a remembered map that fails is only
  // an error once the list has confirmed it (it may pick another)
  const lookupError = ownMap && !passport ? (defaultMap.noMap ? 'You don’t have a map yet.' : defaultMap.error) : null;
  const shownError = lookupError || (!ownMap || defaultMap.confirmed ? error : null);
  const pageRoute = shareCode ? SHARED_PASSPORT_PAGE_URL : ownMap ? PASSPORT_PAGE_URL : MAP_PASSPORT_PAGE_URL;

  return (
    <>
      <AppPageHead route={pageRoute} title={passport ? `${passport.map.name}: passport` : undefined} />
      {/* The bucket list's top across the page, "Switch passport" in it (19 Dec 2026, the user's
          wish), then the book and its cards as wide as they were */}
      <AppPageShell
        width='max-w-[104rem]'
        mainProps={{ 'aria-labelledby': headingId, 'aria-describedby': linesId, 'aria-busy': !passport && !shownError ? 'true' : undefined }}
      >
        <PassportHero headingId={headingId} linesId={linesId} title={passport?.map.name || 'Passport'}>
          {shareCode ? null : <PassportMapPicker maps={maps} mapId={mapId} onChoose={chooseMap} />}
          {/* The bucket list's navy pills (19 Dec 2026, the user's wish: "replace these buttons
              with buttons like on the bucketlist page"): the whole width on a phone, side by side
              where the two fit across the words (44rem), one over the other beside the prints from
              lg, where the words' column is narrower than the pair, and side by side again from 2xl
              (25 Dec 2026: "Scrapbook: every landmark seen" pushed the pair, and the title's box
              with it, over the prints) */}
          <div
            className='grid w-full gap-3 sm:w-auto min-[44rem]:grid-flow-col min-[44rem]:auto-cols-max lg:grid-flow-row 2xl:grid-flow-col'
            data-passport-links=''
          >
            <Link to={backTo} data-back-to-map='' className={NAVY_PILL}>
              <MapIcon className={NAVY_PILL_ICON} />
              Back to the map
            </Link>
            {/* The map's scrapbook, a page of its own outside the book (15 Dec 2026, the user's wish) */}
            {!shareCode && mapId ? (
              <Link to={mapScrapbookPath(mapId)} data-scrapbook-link='' className={NAVY_PILL}>
                <BinocularsIcon className={NAVY_PILL_ICON} />
                Scrapbook: every landmark seen
              </Link>
            ) : null}
          </div>
        </PassportHero>

        <div className='grid w-full min-w-0 max-w-4xl justify-self-center gap-6 pt-4 lg:pt-8' data-passport-content=''>
          {shownError ? (
            <PaperCard>
              <InlineAlert>{shownError}</InlineAlert>
              {ownMap && defaultMap.noMap ? (
                <Link to={WELCOME_PAGE_URL} className='btn-poster justify-self-start'>
                  Set up my map
                </Link>
              ) : null}
            </PaperCard>
          ) : null}
          {/* A passport's shape, the ring turning round a passport stamp (16 Dec 2026, the user's
              wish: as the photo album's, not a card with a spinner) */}
          {!passport && !shownError ? <PassportLoading /> : null}
          {passport ? (
            <PassportBook
              passport={passport}
              onOpenPhoto={openPhoto}
              openAt={typeof openAt === 'string' ? openAt : null}
              travellerEdit={travellerEdit}
              petEdit={petEdit}
            />
          ) : null}
          {passport && canEditTravellers ? (
            <PassportDetailsCard
              key={passport.map.id}
              mapId={passport.map.id}
              travellers={passport.travellers}
              locked={mustVerifyEmail}
              onSaved={detailsSaved}
              onEditPhoto={travellerEdit?.onEditPhoto ?? null}
              onEditSignature={travellerEdit?.onEditSignature ?? null}
            />
          ) : null}
          {passport && canEditTravellers ? (
            <PassportPetsCard
              // Its own key beside the details card's: afresh for another map
              key={`pets-${passport.map.id}`}
              mapId={passport.map.id}
              pets={passport.pets ?? []}
              locked={mustVerifyEmail}
              onChanged={petsChanged}
              onEditPhoto={petEdit?.onEditPhoto ?? null}
            />
          ) : null}
          {/* Its own card, in the boarding pass's look (19 Dec 2026) */}
          {passport?.map.canChooseCover && !shareCode ? (
            <PassportCoverPicker
              value={passport.map.passportColour ?? null}
              lettering={passport.map.passportLettering ?? null}
              plan={passport.map.plan}
              onChange={(colour) => chooseCover('passportColour', colour)}
              onLetteringChange={(lettering) => chooseCover('passportLettering', lettering)}
              busy={cover.busy}
              error={cover.error}
            />
          ) : null}
        </div>
      </AppPageShell>

      {photoId ? (
        <Suspense fallback={null}>
          <PhotoViewer photoId={photoId} shareCode={shareCode} onClose={() => setPhotoId(null)} />
        </Suspense>
      ) : null}
      {editing && passport ? (
        <Suspense fallback={null}>
          {editing.kind === 'photo' ? (
            <TravellerPhotoDialog mapId={passport.map.id} traveller={editing.traveller} onSaved={travellerSaved} onClose={() => setEditing(null)} />
          ) : editing.kind === 'petPhoto' ? (
            <TravellerPhotoDialog forPet mapId={passport.map.id} traveller={editing.traveller} onSaved={petSaved} onClose={() => setEditing(null)} />
          ) : (
            <TravellerSignatureDialog mapId={passport.map.id} traveller={editing.traveller} onSaved={travellerSaved} onClose={() => setEditing(null)} />
          )}
        </Suspense>
      ) : null}
    </>
  );
}

export default PassportPage;
