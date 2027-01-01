import React, { memo } from 'react';
// Data
import { COUNTRIES } from '@/utils/map/countries';
import { COUNTRY_LABEL_WIDTH } from '@/utils/map/countryStyle';
import { UK_NATION_LABEL_WIDTH } from '@/utils/map/ukNationShapes';
// Utils
import { badgeRadiusFor } from '@/utils/map/badges';
import { isAntarctic } from '@/utils/map/specialPlaces';
import { shownName } from '@/utils/map/countryLocalNames';
import { nameWidthEms } from '@/utils/map/labelWidth';
import { clamp } from '@/utils/functions/numbers';

// A name too wide for its country shrinks to fit, down to this share of the usual size...
const MIN_SHRINK = 0.65;
// ...and never below this size on screen (in map units at zoom 1), so it stays readable...
const MIN_SCREEN_SIZE = 11;
// ...but always down to this share, whatever that floor says. The floor is bigger than the
// usual size below zoom 1.2 (the world view), so there a name that didn't fit at full size
// wasn't drawn at all: Madagascar, Uganda, Austria (14 Dec 2026, the user's report).
const ALWAYS_SHRINK = 0.75;
// A name still too wide once shrunk may run this much wider than its country, past its edges
// (14 Dec 2026, the user's wish: "I dont mind if the name overflows a bit"; the Democratic
// Republic of the Congo at the world view); wider than that, it waits for a closer zoom
const OVERFLOW = 1.25;
const HAS_BADGE = { VISITED: true, LIVED: true };

// A place too small for its name even then (a Caribbean island, the Canaries, the
// Falklands, a micro-state's dot) is named under it instead, at that smallest readable
// size, once the map is zoomed in this far for it (18 Nov 2026, the user's wish: they never
// got a name): sooner the bigger it is (OUTSIDE_PER_WIDTH over its width in map units),
// from OUTSIDE_EARLIEST at the soonest and by OUTSIDE_LATEST at the latest, so every one
// is named before the closest zoom. A micro-state's dot (no shape) is named from DOT_FROM.
const OUTSIDE_PER_WIDTH = 6;
const OUTSIDE_EARLIEST = 4;
const OUTSIDE_LATEST = 10;
const DOT_FROM = 6;
const outsideFrom = (width) => (width ? clamp(OUTSIDE_PER_WIDTH / width, OUTSIDE_EARLIEST, OUTSIDE_LATEST) : DOT_FROM);

// Country names at their pins, sized to stay readable as the map zooms. A name is drawn
// inside its country's main shape once it fits; a small country (Guatemala, Costa Rica)
// gets a smaller name rather than none, running a little past its edges if it must
// (OVERFLOW), and one too small for even that gets its name
// under it as you zoom in (outsideFrom), below the island (about its size down, as only its
// width is known). A visited country's name sits under its star badge. Antarctica's name is
// drawn too (unless it's hidden); the poles' are PoleNameLabels'. On a map that splits the
// UK (`splitUk`), its nations are named instead of it. `ownNames`: each in its own language and
// script (the viewer's setting `ownCountryNames`, 13 Dec 2026: 日本, Россия), tagged with its
// language so the browser draws it in the right type, and sized by its script (labelWidth.js).
function CountryNameLabels({ zoom, visitsByCode, showAntarctica = true, splitUk = false, ownNames = false }) {
  const fontSize = 10 / Math.sqrt(zoom) / Math.max(zoom / 4, 1);
  const minSize = clamp(MIN_SCREEN_SIZE / zoom, fontSize * MIN_SHRINK, fontSize * ALWAYS_SHRINK);
  return (
    <g className='pointer-events-none fill-map-names font-medium' fontSize={fontSize} textAnchor='middle' aria-hidden='true'>
      {COUNTRIES.map((country) => {
        const width = splitUk
          ? country.code !== 'GB' && (COUNTRY_LABEL_WIDTH[country.code] ?? UK_NATION_LABEL_WIDTH[country.code])
          : COUNTRY_LABEL_WIDTH[country.code];
        // Drawn as a dot: a micro-state, or a region with no shape of its own (none since Goa
        // became just India's, 15 Dec 2026); never a special place or a UK nation
        const dotted = (!country.kind || country.kind === 'REGION') && COUNTRY_LABEL_WIDTH[country.code] == null;
        if ((!width && !dotted) || (!showAntarctica && isAntarctic(country.code))) return null;

        const name = shownName(country.code, country.name, ownNames);
        const ems = nameWidthEms(name.name);
        // The size that fits the shape, never below minSize; then it may overflow a little
        const size = width ? Math.max(minSize, Math.min(fontSize, width / ems)) : minSize;
        const outside = !width || size * ems > width * OVERFLOW;
        if (outside && zoom < outsideFrom(width)) return null;
        const badge = HAS_BADGE[visitsByCode?.[country.code]] ? badgeRadiusFor(country.code, zoom) : 0;
        const y = country.pinY + (outside ? badge + Math.min((width || 0) * 0.45, 4) + size * 1.1 : badge ? badge + size * 0.9 : size * 0.35);
        return (
          <text key={country.code} x={country.pinX} y={y} fontSize={size < fontSize ? size : undefined} lang={name.lang || undefined}>
            {name.name}
          </text>
        );
      })}
    </g>
  );
}

export default memo(CountryNameLabels);
