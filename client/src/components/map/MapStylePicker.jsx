import React from 'react';
// Components
import StylePreviewImage from './StylePreviewImage';
// Utils
import { MAP_STYLES } from '@/utils/map/mapStyles';

const NO_SEASONAL = [];

// The five looks of the map, each previewed by its picture (`preview`, else its background;
// Black and white's in greys), else in its own colours (the card carries the style's
// data-map-style, so its sea colour applies to a plain block), as paper cards: the chosen
// one is parchment with a red edge. `note` says whose style it is (SettingsPanel). Each card is
// `relative`, so its hidden radio (sr-only, absolutely placed) sits inside it: placed against
// the page instead, far below the scrolled panel, focusing it scrolled the whole map page up
// (22 Nov 2026, the user's report: a blank strip at the bottom of the screen).
// `seasonal`: the styles of the season (mapStyles.js SEASON_STYLES; the Christmas map in December
// and January), after the others with when they're offered, for the map's owner and co-owners
// only (SettingsPanel): a map's, never anyone's own.
function MapStylePicker({ value, onChange, note = null, seasonal = NO_SEASONAL }) {
  return (
    <fieldset className='grid gap-2'>
      <legend className='pb-3 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>Map style</legend>
      {note ? <p className='text-sm'>{note}</p> : null}
      <div className='grid grid-cols-2 gap-2'>
        {[...MAP_STYLES, ...seasonal].map((style) => (
          <label
            key={style.id}
            data-map-style={style.id}
            className={`relative grid cursor-pointer gap-1 overflow-hidden border-2 has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-colour6 ${
              value === style.id ? 'paper-aged border-poster-red text-poster-ink shadow-paper' : 'border-dashed border-poster-brown/60 bg-paper-cream'
            }`}
          >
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
            <span className='px-2 pb-1.5 font-travel text-base uppercase tracking-wide'>
              {style.label}
              {style.seasonal ? <span className='block font-main text-xs normal-case tracking-normal'>December and January</span> : null}
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default MapStylePicker;
