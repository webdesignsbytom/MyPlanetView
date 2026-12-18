import React, { useId, useState } from 'react';
// Icons
import { FaLock, FaCalendarAlt } from 'react-icons/fa';
// Components
import PressedChoices from '@/components/photos/PressedChoices';
import BadgeOwnerSwitch from '@/components/achievements/BadgeOwnerSwitch';
import PanelTabs from '@/components/common/PanelTabs';
import OneShotChapters from '@/components/oneShots/OneShotChapters';
import AlbumSidebar from '@/components/photos/album/AlbumSidebar';
import SettingsNav from '@/components/map/settings/SettingsNav';
// Utils
import {
  ADMIN_FILTER,
  ADMIN_FILTER_ON,
  ADMIN_FILTERS,
  BUCKET_FILTER_OFF,
  BUCKET_FILTER_ON,
  PERIOD_OFF,
  PERIOD_ON,
  PHOTO_TAB,
  PHOTO_TABS,
  PHOTO_TAB_OFF,
  PHOTO_TAB_ON,
} from '@/utils/layout/tabStyles';
import { oneShotGroups } from '@/utils/oneShots/oneShotWords';
import { POSTCARD_PHOTO_TABS } from '@/utils/postcards/postcardRules';
import { statusFilters } from '@/utils/feedback/feedbackForm';
import { settingsSectionsFor } from '@/utils/map/settingsSections';

// Made-up numbers for the samples
const POSTCARD_COUNTS = { c: 6, w: 4, l: 12 };
const TRAVELLERS = [
  { id: 'charlie', name: 'Charlie' },
  { id: 'alex', name: 'Alex' },
  { id: 'robin', name: 'Robin' },
];
const BUCKET_COUNTS = [
  { id: 'all', label: 'All', count: 8 },
  { id: 'todo', label: 'To do', count: 6 },
  { id: 'done', label: 'Completed', count: 2 },
];
const FEEDBACK_FILTERS = statusFilters({ NEW: 3, IN_PROGRESS: 1, DONE: 5, WONT_DO: 1 });
const PERIODS = ['Last 30 days', 'All time'];

// The site's PanelTabs, with the two the Strings panel had until 19 Dec 2026
const STRINGS_TABS = [
  { id: 'VISITED', label: 'Visited' },
  { id: 'PLANNED', label: 'Planned' },
];
// Settings' parts, as the map's owner has them
const SETTINGS_PARTS = settingsSectionsFor({ hasMap: true, canEdit: true, canManage: true, isOwner: true, visited: true, design: true });
// Wildlife's chapters, for Life's One Shots' index
const WILDLIFE_CHAPTERS = oneShotGroups('WILDLIFE');
// A country's trip albums, as its ticket and the photo album show them
const TRIP_ALBUMS = [
  { key: 'all', label: 'Every photo (12)' },
  { key: 'paris', label: 'Paris again (5)' },
  { key: 'summer', label: 'Italian summer (7)' },
];
// The photo album's years, the newest open to its months
const ALBUM_YEARS = [
  { key: '2024', label: '2024', sub: '18 photos', months: ['February', 'January'] },
  { key: '2023', label: '2023', sub: '42 photos' },
  { key: '2019', label: '2019', sub: '9 photos' },
];

/**
 * One row of tabs, or of buttons that work like them, on the design lab (17 Dec 2026, the
 * user's wish: "we will be working on the selector tabs"), drawn with the site's own classes
 * (utils/layout/tabStyles.js) or component, on what it sits on there, and working: a press (or the
 * arrow keys on a real row of tabs) chooses one, and the line under says which. `type` is one of
 * utils/designLab/tabOptions.js' TAB_TYPES; `width` the samples' width ("As wide as a phone").
 */
