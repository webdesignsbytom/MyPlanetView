import React, { useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Button from '@/components/common/Button';
import DesignCountryColoursDialog from './DesignCountryColoursDialog';
import SavingSpinner from './SavingSpinner';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
// Utils
import { colourablePlaces } from '@/utils/map/mapDesign';
import { SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

// A map design's country colours (docs/API.md "Map designs"): every place the map draws (the
// UK's nations on a map that splits it, Antarctica, the regions), each with its own colour
// picker. In Settings (18 Dec 2026, the user's design): "Country colours", how many are coloured
// under it, and "Choose colours" under that, which opens them all in a dialog over Settings
// (DesignCountryColoursDialog, put in <body>: the panels can slide away, and a dialog inside a
// moved panel would move with it). `usual` holds the style's colours by token.
// `saving`: a colour on its way, a small spinner by "Country colours" (SavingSpinner).
// "Randomise colours" under "Choose colours" (28 Dec 2026, the user's wish): `onRandomise`
// hands the style's colours round again (mapDesign.js shuffledCountryColours).
function DesignCountryColours({ countries, usual, onChange, onResetAll, onRandomise, saving = false }) {
  const splitUk = useSplitUk();
  const [open, setOpen] = useState(false);
  const places = useMemo(() => colourablePlaces(splitUk), [splitUk]);
  const colours = countries || {};
  const coloured = places.filter((place) => colours[place.code]).length;

  return (
    <div className='grid content-start justify-items-start gap-2' data-country-colours=''>
      <span className={`grid grid-cols-[auto_auto] items-center justify-start gap-2 ${SETTINGS_SUBHEADING}`}>
        Country colours
        <SavingSpinner saving={saving} />
      </span>
      <span className='text-sm text-atlas-muted'>{coloured ? `${coloured} of ${places.length} coloured your way` : 'The map style’s own colours'}</span>
      <span className='grid justify-items-start gap-2 pt-1'>
        <Button small quiet ariaExpanded={open} onClick={() => setOpen(true)}>
          Choose colours
        </Button>
        <Button small quiet onClick={onRandomise} data-randomise-colours=''>
          Randomise colours
        </Button>
      </span>
      {open
        ? createPortal(
            <DesignCountryColoursDialog
              places={places}
              colours={colours}
              usual={usual}
              coloured={coloured}
              onChange={onChange}
              onResetAll={onResetAll}
              onClose={() => setOpen(false)}
            />,
            document.body,
          )
        : null}
    </div>
  );
}

export default DesignCountryColours;
