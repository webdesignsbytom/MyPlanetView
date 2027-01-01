import React, { useId, useState } from 'react';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import SavedStamp from '@/components/common/SavedStamp';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import TravellerFieldset from '@/components/onboarding/TravellerFieldset';
import PassportPortrait from './PassportPortrait';
import PassportSignature from './PassportSignature';
// Utils
import { saveTravellerDetails } from '@/utils/map/saveMapSetup';
import { TRAVELLER_DETAILS } from '@/utils/passport/passportCards';

// The form's copy of a traveller: every field a string, as the inputs keep them
const formOf = (t) => ({
  id: t.id,
  name: t.name || '',
  lastName: t.lastName || '',
  nationalityCode: t.nationalityCode || '',
  birthCountryCode: t.birthCountryCode || '',
  favouriteCountryCode: t.favouriteCountryCode || '',
  homeCountryCode: t.homeCountryCode || '',
  birthDate: t.birthDate || '',
});

const hasOwnPhoto = (traveller) => ['MAP', 'UPLOAD'].includes(traveller?.photo?.source);

/**
 * A traveller's passport photo and signature in their details (11 Dec 2026, the user's wishes:
 * "an image container and change image option in the travellers details section", then "people
 * can update photo and signature in the travellers details sections from then on": the passport
 * itself offers each only until it's there). Each as the passport shows it, the signature on a
 * strip of the passport's paper, and a button opening the passport's own dialog. `locked`: an
 * unverified address: both wait for the email link, as the server does (the details don't).
 */
function DetailsPassport({ traveller, onEditPhoto, onEditSignature, locked }) {
  const hasPhoto = hasOwnPhoto(traveller);
  return (
    <div className='grid gap-4 sm:grid-cols-2'>
      {onEditPhoto ? (
        <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] items-center gap-4' data-details-photo={traveller.id}>
          <PassportPortrait name={traveller.name} photo={traveller.photo} className='aspect-[3/4] w-[4.5rem]' />
          <div className='grid justify-items-start gap-2'>
            <p className='text-sm font-medium'>Passport photo</p>
            <Button quiet small disabled={locked} onClick={() => onEditPhoto(traveller)} ariaLabel={`${hasPhoto ? 'Change' : 'Add'} ${traveller.name}’s passport photo`}>
              {hasPhoto ? 'Change the photo' : 'Add a photo'}
            </Button>
          </div>
        </div>
      ) : null}
      {onEditSignature ? (
        <div className='grid content-center justify-items-start gap-2' data-details-signature={traveller.id}>
          <p className='text-sm font-medium'>Signature</p>
          {/* The passport's paper and ink, on the card's dark ground */}
          <div className='poster-look grid w-full max-w-[16rem] border border-colour9/50 bg-paper-cream px-3 py-1'>
            <PassportSignature name={traveller.name} signature={traveller.signature} className='h-10' />
          </div>
          <Button
            quiet
            small
            disabled={locked}
            onClick={() => onEditSignature(traveller)}
            ariaLabel={`${traveller.signature ? 'Sign again' : 'Sign'} as ${traveller.name}`}
          >
            {traveller.signature ? 'Sign again' : 'Sign'}
          </Button>
        </div>
      ) : null}
    </div>
  );
}

/**
 * "Travellers’ details" under the passport (27 Nov 2026, the user's wish: "below the passport we
 * should have a edit data container for the peoples info"): for the map's editors, never through
 * a share link, each traveller's first and last name, nationality, birthplace, favourite country
 * date of birth and home (11 Dec 2026: each their own), as the travellers page shows them, with the same fields as Settings
 * (TravellerFieldset). "Save details" sends only what changed (saveTravellerDetails); travellers
 * are added and taken off in Settings. `travellers` are the passport's (every traveller on the
 * map); `onSaved(saved, { birthplaceChanged })` hands the saved ones back, so the book shows them
 * (a new birthplace can bring a page, so the page reads the passport again). `locked`: an
 * unverified address: the details save all the same (1 Jan 2027, the bug hunt: as in Settings,
 * setting up a map needs no email link), but the passport photos and signatures wait for it,
 * with a note saying why. The fields fold away behind "Edit details"
 * (27 Nov 2026, the user's wish: the form was a big block under the book); closed, they're
 * kept, so what was typed is still there when it opens again. `onEditPhoto(traveller)` and
 * `onEditSignature(traveller)`: each traveller's passport photo and signature there too, opening
 * the passport's own dialogs (11 Dec 2026): the passport offers each only until it's there. On
 * the site's boarding pass (19 Dec 2026, the user's wish: "match our cool style more"; as the
 * bucket list's and the challenges' forms; words utils/passport/passportCards.js): its header
 * says what it's for, and "Edit details" opens the form under it.
 */
function PassportDetailsCard({ mapId, travellers, locked = false, onSaved, onEditPhoto = null, onEditSignature = null }) {
  const headingId = useId();
  const fieldsId = useId();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(() => travellers.map(formOf));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState(false);

  const change = (index) => (next) => {
    setSaved(false);
    setForm((list) => list.map((t, i) => (i === index ? next : t)));
  };

  const save = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const done = await saveTravellerDetails(mapId, travellers, form);
      const birthplaceChanged = done.some((t) => (travellers.find((b) => b.id === t.id)?.birthCountryCode || null) !== (t.birthCountryCode || null));
      onSaved?.(done, { birthplaceChanged });
      setSaved(true);
    } catch (err) {
      setError(err?.friendlyMessage || 'The details couldn’t be saved.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <BoardingPass
      kicker={TRAVELLER_DETAILS.kicker}
      title={TRAVELLER_DETAILS.title}
      headingId={headingId}
      headingLevel={2}
      subtitle={TRAVELLER_DETAILS.subtitle}
      route={TRAVELLER_DETAILS.route}
      stub={TRAVELLER_DETAILS.stub}
      stamp={TRAVELLER_DETAILS.stamp}
      widthClassName=''
    >
      <div className='grid gap-5'>
        {/* In the middle while it's shut, at the right once the form is open: one button, so the
            focus stays on it */}
        <div className={`grid ${open ? 'justify-items-end' : 'justify-items-center'}`}>
          <Button
            quiet
            small={open}
            ariaExpanded={open}
            ariaControls={fieldsId}
            ariaLabel={open ? 'Close the travellers’ details' : undefined}
            onClick={() => setOpen((was) => !was)}
          >
            {open ? 'Close' : 'Edit details'}
          </Button>
        </div>
        <form id={fieldsId} hidden={!open} onSubmit={save} noValidate className='grid gap-4' aria-labelledby={headingId} data-passport-details=''>
          {locked && (onEditPhoto || onEditSignature) ? <VerifyFirstNote action='add or change passport photos and signatures' /> : null}
          <div className='grid gap-4'>
            {form.map((traveller, i) => (
              <TravellerFieldset
                key={traveller.id}
                index={i}
                traveller={traveller}
                legend={travellers[i]?.name || `Traveller ${i + 1}`}
                onChange={change(i)}
                onRemove={() => {}}
                canRemove={false}
                askBirthDate
                askHome
                photo={
                  (onEditPhoto || onEditSignature) && travellers[i] ? (
                    <DetailsPassport traveller={travellers[i]} onEditPhoto={onEditPhoto} onEditSignature={onEditSignature} locked={locked} />
                  ) : null
                }
              />
            ))}
          </div>
          <InlineAlert>{error}</InlineAlert>
          {saved ? <SavedStamp /> : null}
          <Button type='submit' busy={busy}>
            Save details
          </Button>
        </form>
      </div>
    </BoardingPass>
  );
}

export default PassportDetailsCard;
