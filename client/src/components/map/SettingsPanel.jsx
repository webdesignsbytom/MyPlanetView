import React, { useEffect, useId, useRef, useState } from 'react';
// Icons
import { FaChevronLeft } from 'react-icons/fa';
// Components
import MapPanel from './MapPanel';
import MapStylePicker from './MapStylePicker';
import MapTypePicker from './MapTypePicker';
import MapDesignSection from './design/MapDesignSection';
import VisitedLookSection from './design/VisitedLookSection';
import ChristmasSection from './christmas/ChristmasSection';
import SettingsNav from './settings/SettingsNav';
import LookSettings from './settings/LookSettings';
import MapPartSettings from './settings/MapPartSettings';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Utils
import { PHONE_QUERY } from '@/utils/layout/phone';
import { isSeasonStyle } from '@/utils/map/mapStyles';
import { keepSettingsSection, openingSection, settingsSectionsFor } from '@/utils/map/settingsSections';
import { DASHED_STACK, SETTINGS_HEADING, SETTINGS_NOTE } from './settings/settingsLook';

/**
 * Settings (18 Dec 2026, the user's design): a list down the side (SettingsNav) and the part
 * chosen beside it, in two columns, the panel 68rem wide (the user: 76% of the screen was "way
 * too wide") and one height whatever part shows. On a phone the list is all there is until a part is pressed, which then takes its
 * place under "All settings", the way back. The parts (utils/map/settingsSections.js):
 * - how the map looks: its style and type; for the map's editors how the places been to
 *   show (VisitedLookSection, the map's own in every style: docs/API.md "The visited look") and
 *   the style's own design (MapDesignSection, one per map style, so keyed by it: docs/API.md
 *   "Map designs"); what the map shows; its details; and the viewer's preferences;
 * - for the map's editors, the map itself: its details and travellers, its plan (its owner),
 *   import and download (MapPartSettings).
 * Its style is the map's (docs/API.md "Map styles"; 22 Nov 2026, the user's wish): the owner,
 * co-owners and, since 2 Jan 2027, editors choose it (`onMapStyleChange`, also kept as their own
 * for maps without one) and everyone who opens the map sees it, share links too; anyone else's
 * choice is for their own maps. A viewer has no Settings on someone else's map (2 Jan 2027).
 * In December and January the map's editors are offered the Christmas map too
 * (`seasonalStyles`; docs/API.md "Seasonal map styles"): while the map wears it, "Visited places"
 * holds ChristmasSection, with its switch round (`onChristmasSwap`), and "Custom design" says the
 * design is kept for after. Every part stays on the page, the others hidden, so a half-filled map
 * form survives a look at another part. The part last shown is kept for the visit.
 */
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
  // The Strings panel, where the strings' colours are (Custom design's link)
  onOpenStrings = null,
  // Import and download's ways to add photos: the upload panel, and the photo scan's address (22 Dec 2026)
  onAddPhotos = null,
  scanHref = null,
  seasonalStyles = undefined,
  onChristmasSwap = null,
  onClose,
}) {
  // Someone else's choice of style is what this map shows (their own applies to their maps)
  const ownersStyle = !onMapStyleChange && mapStyle !== settings.style;
  const christmas = isSeasonStyle(mapStyle);
  const onPhone = useMediaQuery(PHONE_QUERY);
  const sections = settingsSectionsFor({
    hasMap: Boolean(map),
    canEdit,
    isOwner,
    visited: christmas || Boolean(onVisitedLookChange),
    design: Boolean(onDesignChange),
  });
  const [chosen, setChosen] = useState(() => openingSection(sections));
  const current = sections.some((section) => section.id === chosen) ? chosen : sections[0].id;
  // On a phone: whether a part is open in the list's place
  const [phonePart, setPhonePart] = useState(false);
  // "Saved" outlives the map's form, which starts afresh after a save that changes the map
  const [mapSaved, setMapSaved] = useState(false);
  const uid = useId();
  const buttonId = (id) => `${uid}-item-${id}`;
  const sectionId = (id) => `${uid}-part-${id}`;
  const contentRef = useRef(null);
  // Where focus goes once the part or the phone's view has changed: the part, or back to its row
  const focusNext = useRef(null);
  useEffect(() => {
    if (contentRef.current) contentRef.current.scrollTop = 0;
    const next = focusNext.current;
    focusNext.current = null;
    if (next) document.getElementById(next)?.focus();
  }, [current, phonePart]);

  const choose = (id) => {
    setChosen(id);
    keepSettingsSection(id);
    if (onPhone) {
      focusNext.current = sectionId(id);
      setPhonePart(true);
    }
  };
  const backToList = () => {
    focusNext.current = buttonId(current);
    setPhonePart(false);
  };

  const showsPart = !onPhone || phonePart;

  const part = (id) => {
    switch (id) {
      case 'style':
        return (
          <div className={DASHED_STACK}>
            {onMapStyleChange ? (
              <MapStylePicker value={mapStyle} note='Visible to everyone you share this map with.' onChange={onMapStyleChange} seasonal={seasonalStyles} />
            ) : (
              <MapStylePicker
                value={settings.style}
                note={ownersStyle ? 'This map is shown in the style its owner chose, so the one you pick here is for your own maps.' : null}
                onChange={(style) => onChangeSetting('style', style)}
              />
            )}
            <MapTypePicker value={settings.mapType} onChange={(type) => onChangeSetting('mapType', type)} />
          </div>
        );
      case 'visited':
        return christmas ? (
          <ChristmasSection map={map} onSwap={onChristmasSwap} />
        ) : (
          <VisitedLookSection map={map} styleId={mapStyle} onSave={onVisitedLookChange} preview={visitedPreview} />
        );
      case 'design':
        return christmas ? (
          <div className='grid gap-1' data-design-christmas=''>
            <h3 className={SETTINGS_HEADING}>This map’s design</h3>
            <p className={SETTINGS_NOTE}>While “{map.name}” wears its Christmas style, its own design is kept, unseen, for after the season.</p>
          </div>
        ) : (
          <MapDesignSection key={mapStyle} map={map} styleId={mapStyle} onDesignChange={onDesignChange} preview={designPreview} onOpenStrings={onOpenStrings} />
        );
      case 'overlays':
      case 'details':
      case 'preferences':
        return (
          <LookSettings
            part={id}
            settings={settings}
            onChangeSetting={onChangeSetting}
            map={map}
            onShowTips={onShowTips}
            onShowShortcuts={onShowShortcuts}
          />
        );
      default:
        return (
          <MapPartSettings
            part={id}
            map={map}
            settings={settings}
            onChangeSetting={onChangeSetting}
            isOwner={isOwner}
            canManage={canManage}
            locked={locked}
            onMapSaved={onMapSaved}
            onMapDeleted={onMapDeleted}
            onUpgradePay={onUpgradePay}
            onAddPhotos={onAddPhotos}
            scanHref={scanHref}
            mapSaved={mapSaved}
            onMapSavedChange={setMapSaved}
          />
        );
    }
  };

  const nav = <SettingsNav sections={sections} value={current} onChoose={choose} buttonId={buttonId} sectionId={sectionId} phone={onPhone} />;
  // Every part on the page, the one shown its own region named by its row
  const parts = sections.map((section) => (
    <section
      key={section.id}
      id={sectionId(section.id)}
      aria-label={section.label}
      tabIndex={-1}
      hidden={!showsPart || section.id !== current}
      data-settings-section={section.id}
      className='grid content-start outline-none'
    >
      {part(section.id)}
    </section>
  ));

  return (
    <MapPanel broad fixedHeight plainTitle scroll={false} title='Settings' onClose={onClose}>
      {onPhone ? (
        // A phone: the list, or a part under the way back to it, scrolling
        <div className={`grid min-h-0 gap-3 pt-4 ${phonePart ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]'}`} data-settings-view={phonePart ? 'part' : 'list'}>
          {phonePart ? (
            <button
              type='button'
              onClick={backToList}
              className='grid cursor-pointer grid-cols-[auto_auto] items-center justify-start gap-2 text-base text-atlas-gold transition hover:text-atlas-gold-bright'
              data-settings-back=''
            >
              <FaChevronLeft aria-hidden='true' className='text-sm' />
              All settings
            </button>
          ) : null}
          <div ref={contentRef} className='grid min-h-0 content-start overflow-y-auto overflow-x-hidden pb-4'>
            {phonePart ? null : nav}
            {parts}
          </div>
        </div>
      ) : (
        // Wide: the list down the left, the part beside it, each scrolling on its own, the line
        // between them from the header's rule to the panel's foot. Neither ever scrolls sideways
        // (19 Dec 2026, the user's wish: a few letters past the edge gave the part a scrollbar),
        // and the part keeps a little room between its words and its scrollbar (the same day,
        // the user's wish: the fields ran right up to it)
        <div className='grid min-h-0 grid-cols-[minmax(12rem,16rem)_minmax(0,1fr)] gap-6' data-settings-view='wide'>
          <div className='grid min-h-0 content-start overflow-y-auto overflow-x-hidden border-r border-poster-brown/50 py-4 pr-4' data-settings-list=''>
            {nav}
          </div>
          <div ref={contentRef} className='grid min-h-0 content-start overflow-y-auto overflow-x-hidden py-4 pr-4' data-settings-part=''>
            {parts}
          </div>
        </div>
      )}
    </MapPanel>
  );
}

export default SettingsPanel;
