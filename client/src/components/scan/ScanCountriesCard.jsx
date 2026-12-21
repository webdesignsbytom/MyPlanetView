import React, { useId } from 'react';
import { Link } from 'react-router-dom';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { mapPath } from '@/utils/constants/routes';
import { countsAsVisited } from '@/utils/map/visitStatus';
import { colourInLabel, countryLine, savedWords } from '@/utils/scan/scanWords';

// The photo scan, step 2 (job 17): the countries the photos were taken in, each with its
// photos and its first and last day, all ticked; "Colour in N countries" marks them visited
// with the first day as the first visit (only when it's earlier than the one the map has: the
// quick fill, which needs no verified email). The map: one you own or co-own.
function ScanCountriesCard({ rows, chosen, onToggle, onAll, mapId, mapOptions, onMap, visitsByCode, saving, saved, error, onSave }) {
  const uid = useId();
  const picked = rows.filter((row) => chosen.has(row.code));
  const onMapAlready = picked.filter((row) => countsAsVisited(visitsByCode?.[row.code])).length;

  return (
    <PaperCard strip title='The countries in your photos' titleId={`${uid}-title`} kicker='Step 2'>
      <FormField id={`${uid}-map`} label='Colour them in on' align='start'>
        <PlainOptionSelect value={mapId} onChange={(e) => onMap(e.target.value)} options={mapOptions} />
      </FormField>

      <fieldset className='grid gap-2'>
        <legend className='pb-2 font-medium'>
          Countries ({picked.length} of {rows.length})
        </legend>
        <div className='grid grid-cols-2 gap-2'>
          <Button small quiet onClick={() => onAll(true)}>
            All of them
          </Button>
          <Button small quiet onClick={() => onAll(false)}>
            None
          </Button>
        </div>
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
        <div className='grid gap-2' data-scan-saved>
          <p role='status' className='font-medium'>
            {savedWords(saved)}
          </p>
          <Link to={mapPath(saved.mapId)} className='btn-paper justify-self-start'>
            Open the map
          </Link>
        </div>
      ) : (
        <Button busy={saving} disabled={!picked.length || !mapId} onClick={onSave}>
          {colourInLabel(picked.length)}
        </Button>
      )}
      <InlineAlert>{error}</InlineAlert>
    </PaperCard>
  );
}

export default ScanCountriesCard;
