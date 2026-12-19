import React from 'react';
import { FaCamera } from 'react-icons/fa';
// Components
import PassportBearerRequest from './PassportBearerRequest';
import PassportLeaf from './PassportLeaf';
import PassportPortrait from './PassportPortrait';
import PassportSignature from './PassportSignature';
// Utils
import { bearerRequestLines } from '@/utils/passport/bearerRequest';
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { fullName, machineLine, passportNumber } from '@/utils/passport/travellerDetails';

const LABEL = 'font-travel text-xs uppercase tracking-wide text-colour9';
const ACTION = 'underline underline-offset-2 disabled:no-underline disabled:opacity-50';

// One detail: its label, then the value (a place's name, or "Not given"); `grouped` in the
// two columns under the photo, where each label and value keep together
function Detail({ label, children, grouped = false }) {
  const pair = (
    <>
      <dt className={LABEL}>{label}</dt>
      <dd className='break-words'>{children}</dd>
    </>
  );
  return grouped ? <div className='grid content-start'>{pair}</div> : pair;
}

const placeName = (code) => (code ? countryName(code) : 'Not given');
// A photo of their own to change (uploaded or the map's), not an account's picture or initials
const hasOwnPhoto = (traveller) => ['MAP', 'UPLOAD'].includes(traveller.photo?.source);

/**
 * A travellers' page of the passport (one passport per map, everyone in it, a page each: the
 * book gives this page one traveller on a phone, two on a wide screen's spread; 29 Nov 2026):
 * each traveller laid out as a passport's holder (25 Nov
 * 2026, the user's wish: "improve passport page for user avatars and info"): their photo
 * (PassportPortrait: one uploaded for it or one of the map's photos, cropped to the box, else
 * their account's picture, else their initials; for an editor a small camera button on it opens
 * the photo dialog, 11 Dec 2026, the user's wish) with their surname and given names (27 Nov 2026, the user's wish:
 * "Passport needs first name last name"; "Not given" with no last name), nationality (27 Nov
 * 2026, the user's wish), date of birth (the map's editors only: the passport reply has it for
 * no one else) and where they were born beside it; under them, in two columns, their own home
 * (11 Dec 2026, the user's report: it was the map's, else the owner's birthplace, the same for
 * everyone), their favourite country, when they started travelling (the year of their first trip),
 * the date of issue (when they were added to the map) and a made-up passport number; then their
 * signature (drawn, else their whole name in a handwriting face). The photo keeps a passport
 * photo's shape: with every detail beside it, it stretched into a thin strip. An editor
 * (`onEditPhoto`, `onEditSignature`) adds the photo and the signature here, each only until it's
 * there (11 Dec 2026, the user's wish: "once i have uploaded a photo and signed the buttons
 * should be hidden forever, so the passport looks like a real passport. same with the photo
 * icon"): from then on they're changed under the book, in "Travellers’ details". The buttons sit
 * at the foot of each traveller's box, level on a spread whatever the signatures' heights;
 * `locked` (an unverified address) says why they can't yet.
 * Given `everyone` (all the map's travellers), a page with one traveller has the bearer's
 * request beside them on a wide screen (17 Dec 2026, the user's pick for the empty right-hand
 * page: a solo map, or a family's last spread with an odd number): PassportBearerRequest. On a
 * phone each traveller has a page alone, so there's no empty page and no request. `bookNumber`:
 * the book's own number, printed with the request. `zoom`: drawn smaller to fit a phone's
 * screen (19 Dec 2026, PassportBook); `measureZoom`: the book's hidden copy, laid out for one.
 */