function TabSample({ type, width }) {
  const uid = useId();
  const [at, setAt] = useState(0);
  const [owner, setOwner] = useState(null);
  const [view, setView] = useState(TRIP_ALBUMS[0].key);
  const [albumRow, setAlbumRow] = useState('2024-February');
  const [settingsPart, setSettingsPart] = useState(SETTINGS_PARTS[0].id);
  const panelId = `${uid}-panel`;

  // A real row of tabs, the site's own (PanelTabs), and the part it shows
  if (type === 'panel') {
    const tabs = STRINGS_TABS;
    return (
      <div className={`atlas-card grid w-full gap-3 p-5 ${width}`}>
        <PanelTabs
          label='Strings'
          tabs={tabs}
          value={tabs[at].id}
          onChange={(id) => setAt(tabs.findIndex((tab) => tab.id === id))}
          tabId={(id) => `${uid}-tab-${id}`}
          panelId={() => panelId}
        />
        <p id={panelId} role='tabpanel' aria-labelledby={`${uid}-tab-${tabs[at].id}`} className='text-sm text-atlas-muted' data-lab-showing=''>
          Here: what “{tabs[at].label}” shows.
        </p>
      </div>
    );
  }

  // Buttons pressed one at a time: what they show now
  const showing = (label) => (
    <p className='text-sm text-atlas-muted' data-lab-showing=''>
      Showing: {label}
    </p>
  );

  // Life's One Shots' chapter index, the site's own (OneShotChapters), at its width on the panel
  if (type === 'lists') {
    const chapter = WILDLIFE_CHAPTERS[at] || WILDLIFE_CHAPTERS[0];
    return (
      <div className={`atlas-card grid w-full gap-3 p-5 ${width}`}>
        <div className='grid w-full max-w-[17rem]'>
          <OneShotChapters
            list='WILDLIFE'
            groups={WILDLIFE_CHAPTERS}
            value={chapter.group}
            onChoose={(group) => setAt(WILDLIFE_CHAPTERS.findIndex((g) => g.group === group))}
          />
        </div>
        {showing(chapter.label)}
      </div>
    );
  }

  if (type === 'album') {
    return (
      <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
        <PressedChoices label='France’s trips' name='lab-album-view' options={TRIP_ALBUMS} value={view} onChange={setView} />
        {showing(TRIP_ALBUMS.find((album) => album.key === view).label)}
      </div>
    );
  }

  if (type === 'albumSide') {
    const rows = ALBUM_YEARS.flatMap((year) => [
      { key: year.key, label: year.label, sub: year.sub, chevron: year.months ? 'down' : 'right', expanded: Boolean(year.months), current: albumRow === year.key, onSelect: () => setAlbumRow(year.key) },
      ...(year.months ?? []).map((month) => ({
        key: `${year.key}-${month}`,
        label: month,
        nested: true,
        icon: <FaCalendarAlt />,
        current: albumRow === `${year.key}-${month}`,
        onSelect: () => setAlbumRow(`${year.key}-${month}`),
      })),
    ]);
    return (
      <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
        <div className='w-full max-w-72'>
          <AlbumSidebar label='The years' name='lab' rows={rows} />
        </div>
        {showing(albumRow.replace('-', ' '))}
      </div>
    );
  }

  // Settings' list, the site's own (SettingsNav), at its width in the panel
  if (type === 'settingsSide') {
    return (
      <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
        <div className='grid w-full max-w-[16rem]'>
          <SettingsNav
            sections={SETTINGS_PARTS}
            value={settingsPart}
            onChoose={setSettingsPart}
            buttonId={(id) => `${uid}-settings-${id}`}
            sectionId={(id) => `${uid}-settings-part-${id}`}
          />
        </div>
        {showing(SETTINGS_PARTS.find((part) => part.id === settingsPart).label)}
      </div>
    );
  }

  if (type === 'postcard') {
    return (
      <div className={`atlas-card grid w-full gap-3 p-5 ${width}`}>
        <p id={`${uid}-label`} className='text-sm font-medium'>
          The photo on the front
        </p>
        <div role='group' aria-labelledby={`${uid}-label`} className={PHOTO_TABS}>
          {POSTCARD_PHOTO_TABS.map((t, i) => (
            <button key={t.value} type='button' aria-pressed={at === i} onClick={() => setAt(i)} className={`${PHOTO_TAB} ${at === i ? PHOTO_TAB_ON : PHOTO_TAB_OFF}`}>
              {t.free ? null : <FaLock aria-hidden='true' className='text-xs' />}
              <span>{t.label}</span>
              {POSTCARD_COUNTS[t.value] ? <span className='text-xs font-normal'>({POSTCARD_COUNTS[t.value]})</span> : null}
            </button>
          ))}
        </div>
        {showing(POSTCARD_PHOTO_TABS[at].label)}
      </div>
    );
  }

  if (type === 'owner') {
    return (
      <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
        <BadgeOwnerSwitch travellers={TRAVELLERS} value={owner} onChange={setOwner} />
        {showing(TRAVELLERS.find((t) => t.id === owner)?.name ?? 'Everyone')}
      </div>
    );
  }

  if (type === 'bucket') {
    // Straight on the page, as the bucket list page's (its ground's words, in either mode)
    return (
      <div className={`bucket-section grid w-full gap-4 p-5 text-ground-ink ${width}`}>
        <div role='group' aria-label='Show' className='grid grid-flow-col justify-start gap-2'>
          {BUCKET_COUNTS.map((f, i) => (
            <button key={f.id} type='button' aria-pressed={at === i} onClick={() => setAt(i)} className={at === i ? BUCKET_FILTER_ON : BUCKET_FILTER_OFF}>
              {f.label} ({f.count})
            </button>
          ))}
        </div>
        <p className='text-sm' data-lab-showing=''>
          Showing: {BUCKET_COUNTS[at].label}
        </p>
      </div>
    );
  }

  if (type === 'admin') {
    return (
      <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
        <fieldset className='grid gap-2'>
          <legend className='text-sm font-medium'>Show</legend>
          <div className={`${ADMIN_FILTERS} pt-2`}>
            {FEEDBACK_FILTERS.map((f, i) => (
              <button key={f.id} type='button' aria-pressed={at === i} onClick={() => setAt(i)} className={at === i ? ADMIN_FILTER_ON : ADMIN_FILTER}>
                {f.label} ({f.count})
              </button>
            ))}
          </div>
        </fieldset>
        {showing(FEEDBACK_FILTERS[at].label)}
      </div>
    );
  }

  // 'period'
  return (
    <div className={`atlas-card grid w-full gap-4 p-5 ${width}`}>
      <div role='group' aria-label='Which sign-ups' className='grid grid-cols-2 gap-2 justify-self-start'>
        {PERIODS.map((label, i) => (
          <button key={label} type='button' aria-pressed={at === i} onClick={() => setAt(i)} className={at === i ? PERIOD_ON : PERIOD_OFF}>
            {label}
          </button>
        ))}
      </div>
      {showing(PERIODS[at])}
    </div>
  );
}

export default TabSample;
