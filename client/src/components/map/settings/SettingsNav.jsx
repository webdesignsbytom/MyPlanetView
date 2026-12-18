import React from 'react';
// Icons
import {
  FaChevronRight,
  FaCog,
  FaExchangeAlt,
  FaGlobeAmericas,
  FaLayerGroup,
  FaMapMarkerAlt,
  FaPaintBrush,
  FaRegMap,
  FaSuitcase,
  FaTicketAlt,
} from 'react-icons/fa';

const ICONS = {
  style: FaGlobeAmericas,
  visited: FaMapMarkerAlt,
  design: FaPaintBrush,
  overlays: FaLayerGroup,
  details: FaRegMap,
  preferences: FaCog,
  thisMap: FaSuitcase,
  plan: FaTicketAlt,
  import: FaExchangeAlt,
};

/**
 * Settings' list down the side (18 Dec 2026, the user's design): each part its gold icon and its
 * name, the one showing burgundy with a gold edge (the site's chosen look, as Life's One Shots'
 * chapters), a dashed line between how the map looks and the map itself. Pressing one shows it:
 * beside the list on wide screens; on a phone the list is all there is until one is pressed,
 * so each row has an arrow and none is marked. `sections` are utils/map/settingsSections.js'
 * parts this person has, `value` the one showing, `onChoose(id)`; `buttonId(id)` each row's id
 * (focus comes back to it) and `sectionId(id)` the part it shows.
 */
function SettingsNav({ sections, value, onChoose, buttonId, sectionId, phone = false }) {
  const groups = ['look', 'map'].map((group) => sections.filter((section) => section.group === group)).filter((rows) => rows.length);
  return (
    <nav aria-label='Settings' data-settings-nav=''>
      <div className='grid gap-3 [&>*+*]:border-t-2 [&>*+*]:border-dashed [&>*+*]:border-poster-brown/50 [&>*+*]:pt-3'>
        {groups.map((rows) => (
          <ul key={rows[0].group} className='grid gap-1' data-settings-group={rows[0].group}>
            {rows.map((section) => {
              const Icon = ICONS[section.id];
              const chosen = !phone && section.id === value;
              return (
                <li key={section.id} className='grid'>
                  <button
                    type='button'
                    id={buttonId(section.id)}
                    onClick={() => onChoose(section.id)}
                    aria-current={chosen ? 'true' : undefined}
                    aria-controls={sectionId(section.id)}
                    data-settings-item={section.id}
                    className={`grid w-full cursor-pointer items-center gap-3 rounded-lg border px-3 py-2 text-left text-lg leading-snug text-atlas-cream transition motion-reduce:transition-none ${
                      phone ? 'grid-cols-[1.5rem_minmax(0,1fr)_auto]' : 'grid-cols-[1.5rem_minmax(0,1fr)]'
                    } ${
                      chosen
                        ? 'border-atlas-gold bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) shadow-[0_2px_6px_var(--atlas-shadow)] hover:brightness-110'
                        : 'border-transparent hover:bg-atlas-gold/10'
                    }`}
                  >
                    <Icon aria-hidden='true' className='h-5 w-5 text-atlas-gold' />
                    <span>{section.label}</span>
                    {phone ? <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' /> : null}
                  </button>
                </li>
              );
            })}
          </ul>
        ))}
      </div>
    </nav>
  );
}

export default SettingsNav;
