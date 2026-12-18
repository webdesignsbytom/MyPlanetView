import React from 'react';
// Components
import StylePreviewImage from './StylePreviewImage';
// Utils
import { MAP_STYLES } from '@/utils/map/mapStyles';
import { SETTINGS_HEADING, SETTINGS_NOTE } from './settings/settingsLook';

const NO_SEASONAL = [];

// The look of a Settings picture card (the map styles, the map types): navy with a dashed gold
// edge, the chosen one a solid bright gold edge (18 Dec 2026, the user's design), a little rounded
export const PICTURE_CARD =
  'relative grid cursor-pointer overflow-hidden rounded-md border-2 text-atlas-cream has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-atlas-gold-bright';
export const PICTURE_CARD_ON = 'border-atlas-gold-bright shadow-[0_2px_8px_var(--atlas-shadow)]';
export const PICTURE_CARD_OFF = 'border-dashed border-poster-brown/60 hover:border-atlas-gold';

// The looks of the map, each previewed by its picture (`preview`, else its background; Black and
// white's in greys), else in its own colours (the card carries the style's data-map-style, so its
// sea colour applies to a plain block), three to a row with each one's name under its picture
// (18 Dec 2026, the user's design: as written, no capitals). `note` says whose style it is
// (SettingsPanel). Each card is `relative`, so its hidden radio (sr-only, absolutely placed) sits
// inside it: placed against the page instead, far below the scrolled panel, focusing it scrolled
// the whole map page up (22 Nov 2026, the user's report: a blank strip at the bottom of the screen).
// `seasonal`: the styles of the season (mapStyles.js SEASON_STYLES; the Christmas map in December
// and January), after the others with when they're offered, for the map's owner and co-owners
// only (SettingsPanel): a map's, never anyone's own.
function MapStylePicker({ value, onChange, note = null, seasonal = NO_SEASONAL }) {
  return (
    <fieldset className='grid gap-3' data-map-style-picker=''>
      <legend className={`pb-1 ${SETTINGS_HEADING}`}>Map style</legend>
      {note ? <p className={SETTINGS_NOTE}>{note}</p> : null}
      <div className='grid grid-cols-2 gap-3 sm:grid-cols-3'>
        {[...MAP_STYLES, ...seasonal].map((style) => (
          <label key={style.id} data-map-style={style.id} className={`${PICTURE_CARD} ${value === style.id ? PICTURE_CARD_ON : PICTURE_CARD_OFF}`}>
            <input
              type='radio'
              name='map-style'
              value={style.id}
              checked={value === style.id}
              onChange={() => onChange(style.id)}
              className='sr-only'
            />
            {style.preview || style.background ? (
              <StylePreviewImage name={style.preview || style.background} className={style.previewGrey ? 'grayscale' : ''} />
            ) : (
              <span aria-hidden='true' className='block h-16 w-full bg-map-sea' />
            )}
            <span className='px-3 py-1.5 text-base leading-snug'>
              {style.label}
              {style.seasonal ? <span className='block text-xs text-atlas-muted'>December and January</span> : null}
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default MapStylePicker;
