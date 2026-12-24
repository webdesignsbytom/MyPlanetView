import React from 'react';
// Icons
import { FaCheckSquare, FaChevronDown, FaList, FaSort, FaTh } from 'react-icons/fa';
import PlaneArrow from '@/components/common/PlaneArrow';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import AlbumMenu from './AlbumMenu';

// The tools' square buttons, raised navy with a gold edge, as the quiet buttons; the one in use gold
const TOOL = 'grid h-9 cursor-pointer place-items-center rounded-md border px-2.5 text-sm transition motion-reduce:transition-none';
const TOOL_UP = 'border-atlas-gold-muted bg-atlas-raised text-atlas-cream hover:border-atlas-gold hover:text-atlas-gold-bright';
const TOOL_ON = 'border-atlas-gold-bright bg-atlas-gold/15 text-atlas-gold-bright';

/**
 * The top of one of the photo album's galleries (17 Dec 2026, the user's redesign): a way back
 * (`back`: `{ label, onBack }`), its name and a line under it (`title`, `sub`; or `children` in
 * the name's place: the search's filters), and on the right its tools: the sort (`sorts`
 * `[{ id, label }]`, `sort`, `onSort`), choosing photos (`selecting`, `onSelecting`; none without)
 * and tiles or a list (`layout`, `onLayout`; not on a phone, as drawn). A gold rule under it when
 * it has a name. With nothing on its left (the newest added: the dropdown above says which it is),
 * `note` there instead (how many photos).
 */
function AlbumGalleryBar({ back = null, title = null, sub = null, note = null, children = null, sorts = [], sort = null, onSort = null, selecting = false, onSelecting = null, layout = 'grid', onLayout = null, headingRef = null }) {
  const named = Boolean(title || children);
  const sortLabel = sorts.find((s) => s.id === sort)?.label ?? '';
  return (
    <div className='grid gap-3' data-album-bar=''>
      <div className={`grid items-center gap-3 ${back ? 'grid-cols-[auto_minmax(0,1fr)_auto]' : 'grid-cols-[minmax(0,1fr)_auto]'}`}>
        {back ? (
          <MapIconButton quiet label={back.label} onClick={back.onBack} data-album-back=''>
            <PlaneArrow way='left' className='size-[1.1em]' />
          </MapIconButton>
        ) : null}
        <div className='grid min-w-0'>
          {title ? (
            <h3 ref={headingRef} tabIndex={headingRef ? -1 : undefined} className='truncate text-2xl leading-tight text-atlas-title focus:outline-none phone:text-xl' data-album-title=''>
              {title}
            </h3>
          ) : null}
          {children}
          {sub ? <p className='truncate text-sm text-atlas-muted'>{sub}</p> : null}
          {!named && note ? <p className='truncate text-sm text-atlas-muted' data-album-note=''>{note}</p> : null}
        </div>
        <div className='grid grid-flow-col items-center gap-2' data-album-tools=''>
          {sorts.length > 1 && onSort ? (
            <AlbumMenu
              name='sort'
              label={`Sort: ${sortLabel}`}
              title={`Sort: ${sortLabel}`}
              buttonClass={`${TOOL} ${TOOL_UP} grid-flow-col gap-1.5`}
              button={
                <>
                  <FaSort aria-hidden='true' />
                  <FaChevronDown aria-hidden='true' className='text-xs' />
                </>
              }
              items={sorts.map((choice) => ({ key: choice.id, label: choice.label, current: choice.id === sort, onSelect: () => onSort(choice.id) }))}
            />
          ) : null}
          {onSelecting ? (
            <button
              type='button'
              aria-label='Choose photos'
              title='Choose photos'
              aria-pressed={selecting}
              onClick={() => onSelecting(!selecting)}
              className={`${TOOL} ${selecting ? TOOL_ON : TOOL_UP}`}
              data-album-select=''
            >
              <FaCheckSquare aria-hidden='true' />
            </button>
          ) : null}
          {onLayout ? (
            <div role='group' aria-label='Show the photos as' className='grid grid-cols-2 overflow-hidden rounded-md border border-atlas-gold-muted phone:hidden' data-album-layout={layout}>
              {[
                { id: 'grid', label: 'Tiles', icon: <FaTh aria-hidden='true' /> },
                { id: 'list', label: 'A list', icon: <FaList aria-hidden='true' /> },
              ].map((choice) => (
                <button
                  key={choice.id}
                  type='button'
                  aria-label={choice.label}
                  title={choice.label}
                  aria-pressed={layout === choice.id}
                  onClick={() => onLayout(choice.id)}
                  className={`grid h-[2.125rem] w-10 cursor-pointer place-items-center text-sm transition focus-visible:outline-offset-[-3px] motion-reduce:transition-none ${
                    layout === choice.id ? 'bg-atlas-gold/15 text-atlas-gold-bright' : 'bg-atlas-raised text-atlas-cream hover:text-atlas-gold-bright'
                  }`}
                >
                  {choice.icon}
                </button>
              ))}
            </div>
          ) : null}
        </div>
      </div>
      {named ? <span aria-hidden='true' className='atlas-rule h-px' /> : null}
    </div>
  );
}

export default AlbumGalleryBar;
