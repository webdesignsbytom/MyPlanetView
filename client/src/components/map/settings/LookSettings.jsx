import React from 'react';
// Components
import SettingsColumns from './SettingsColumns';
import SettingsSwitchList from './SettingsSwitchList';
import LandmarkPinsPicker from '@/components/map/LandmarkPinsPicker';
import DistanceUnitPicker from '@/components/map/DistanceUnitPicker';
import Button from '@/components/common/Button';
// Utils
import { distanceUnitFor } from '@/utils/map/distanceUnits';

/**
 * The viewer's own Settings parts (18 Dec 2026, the user's design), each in two columns:
 * - `overlays` ("Map overlays"): what the map shows, beside the landmark pins and the distances;
 * - `details` ("Map details"): the lines, names and key, beside the sea and the hover card;
 * - `preferences`: the looks back, beside Help, its switches and "Show the tips" and "Keyboard
 *   shortcuts" (the list, while they're on; phones have no keyboard).
 */
function LookSettings({ part, settings, onChangeSetting, map = null, onShowTips = null, onShowShortcuts = null }) {
  if (part === 'overlays') {
    return (
      <SettingsColumns
        left={<SettingsSwitchList group='countries' settings={settings} onChange={onChangeSetting} />}
        right={
          <>
            <LandmarkPinsPicker value={settings.landmarkPins} onChange={(mode) => onChangeSetting('landmarkPins', mode)} />
            <DistanceUnitPicker
              value={distanceUnitFor(settings.distanceUnit, map?.stats?.homeCountryCode)}
              onChange={(unit) => onChangeSetting('distanceUnit', unit)}
            />
          </>
        }
      />
    );
  }
  if (part === 'details') {
    return (
      <SettingsColumns
        left={<SettingsSwitchList group='map' settings={settings} onChange={onChangeSetting} />}
        right={<SettingsSwitchList group='sky' settings={settings} onChange={onChangeSetting} />}
      />
    );
  }
  const helpButtons =
    onShowTips || onShowShortcuts ? (
      <div data-help-buttons='' className='grid grid-cols-[repeat(auto-fit,minmax(9rem,max-content))] gap-3 pt-3'>
        {onShowTips ? (
          <Button small quiet onClick={onShowTips}>
            Show the tips
          </Button>
        ) : null}
        {onShowShortcuts && settings.keyboardShortcuts !== false ? (
          <span className='grid phone:hidden'>
            <Button small quiet onClick={onShowShortcuts}>
              Keyboard shortcuts
            </Button>
          </span>
        ) : null}
      </div>
    ) : null;
  return (
    <SettingsColumns
      left={
        <SettingsSwitchList group='lookBack' settings={settings} onChange={onChangeSetting} />
      }
      right={
        <SettingsSwitchList group='help' settings={settings} onChange={onChangeSetting}>
          {helpButtons}
        </SettingsSwitchList>
      }
    />
  );
}

export default LookSettings;
