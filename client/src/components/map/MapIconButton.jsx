import React from 'react';
import { Link } from 'react-router-dom';

/**
 * A round button with an icon alone, in a map panel's button look (MapActionButton's: `quiet`
 * the raised navy, `danger` a delete button's red, else the burgundy), as tall as the buttons beside it: a country ticket's
 * "Add photos" and its note's pen (15 Dec 2026, the user's wish). `label` names it for screen
 * readers and in its tooltip; `expanded` and `controls` make it a button that shows and hides a
 * part of the panel. `small`: 32px, for a list item's own buttons (a moment's edit and delete).
 * `href`: a link drawn the same, opening in a new tab; with `download` (a file name, or '' for
 * the address's own) it saves the file where it is instead: the photo viewer's download, whose
 * signed link the server marks "attachment" (a link's `download` is ignored across sites; 17
 * Dec 2026, the user's report: "Download original" only opened the photo in a new tab).
 * `to`: a link to one of the site's own pages, in the same tab (a country ticket's "Country
 * guide" on a phone held upright, 19 Dec 2026).
 * Other `data-*` props are passed on.
 * Not utils/map/mapActionClass.js: its side padding (a variable set twice on one element, the
 * later rule winning) left the icon no room in a 36px circle.
 */
const ICON_BUTTON_CLASS = 'grid place-items-center rounded-full text-center [--btn-pad-x:0] [--btn-pad-y:0] [--btn-leading:1]';
const SIZE_CLASS = { usual: 'size-9 [--btn-size:1.0625rem]', small: 'size-8 [--btn-size:0.875rem]' };

function MapIconButton({ label, onClick, href, to, download, quiet = false, danger = false, small = false, disabled = false, busy = false, expanded, controls, children, buttonRef, ...data }) {
  const className = `${ICON_BUTTON_CLASS} ${SIZE_CLASS[small ? 'small' : 'usual']} ${danger ? 'btn-danger' : quiet ? 'btn-paper' : 'btn-poster'}`;
  if (to) {
    return (
      <Link ref={buttonRef} to={to} aria-label={label} title={label} className={className} {...data}>
        {children}
      </Link>
    );
  }
  if (href) {
    const opens = download === undefined ? { target: '_blank', rel: 'noreferrer' } : { download };
    return (
      <a ref={buttonRef} href={href} {...opens} aria-label={label} title={label} className={className} {...data}>
        {children}
      </a>
    );
  }
  return (
    <button
      ref={buttonRef}
      type='button'
      onClick={onClick}
      disabled={disabled || busy}
      aria-busy={busy ? 'true' : undefined}
      aria-label={label}
      title={label}
      aria-expanded={expanded}
      aria-controls={controls}
      className={className}
      {...data}
    >
      {children}
    </button>
  );
}

export default MapIconButton;
