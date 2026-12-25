import React, { useId, useMemo } from 'react';
// Components
import Button from '@/components/common/Button';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { countryOptionsFor } from '@/utils/map/countries';
import { chosenPlace } from '@/utils/scan/photoScan';
import { count, countryLine, folderName } from '@/utils/scan/scanWords';
import { pluralWord } from '@/utils/functions/plural';

const NOT_SURE = 'Not sure: leave them out';

// The photo scan's photos with no location (21 Dec 2026, the user's wish: "have them upload a
// folder and ask them to select a country. so they can find all the ones from france and upload
// just them"): each folder they're in, with its photos and days, and a country for all of them
// at once. A folder given one joins the countries found (step 2: its first photo's day its first
// visit) and its photos upload there (step 3). "Not sure" leaves a folder out, as to start with.
// The places are this map's (a UK nation on a map that splits the UK), as the uploader offers.
// The body of its step in the scan's card (ScanStep; 22 Dec 2026), "Done" (`onDone`) going on,
// off (`canGoOn` false) while there's nothing to go on with: no photos found with a place, none given one.
function ScanUnplacedCard({ folders, places, splitUk, onChoose, canGoOn = true, onDone }) {
  const uid = useId();
  const options = useMemo(() => [{ value: '', label: NOT_SURE }, ...countryOptionsFor(splitUk)], [splitUk]);
  const total = folders.reduce((n, row) => n + row.count, 0);
  const given = folders.filter((row) => chosenPlace(places[row.folder], splitUk)).reduce((n, row) => n + row.count, 0);

  return (
    <div className='grid gap-4' data-scan-unplaced>
      <p>
        {total === 1 ? 'This photo doesn’t' : `These ${count(total, 'photo')} don’t`} say where {pluralWord(total, 'it was', 'they were')} taken.
        Choose the country each folder’s photos are from and they’re added with the rest: the country goes on your map from the day
        of its first photo, and the photos can be uploaded to it.
      </p>
      <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/60 border-y border-dashed border-atlas-gold-muted/60'>
        {folders.map((row, index) => {
          const id = `${uid}-folder-${index}`;
          return (
            <li key={row.folder} className='grid gap-2 py-3 sm:grid-cols-[minmax(0,1fr)_16rem] sm:items-center' data-scan-unplaced-folder={row.folder}>
              <span className='grid'>
                <label htmlFor={id} className='font-medium break-words'>
                  {folderName(row.folder)}
                </label>
                <span id={`${id}-line`} className='text-sm opacity-80'>
                  {countryLine(row)}
                </span>
              </span>
              <PlainOptionSelect
                id={id}
                value={chosenPlace(places[row.folder], splitUk)}
                onChange={(e) => onChoose(row.folder, e.target.value)}
                options={options}
                ariaDescribedBy={`${id}-line`}
              />
            </li>
          );
        })}
      </ul>
      <p className='text-sm' role='status' data-scan-unplaced-given={given}>
        {given ? `${given.toLocaleString('en-GB')} of ${count(total, 'photo')} given a country.` : 'None given a country yet.'}
      </p>
      {/* Choosing countries has no end of its own: "Done" goes on to the countries (22 Dec 2026) */}
      {canGoOn ? null : (
        <p className='text-sm' data-scan-unplaced-none>
          Give a folder its country to go on: none of these photos say where they were taken.
        </p>
      )}
      <Button onClick={onDone} disabled={!canGoOn}>
        Done
      </Button>
    </div>
  );
}

export default ScanUnplacedCard;
