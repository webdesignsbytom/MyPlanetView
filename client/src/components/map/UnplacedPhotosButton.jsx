import React from 'react';
// Icons
import { FaImage } from 'react-icons/fa';
// Components
import MapActionButton from './MapActionButton';

// The way into the unplaced photos (no country), from the statistics panel (the country
// list's went on 15 Dec 2026, the user's wish).
// Shown only while there are some; `more` when there are more than one page holds. `stretch`
// fills its place, as in the statistics' grid of buttons (15 Dec 2026); else it's as wide as its words.
// A photo's icon before its words (19 Dec 2026, the user's wish), laid out as the buttons beside it
// (`iconStart`: MapActionButton's). Its words just "Unplaced" and the count (19 Dec 2026, the
// user's wish: "Unplaced photos" took two lines); the panel it opens keeps "Unplaced photos".
function UnplacedPhotosButton({ count, more = false, onOpen, stretch = false, iconStart = false }) {
  if (!count) return null;
  return (
    <div className={stretch ? 'grid' : 'grid justify-items-start'}>
      <MapActionButton quiet onClick={onOpen} iconStart={iconStart}>
        <FaImage aria-hidden='true' />
        {/* One string: the button is a grid, so separate text nodes would sit apart */}
        <span>{`Unplaced (${count}${more ? '+' : ''})`}</span>
      </MapActionButton>
    </div>
  );
}

export default UnplacedPhotosButton;
