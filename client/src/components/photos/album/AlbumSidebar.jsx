import React from 'react';
// Icons
import { FaChevronDown, FaChevronRight } from 'react-icons/fa';

// A row's picture: its first photo in the site's white photo frame (21 Dec 2026, the user's wish:
// every photo's frame white), else its icon in a gold-edged box, both the same size
const PICTURE = 'h-10 w-14 border-2 border-photo-white bg-photo-white object-cover';
const ICON_BOX = 'grid h-10 w-14 place-items-center rounded-md border border-atlas-gold-muted/60 bg-atlas-field text-lg text-atlas-gold';
const NESTED_ICON = 'grid h-7 w-7 place-items-center text-atlas-gold';

/**
 * The photo album's list down its side (17 Dec 2026, the user's redesign): the years and their
 * months, the trips, the countries or the tags, as Life's One Shots' chapters (one box with a gold
 * edge, a row each the box's whole width, thin gold lines between them, the one showing burgundy
 * edge to edge). `label` names the list; `rows` are `{ key, label, sub, picture, icon, chevron
 * ('right', 'down' or none), nested, current, onSelect, expanded, data }`: `picture` a photo's
 * thumbnail, else `icon`; `nested` a row under another (a year's months), indented with its icon;
 * `expanded` for a row that shows and hides those (`aria-expanded`); `data` its `data-*` for the
 * tests. On a phone it's all there is until a row is pressed (each a little taller), and nothing
 * is marked as showing. `children` go under the box (the tags' "Tag photos").
 */
function AlbumSidebar({ label, rows, children = null, name }) {
  return (
    <nav aria-label={label} className='grid content-start gap-4' data-album-sidebar={name}>
      <ul className='grid divide-y divide-atlas-gold-muted/40 overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep/40'>
        {rows.map((row) => (
          <li key={row.key} className='grid'>
            <button
              type='button'
              onClick={row.onSelect}
              aria-current={row.current ? 'true' : undefined}
              aria-expanded={row.expanded}
              {...row.data}
              className={`grid w-full cursor-pointer items-center gap-3 py-2 pr-3 text-left leading-snug text-atlas-cream transition hover:bg-atlas-gold/10 focus-visible:outline-offset-[-3px] motion-reduce:transition-none phone:py-2.5 ${
                row.nested ? 'grid-cols-[1.75rem_minmax(0,1fr)_auto] pl-8 text-sm' : 'grid-cols-[3.5rem_minmax(0,1fr)_auto] pl-3 text-base'
              } ${row.current ? 'bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) hover:brightness-110' : ''}`}
            >
              {row.picture ? (
                <img src={row.picture} alt='' loading='lazy' decoding='async' draggable={false} className={PICTURE} />
              ) : (
                <span aria-hidden='true' className={row.nested ? NESTED_ICON : ICON_BOX}>
                  {row.icon ?? null}
                </span>
              )}
              <span className='grid min-w-0'>
                <span className='line-clamp-2 break-words'>{row.label}</span>
                {row.sub ? <span className={`truncate text-xs ${row.current ? 'text-atlas-cream/85' : 'text-atlas-muted'}`}>{row.sub}</span> : null}
              </span>
              {row.chevron === 'down' ? (
                <FaChevronDown aria-hidden='true' className='text-sm text-atlas-gold' />
              ) : row.chevron === 'right' ? (
                <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
              ) : (
                <span />
              )}
            </button>
          </li>
        ))}
      </ul>
      {children}
    </nav>
  );
}

export default AlbumSidebar;
