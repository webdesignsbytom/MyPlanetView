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
// Styles: the slim ticket's (its stub, perforation and notches)
import '@/styles/stubTicket.css';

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

// A punched notch at each end of the stub's perforation, its middle on the dashed line; the
// ticket's `overflow-hidden` leaves half of it. Smaller than Life's One Shots' (22 Dec 2026, the
// user's wish: "the semi circles are a little too big"), as these tickets are slimmer
const NOTCH = 'stub-ticket-notch absolute left-[calc(3rem-1px-0.4375rem)] size-3.5 rounded-full';

/**
 * Settings' list down the side: each part a slim ticket (22 Dec 2026, the user's wish: "a similar
 * tab design on the settings panel ... as we did for the one shots"), its gold icon on a stub
 * behind a dashed perforation punched at both ends, then its name; the one showing burgundy with
 * the brighter gold edge (`stub-ticket-chosen`, wide screens only), the rest a shade lighter when
 * pointed at; a dashed line between how the map looks and the map itself. Pressing one shows it:
 * beside the list on wide screens; on a phone the list is all there is until one is pressed, so
 * each row has an arrow and none is marked. `sections` are utils/map/settingsSections.js' parts
 * this person has, `value` the one showing, `onChoose(id)`; `buttonId(id)` each row's id (focus
 * comes back to it) and `sectionId(id)` the part it shows.
 */
function SettingsNav({ sections, value, onChoose, buttonId, sectionId, phone = false }) {
  const groups = ['look', 'map'].map((group) => sections.filter((section) => section.group === group)).filter((rows) => rows.length);
  return (
    <nav aria-label='Settings' data-settings-nav=''>
      <div className='grid gap-3 [&>*+*]:border-t-2 [&>*+*]:border-dashed [&>*+*]:border-poster-brown/50 [&>*+*]:pt-3'>
        {groups.map((rows) => (
          <ul key={rows[0].group} className='grid gap-2' data-settings-group={rows[0].group}>
            {rows.map((section) => {
              const Icon = ICONS[section.id];
              const chosen = !phone && section.id === value;
              return (
                <li
                  key={section.id}
                  className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${chosen ? 'stub-ticket-chosen nophone:hover:brightness-110' : 'stub-ticket-link'}`}
                  data-settings-ticket={chosen ? 'chosen' : ''}
                >
                  <button
                    type='button'
                    id={buttonId(section.id)}
                    onClick={() => onChoose(section.id)}
                    aria-current={chosen ? 'true' : undefined}
                    aria-controls={sectionId(section.id)}
                    data-settings-item={section.id}
                    data-ticket-open=''
                    className={`grid w-full cursor-pointer items-center rounded-[11px] text-left text-base leading-snug text-atlas-cream focus-visible:outline-offset-[-3px] phone:text-lg ${
                      phone ? 'grid-cols-[3rem_minmax(0,1fr)_auto]' : 'grid-cols-[3rem_minmax(0,1fr)]'
                    }`}
                  >
                    <span aria-hidden='true' className='grid h-full place-items-center border-r-2 border-dashed border-atlas-gold-muted py-2' data-settings-stub=''>
                      <Icon className='h-6 w-6 text-atlas-gold' />
                    </span>
                    <span className='px-3 py-2 font-semibold'>{section.label}</span>
                    {phone ? <FaChevronRight aria-hidden='true' className='mr-3.5 text-sm text-atlas-gold' /> : null}
                  </button>
                  <span aria-hidden='true' className={`${NOTCH} -top-[0.4375rem]`} />
                  <span aria-hidden='true' className={`${NOTCH} -bottom-[0.4375rem]`} />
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
