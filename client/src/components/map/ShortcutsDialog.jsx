import React from 'react';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import ShortcutsTable from '@/components/shortcuts/ShortcutsTable';
// Utils
import { SHORTCUT_ROWS } from '@/utils/map/mapShortcuts';

/**
 * The map's keyboard shortcuts (? on the map, or Settings' Help; 13 Dec 2026, the user's idea):
 * the table of keys, only those this viewer can use (`hidden`: ids to leave out, "Your maps" on a
 * share link, full screen where the browser has none). "Got it" at its foot closes it, as the
 * tips' does; it's also what lets the keyboard scroll the list on a short screen (axe's
 * scrollable-region-focusable: the dialog's body scrolls, and the table has nothing to focus).
 * `settings`: false for a visitor, who has no Settings (2 Jan 2027, the browser test run's finding
 * 40), so it doesn't say they can be turned off there.
 */
function ShortcutsDialog({ hidden = [], settings = true, onClose }) {
  const rows = SHORTCUT_ROWS.filter((row) => !hidden.includes(row.id));
  return (
    <Modal title='Keyboard shortcuts' onClose={onClose}>
      <div className='grid gap-3' data-shortcuts-dialog=''>
        <p className='text-sm'>
          Press a key on its own while you’re not typing in a box.{settings ? ' You can turn them off in Settings, under Help.' : ''}
        </p>
        <ShortcutsTable rows={rows} caption='Keyboard shortcuts on the map' />
        <div className='grid justify-end'>
          <Button onClick={onClose}>Got it</Button>
        </div>
      </div>
    </Modal>
  );
}

export default ShortcutsDialog;
