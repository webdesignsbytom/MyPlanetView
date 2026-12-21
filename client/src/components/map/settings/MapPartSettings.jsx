import React, { useId } from 'react';
// Components
import SettingsColumns from './SettingsColumns';
import MapSetupForm from '@/components/onboarding/MapSetupForm';
import MapHomeSection from '@/components/map/MapHomeSection';
import DeleteMapSection from '@/components/map/DeleteMapSection';
import MainMapSection from '@/components/map/MainMapSection';
import MapUpgradeSection from '@/components/map/MapUpgradeSection';
import MapPlanStampSection from '@/components/map/MapPlanStampSection';
import FreeMonthSection from '@/components/map/FreeMonthSection';
import MapImportSection from '@/components/map/MapImportSection';
import MapAddPhotosSection from '@/components/map/MapAddPhotosSection';
import MapDownloadSection from '@/components/map/MapDownloadSection';
import TravelCopySection from '@/components/travelCopies/TravelCopySection';
// Utils
import { saveMapSetup } from '@/utils/map/saveMapSetup';
import { DASHED_STACK, SETTINGS_HEADING, SETTINGS_NOTE } from './settingsLook';

/**
 * Settings' parts about the map itself, for its editors (18 Dec 2026: what was the "This map" tab,
 * split up so each part is short; the user: "lets do what is best and simple for the user"):
 * - `thisMap`: its name, who it's for and its travellers (MapSetupForm; the owner and co-owners
 *   rename it), then its home (the owner and co-owners) beside deleting it (its owner, never the
 *   main map);
 * - `plan` (its owner): the map's plan as a stamp (19 Dec 2026, the user's wish: "a stamp for your
 *   plan level"), then which plan it's on and making it the main map (neither on the main map),
 *   beside the free month their links offer;
 * - `import`: adding photos (`onAddPhotos`, the upload panel; `scanHref`, the photo scan; 22 Dec
 *   2026), Polarsteps and bringing travels from another map (the owner and co-owners), beside
 *   every photo as a zip.
 * `mapSaved` and `onMapSavedChange`: the set-up form's "Saved", which outlives the form (it starts
 * afresh after a save that changes the map).
 */
function MapPartSettings({
  part,
  map,
  settings,
  onChangeSetting,
  isOwner,
  canManage,
  locked,
  onMapSaved,
  onMapDeleted,
  onUpgradePay,
  onAddPhotos = null,
  scanHref = null,
  mapSaved,
  onMapSavedChange,
}) {
  const uid = useId();
  if (part === 'thisMap') {
    return (
      <div className={DASHED_STACK}>
        <section aria-labelledby={`${uid}-heading`} className='grid gap-4'>
          <div className='grid gap-1'>
            <h3 id={`${uid}-heading`} className={SETTINGS_HEADING}>
              About this map
            </h3>
            <p className={SETTINGS_NOTE}>Its name, who it’s for and the travellers on it.</p>
          </div>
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
            onSavedChange={onMapSavedChange}
            wideSubmit
            onSubmit={async (form) => {
              await saveMapSetup(map.id, map, form, { canRename: canManage });
              await onMapSaved();
            }}
          />
        </section>
        <SettingsColumns
          // Where the map's people live, for the statistics' distances (docs/API.md "Stats")
          left={canManage ? <MapHomeSection map={map} onChanged={onMapSaved} /> : null}
          right={isOwner && !map.isDefault ? <DeleteMapSection map={map} locked={locked} onDeleted={onMapDeleted} /> : null}
        />
      </div>
    );
  }
  if (part === 'plan') {
    const columns = (
      <SettingsColumns
        left={
          isOwner && !map.isDefault ? (
            <>
              <MapUpgradeSection map={map} locked={locked} onChanged={onMapSaved} onPay={onUpgradePay} />
              <MainMapSection map={map} locked={locked} onChanged={onMapSaved} />
            </>
          ) : null
        }
        // A free month from the owner for whoever opens their links (docs/API.md "Where sign-ups come from")
        right={isOwner ? <FreeMonthSection checked={settings.offerFreeMonth !== false} onChange={(on) => onChangeSetting('offerFreeMonth', on)} /> : null}
      />
    );
    return isOwner && map.plan?.id ? (
      <div className={DASHED_STACK}>
        <MapPlanStampSection map={map} />
        {columns}
      </div>
    ) : (
      columns
    );
  }
  return (
    <SettingsColumns
      left={
        <>
          {/* Photos one by one, or a folder scanned (22 Dec 2026, the user's wish: for anyone lost on a big site) */}
          <MapAddPhotosSection map={map} onAddPhotos={onAddPhotos} scanHref={scanHref} />
          {/* Trips, photos and stories from Polarsteps (docs/API.md, "Importing from Polarsteps") */}
          <MapImportSection map={map} />
          {/* Bringing travels from another map, and the requests to copy from this one (docs/API.md, "Travel copies") */}
          {canManage ? <TravelCopySection map={map} /> : null}
        </>
      }
      right={<MapDownloadSection map={map} />}
    />
  );
}

export default MapPartSettings;
