import React from 'react';
import { FaCamera } from 'react-icons/fa';
// Components
import PassportLeaf from './PassportLeaf';
import PassportPawPrint from './PassportPawPrint';
import PassportPortrait from './PassportPortrait';
// Utils
import { animalName } from '@/utils/passport/pets';
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { machineLine, passportNumber } from '@/utils/passport/travellerDetails';

const LABEL = 'font-travel text-xs uppercase tracking-wide text-colour9';
const ACTION = 'underline underline-offset-2 disabled:no-underline disabled:opacity-50';

// One detail: its label, then the value; `grouped` in the two columns under the photo, where
// each label and value keep together (as the travellers' page)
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
// A photo of its own (uploaded for it or one of the map's), not its initials
const hasOwnPhoto = (pet) => ['MAP', 'UPLOAD'].includes(pet.photo?.source);

/**
 * A pets' page of the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"), after
 * the travellers' pages: one pet on a phone, two on a wide screen's spread, a page each, laid
 * out as the travellers' (PassportPhotoPage). Each pet as a passport's holder: its photo
 * (PassportPortrait: uploaded for it or one of the map's photos, cropped to the box, else its
 * initials; for an editor a small camera button on it), its name, what animal it is and its
 * breed ("Not given" with none), its date of birth (the map's editors only: the passport reply
 * has it for no one else) and where it was born; under them its home, the date of issue (when it
 * was added) and a made-up passport number; then, where people sign, a paw print (the user's
 * pick: PassportPawPrint). An editor (`onEditPhoto`) adds the photo here only until it's there, as
 * a traveller's; from then on it's changed under the book, in "Pets". `locked` (an unverified
 * address) says why it can't yet. A spread with one pet leaves the right-hand page empty, as a
 * real passport's. `zoom`, `measureZoom`: as the travellers' page.
 */
function PassportPetPage({ pets, pageNumber, headingId, onEditPhoto = null, locked = false, zoom = 1, measureZoom = 1 }) {
  const toAdd = (pet) => Boolean(onEditPhoto) && !hasOwnPhoto(pet);
  return (
    <PassportLeaf pageNumber={pageNumber} labelledBy={headingId} zoom={zoom} measureZoom={measureZoom}>
      <div className='grid content-start gap-3 md:gap-5'>
        {/* For screen readers only, as the travellers' page */}
        <h2 id={headingId} className='sr-only'>
          Pets
        </h2>
        {pets.some(toAdd) && locked ? <p className='text-sm'>Verify your email address to add photos.</p> : null}
        <ul className='grid gap-4 md:grid-cols-2 md:gap-x-16'>
          {pets.map((pet) => (
            // With the button, its last row takes what's spare, so it sits at the foot of the box
            <li
              key={pet.id}
              className={`grid gap-3 border-2 border-colour9/50 p-3 ${toAdd(pet) ? 'grid-rows-[auto_auto_auto_1fr]' : 'content-start'}`}
              data-passport-pet={pet.id}
            >
              <div className='grid grid-cols-[minmax(0,10rem)_minmax(7rem,1fr)] gap-4'>
                <PassportPortrait name={pet.name} photo={pet.photo} className='col-start-1 row-start-1 aspect-[3/4] place-self-stretch' />
                {toAdd(pet) ? (
                  <button
                    type='button'
                    disabled={locked}
                    onClick={() => onEditPhoto(pet)}
                    aria-label={`Add ${pet.name}’s passport photo`}
                    title='Upload or choose a photo'
                    className='relative z-10 col-start-1 row-start-1 m-1.5 grid size-9 place-items-center self-end justify-self-end rounded-full border-2 border-colour9 bg-paper-cream text-colour9 shadow-paper hover:bg-colour8 disabled:opacity-50'
                    data-portrait-camera=''
                  >
                    <FaCamera aria-hidden='true' />
                  </button>
                ) : null}
                <dl className='grid min-w-0 content-start gap-1 text-sm' data-beside-photo=''>
                  <dt className={LABEL}>Name</dt>
                  <dd className='break-words font-semibold' data-pet-name=''>
                    {pet.name}
                  </dd>
                  <dt className={LABEL}>Animal</dt>
                  <dd className='break-words' data-pet-animal=''>
                    {animalName(pet.animal)}
                  </dd>
                  <dt className={LABEL}>Breed</dt>
                  <dd className='break-words' data-pet-breed=''>
                    {pet.breed || 'Not given'}
                  </dd>
                  {pet.birthDate ? <Detail label='Date of birth'>{formatDay(pet.birthDate)}</Detail> : null}
                  <Detail label='Born in'>{placeName(pet.birthCountryCode)}</Detail>
                </dl>
              </div>
              <dl className='grid grid-cols-2 gap-x-4 gap-y-2 text-sm'>
                <Detail grouped label='Home'>
                  {placeName(pet.homeCountryCode)}
                </Detail>
                {pet.issuedOn ? (
                  <Detail grouped label='Date of issue'>
                    {formatDay(pet.issuedOn)}
                  </Detail>
                ) : null}
                <Detail grouped label='Passport no.'>
                  <span className='font-mono tracking-wider'>{passportNumber(pet.id)}</span>
                </Detail>
              </dl>
              <div className='grid gap-1 border-t border-dashed border-colour9/50 pt-2'>
                <p className={LABEL}>Paw print</p>
                <PassportPawPrint />
              </div>
              {toAdd(pet) ? (
                <div className='grid justify-start gap-4 self-end text-sm' data-passport-actions=''>
                  <button type='button' disabled={locked} onClick={() => onEditPhoto(pet)} className={ACTION}>
                    Choose a photo
                    <span className='sr-only'> of {pet.name}</span>
                  </button>
                </div>
              ) : null}
            </li>
          ))}
        </ul>
        {/* One line, cut off at the page's edge, on the left-hand page as the travellers' */}
        <div className='grid md:grid-cols-2 md:gap-x-16'>
          <p aria-hidden='true' className='overflow-hidden whitespace-nowrap font-mono text-xs tracking-widest text-colour9'>
            {machineLine(pets)}
          </p>
        </div>
      </div>
    </PassportLeaf>
  );
}

export default PassportPetPage;
