import React from 'react';
// Icons
import { FaChevronDown, FaChevronRight } from 'react-icons/fa';
// Styles: the slim ticket's (its stub, perforation, notches and dashed line)
import '@/styles/stubTicket.css';

// Each row's stub: a top row's wide enough for its photo to be seen at a glance (22 Dec 2026, the
// user's wish: "the photo needs to be big enough to notice clearly"), a year's month a size smaller
const LOOK = {
  top: {
    columns: 'grid-cols-[7.5rem_minmax(0,1fr)_auto]',
    stub: 'min-h-20',
    notch: 'left-[calc(7.5rem-1px-0.625rem)]',
    stamp: 'size-12 text-xl',
    label: 'text-base',
  },
  nested: {
    columns: 'grid-cols-[5rem_minmax(0,1fr)_auto]',
    stub: 'min-h-14',
    notch: 'left-[calc(5rem-1px-0.625rem)]',
    stamp: 'size-9 text-base',
    label: 'text-sm',
  },
};
// A punched notch at each end of the stub's perforation, its middle on the dashed line, over the
// photo and the ticket's dashed line; the ticket's `overflow-hidden` leaves half of it
const NOTCH = 'stub-ticket-notch absolute z-[2] size-5 rounded-full';

/**
 * The photo album's list down its side: the years and their months, the trips, the countries or
 * the tags. Each row a slim ticket (22 Dec 2026, the user's wish: "similar" to Life's One Shots'
 * chapters, with "more room for a photo"): its photo filling the stub to the ticket's edge, the
 * ticket's dashed line drawn over it (`stub-ticket-line`), else its icon as a tilted gold rubber
 * stamp; a dashed perforation punched at both ends; its name, a line under it and an arrow. The
 * one showing burgundy with the brighter gold edge (`stub-ticket-chosen`, wide screens only), the
 * rest a shade lighter when pointed at. `label` names the list; `rows` are `{ key, label, sub,
 * picture, icon, chevron ('right', 'down' or none), nested, current, onSelect, expanded, data }`:
 * `picture` a photo's thumbnail, else `icon`; `nested` a row under another (a year's months), a
 * smaller ticket set in; `expanded` for a row that shows and hides those (`aria-expanded`); `data`
 * its `data-*` for the tests. On a phone it's all there is until a row is pressed, and nothing is
 * marked as showing. `children` go under the list (the tags' "Tag photos").
 */
function AlbumSidebar({ label, rows, children = null, name }) {
  return (
    <nav aria-label={label} className='grid content-start gap-4' data-album-sidebar={name}>
      <ul className='grid gap-2.5'>
        {rows.map((row) => {
          const look = row.nested ? LOOK.nested : LOOK.top;
          return (
            <li
              key={row.key}
              className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${row.nested ? 'ml-6' : ''} ${
                row.current ? 'stub-ticket-chosen nophone:hover:brightness-110' : 'stub-ticket-link'
              }`}
              data-album-ticket={row.current ? 'chosen' : ''}
            >
              <button
                type='button'
                onClick={row.onSelect}
                aria-current={row.current ? 'true' : undefined}
                aria-expanded={row.expanded}
                {...row.data}
                data-ticket-open=''
                className={`grid w-full cursor-pointer ${look.columns} rounded-[11px] text-left leading-snug text-atlas-cream focus-visible:outline-offset-[-3px]`}
              >
                <span
                  aria-hidden='true'
                  className={`relative grid ${look.stub} border-r-2 border-dashed border-atlas-gold-muted`}
                  data-album-row-stub={row.picture ? 'photo' : 'icon'}
                >
                  {row.picture ? (
                    <img src={row.picture} alt='' loading='lazy' decoding='async' draggable={false} className='absolute inset-0 size-full object-cover' />
                  ) : (
                    <span className='grid place-items-center'>
                      <span className={`grid ${look.stamp} -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold`}>
                        {row.icon ?? null}
                      </span>
                    </span>
                  )}
                </span>
                <span className='grid min-w-0 content-center gap-0.5 px-3 py-2'>
                  <span className={`line-clamp-2 break-words font-semibold ${look.label}`}>{row.label}</span>
                  {row.sub ? <span className={`truncate text-sm ${row.current ? 'text-atlas-cream/85' : 'text-atlas-muted'}`}>{row.sub}</span> : null}
                </span>
                {row.chevron === 'down' ? (
                  <FaChevronDown aria-hidden='true' className='mr-3.5 self-center text-sm text-atlas-gold' />
                ) : row.chevron === 'right' ? (
                  <FaChevronRight aria-hidden='true' className='mr-3.5 self-center text-sm text-atlas-gold' />
                ) : (
                  <span />
                )}
              </button>
              <span aria-hidden='true' className='stub-ticket-line' data-ticket-line='' />
              <span aria-hidden='true' className={`${NOTCH} ${look.notch} -top-2.5`} />
              <span aria-hidden='true' className={`${NOTCH} ${look.notch} -bottom-2.5`} />
            </li>
          );
        })}
      </ul>
      {children}
    </nav>
  );
}

export default AlbumSidebar;
