import React, { useId } from 'react';
import { IoMap } from 'react-icons/io5';
// Components
import PaperCard from '@/components/common/PaperCard';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { countsAsVisited } from '@/utils/map/visitStatus';
import { addCountriesLabel, countryLine, savedWords } from '@/utils/scan/scanWords';

// The photo scan, step 2 (job 17): the countries the photos were taken in, each with its
// photos and its first and last day, all ticked; "Add N countries to my map" marks them visited
// with the first day as the first visit (only when it's earlier than the one the map has: the
// quick fill, which needs no verified email). The map: one you own or co-own. While the chosen
// map's details load (`loading`, a map just picked too: 21 Dec 2026, the user's wish), its
// dropdown stays and the site's loading stamp takes the countries' place.
function ScanCountriesCard({ loading = false, rows, chosen, onToggle, mapId, mapOptions, onMap, visitsByCode, saving, saved, error, onSave }) {
  const uid = useId();
  const picked = rows.filter((row) => chosen.has(row.code));
  const onMapAlready = picked.filter((row) => countsAsVisited(visitsByCode?.[row.code])).length;
  const mapName = mapOptions.find((option) => option.value === mapId)?.name || 'your map';

  return (
    <PaperCard strip title='The countries in your photos' titleId={`${uid}-title`} kicker='Step 2'>
      <FormField id={`${uid}-map`} label='Add them to' align='start'>
        <PlainOptionSelect value={mapId} onChange={(e) => onMap(e.target.value)} options={mapOptions} />
      </FormField>
      {loading ? (
        <div className='grid' data-scan-map-loading>
          <PanelEmptyState busy shape='card' icon={<IoMap />} title={`Loading ${mapName}…`} />
        </div>
      ) : (
        <CountryChoices
          uid={uid}
          rows={rows}
          chosen={chosen}
          picked={picked}
          onMapAlready={onMapAlready}
          onToggle={onToggle}
          mapId={mapId}
          visitsByCode={visitsByCode}
          saving={saving}
          saved={saved}
          onSave={onSave}
        />
      )}
      <InlineAlert>{error}</InlineAlert>
    </PaperCard>
  );
}

// The countries to tick, what adding them does, and the button (or what it did)
function CountryChoices({ uid, rows, chosen, picked, onMapAlready, onToggle, mapId, visitsByCode, saving, saved, onSave }) {
  return (
    <>
      {/* One plain line over the ticks (22 Dec 2026, the user's report: "Countries (3 of 3)"
          with "All of them" and "None" made no sense to anyone) */}
      <fieldset className='grid gap-2'>
        <legend className='pb-2' data-scan-countries-hint>
          Untick any country you don’t want added to your map.
        </legend>
        <ul className='grid max-h-96 divide-y divide-dashed divide-poster-brown/50 overflow-y-auto border-y-2 border-dashed border-poster-brown/50 px-1'>
          {rows.map((row) => (
            <li key={row.code} className='py-2' data-scan-country={row.code}>
              <CheckboxInput
                id={`${uid}-${row.code}`}
                checked={chosen.has(row.code)}
                onChange={() => onToggle(row.code)}
                label={
                  <span className='grid'>
                    <span className='font-medium'>
                      {row.name}
                      {countsAsVisited(visitsByCode?.[row.code]) ? <span className='text-sm font-normal opacity-80'> · on your map</span> : null}
                    </span>
                    <span className='text-sm opacity-80'>{countryLine(row)}</span>
                  </span>
                }
              />
            </li>
          ))}
        </ul>
      </fieldset>

      <p className='text-sm'>
        Each one’s first visit is the day of its first photo, unless your map has an earlier day.
        {onMapAlready
          ? ` ${onMapAlready === 1 ? 'One is' : `${onMapAlready} are`} on your map already: ${onMapAlready === 1 ? 'it keeps' : 'they keep'} how ${onMapAlready === 1 ? 'it’s' : 'they’re'} marked.`
          : ''}
      </p>

      {saved ? (
        // What it did, and no way off the page here (22 Dec 2026, the user's wish: "Open the map"
        // here led away before the photos were uploaded; Step 3's result has it)
        <div className='grid gap-2' data-scan-saved>
          <p role='status' className='font-medium'>
            {savedWords(saved)}
          </p>
        </div>
      ) : (
        <Button busy={saving} disabled={!picked.length || !mapId} onClick={onSave}>
          {addCountriesLabel(picked.length)}
        </Button>
      )}
    </>
  );
}

export default ScanCountriesCard;
