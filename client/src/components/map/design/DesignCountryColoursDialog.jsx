import React, { useId, useMemo, useState } from 'react';
// Icons
import { FaUndoAlt } from 'react-icons/fa';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import DesignCountryRow from './DesignCountryRow';
// Utils
import { usualColourToken } from '@/utils/map/mapDesign';

// "São Tomé" found by "sao tome"
const plain = (text) => text.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();

/**
 * Every place's own colour, in a dialog over Settings (18 Dec 2026, the user's choice: the list
 * is about 230 rows, too long for Settings' columns): a search, a colour picker each, and a way
 * back to the map style's own colours for all of them ("Reset every country", with the reset
 * icon). `places` are the places the map draws (colourablePlaces), `colours` the design's,
 * `usual` the style's colours by token.
 */
function DesignCountryColoursDialog({ places, colours, usual, coloured, onChange, onResetAll, onClose }) {
  const uid = useId();
  const [search, setSearch] = useState('');
  const listed = useMemo(() => {
    const wanted = plain(search.trim());
    return wanted ? places.filter((place) => plain(place.name).includes(wanted)) : places;
  }, [places, search]);

  return (
    <Modal title='Country colours' onClose={onClose}>
      <div className='grid gap-3' data-country-colours-dialog=''>
        <FormField id={`${uid}-search`} label='Find a country' align='start'>
          <TextInput type='search' value={search} onChange={(e) => setSearch(e.target.value)} autoComplete='off' />
        </FormField>
        {listed.length ? (
          <ul aria-label='Country colours' className='grid border-y-2 border-dashed border-poster-brown/50 px-1'>
            {listed.map((place) => (
              <DesignCountryRow
                key={place.code}
                code={place.code}
                name={place.name}
                colour={colours[place.code] ?? null}
                usual={usual[usualColourToken(place.code)]}
                onChange={onChange}
              />
            ))}
          </ul>
        ) : (
          <p className='text-sm'>No country is called that.</p>
        )}
        {coloured ? (
          <Button small quiet onClick={onResetAll}>
            <FaUndoAlt aria-hidden='true' />
            <span>Reset every country</span>
          </Button>
        ) : null}
      </div>
    </Modal>
  );
}

export default DesignCountryColoursDialog;
