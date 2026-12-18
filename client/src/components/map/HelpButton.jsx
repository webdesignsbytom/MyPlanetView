import React from 'react';
import { FaQuestion } from 'react-icons/fa';
// Components
import MapIconButton from './MapIconButton';

/**
 * A small round "?" in a map panel that shows and hides a few words on what's beside it (the
 * Strings panel's, 19 Dec 2026, the user's design: the long explanations folded away). The
 * raised navy of the site's quiet buttons; `label` names it ("How strings work"), `open` and
 * `controls` say what it shows. Other `data-*` props are passed on.
 */
function HelpButton({ label, open, controls, onToggle, ...data }) {
  return (
    <MapIconButton quiet small label={label} expanded={open} controls={controls} onClick={onToggle} {...data}>
      <FaQuestion aria-hidden='true' />
    </MapIconButton>
  );
}

export default HelpButton;
