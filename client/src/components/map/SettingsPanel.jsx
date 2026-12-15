import React, { useId, useRef, useState } from 'react';
// Components
import MapPanel from './MapPanel';
import MapStylePicker from './MapStylePicker';
import MapTypePicker from './MapTypePicker';
import LandmarkPinsPicker from './LandmarkPinsPicker';
import DistanceUnitPicker from './DistanceUnitPicker';
import MapSettingsToggles, { DASHED_BETWEEN } from './MapSettingsToggles';
import DeleteMapSection from './DeleteMapSection';
import MainMapSection from './MainMapSection';
import MapUpgradeSection from './MapUpgradeSection';
import MapDownloadSection from './MapDownloadSection';
import MapImportSection from './MapImportSection';
import MapHomeSection from './MapHomeSection';
import TravelCopySection from '@/components/travelCopies/TravelCopySection';
import MapDesignSection from './design/MapDesignSection';
import VisitedLookSection from './design/VisitedLookSection';
import SupporterBadgeSection from './SupporterBadgeSection';
import FreeMonthSection from './FreeMonthSection';
import ChristmasSection from './christmas/ChristmasSection';
import MapSetupForm from '@/components/onboarding/MapSetupForm';
// Utils
import { saveMapSetup } from '@/utils/map/saveMapSetup';
import { distanceUnitFor } from '@/utils/map/distanceUnits';
import { isSeasonStyle } from '@/utils/map/mapStyles';

const TABS = [
  { id: 'view', label: 'How it looks' },
  { id: 'map', label: 'This map' },
];

