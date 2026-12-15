import React from 'react';
// Components
import MapActionButton from './MapActionButton';

// The way into the unplaced photos (no country), from the statistics panel (the country
// list's went on 15 Dec 2026, the user's wish).
// Shown only while there are some; `more` when there are more than one page holds. `stretch`
// fills its place, as in the statistics' grid of buttons (15 Dec 2026); else it's as wide as its words.
function UnplacedPhotosButton({ count, more = false, onOpen, stretch = false }) {
  if (!count) return null;
  return (
    <div className={stretch ? 'grid' : 'grid justify-items-start'}>
      {/* One string: the button is a grid, so separate text nodes would sit apart */}
      <MapActionButton quiet onClick={onOpen}>{`Unplaced photos (${count}${more ? '+' : ''})`}</MapActionButton>
    </div>
  );
}

export default UnplacedPhotosButton;
