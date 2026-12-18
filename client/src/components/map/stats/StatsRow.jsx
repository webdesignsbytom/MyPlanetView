import React from 'react';
// Components
import StatCell from './StatCell';

// As many columns as figures, three at most (StatsPanel's rows)
const COLUMNS = { 1: 'grid-cols-1', 2: 'grid-cols-2', 3: 'grid-cols-3' };

/**
 * A row of the travel statistics (18 Dec 2026, the user's design): up to three figures side by
 * side, a gold line between each, as a definition list. Its grid has four rows the figures share
 * (StatCell: icon, name, value, note), so each part lines up across the row. `cells` are
 * StatCell's props, each with a `key`.
 */
function StatsRow({ cells }) {
  return (
    <dl className={`grid ${COLUMNS[cells.length] || COLUMNS[3]} grid-rows-[repeat(4,auto)] gap-y-1 py-3`}>
      {cells.map(({ key, ...cell }, i) => (
        <StatCell key={key} {...cell} divider={i > 0} />
      ))}
    </dl>
  );
}

export default StatsRow;
