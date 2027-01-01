import React, { useId, useState } from 'react';
// API
import { createPet, deletePet, updatePet } from '@/api/travelApi';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import SavedStamp from '@/components/common/SavedStamp';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import ConfirmModal from '@/components/modals/ConfirmModal';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TextInput from '@/components/ui/TextInput';
import PassportPortrait from './PassportPortrait';
// Utils
import { ANIMAL_OPTIONS, BREED_MAX, PETS_PER_MAP } from '@/utils/passport/pets';
import { PET_DETAILS } from '@/utils/passport/passportCards';
import { HOME_COUNTRY_OPTIONS } from '@/utils/map/countries';
import { BIRTH_DATE_MIN, todayInput } from '@/utils/map/birthDates';

// The countries and Antarctica, as a traveller's birthplace and home (the server refuses a pole)
const COUNTRY_CHOICES = [{ value: '', label: 'Not set' }, ...HOME_COUNTRY_OPTIONS];
// The fields a pet's form has, each as the form keeps it ('' for none)
const FIELDS = ['name', 'animal', 'breed', 'birthDate', 'birthCountryCode', 'homeCountryCode'];

// A saved pet as its form shows it
const formOf = (pet) => ({ key: pet.id, id: pet.id, ...Object.fromEntries(FIELDS.map((field) => [field, pet[field] || ''])) });
// What the server is sent for a form's pet: the name trimmed, anything left empty as null
const bodyOf = (entry) => ({ ...Object.fromEntries(FIELDS.map((field) => [field, entry[field].trim() || null])), name: entry.name.trim() });
// Only what changed on a saved pet
const changesOf = (pet, body) => Object.fromEntries(Object.entries(body).filter(([field, value]) => (pet[field] ?? null) !== value));
// A photo of its own, uploaded or the map's
const hasOwnPhoto = (pet) => ['MAP', 'UPLOAD'].includes(pet?.photo?.source);

/** One pet's fields, its passport photo (once it's saved) and its "Remove". */
function PetFieldset({ index, entry, pet, today, locked, onChange, onRemove, onEditPhoto }) {
  const prefix = `pet-${index}`;
  const set = (field) => (e) => onChange({ ...entry, [field]: e.target.value });
  const name = entry.name.trim() || pet?.name || 'this pet';
  return (
    <fieldset className='grid gap-3 border-2 border-dashed border-poster-brown/60 px-4 py-3' data-pet-fields={entry.key}>
      <legend className='px-1 font-travel text-base uppercase tracking-wide text-colour9'>{pet?.name || 'New pet'}</legend>
      {pet && onEditPhoto ? (
        <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] items-center gap-4' data-pet-photo={pet.id}>
          <PassportPortrait name={pet.name} photo={pet.photo} className='aspect-[3/4] w-[4.5rem]' />
          <div className='grid justify-items-start gap-2'>
            <p className='text-sm font-medium'>Passport photo</p>
            <Button quiet small disabled={locked} onClick={() => onEditPhoto(pet)} ariaLabel={`${hasOwnPhoto(pet) ? 'Change' : 'Add'} ${pet.name}’s passport photo`}>
              {hasOwnPhoto(pet) ? 'Change the photo' : 'Add a photo'}
            </Button>
          </div>
        </div>
      ) : null}
      {!pet ? <p className='text-sm'>Save it first, then add its passport photo.</p> : null}
      <div className='grid gap-3 sm:grid-cols-2'>
        <FormField id={`${prefix}-name`} label='Name' required>
          <TextInput value={entry.name} onChange={set('name')} maxLength={60} autoComplete='off' required />
        </FormField>
        <FormField id={`${prefix}-animal`} label='Animal'>
          <PlainOptionSelect value={entry.animal} onChange={set('animal')} options={ANIMAL_OPTIONS} />
        </FormField>
      </div>
      <div className='grid gap-3 sm:grid-cols-2'>
        <FormField id={`${prefix}-breed`} label='Breed (optional)'>
          <TextInput value={entry.breed} onChange={set('breed')} maxLength={BREED_MAX} autoComplete='off' />
        </FormField>
        <FormField id={`${prefix}-born-on`} label='Date of birth (optional)' hint='Only the map’s editors see it.'>
          <TextInput type='date' value={entry.birthDate} onChange={set('birthDate')} min={BIRTH_DATE_MIN} max={today} autoComplete='off' />
        </FormField>
      </div>
      <div className='grid gap-3 sm:grid-cols-2'>
        <FormField id={`${prefix}-birth`} label='Born in'>
          <PlainOptionSelect value={entry.birthCountryCode} onChange={set('birthCountryCode')} options={COUNTRY_CHOICES} />
        </FormField>
        <FormField id={`${prefix}-home`} label='Home (optional)' hint='Where it lives now.'>
          <PlainOptionSelect value={entry.homeCountryCode} onChange={set('homeCountryCode')} options={COUNTRY_CHOICES} />
        </FormField>
      </div>
      <div className='grid justify-items-end'>
        <Button danger small disabled={locked && Boolean(pet)} onClick={onRemove} ariaLabel={`Remove ${name} from the passport`}>
          Remove
        </Button>
      </div>
    </fieldset>
  );
}

