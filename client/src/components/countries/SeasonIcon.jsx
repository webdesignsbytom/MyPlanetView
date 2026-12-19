import React from 'react';
import { FaCloudRain, FaCloudShowersHeavy, FaCloudSun, FaLeaf, FaSeedling, FaSnowflake, FaSun, FaTemperatureHigh, FaWind } from 'react-icons/fa';

// The guides' season names (spring to winter, and the tropics' dry, wet, hot and cool
// seasons, the monsoon and the rains), matched by a word in the name, each with its icon. A name
// it doesn't know gets a sun behind a cloud.
const SEASON_ICONS = [
  [/after the monsoon|between/i, FaCloudSun, 'between'],
  [/monsoon/i, FaCloudShowersHeavy, 'monsoon'],
  [/rain|wet/i, FaCloudRain, 'rain'],
  [/spring/i, FaSeedling, 'spring'],
  [/summer|dry/i, FaSun, 'sun'],
  [/hot/i, FaTemperatureHigh, 'hot'],
  [/autumn|fall/i, FaLeaf, 'autumn'],
  [/winter/i, FaSnowflake, 'winter'],
  [/cool/i, FaWind, 'cool'],
];
const FALLBACK = [null, FaCloudSun, 'between'];

// A season's icon on the country guides' "Season by season" (17 Nov 2026, the user's wish), in a
// gold ring on a navy disc beside its name (the guides' new look, 19 Dec 2026: About's icons).
// `data-season-icon` names which. Decorative: the name says it.
function SeasonIcon({ name }) {
  const [, Icon, kind] = SEASON_ICONS.find(([pattern]) => pattern.test(name)) ?? FALLBACK;
  return (
    <span aria-hidden='true' data-season-icon={kind} className='guide-ring grid size-12 place-items-center rounded-full text-xl'>
      <Icon />
    </span>
  );
}

export default SeasonIcon;
