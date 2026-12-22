import React, { useId } from 'react';
import { IoMap } from 'react-icons/io5';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { addCountriesLabel, allOnMapWords, andList, countryLine, earlierWords, savedWords } from '@/utils/scan/scanWords';

// The photo scan, step 2 (job 17): the countries the photos were taken in. Only the ones new to
// the map are ticked to add (22 Dec 2026, the user's wish: countries already on it were offered
// "to add"); the rest are named as on the map already. "Add N countries to my map" marks the
// ticked ones visited, each with its first photo's day as its first visit, and gives a country
// already on the map the photos' earlier day where its first visit is later (`earlier`; the quick
// fill, which needs no verified email). With nothing new, it says so, and offers only that
// earlier day (`onUseDates`); Step 3 shows at once. The map: one you own or co-own. While the
// chosen map's details load (`loading`, a map just picked too: 21 Dec 2026, the user's wish),
// its dropdown stays and the site's loading stamp takes the countries' place. The body of its
// step in the scan's card (ScanStep; 22 Dec 2026).
function ScanCountriesCard({ loading = false, fresh, already, earlier, chosen, onToggle, mapId, mapOptions, onMap, saving, saved, error, onSave, onUseDates }) {
  const uid = useId();
  const mapName = mapOptions.find((option) => option.value === mapId)?.name || 'your map';

  return (
    <>
      <FormField id={`${uid}-map`} label='Add them to' align='start'>
        <PlainOptionSelect value={mapId} onChange={(e) => onMap(e.target.value)} options={mapOptions} />
      </FormField>
      {loading ? (
        <div className='grid' data-scan-map-loading>
          <PanelEmptyState busy shape='card' icon={<IoMap />} title={`Loading ${mapName}…`} />
        </div>
      ) : saved ? (
        // What it did, and no way off the page here (22 Dec 2026, the user's wish: "Open the map"
        // here led away before the photos were uploaded; Step 3's result has it)
        <div className='grid gap-2' data-scan-saved>
          <p role='status' className='font-medium'>
            {savedWords(saved)}
          </p>
        </div>
      ) : fresh.length ? (
        <NewCountries uid={uid} fresh={fresh} already={already} earlier={earlier} chosen={chosen} onToggle={onToggle} mapId={mapId} saving={saving} onSave={onSave} />
      ) : (
        <div className='grid gap-3' data-scan-all-on-map>
          <p className='font-medium'>{allOnMapWords(already)}</p>
          {earlier.length ? (
            <>
              <p className='text-sm' data-scan-earlier>
                {earlierWords(earlier).text}
              </p>
              <Button quiet busy={saving} onClick={onUseDates}>
                {earlierWords(earlier).button}
              </Button>
            </>
          ) : null}
        </div>
      )}
      <InlineAlert>{error}</InlineAlert>
    </>
  );
}

// The countries new to the map, ticked, the ones on it already named, and the button
function NewCountries({ uid, fresh, already, earlier, chosen, onToggle, mapId, saving, onSave }) {
  const picked = fresh.filter((row) => chosen.has(row.code));
  return (
    <>
      {/* One plain line over the ticks (22 Dec 2026, the user's report: "Countries (3 of 3)"
          with "All of them" and "None" made no sense to anyone) */}
      <fieldset className='grid gap-2'>
        <legend className='pb-2' data-scan-countries-hint>
          {fresh.length === 1 ? 'New to your map. Untick it if you don’t want it added.' : 'New to your map. Untick any you don’t want added.'}
        </legend>
        <ul className='grid max-h-96 divide-y divide-dashed divide-poster-brown/50 overflow-y-auto border-y-2 border-dashed border-poster-brown/50 px-1'>
          {fresh.map((row) => (
            <li key={row.code} className='py-2' data-scan-country={row.code}>
              <CheckboxInput
                id={`${uid}-${row.code}`}
                checked={chosen.has(row.code)}
                onChange={() => onToggle(row.code)}
                label={
                  <span className='grid'>
                    <span className='font-medium'>{row.name}</span>
                    <span className='text-sm opacity-80'>{countryLine(row)}</span>
                  </span>
                }
              />
            </li>
          ))}
        </ul>
      </fieldset>
      {already.length ? (
        <p className='text-sm' data-scan-already={already.map((row) => row.code).join(' ')}>
          On your map already: {andList(already.map((row) => row.name))}.
        </p>
      ) : null}
      <p className='text-sm'>
        Each one’s first visit will be the day of its first photo.
        {earlier.length ? ` ${earlierWords(earlier).text} ${earlier.length === 1 ? 'That date is' : 'Those dates are'} used too.` : ''}
      </p>
      <Button busy={saving} disabled={!picked.length || !mapId} onClick={onSave}>
        {addCountriesLabel(picked.length)}
      </Button>
    </>
  );
}

export default ScanCountriesCard;