// Settings: how the map looks. Its style is the map's (docs/API.md "Map styles"; 22 Nov 2026,
// the user's wish): the owner and co-owners choose it (`onMapStyleChange`, also kept as their
// own for maps without one) and everyone who opens the map sees it, share links too; anyone
// else's choice is for their own maps. The rest is yours alone, on every map. The owner and
// co-owners also set how the places been to show, the map's own in every style
// (VisitedLookSection, docs/API.md "The visited look"), and the map's own design under the map
// style (MapDesignSection,
// docs/API.md "Map designs"): one per map style, so the section is the map style's own; the
// owner of a paid account, their supporter badge's switch (SupporterBadgeSection). In December
// and January the owner and co-owners are offered the Christmas map too (`seasonalStyles`;
// docs/API.md "Seasonal map styles"): while the map wears it, ChristmasSection takes the place of
// the visited look and the design, which the Christmas paper covers (kept for after), with its
// switch round (`onChristmasSwap`); and,
// for editors,
// this map's travellers and its photos as a zip ("Print or download"); for the owner and
// co-owners, bringing travels from another map and the requests to copy from this one
// (TravelCopySection); for the owner, its
// name, group, making it the main map (the one the plan includes) and deletion. The two tabs are
// ticket tabs: the open one is parchment and sits on the panel's brown rule. They follow
// the ARIA tabs pattern: only the open tab is in the tab order, the arrow keys (and Home,
// End) move between tabs and open them, and each tab names its panel.
function SettingsPanel({
  settings,
  onChangeSetting,
  map,
  mapStyle = settings.style,
  onMapStyleChange = null,
  canEdit,
  isOwner,
  canManage = isOwner,
  locked = false,
  onMapSaved,
  onDesignChange,
  designPreview,
  onVisitedLookChange = null,
  visitedPreview,
  onMapDeleted,
  onUpgradePay,
  onShowTips = null,
  // The keyboard shortcuts' list, from Help (13 Dec 2026)
  onShowShortcuts = null,
  seasonalStyles = undefined,
  onChristmasSwap = null,
  onClose,
}) {
  // Someone else's choice of style is what this map shows (their own applies to their maps)
  const ownersStyle = !onMapStyleChange && mapStyle !== settings.style;
  const [tab, setTab] = useState('view');
  // "Saved" outlives the form, which starts afresh after a save that changes the map
  const [mapSaved, setMapSaved] = useState(false);
  const showTabs = Boolean(map) && canEdit;
  const uid = useId();
  const tabsRef = useRef(null);
  const tabId = (id) => `${uid}-tab-${id}`;
  const panelId = (id) => `${uid}-panel-${id}`;

  const handleTabKeys = (e) => {
    const index = TABS.findIndex((t) => t.id === tab);
    const next = {
      ArrowRight: (index + 1) % TABS.length,
      ArrowLeft: (index - 1 + TABS.length) % TABS.length,
      Home: 0,
      End: TABS.length - 1,
    }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    setTab(TABS[next].id);
    tabsRef.current?.querySelectorAll('[role="tab"]')[next]?.focus();
  };

  // The open panel, labelled by its tab (no tab semantics when there's only one). Focusable, as
  // a tab panel is, but never ringed: a press on its empty space focuses it, and any key after
  // (a screenshot's) drew a gold box round everything (14 Dec 2026, the user's report: "people
  // dont need to know they have selected this container"); its controls keep their own rings
  const panelProps = (id) =>
    showTabs ? { role: 'tabpanel', id: panelId(id), 'aria-labelledby': tabId(id), tabIndex: 0 } : {};
  const PANEL = `grid gap-5${showTabs ? ' outline-none' : ''}`;

  return (
    <MapPanel roomy title='Settings' onClose={onClose}>
      {showTabs ? (
        <div
          ref={tabsRef}
          role='tablist'
          aria-label='Settings'
          onKeyDown={handleTabKeys}
          className='grid grid-cols-2 gap-2 border-b-2 border-poster-brown px-1'
        >
          {TABS.map((t) => (
            <button
              key={t.id}
              id={tabId(t.id)}
              type='button'
              role='tab'
              aria-selected={tab === t.id}
              aria-controls={panelId(t.id)}
              tabIndex={tab === t.id ? 0 : -1}
              onClick={() => setTab(t.id)}
              className={`border-2 border-b-0 border-poster-brown px-3 pb-1.5 pt-2 font-travel text-base uppercase leading-tight tracking-wide transition ${
                tab === t.id ? 'paper-aged translate-y-0.5 text-poster-red-deep' : 'border-dashed bg-paper-cream text-colour9 hover:brightness-95'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      ) : null}

      {/* Both panels stay on the page (the closed one hidden), so every tab's
          aria-controls has its panel, and a half-filled map form survives a look at the other tab */}
      {/* A dashed rule between each of its sections (DASHED_BETWEEN; 15 Dec 2026, the user's wish) */}
      <div {...panelProps('view')} hidden={showTabs && tab !== 'view'} data-settings-view='' className={`${PANEL} ${DASHED_BETWEEN}`}>
        {onMapStyleChange ? (
          <MapStylePicker
            value={mapStyle}
            note='Everyone who opens this map sees it in this style, people you share it with too.'
            onChange={onMapStyleChange}
            seasonal={seasonalStyles}
          />
        ) : (
          <MapStylePicker
            value={settings.style}
            note={ownersStyle ? 'This map is shown in the style its owner chose, so the one you pick here is for your own maps.' : null}
            onChange={(style) => onChangeSetting('style', style)}
          />
        )}
        {/* How the places been to show, in every style (25 Nov 2026, the user's wish), so above the
            style's own design */}
        {map && canManage && isSeasonStyle(mapStyle) ? <ChristmasSection map={map} onSwap={onChristmasSwap} /> : null}
        {map && canManage && onVisitedLookChange && !isSeasonStyle(mapStyle) ? (
          <VisitedLookSection map={map} styleId={mapStyle} onSave={onVisitedLookChange} preview={visitedPreview} />
        ) : null}
        {/* Under the style it belongs to (23 Nov 2026, the user's wish: it was at the top) */}
        {map && canManage && onDesignChange && !isSeasonStyle(mapStyle) ? (
          <MapDesignSection key={mapStyle} map={map} styleId={mapStyle} onDesignChange={onDesignChange} preview={designPreview} />
        ) : null}
        {/* A paying owner's badge on their maps' banner, and its switch (24 Nov 2026, the user's wish) */}
        {map?.supporter && isOwner ? (
          <SupporterBadgeSection
            supporter={map.supporter}
            checked={settings.showSupporterBadge !== false}
            onChange={(on) => onChangeSetting('showSupporterBadge', on)}
          />
        ) : null}
        <MapTypePicker value={settings.mapType} onChange={(type) => onChangeSetting('mapType', type)} />
        <LandmarkPinsPicker value={settings.landmarkPins} onChange={(mode) => onChangeSetting('landmarkPins', mode)} />
        <DistanceUnitPicker
          value={distanceUnitFor(settings.distanceUnit, map?.stats?.homeCountryCode)}
          onChange={(unit) => onChangeSetting('distanceUnit', unit)}
        />
        <MapSettingsToggles settings={settings} onChange={onChangeSetting} onShowTips={onShowTips} onShowShortcuts={onShowShortcuts} />
      </div>
      {showTabs ? (
        <div {...panelProps('map')} hidden={tab !== 'map'} className={PANEL}>
          <MapSetupForm
            // Fresh after each save, so new travellers carry their ids
            key={`${map.name}|${map.groupType}|${map.travellers.map((t) => `${t.id}:${t.name}`).join(',')}`}
            initial={map}
            canRename={canManage}
            splitUkNote
            // Each traveller's optional date of birth: asked here, never at sign-up (23 Nov 2026)
            askBirthDate
            // Who it's for behind "Change map type" (27 Nov 2026, the user's wish)
            typeBehindButton
            submitLabel='Save map'
            saved={mapSaved}
            onSavedChange={setMapSaved}
            wideSubmit
            onSubmit={async (form) => {
              await saveMapSetup(map.id, map, form, { canRename: canManage });
              await onMapSaved();
            }}
          />
          {/* Where the map's people live, for the statistics' distances (docs/API.md "Stats") */}
          {canManage ? <MapHomeSection map={map} onChanged={onMapSaved} /> : null}
          <MapDownloadSection map={map} />
          {/* Trips, photos and stories from Polarsteps (docs/API.md, "Importing from Polarsteps") */}
          <MapImportSection map={map} />
          {/* Bringing travels from another map, and the requests to copy from this one (docs/API.md, "Travel copies") */}
          {canManage ? <TravelCopySection map={map} /> : null}
          {/* A free month from the owner for whoever opens their links (docs/API.md "Where sign-ups come from") */}
          {isOwner ? (
            <FreeMonthSection checked={settings.offerFreeMonth !== false} onChange={(on) => onChangeSetting('offerFreeMonth', on)} />
          ) : null}
          {isOwner && !map.isDefault ? <MapUpgradeSection map={map} locked={locked} onChanged={onMapSaved} onPay={onUpgradePay} /> : null}
          {isOwner && !map.isDefault ? <MainMapSection map={map} locked={locked} onChanged={onMapSaved} /> : null}
          {isOwner && !map.isDefault ? <DeleteMapSection map={map} locked={locked} onDeleted={onMapDeleted} /> : null}
        </div>
      ) : null}
    </MapPanel>
  );
}

export default SettingsPanel;
