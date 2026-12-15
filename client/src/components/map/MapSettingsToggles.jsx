import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import Button from '@/components/common/Button';
// Utils
import { MAP_SETTING_GROUPS, MAP_SETTING_TOGGLES } from '@/utils/map/mapSettings';

// The on/off settings from the old map pages (my_planet added the visited filters and
// the banner), in four groups.
// The Detailed map type always draws the lines, their labels and the names, so those
// switches are locked on there, with a note saying why. The banner only fits on wide
// screens, so its switch only shows there too; phones have no map key, so no switch for it
// either. Help ends with "Show the tips" (`onShowTips`;
// the toolbar's own "Tips" stamp until 24 Nov 2026, the user's wish: a shorter bar), then
// "Keyboard shortcuts", their list (`onShowShortcuts`; 13 Dec 2026).

// A dashed rule under every section but the last, with room above it (15 Dec 2026, the user's
// wish: a dashed line between all of Settings' sections): Settings' "How it looks" and these
// groups. The same rule as the sections that had their own (the visited look, the design)
export const DASHED_BETWEEN =
  '[&>*:not(:last-child)]:border-b-2 [&>*:not(:last-child)]:border-dashed [&>*:not(:last-child)]:border-poster-brown/50 [&>*:not(:last-child)]:pb-5';

function MapSettingsToggles({ settings, onChange, onShowTips = null, onShowShortcuts = null }) {
  const detailedNoteId = useId();
  const detailed = settings.mapType === 'detailed';

  return (
    <div data-setting-groups='' className={`grid gap-5 ${DASHED_BETWEEN}`}>
      {MAP_SETTING_GROUPS.map((group) => {
        const toggles = MAP_SETTING_TOGGLES.filter((toggle) => toggle.group === group.id);
        const showNote = detailed && toggles.some((toggle) => toggle.detailed);
        return (
          <fieldset key={group.id} className='grid gap-3'>
            {/* A legend sits outside the fieldset's grid, so gap-3 doesn't reach it: its
                own bottom padding gives the same space before the first switch. */}
            <legend className='pb-3 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>{group.legend}</legend>
            {showNote ? (
              <p id={detailedNoteId} className='text-sm'>
                The Detailed map always shows these. Pick Regular under Map type to choose for yourself.
              </p>
            ) : null}
            {toggles.map((toggle) => {
              const locked = detailed && toggle.detailed;
              return (
                <SwitchInput
                  key={toggle.key}
                  id={`setting-${toggle.key}`}
                  name={toggle.key}
                  label={toggle.label}
                  checked={locked || settings[toggle.key]}
                  onChange={(e) => onChange(toggle.key, e.target.checked)}
                  disabled={locked || (toggle.key === 'showGridLabels' && !settings.showGrid)}
                  ariaDescribedBy={locked ? detailedNoteId : undefined}
                  wrapperClassName={toggle.wideOnly ? 'max-lg:hidden' : toggle.notOnPhones ? 'phone:hidden' : ''}
                />
              );
            })}
            {/* Help's buttons, set further below the switches than they are from each other
                (15 Dec 2026, the user's wish) */}
            {group.id === 'help' && (onShowTips || onShowShortcuts) ? (
              <div data-help-buttons='' className='grid grid-flow-col justify-start gap-2 pt-3'>
                {onShowTips ? (
                  <Button small quiet onClick={onShowTips}>
                    Show the tips
                  </Button>
                ) : null}
                {/* The keyboard shortcuts' list, while they're on; phones have no keyboard */}
                {onShowShortcuts && settings.keyboardShortcuts !== false ? (
                  <span className='grid phone:hidden'>
                    <Button small quiet onClick={onShowShortcuts}>
                      Keyboard shortcuts
                    </Button>
                  </span>
                ) : null}
              </div>
            ) : null}
          </fieldset>
        );
      })}
    </div>
  );
}

export default MapSettingsToggles;
