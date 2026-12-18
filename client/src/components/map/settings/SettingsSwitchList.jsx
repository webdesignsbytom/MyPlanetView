import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
// Utils
import { MAP_SETTING_GROUPS, MAP_SETTING_TOGGLES } from '@/utils/map/mapSettings';
import { DASHED_ROWS, SETTINGS_HEADING, SETTINGS_NOTE } from './settingsLook';

/**
 * One group of Settings' switches (utils/map/mapSettings.js MAP_SETTING_GROUPS: "Show on the
 * map", "Map details", "Sea and hover", "Looking back", "Help"), as the user drew them (18 Dec
 * 2026): its heading, then a row each, the words on the left and the switch on the right, a
 * dashed line between each two (the user: every group like Map details). The Detailed map type
 * always draws the lines, their labels and the names, so those switches are locked on there,
 * with a note saying why. The banner only fits on wide screens, so its switch only shows there
 * too; phones have no map key, so no switch for it either. `children` go under the rows (Help's
 * buttons).
 */
function SettingsSwitchList({ group, settings, onChange, children = null }) {
  const uid = useId();
  const noteId = `${uid}-detailed`;
  const { legend } = MAP_SETTING_GROUPS.find((g) => g.id === group);
  const toggles = MAP_SETTING_TOGGLES.filter((toggle) => toggle.group === group);
  const detailed = settings.mapType === 'detailed';
  const showNote = detailed && toggles.some((toggle) => toggle.detailed);

  return (
    <fieldset className='grid gap-2' data-setting-group={group}>
      {/* A legend sits outside the fieldset's grid: its bottom padding gives the gap */}
      <legend className={`pb-2 ${SETTINGS_HEADING}`}>{legend}</legend>
      {showNote ? (
        <p id={noteId} className={SETTINGS_NOTE}>
          The Detailed map always shows these. Choose the Regular map type, in Map style, to set them yourself.
        </p>
      ) : null}
      <div className={`grid ${DASHED_ROWS}`}>
        {toggles.map((toggle) => {
          const locked = detailed && toggle.detailed;
          const disabled = locked || (toggle.key === 'showGridLabels' && !settings.showGrid);
          const id = `setting-${toggle.key}`;
          return (
            <div
              key={toggle.key}
              data-setting-row={toggle.key}
              className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-2.5 ${
                toggle.wideOnly ? 'max-lg:hidden' : toggle.notOnPhones ? 'phone:hidden' : ''
              }`}
            >
              <label htmlFor={id} className={disabled ? 'cursor-not-allowed opacity-50' : 'cursor-pointer'}>
                {toggle.label}
              </label>
              <SwitchInput
                id={id}
                name={toggle.key}
                checked={locked || settings[toggle.key]}
                onChange={(e) => onChange(toggle.key, e.target.checked)}
                disabled={disabled}
                ariaDescribedBy={locked ? noteId : undefined}
              />
            </div>
          );
        })}
      </div>
      {children}
    </fieldset>
  );
}

export default SettingsSwitchList;
