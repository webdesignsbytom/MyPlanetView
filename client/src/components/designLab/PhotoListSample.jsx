import React, { useState } from 'react';
// Icons
import { FaCalendarAlt, FaChevronRight, FaMapMarkerAlt, FaPlay, FaSuitcaseRolling, FaTag } from 'react-icons/fa';
import { IoEyeOff } from 'react-icons/io5';
// Styles: the slim ticket's (its stub, perforation, notches and dashed line)
import '@/styles/stubTicket.css';
// Data
import { PHOTO_LIST_SAMPLE } from '@/utils/designLab/photoListOptions';

const NOTHING = () => {};
const ALL_PHOTOS = PHOTO_LIST_SAMPLE.flatMap((group) => group.photos);
const LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';

/** A photo filling its box, with a video's play mark and length and a hidden one's mark, as a tile's. */
function Picture({ photo, className = '', big = false }) {
  return (
    <span className={`relative block overflow-hidden bg-atlas-deep ${className}`}>
      <img src={big ? photo.displayUrl : photo.thumbUrl} alt='' loading='lazy' decoding='async' draggable={false} className='absolute inset-0 size-full object-cover' />
      {photo.video ? (
        <>
          <span aria-hidden='true' className='absolute top-1/2 left-1/2 grid size-8 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-photo-stage/75 text-xs text-photo-white'>
            <FaPlay className='translate-x-px' />
          </span>
          <span aria-hidden='true' className='absolute bottom-1 left-1 rounded bg-photo-stage/75 px-1.5 text-2xs font-semibold tabular-nums text-photo-white'>
            {photo.video}
          </span>
        </>
      ) : null}
      {photo.hidden ? (
        <span aria-hidden='true' className='absolute top-1 right-1 grid size-6 place-items-center rounded-full bg-photo-stage/75 text-xs text-photo-white'>
          <IoEyeOff />
        </span>
      ) : null}
    </span>
  );
}

/** A month's heading, as the gallery's: its name and a gold rule after it. */
function MonthHeading({ children }) {
  return (
    <h4 className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 text-xl leading-tight text-atlas-cream'>
      <span>{children}</span>
      <span aria-hidden='true' className='atlas-rule h-px' />
    </h4>
  );
}

function Tags({ tags }) {
  if (!tags?.length) return null;
  return (
    <span className='grid auto-cols-max grid-flow-col justify-start gap-1.5 overflow-hidden'>
      {tags.map((tag) => (
        <span key={tag} className='rounded-full border border-atlas-gold-muted/70 bg-atlas-deep/50 px-2 py-0.5 text-xs leading-tight text-atlas-cream'>
          {tag}
        </span>
      ))}
    </span>
  );
}

/** A fact with its gold icon: where, when, the trip. */
function Fact({ icon, children }) {
  if (!children) return null;
  return (
    <span className='grid grid-cols-[1rem_minmax(0,1fr)] items-baseline gap-1.5 text-sm'>
      <span aria-hidden='true' className='translate-y-0.5 text-xs text-atlas-gold'>
        {icon}
      </span>
      <span className='truncate'>{children}</span>
    </span>
  );
}

// Each month's photos under its heading, drawn by `row`; `list` the classes of each month's list
function ByMonth({ list, row }) {
  return (
    <div className='grid gap-5'>
      {PHOTO_LIST_SAMPLE.map((group) => (
        <section key={group.month} className='grid gap-3' aria-label={group.month}>
          <MonthHeading>{group.month}</MonthHeading>
          <ul className={list}>{group.photos.map(row)}</ul>
        </section>
      ))}
    </div>
  );
}

