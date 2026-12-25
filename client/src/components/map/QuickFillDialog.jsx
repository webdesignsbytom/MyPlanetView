import React, { useId, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Api
import { quickFillVisits } from '@/api/travelApi';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import CheckboxInput from '@/components/ui/CheckboxInput';
import RadioInput from '@/components/ui/RadioInput';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { CONTINENT_LABELS, COUNTRY_BY_CODE, countriesOnMap } from '@/utils/map/countries';
import { countsAsVisited } from '@/utils/map/visitStatus';
import { trackCountriesMarked } from '@/utils/analytics/siteActions';
import { plural } from '@/utils/functions/plural';

const CONTINENT_ORDER = ['EUROPE', 'ASIA', 'AFRICA', 'NORTH_AMERICA', 'SOUTH_AMERICA', 'OCEANIA', 'ANTARCTICA'];
const plain = (text) => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// Every country on this map (a split UK's nations in its place) and Antarctica, by continent
function placesByContinent(splitUk) {
  const places = [...countriesOnMap(splitUk), COUNTRY_BY_CODE.AQ].filter(Boolean);
  return CONTINENT_ORDER.map((continent) => ({
    continent,
    label: CONTINENT_LABELS[continent],
    places: places.filter((place) => place.continent === continent).sort((a, b) => a.name.localeCompare(b.name)),
  })).filter((group) => group.places.length);
}

/**
 * "Where have you been?" (22 Nov 2026, the user's wish: the map starts full instead of empty):
 * every country by continent with a tick box, to colour in many at once. The map offers it
 * once, the first time it loads with few countries on it (MapExperience), and the country
 * list any time after; it's always optional. "Tick them as" (14 Dec 2026, the user's wish):
 * Visited or Lived there, each tick keeping the one chosen when it was ticked, so one pass
 * can do both, a lived one saying so by its name. Countries already visited or lived in are
 * ticked and fixed (nothing is taken off here); a "want to go" one ticked becomes visited or
 * lived in. The owner or a co-owner; it needs no verified email (POST
 * /maps/:mapId/visits/quick-fill, `livedCodes` those lived in). Portalled. `onSaved(added,
 * ticked)` after the countries are saved, `ticked` each `{ code, status }` in the order ticked
 * (the map celebrates each new one, 22 Dec 2026); `first` words it for the first time.
 */
function QuickFillDialog({ mapId, splitUk = false, visitsByCode, first = false, onSaved, onClose }) {
  const uid = useId();
  const groups = useMemo(() => placesByContinent(splitUk), [splitUk]);
  // Each ticked country's status: VISITED or LIVED, as "Tick them as" was when it was ticked
  const [chosen, setChosen] = useState(() => new Map());
  const [tickAs, setTickAs] = useState('VISITED');
  const [query, setQuery] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const onMap = (code) => countsAsVisited(visitsByCode?.[code]);
  const wanted = plain(query.trim());

  const toggle = (code, on) =>
    setChosen((was) => {
      const next = new Map(was);
      if (on) next.set(code, tickAs);
      else next.delete(code);
      return next;
    });

  const save = async () => {
    setBusy(true);
    setError('');
    try {
      const codes = [...chosen.keys()];
      const lived = codes.filter((code) => chosen.get(code) === 'LIVED');
      const { added } = await quickFillVisits(mapId, codes, null, lived);
      if (codes.length > lived.length) trackCountriesMarked({ status: 'VISITED', count: codes.length - lived.length, method: 'quick_fill' });
      if (lived.length) trackCountriesMarked({ status: 'LIVED', count: lived.length, method: 'quick_fill' });
      await onSaved?.(
        added,
        codes.map((code) => ({ code, status: chosen.get(code) })),
      );
      onClose();
    } catch (err) {
      setError(err.friendlyMessage || 'Your countries couldn’t be saved. Please try again.');
      setBusy(false);
    }
  };

  const count = chosen.size;
  return createPortal(
    <Modal title='Where have you been?' onClose={onClose} wide fill>
      <p className='text-sm'>
        {first ? 'Your map is ready. ' : ''}Tick the countries you’ve already been to and they’re added to your map. For the places
        you’ve lived, choose “Lived there” before ticking them.{' '}
        {first ? 'Skip it if you like: you can tick more any time from the country list.' : ''}
      </p>
      {/* The search and the buttons stay put while the list scrolls under them */}
      <div className='sticky -top-5 z-10 -mx-5 grid gap-3 border-b-2 border-dashed border-poster-brown/50 bg-paper-cream px-5 pb-3 pt-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end'>
        {/* What a tick marks; each tick keeps the one it was made with */}
        <div
          role='radiogroup'
          aria-labelledby={`${uid}-as`}
          className='grid grid-cols-[auto_auto_auto] items-start justify-start gap-x-4 sm:col-span-2'
          data-quick-fill-as={tickAs}
        >
          <p id={`${uid}-as`} className='font-semibold'>
            Tick them as
          </p>
          <RadioInput
            id={`${uid}-as-visited`}
            name={`${uid}-as`}
            value='VISITED'
            checked={tickAs === 'VISITED'}
            disabled={busy}
            onChange={() => setTickAs('VISITED')}
            label='Visited'
          />
          <RadioInput
            id={`${uid}-as-lived`}
            name={`${uid}-as`}
            value='LIVED'
            checked={tickAs === 'LIVED'}
            disabled={busy}
            onChange={() => setTickAs('LIVED')}
            label='Lived there'
          />
        </div>
        <FormField id={`${uid}-find`} label='Find a country' align='start'>
          <TextInput type='search' value={query} onChange={(e) => setQuery(e.target.value)} autoComplete='off' />
        </FormField>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-3'>
          <Button busy={busy} disabled={!count} onClick={save}>
            {count ? `Add ${plural(count, 'country', 'countries')} to my map` : 'Add them to my map'}
          </Button>
          <Button quiet onClick={onClose}>
            {first ? 'Skip' : 'Cancel'}
          </Button>
        </div>
        {error ? (
          <p role='alert' className='text-sm font-medium text-status-critical'>
            {error}
          </p>
        ) : null}
      </div>

      {groups.map((group) => {
        const shown = wanted ? group.places.filter((place) => plain(place.name).includes(wanted)) : group.places;
        if (!shown.length) return null;
        return (
          <fieldset key={group.continent} className='grid gap-2' data-quick-fill-continent={group.continent}>
            <legend className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>{group.label}</legend>
            <div className='grid gap-x-4 gap-y-1.5 sm:grid-cols-2 lg:grid-cols-3'>
              {shown.map((place) => {
                const already = onMap(place.code);
                const lived = !already && chosen.get(place.code) === 'LIVED';
                return (
                  <CheckboxInput
                    key={place.code}
                    id={`${uid}-${place.code}`}
                    checked={already || chosen.has(place.code)}
                    disabled={already || busy}
                    onChange={(e) => toggle(place.code, e.target.checked)}
                    label={already ? `${place.name} (on your map)` : lived ? `${place.name} (lived there)` : place.name}
                    wrapperClassName={lived ? 'text-poster-red-deep' : ''}
                  />
                );
              })}
            </div>
          </fieldset>
        );
      })}
      {wanted && !groups.some((group) => group.places.some((place) => plain(place.name).includes(wanted))) ? (
        <p className='text-sm'>No country is called that.</p>
      ) : null}
    </Modal>,
    document.body,
  );
}

export default QuickFillDialog;
