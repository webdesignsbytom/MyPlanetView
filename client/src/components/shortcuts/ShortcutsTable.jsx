import React from 'react';
// Utils
import { SHORTCUT_ROWS } from '@/utils/map/mapShortcuts';

/**
 * The map's keyboard shortcuts as a table, keys and what each does (utils/map/mapShortcuts.js,
 * the one list): the map's own dialog (ShortcutsDialog) and the FAQ page's answer. `rows` leaves
 * out what this viewer can't use (the map's dialog); the FAQ lists them all.
 */
function ShortcutsTable({ rows = SHORTCUT_ROWS, caption = null }) {
  return (
    <table className='w-full border-collapse text-left text-sm' data-shortcuts-table=''>
      {caption ? <caption className='sr-only'>{caption}</caption> : null}
      <thead>
        <tr className='border-b-2 border-current/40'>
          <th scope='col' className='py-2 pr-4 font-semibold'>
            Key
          </th>
          <th scope='col' className='py-2 font-semibold'>
            What it does
          </th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id} className='border-b border-current/15 align-top' data-shortcut={row.id}>
            <th scope='row' className='whitespace-nowrap py-1.5 pr-4 font-normal'>
              {row.keys.map((key, i) => (
                <React.Fragment key={key}>
                  {i ? ' ' : null}
                  <kbd className='inline-grid min-w-7 place-items-center rounded-sm border border-current/50 px-1.5 py-0.5 font-mono text-xs font-semibold leading-none'>
                    {key}
                  </kbd>
                </React.Fragment>
              ))}
            </th>
            <td className='py-1.5'>{row.label}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default ShortcutsTable;