// 1. The list as it is now (components/photos/album/AlbumPhotoRow.jsx)
function NowList() {
  return (
    <ByMonth
      list='grid gap-2'
      row={(photo) => (
        <li key={photo.id} className='grid'>
          <button type='button' onClick={NOTHING} className='grid w-full cursor-pointer grid-cols-[5rem_minmax(0,1fr)_auto] items-center gap-3 rounded-lg border border-atlas-gold-muted/50 p-2 text-left transition hover:bg-atlas-gold/10'>
            <span className='relative grid aspect-[4/3] w-20 overflow-hidden border-2 border-photo-white shadow-paper'>
              <img src={photo.thumbUrl} alt='' className='absolute inset-0 size-full object-cover' />
            </span>
            <span className='grid min-w-0 gap-0.5'>
              <span className='truncate font-semibold text-atlas-cream'>{photo.name}</span>
              <span className='truncate text-sm text-atlas-muted'>{[photo.place, `Taken ${photo.day.words}`].filter(Boolean).join(' · ')}</span>
            </span>
            <span className='text-sm text-atlas-muted tabular-nums'>{photo.video}</span>
          </button>
        </li>
      )}
    />
  );
}

// 2. Slim tickets, side by side
function TicketList({ narrow }) {
  const stub = narrow ? '7rem' : '9.5rem';
  return (
    <ByMonth
      list={`grid gap-3 ${narrow ? '' : 'grid-cols-[repeat(auto-fill,minmax(27rem,1fr))]'}`}
      row={(photo) => (
        <li key={photo.id} className='stub-ticket stub-ticket-slim stub-ticket-link relative grid overflow-hidden'>
          <button
            type='button'
            onClick={NOTHING}
            data-ticket-open=''
            style={{ gridTemplateColumns: `${stub} minmax(0,1fr)` }}
            className='grid w-full cursor-pointer rounded-[11px] text-left text-atlas-cream focus-visible:outline-offset-[-3px]'
          >
            <span aria-hidden='true' className={`relative grid border-r-2 border-dashed border-atlas-gold-muted ${narrow ? 'min-h-24' : 'min-h-28'}`}>
              <Picture photo={photo} className='absolute! inset-0' />
            </span>
            <span className='grid min-w-0 content-center gap-1 px-4 py-3'>
              <span className='truncate font-semibold'>{photo.name}</span>
              <Fact icon={<FaMapMarkerAlt />}>{photo.place}</Fact>
              <Fact icon={<FaCalendarAlt />}>{`Taken ${photo.day.words}`}</Fact>
              {narrow ? null : <Fact icon={<FaSuitcaseRolling />}>{photo.trip}</Fact>}
              <Tags tags={photo.tags} />
            </span>
          </button>
          <span aria-hidden='true' className='stub-ticket-line' />
          <span aria-hidden='true' style={{ left: `calc(${stub} - 1px - 0.625rem)` }} className='stub-ticket-notch absolute -top-2.5 z-[2] size-5 rounded-full' />
          <span aria-hidden='true' style={{ left: `calc(${stub} - 1px - 0.625rem)` }} className='stub-ticket-notch absolute -bottom-2.5 z-[2] size-5 rounded-full' />
        </li>
      )}
    />
  );
}