function PassportPhotoPage({ travellers, pageNumber, headingId, everyone = null, bookNumber = null, onEditPhoto = null, onEditSignature = null, locked = false, zoom = 1, measureZoom = 1 }) {
  const request = everyone && travellers.length === 1 ? bearerRequestLines(everyone) : null;
  // What's still to add, per traveller: a photo of their own, a drawn signature
  const toAdd = (traveller) => ({
    photo: Boolean(onEditPhoto) && !hasOwnPhoto(traveller),
    signature: Boolean(onEditSignature) && !traveller.signature,
  });
  const anyToAdd = travellers.some((traveller) => toAdd(traveller).photo || toAdd(traveller).signature);
  return (
    <PassportLeaf pageNumber={pageNumber} labelledBy={headingId} zoom={zoom} measureZoom={measureZoom}>
      {/* Wide screens: the travellers two by two, a page each, clear of the fold; the
          machine-readable line on the left-hand page */}
      <div className='grid content-start gap-3 md:gap-5'>
        {/* For screen readers only (27 Nov 2026, the user's wish: the page needn't say it) */}
        <h2 id={headingId} className='sr-only'>
          Travellers
        </h2>
        {anyToAdd && locked ? <p className='text-sm'>Verify your email address to add photos and signatures.</p> : null}
        {/* With the bearer's request, the spread's two columns are this grid's: the traveller
            on the left-hand page, the request on the right, as tall as the traveller's box */}
        <div className={request ? 'grid gap-4 md:grid-cols-2 md:gap-x-16' : 'contents'}>
          {travellers.length ? (
            <ul className={`grid gap-4 ${request ? '' : 'md:grid-cols-2 md:gap-x-16'}`}>
              {travellers.map((traveller) => (
                // With buttons, its last row takes what's spare, so they sit at the foot of the box;
                // without (a viewer, or both done), no empty row and its gap
                <li
                  key={traveller.id}
                  className={`grid gap-3 border-2 border-colour9/50 p-3 ${toAdd(traveller).photo || toAdd(traveller).signature ? 'grid-rows-[auto_auto_auto_1fr]' : 'content-start'}`}
                  data-passport-traveller={traveller.id}
                >
                  {/* The photo box as tall as the details beside it, to their last line (24 Nov 2026,
                      the user's wish: a 3:4 box stopped a line short), and never shorter than 3:4
                      (place-self-stretch: a grid item with a ratio is otherwise placed at the start, at
                      its ratio). Up to 10rem wide, the details moved over into the room on the
                      right but kept 7rem, so "United Kingdom" stays on one line (27 Nov 2026, the
                      user's wish: it was a 6rem strip) */}
                  <div className='grid grid-cols-[minmax(0,10rem)_minmax(7rem,1fr)] gap-4'>
                    <PassportPortrait name={fullName(traveller)} photo={traveller.photo} className='col-start-1 row-start-1 aspect-[3/4] place-self-stretch' />
                    {/* The photo dialog from the photo itself (11 Dec 2026, the user's wish: "a little
                        upload photo button"), over the box's corner in the same cell; raised over the
                        box, which is positioned (relative) and would otherwise take the press. Gone
                        once they have a photo of their own */}
                    {toAdd(traveller).photo ? (
                      <button
                        type='button'
                        disabled={locked}
                        onClick={() => onEditPhoto(traveller)}
                        aria-label={`Add ${traveller.name}’s passport photo`}
                        title='Upload or choose a photo'
                        className='relative z-10 col-start-1 row-start-1 m-1.5 grid size-9 place-items-center self-end justify-self-end rounded-full border-2 border-colour9 bg-paper-cream text-colour9 shadow-paper hover:bg-colour8 disabled:opacity-50'
                        data-portrait-camera=''
                      >
                        <FaCamera aria-hidden='true' />
                      </button>
                    ) : null}
                    <dl className='grid min-w-0 content-start gap-1 text-sm' data-beside-photo=''>
                      <dt className={LABEL}>Surname</dt>
                      <dd className='break-words font-semibold' data-passport-surname=''>
                        {traveller.lastName || 'Not given'}
                      </dd>
                      <dt className={LABEL}>Given names</dt>
                      <dd className='break-words font-semibold' data-passport-given-names=''>
                        {traveller.name}
                      </dd>
                      {/* 27 Nov 2026, the user's wish: "Passport also needs nationality" */}
                      <dt className={LABEL}>Nationality</dt>
                      <dd className='break-words' data-passport-nationality=''>
                        {placeName(traveller.nationalityCode)}
                      </dd>
                      {traveller.birthDate ? <Detail label='Date of birth'>{formatDay(traveller.birthDate)}</Detail> : null}
                      <Detail label='Born in'>{placeName(traveller.birthCountryCode)}</Detail>
                    </dl>
                  </div>
                  <dl className='grid grid-cols-2 gap-x-4 gap-y-2 text-sm'>
                    <Detail grouped label='Home'>
                      {placeName(traveller.homeCountryCode)}
                    </Detail>
                    <Detail grouped label='Favourite country'>
                      {placeName(traveller.favouriteCountryCode)}
                    </Detail>
                    {traveller.travellingSince ? (
                      <Detail grouped label='Travelling since'>
                        {traveller.travellingSince.slice(0, 4)}
                      </Detail>
                    ) : null}
                    {traveller.issuedOn ? (
                      <Detail grouped label='Date of issue'>
                        {formatDay(traveller.issuedOn)}
                      </Detail>
                    ) : null}
                    <Detail grouped label='Passport no.'>
                      <span className='font-mono tracking-wider'>{passportNumber(traveller.id)}</span>
                    </Detail>
                  </dl>
                  <div className='grid gap-1 border-t border-dashed border-colour9/50 pt-2'>
                    <p className={LABEL}>Signature</p>
                    <PassportSignature name={fullName(traveller)} signature={traveller.signature} />
                  </div>
                  {toAdd(traveller).photo || toAdd(traveller).signature ? (
                    <div className='grid grid-row justify-start gap-4 self-end text-sm' data-passport-actions=''>
                      {toAdd(traveller).photo ? (
                        <button type='button' disabled={locked} onClick={() => onEditPhoto(traveller)} className={ACTION}>
                          Choose a photo
                          <span className='sr-only'> of {traveller.name}</span>
                        </button>
                      ) : null}
                      {toAdd(traveller).signature ? (
                        <button type='button' disabled={locked} onClick={() => onEditSignature(traveller)} className={ACTION}>
                          Sign
                          <span className='sr-only'> as {traveller.name}</span>
                        </button>
                      ) : null}
                    </div>
                  ) : null}
                </li>
              ))}
            </ul>
          ) : (
            <p className='text-sm'>No travellers on this map yet.</p>
          )}
          {/* Laid over a slot that adds no height of its own, so the request fills the traveller's
              box's height and never makes the spread taller (no scrollbar): on wide screens only */}
          {request ? (
            <div className='relative hidden md:block' data-bearer-slot=''>
              <PassportBearerRequest lines={request} className='absolute inset-0' />
            </div>
          ) : null}
        </div>
        {/* One line, cut off at the page's edge as a real one runs to it (11 Dec 2026, the
            user's report: its last "<<" wrapped onto a line of their own); with the bearer's
            request, the book's own number level with it on the right-hand page, in the same
            print, at the page's outer edge */}
        {travellers.length ? (
          <div className='grid md:grid-cols-2 md:gap-x-16'>
            <p aria-hidden='true' className='overflow-hidden whitespace-nowrap font-mono text-xs tracking-widest text-colour9'>
              {machineLine(travellers)}
            </p>
            {request && bookNumber ? (
              <span aria-hidden='true' className='hidden text-right font-mono text-xs tracking-widest text-colour9 md:block' data-book-serial=''>
                {bookNumber}
              </span>
            ) : null}
          </div>
        ) : null}
      </div>
    </PassportLeaf>
  );
}

export default PassportPhotoPage;