/**
 * "Pets" under the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; the user's
 * decisions: passport only, up to 5 a map on every plan): for the map's editors, never through a
 * share link, on the site's boarding pass as "Travellers’ details" (words
 * utils/passport/passportCards.js). Each pet's name, what animal it is, its breed, date of birth
 * (the map's editors only), where it was born and its home; a saved pet's passport photo, in the
 * passport's own dialog (`onEditPhoto(pet)`). "Add a pet" puts an empty one in the form until the
 * passport has PETS_PER_MAP; "Save pets" adds the new ones and sends only what changed on the
 * others, one after another, so a pet saved before a failure stays saved. "Remove" takes an
 * unsaved pet out of the form, and a saved one off the passport once it's confirmed.
 * `pets`: the passport's; `onChanged(pets)` hands the new list back, so the book shows it.
 * `locked`: an unverified address (every change to pets needs the email link), told why. The
 * fields fold away behind "Edit pets" ("Add a pet" with none yet), as the travellers' details.
 */
function PassportPetsCard({ mapId, pets, locked = false, onChanged, onEditPhoto = null }) {
  const headingId = useId();
  const fieldsId = useId();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(() => pets.map(formOf));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState(false);
  // A saved pet whose "Remove" was pressed, waiting for the confirm
  const [removing, setRemoving] = useState(null);
  const [newCount, setNewCount] = useState(0);
  // Read once: the passport is only ever drawn in the browser
  const [today] = useState(todayInput);
  const petOf = (entry) => (entry.id ? pets.find((p) => p.id === entry.id) ?? null : null);

  const edit = (next) => {
    setSaved(false);
    setForm(next);
  };
  const addPet = () => {
    setNewCount((n) => n + 1);
    edit([...form, { key: `new-${newCount}`, id: null, name: '', animal: 'DOG', breed: '', birthDate: '', birthCountryCode: '', homeCountryCode: '' }]);
  };
  const toggle = () => {
    // Opened with no pets: an empty one to fill in
    if (!open && !form.length) addPet();
    setOpen((was) => !was);
  };

  const save = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    const next = [...form];
    let list = pets;
    try {
      for (let i = 0; i < next.length; i += 1) {
        const entry = next[i];
        const body = bodyOf(entry);
        // New until it's saved: its form's entry then has its id, so trying again never adds it twice
        if (!entry.id) {
          const { pet: made } = await createPet(mapId, body);
          list = [...list, made];
          next[i] = formOf(made);
        } else {
          const pet = petOf(entry);
          const changes = pet ? changesOf(pet, body) : body;
          if (!Object.keys(changes).length) continue;
          const { pet: changed } = await updatePet(mapId, entry.id, changes);
          list = list.some((p) => p.id === changed.id) ? list.map((p) => (p.id === changed.id ? changed : p)) : [...list, changed];
          next[i] = formOf(changed);
        }
      }
      setSaved(true);
    } catch (err) {
      setError(err?.friendlyMessage || 'The pets couldn’t be saved.');
    } finally {
      if (list !== pets) onChanged?.(list);
      setForm(next);
      setBusy(false);
    }
  };

  const remove = async (pet) => {
    setError('');
    try {
      await deletePet(mapId, pet.id);
      onChanged?.(pets.filter((p) => p.id !== pet.id));
      setForm((list) => list.filter((entry) => entry.id !== pet.id));
    } catch (err) {
      setError(err?.friendlyMessage || 'The pet couldn’t be removed.');
    } finally {
      setRemoving(null);
    }
  };

  return (
    <BoardingPass
      kicker={PET_DETAILS.kicker}
      title={PET_DETAILS.title}
      headingId={headingId}
      headingLevel={2}
      subtitle={PET_DETAILS.subtitle}
      route={PET_DETAILS.route}
      stub={PET_DETAILS.stub}
      stamp={PET_DETAILS.stamp}
      widthClassName=''
    >
      <div className='grid gap-5' data-passport-pets=''>
        {/* In the middle while it's shut, at the right once the form is open, as the travellers'
            details: one button, so the focus stays on it */}
        <div className={`grid ${open ? 'justify-items-end' : 'justify-items-center'}`}>
          <Button quiet small={open} ariaExpanded={open} ariaControls={fieldsId} ariaLabel={open ? 'Close the pets' : undefined} onClick={toggle}>
            {open ? 'Close' : pets.length ? 'Edit pets' : 'Add a pet'}
          </Button>
        </div>
        <form id={fieldsId} hidden={!open} onSubmit={save} noValidate className='grid gap-4' aria-labelledby={headingId} data-pet-form=''>
          {locked ? <VerifyFirstNote action='add or change pets' /> : null}
          <div className='grid gap-4'>
            {form.map((entry, i) => (
              <PetFieldset
                key={entry.key}
                index={i}
                entry={entry}
                pet={petOf(entry)}
                today={today}
                locked={locked}
                onChange={(changed) => edit(form.map((e) => (e.key === entry.key ? changed : e)))}
                onRemove={() => (petOf(entry) ? setRemoving(petOf(entry)) : edit(form.filter((e) => e.key !== entry.key)))}
                onEditPhoto={onEditPhoto}
              />
            ))}
          </div>
          {form.length < PETS_PER_MAP ? (
            <Button quiet small onClick={addPet} className='justify-self-start'>
              Add a pet
            </Button>
          ) : (
            <p className='text-sm'>A passport has room for up to {PETS_PER_MAP} pets.</p>
          )}
          <InlineAlert>{error}</InlineAlert>
          {saved ? <SavedStamp /> : null}
          {form.length ? (
            <Button type='submit' busy={busy} disabled={locked}>
              Save pets
            </Button>
          ) : null}
        </form>
      </div>
      {removing ? (
        <ConfirmModal
          portal
          danger
          header={`Remove ${removing.name} from the passport?`}
          message={`${removing.name}’s page will be taken out of the passport, with its passport photo. It can’t be brought back.`}
          confirmLabel='Remove'
          onConfirm={() => remove(removing)}
          onClose={() => setRemoving(null)}
        />
      ) : null}
    </BoardingPass>
  );
}

export default PassportPetsCard;