// 3. A table, a row each; on a phone each row stacks
function TableList({ narrow }) {
  if (narrow) {
    return (
      <ByMonth
        list='grid divide-y divide-atlas-gold-muted/40'
        row={(photo) => (
          <li key={photo.id} className='grid'>
            <button type='button' onClick={NOTHING} className='grid cursor-pointer grid-cols-[6rem_minmax(0,1fr)] gap-3 py-2.5 text-left hover:bg-atlas-gold/10'>
              <Picture photo={photo} className='aspect-[4/3] rounded-md' />
              <span className='grid min-w-0 content-center gap-0.5'>
                <span className='truncate font-semibold text-atlas-cream'>{photo.name}</span>
                <span className='truncate text-sm text-atlas-muted'>{photo.day.words}</span>
                <Tags tags={photo.tags} />
              </span>
            </button>
          </li>
        )}
      />
    );
  }
  const head = 'px-3 py-2 text-left font-normal ' + LABEL;
  return (
    <table className='w-full border-collapse text-sm text-atlas-cream'>
      <thead>
        <tr className='border-b border-atlas-gold-muted'>
          <th className={head}>Photo</th>
          <th className={head}>Name</th>
          <th className={head}>Where</th>
          <th className={head}>Taken</th>
          <th className={head}>Trip</th>
          <th className={head}>Tags</th>
        </tr>
      </thead>
      {PHOTO_LIST_SAMPLE.map((group) => (
        <tbody key={group.month}>
          <tr>
            <th colSpan={6} className='px-3 pt-5 pb-2 text-left text-lg font-normal text-atlas-title'>
              {group.month}
            </th>
          </tr>
          {group.photos.map((photo) => (
            <tr key={photo.id} className='border-t border-atlas-gold-muted/30 transition hover:bg-atlas-gold/10'>
              <td className='w-36 px-3 py-2'>
                <Picture photo={photo} className='aspect-[3/2] w-32 rounded-md' />
              </td>
              <td className='px-3 py-2'>
                <button type='button' onClick={NOTHING} className='cursor-pointer text-left text-base font-semibold hover:underline'>
                  {photo.name}
                </button>
              </td>
              <td className='px-3 py-2 text-atlas-muted'>{photo.place ?? '–'}</td>
              <td className='px-3 py-2 whitespace-nowrap tabular-nums'>{photo.day.words}</td>
              <td className='px-3 py-2'>{photo.trip ?? <span className='text-atlas-muted'>–</span>}</td>
              <td className='px-3 py-2'>
                <Tags tags={photo.tags} />
              </td>
            </tr>
          ))}
        </tbody>
      ))}
    </table>
  );
}

