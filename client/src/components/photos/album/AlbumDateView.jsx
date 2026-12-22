import React, { useEffect, useMemo, useRef, useState } from 'react';
// Icons
import { FaCalendarAlt, FaImages } from 'react-icons/fa';
// Components
import AlbumLoading from '@/components/photos/AlbumLoading';
import AlbumEmpty from '@/components/photos/AlbumEmpty';
import AlbumSidebar from './AlbumSidebar';
import AlbumGallery from './AlbumGallery';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { albumYears, monthHeading, monthRange, monthTitle, yearRange } from '@/utils/photos/photoFolders';
import { photoPlace } from '@/utils/photos/albumLayout';
import { photoCountWords } from '@/utils/photos/photoSearch';

const ALL = { kind: 'all' };
const byMonth = () => monthHeading;
const TAKEN_EMPTY = (
  <AlbumEmpty name='taken' icon={<FaCalendarAlt />} title='No photos yet' text='Photos show here by the day they were taken, under each month.' />
);

/**
 * The photo album "By date taken" (17 Dec 2026, the user's redesign): its years down the side,
 * newest first, each opening to its months, and the photos of what's chosen beside them: every
 * photo under its month to start with, a year's, or a month's (`groups` the photo folders, whose
 * `months` count them). On a phone the years are all there is until one of them, a month or "Every
 * photo" is pressed, which then takes their place under a way back. `gallery` is what every
 * gallery gets (playing, the slideshow, tagging); `total` the album's photos.
 */
function AlbumDateView({ groups, loading, error, source, version, onPhone, total = null, gallery }) {
  const years = useMemo(() => albumYears(groups?.months), [groups]);
  const [chosen, setChosen] = useState(onPhone ? null : ALL);
  const [open, setOpen] = useState(null);
  const headingRef = useRef(null);
  const focusTitle = useRef(false);
  useEffect(() => {
    if (!focusTitle.current) return;
    focusTitle.current = false;
    headingRef.current?.focus();
  }, [chosen]);
  // A wide screen always shows something; a phone its list until one is pressed
  const showing = chosen ?? (onPhone ? null : ALL);
  const choose = (next) => {
    focusTitle.current = onPhone;
    setChosen(next);
  };

  const rows = [
    {
      key: 'all',
      label: 'Every photo',
      sub: total ? photoCountWords(total) : null,
      icon: <FaImages />,
      chevron: onPhone ? 'right' : null,
      current: !onPhone && showing?.kind === 'all',
      onSelect: () => choose(ALL),
      data: { 'data-album-date': 'all' },
    },
  ];
  for (const year of years) {
    const expanded = open === year.year;
    rows.push({
      key: year.year,
      label: year.year,
      sub: photoCountWords(year.count),
      picture: year.cover?.thumbUrl ?? null,
      chevron: expanded ? 'down' : 'right',
      expanded,
      current: !onPhone && showing?.kind === 'year' && showing.key === year.year,
      onSelect: () => {
        // A phone opens and closes its months; a wide screen shows the year too
        if (onPhone) {
          setOpen(expanded ? null : year.year);
          return;
        }
        const showingIt = showing?.kind === 'year' && showing.key === year.year;
        setOpen(expanded && showingIt ? null : year.year);
        choose({ kind: 'year', key: year.year, count: year.count });
      },
      data: { 'data-album-date': year.year },
    });
    if (!expanded) continue;
    if (onPhone) {
      rows.push({
        key: `${year.year}-all`,
        label: `All of ${year.year}`,
        sub: photoCountWords(year.count),
        icon: <FaImages />,
        nested: true,
        chevron: 'right',
        onSelect: () => choose({ kind: 'year', key: year.year, count: year.count }),
        data: { 'data-album-date': `${year.year}-all` },
      });
    }
    for (const month of year.months) {
      rows.push({
        key: month.month,
        label: month.label,
        sub: photoCountWords(month.count),
        picture: month.cover?.thumbUrl ?? null,
        icon: <FaCalendarAlt />,
        nested: true,
        chevron: 'right',
        current: !onPhone && showing?.kind === 'month' && showing.key === month.month,
        onSelect: () => choose({ kind: 'month', key: month.month, count: month.count }),
        data: { 'data-album-date': month.month },
      });
    }
  }

  const base = { ...source, ...MAP_PHOTOS };
  const backToList = { label: 'Back to the years', onBack: () => setChosen(null) };
  let main = null;
  if (showing?.kind === 'all') {
    main = (
      <AlbumGallery
        key='all'
        {...gallery}
        filters={base}
        sortKind='taken'
        headingFor={byMonth}
        caption={photoPlace}
        version={version}
        empty={TAKEN_EMPTY}
        back={onPhone ? backToList : null}
        title={onPhone ? 'Every photo' : null}
        sub={onPhone && total ? photoCountWords(total) : null}
        note={total ? photoCountWords(total) : null}
        headingRef={headingRef}
      />
    );
  } else if (showing) {
    const range = showing.kind === 'year' ? yearRange(showing.key) : monthRange(showing.key);
    const title = showing.kind === 'year' ? showing.key : monthTitle(showing.key);
    main = (
      <AlbumGallery
        key={showing.key}
        {...gallery}
        filters={{ ...base, search: range }}
        sortKind='taken'
        headingFor={showing.kind === 'year' ? byMonth : null}
        caption={photoPlace}
        version={version}
        empty={TAKEN_EMPTY}
        back={onPhone ? backToList : { label: 'Every photo', onBack: () => setChosen(ALL) }}
        title={title}
        sub={photoCountWords(showing.count)}
        headingRef={headingRef}
      />
    );
  }

  const list =
    loading && !years.length ? (
      <AlbumLoading title='Loading the years…' />
    ) : (
      <>
        {error && !years.length ? (
          <p role='alert' className='text-sm text-status-critical'>
            {error}
          </p>
        ) : null}
        <AlbumSidebar name='date' label='Years and months' rows={rows} />
      </>
    );

  if (onPhone) {
    return main ?? <div className='grid min-h-0 content-start gap-3 overflow-y-auto pb-4' data-album-list=''>{list}</div>;
  }
  return (
    <div className='grid min-h-0 grid-cols-[minmax(15rem,20rem)_minmax(0,1fr)] gap-5' data-album-columns=''>
      <div className='grid min-h-0 content-start gap-3 overflow-y-auto border-r border-atlas-gold-muted/50 pb-4 pr-4' data-album-list=''>
        {list}
      </div>
      {main}
    </div>
  );
}

export default AlbumDateView;
