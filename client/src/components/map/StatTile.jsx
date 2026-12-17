import React from 'react';

// One number in the stats panel, on a ticket stub with a dashed brown edge; `outOf` adds
// the most there can be ("3 of 7"), `unit` a small word after it ("km"), `note` a line under
// it ("about 30,000 miles"). Every value is the one size, a number or words alike ("26 days",
// "New Zealand"; 15 Dec 2026, the user's wish: the numbers were bigger than the words and all too
// big); `large` keeps the bigger numbers the passport's back page has, a size smaller past six
// characters ("162,900"), so a long one still fits its tile. On the map the tile is filled as the
// tips' box is (paper-aged: the atlas's raised navy, darker at its edges; 17 Dec 2026, the user's
// wish: every dashed box on the map page); the passport's back page keeps its own paper.
function StatTile({ label, value, outOf, unit, note, large = false }) {
  const size = large ? (String(value ?? 0).length > 6 ? 'text-2xl' : 'text-3xl') : 'text-lg';
  const fill = large ? '' : 'paper-aged ';
  return (
    <div className={`${fill}grid content-start gap-0.5 border-2 border-dashed border-poster-brown/60 px-3 py-2`} data-stat-tile=''>
      <dt className='font-travel text-sm uppercase tracking-wide text-colour9'>{label}</dt>
      <dd className={`font-travel leading-none text-colour6 ${size}`}>
        {value ?? 0}
        {unit ? <span className='font-main text-sm text-colour9'> {unit}</span> : null}
        {outOf ? <span className='font-main text-sm text-colour9'> of {outOf}</span> : null}
      </dd>
      {note ? <dd className='text-xs text-colour9'>{note}</dd> : null}
    </div>
  );
}

export default StatTile;