// 4. Contact sheet rows: a big photo, its facts as a boarding pass's fields
function SheetList({ narrow }) {
  const field = (label, value) => (
    <span className='grid content-start gap-1 rounded-md border border-dashed border-atlas-gold-muted/70 px-3 py-2'>
      <span className={LABEL}>{label}</span>
      <span className='text-sm text-atlas-cream'>{value || '–'}</span>
    </span>
  );
  return (
    <ByMonth
      list='grid gap-3'
      row={(photo) => (
        <li key={photo.id} className='grid'>
          <button
            type='button'
            onClick={NOTHING}
            className={`grid w-full cursor-pointer gap-4 rounded-xl border border-atlas-gold-muted/60 bg-atlas-deep/40 p-3 text-left transition hover:bg-atlas-gold/10 ${narrow ? '' : 'grid-cols-[15rem_minmax(0,1fr)]'}`}
          >
            <Picture photo={photo} className='aspect-[3/2] rounded-lg' />
            <span className='grid content-center gap-3'>
              <span className='text-lg font-semibold text-atlas-cream'>{photo.name}</span>
              <span className={`grid gap-2 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
                {field('Where', photo.place)}
                {field('Taken', photo.day.words)}
                {field('Trip', photo.trip)}
                <span className='grid content-start gap-1 rounded-md border border-dashed border-atlas-gold-muted/70 px-3 py-2'>
                  <span className={LABEL}>Tags</span>
                  {photo.tags.length ? <Tags tags={photo.tags} /> : <span className='text-sm'>–</span>}
                </span>
              </span>
            </span>
          </button>
        </li>
      )}
    />
  );
}

// 5. Diary: the day as a gold date stamp, the photo as a print, then its words
function DiaryList({ narrow }) {
  return (
    <ByMonth
      list='grid divide-y divide-dashed divide-atlas-gold-muted/60'
      row={(photo, i) => (
        <li key={photo.id} className='grid'>
          <button
            type='button'
            onClick={NOTHING}
            className={`grid w-full cursor-pointer items-center gap-5 py-4 text-left transition hover:bg-atlas-gold/5 ${
              narrow ? 'grid-cols-[4rem_minmax(0,1fr)]' : 'grid-cols-[5rem_12rem_minmax(0,1fr)_auto]'
            }`}
          >
            <span aria-hidden='true' className={`grid size-[4.5rem] place-content-center justify-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold ${i % 2 ? 'rotate-6' : '-rotate-6'} ${narrow ? 'size-16' : ''}`}>
              <span className='text-2xs font-bold uppercase tracking-wide leading-none'>{photo.day.month}</span>
              <span className='text-2xl font-bold leading-none'>{photo.day.day}</span>
              <span className='text-2xs leading-none'>{photo.day.year}</span>
            </span>
            <Picture photo={photo} className={`aspect-[4/3] border-4 border-photo-white shadow-paper ${i % 2 ? 'rotate-1' : '-rotate-1'}`} />
            <span className={`grid min-w-0 gap-1.5 ${narrow ? 'col-span-2' : ''}`}>
              <span className='text-lg font-semibold text-atlas-cream'>{photo.name}</span>
              <Fact icon={<FaMapMarkerAlt />}>{photo.place}</Fact>
              <Fact icon={<FaSuitcaseRolling />}>{photo.trip}</Fact>
              <Tags tags={photo.tags} />
            </span>
            {narrow ? null : <FaChevronRight aria-hidden='true' className='mr-2 text-atlas-gold' />}
          </button>
        </li>
      )}
    />
  );
}

// 6. Timeline: a gold line, a dot and the day at each photo; on a wide screen the photos either
// side of a line down the middle
function TimelineList({ narrow }) {
  const card = (photo) => (
    <button
      type='button'
      onClick={NOTHING}
      className='grid w-full cursor-pointer grid-cols-[9rem_minmax(0,1fr)] gap-3 rounded-xl border border-atlas-gold-muted/60 bg-atlas-deep/40 p-2.5 text-left transition hover:bg-atlas-gold/10'
    >
      <Picture photo={photo} className='aspect-[4/3] rounded-lg' />
      <span className='grid min-w-0 content-center gap-1'>
        <span className='truncate font-semibold text-atlas-cream'>{photo.name}</span>
        <Fact icon={<FaMapMarkerAlt />}>{photo.place}</Fact>
        <Tags tags={photo.tags} />
      </span>
    </button>
  );
  if (narrow) {
    return (
      <ol className='relative grid gap-4 pl-8'>
        <span aria-hidden='true' className='absolute top-2 bottom-2 left-2.5 w-0.5 bg-atlas-gold/60' />
        {PHOTO_LIST_SAMPLE.map((group) => (
          <li key={group.month} className='grid gap-3'>
            <span className='relative text-lg text-atlas-title'>
              <span aria-hidden='true' className='absolute top-1.5 -left-[1.6rem] size-4 rounded-full border-2 border-atlas-gold bg-atlas-gold' />
              {group.month}
            </span>
            {group.photos.map((photo) => (
              <span key={photo.id} className='relative grid gap-1'>
                <span aria-hidden='true' className='absolute top-1 -left-[1.45rem] size-2.5 rounded-full border-2 border-atlas-gold bg-atlas-deep' />
                <span className='text-xs text-atlas-gold'>{photo.day.words}</span>
                {card(photo)}
              </span>
            ))}
          </li>
        ))}
      </ol>
    );
  }
  let side = 0;
  return (
    <ol className='relative grid gap-4'>
      <span aria-hidden='true' className='absolute top-0 bottom-0 left-1/2 w-0.5 -translate-x-1/2 bg-atlas-gold/60' />
      {PHOTO_LIST_SAMPLE.map((group) => (
        <li key={group.month} className='grid gap-4'>
          <span className='relative z-[1] justify-self-center rounded-full border border-atlas-gold bg-atlas-deep px-4 py-1 text-lg text-atlas-title'>{group.month}</span>
          {group.photos.map((photo) => {
            const left = side++ % 2 === 0;
            return (
              <span key={photo.id} className='grid grid-cols-[minmax(0,1fr)_3rem_minmax(0,1fr)] items-center'>
                <span className={left ? 'grid' : 'grid justify-items-end pr-2 text-sm text-atlas-gold'}>{left ? card(photo) : photo.day.words}</span>
                <span aria-hidden='true' className='relative z-[1] size-3.5 justify-self-center rounded-full border-2 border-atlas-gold bg-atlas-deep' />
                <span className={left ? 'pl-2 text-sm text-atlas-gold' : 'grid'}>{left ? photo.day.words : card(photo)}</span>
              </span>
            );
          })}
        </li>
      ))}
    </ol>
  );
}

// 7. Preview pane: a compact list, the photo pointed at shown large beside it
function PreviewList({ narrow }) {
  const [active, setActive] = useState(ALL_PHOTOS[0].id);
  const shown = ALL_PHOTOS.find((photo) => photo.id === active) ?? ALL_PHOTOS[0];
  const list = (
    <ByMonth
      list='grid gap-1'
      row={(photo) => (
        <li key={photo.id} className='grid'>
          <button
            type='button'
            onClick={NOTHING}
            onMouseEnter={() => setActive(photo.id)}
            onFocus={() => setActive(photo.id)}
            className={`grid w-full cursor-pointer grid-cols-[4.5rem_minmax(0,1fr)] items-center gap-3 rounded-lg border p-1.5 text-left transition ${
              photo.id === active && !narrow ? 'border-atlas-gold bg-atlas-gold/10' : 'border-transparent hover:bg-atlas-gold/10'
            }`}
          >
            <Picture photo={photo} className='aspect-[4/3] rounded-md' />
            <span className='grid min-w-0 gap-0.5'>
              <span className='truncate font-semibold text-atlas-cream'>{photo.name}</span>
              <span className='truncate text-xs text-atlas-muted'>{photo.day.words}</span>
            </span>
          </button>
        </li>
      )}
    />
  );
  if (narrow) return list;
  return (
    <div className='grid grid-cols-[minmax(0,22rem)_minmax(0,1fr)] gap-6'>
      {list}
      <div className='sticky top-4 grid content-start gap-4 self-start rounded-xl border border-atlas-gold-muted/60 bg-atlas-deep/40 p-4' aria-live='polite'>
        <span className='relative grid aspect-[3/2] overflow-hidden rounded-lg bg-photo-stage'>
          <img src={shown.displayUrl} alt='' className='absolute inset-0 size-full object-contain' />
        </span>
        <span className='grid gap-1'>
          <span className='text-xl font-semibold text-atlas-cream'>{shown.name}</span>
          <span className='grid grid-cols-3 gap-3 pt-1'>
            <span className='grid gap-0.5'>
              <span className={LABEL}>Where</span>
              <span className='text-sm'>{shown.place ?? '–'}</span>
            </span>
            <span className='grid gap-0.5'>
              <span className={LABEL}>Taken</span>
              <span className='text-sm'>{shown.day.words}</span>
            </span>
            <span className='grid gap-0.5'>
              <span className={LABEL}>Trip</span>
              <span className='text-sm'>{shown.trip ?? '–'}</span>
            </span>
          </span>
        </span>
        <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm'>
          <FaTag aria-hidden='true' className='text-atlas-gold' />
          {shown.tags.length ? <Tags tags={shown.tags} /> : <span className='text-atlas-muted'>No tags</span>}
        </span>
        <button type='button' onClick={NOTHING} className='btn-atlas justify-self-start [--btn-size:1rem]'>
          Open the photo
        </button>
      </div>
    </div>
  );
}

// 8. The table's headings with a slim ticket for each row (22 Dec 2026, the user's wish: "a
// combination of design 2 and 3, with the table view but the ticket style"): the headings and
// every ticket share one set of columns, so each fact sits under its heading
const TICKET_STUB = '8.5rem';
const TICKET_COLUMNS = `${TICKET_STUB} minmax(0,1.5fr) minmax(0,1.3fr) 7.5rem minmax(0,1fr) minmax(0,1.1fr)`;
function TicketTableList({ narrow }) {
  if (narrow) return <TicketList narrow />;
  const cell = 'min-w-0 px-3 py-2';
  return (
    <div className='grid gap-5'>
      <div aria-hidden='true' className='grid border-b border-atlas-gold-muted pb-2' style={{ gridTemplateColumns: TICKET_COLUMNS }}>
        {['Photo', 'Name', 'Where', 'Taken', 'Trip', 'Tags'].map((heading, i) => (
          <span key={heading} className={`${LABEL} ${i === 0 ? 'text-center' : 'px-3'}`}>
            {heading}
          </span>
        ))}
      </div>
      {PHOTO_LIST_SAMPLE.map((group) => (
        <section key={group.month} className='grid gap-3' aria-label={group.month}>
          <MonthHeading>{group.month}</MonthHeading>
          <ul className='grid gap-2.5'>
            {group.photos.map((photo) => (
              <li key={photo.id} className='stub-ticket stub-ticket-slim stub-ticket-link relative grid overflow-hidden'>
                <button
                  type='button'
                  onClick={NOTHING}
                  data-ticket-open=''
                  style={{ gridTemplateColumns: TICKET_COLUMNS }}
                  className='grid w-full cursor-pointer items-center rounded-[11px] text-left text-sm text-atlas-cream focus-visible:outline-offset-[-3px]'
                >
                  <span aria-hidden='true' className='relative grid h-full min-h-[5.5rem] border-r-2 border-dashed border-atlas-gold-muted'>
                    <Picture photo={photo} className='absolute! inset-0' />
                  </span>
                  <span className={`${cell} line-clamp-2 pl-4 text-base font-semibold`}>{photo.name}</span>
                  <span className={`${cell} ${photo.place ? '' : 'text-atlas-muted'}`}>{photo.place ?? '–'}</span>
                  <span className={`${cell} tabular-nums`}>{photo.day.words}</span>
                  <span className={`${cell} ${photo.trip ? '' : 'text-atlas-muted'}`}>{photo.trip ?? '–'}</span>
                  <span className={`${cell} pr-4`}>{photo.tags.length ? <Tags tags={photo.tags} /> : <span className='text-atlas-muted'>–</span>}</span>
                </button>
                <span aria-hidden='true' className='stub-ticket-line' />
                <span aria-hidden='true' style={{ left: `calc(${TICKET_STUB} - 1px - 0.625rem)` }} className='stub-ticket-notch absolute -top-2.5 z-[2] size-5 rounded-full' />
                <span aria-hidden='true' style={{ left: `calc(${TICKET_STUB} - 1px - 0.625rem)` }} className='stub-ticket-notch absolute -bottom-2.5 z-[2] size-5 rounded-full' />
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

const DESIGNS = {
  now: NowList,
  tickets: TicketList,
  table: TableList,
  sheet: SheetList,
  diary: DiaryList,
  timeline: TimelineList,
  preview: PreviewList,
  ticketTable: TicketTableList,
};

/**
 * Dev only (the design lab): the photo album's list view drawn one way (`design`, an id of
 * utils/designLab/photoListOptions.js PHOTO_LIST_DESIGNS) with the sample photos, on the album
 * panel's navy; `narrow` draws it as on a phone. Pressing a photo does nothing here.
 */
function PhotoListSample({ design, narrow = false }) {
  const Design = DESIGNS[design];
  return (
    <div data-keep-navy='' className={`atlas-card grid w-full p-5 ${narrow ? 'max-w-[21rem]' : ''}`} data-lab-photo-list={design}>
      <Design narrow={narrow} />
    </div>
  );
}

export default PhotoListSample;
