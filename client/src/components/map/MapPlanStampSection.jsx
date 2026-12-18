import React, { useId } from 'react';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
// Components
import AppLink from '@/components/common/AppLink';
import PlanStamp from '@/components/plans/PlanStamp';
// Utils
import { mapPlanLine, travelClass } from '@/utils/plans/planStamp';
import { SETTINGS_HEADING, SETTINGS_NOTE } from '@/components/map/settings/settingsLook';

/**
 * The top of Settings' "Plan", for the map's owner (19 Dec 2026, the user's wish: "a stamp for
 * your plan level"): the map's plan as a postmark (PlanStamp), and beside it its class and why the
 * map travels in it (`mapPlanLine`), with the way to the account's plan. Nothing when the reply has
 * no plan (`map.plan`, the owner's and editors' only).
 */
function MapPlanStampSection({ map }) {
  const uid = useId();
  if (!map?.plan?.id) return null;
  const line = mapPlanLine(map);
  return (
    <section aria-labelledby={`${uid}-heading`} className='grid items-center gap-4 sm:grid-cols-[minmax(0,19rem)_minmax(0,1fr)] sm:gap-6' data-map-plan-stamp=''>
      <PlanStamp planId={map.plan.id} />
      <div className='grid content-center justify-items-center gap-2 text-center sm:justify-items-start sm:text-left'>
        <h3 id={`${uid}-heading`} className={SETTINGS_HEADING}>
          This map travels {travelClass(map.plan.id)}
        </h3>
        {line ? <p className={SETTINGS_NOTE}>{line}</p> : null}
        <AppLink
          to={`${ACCOUNT_PAGE_URL}#account-plan-heading`}
          label='Your plan and billing'
          // Its words in its name, and where it goes
          ariaLabel='Your plan and billing, on your account page'
          description='your account page'
          className='btn-paper justify-self-center sm:justify-self-start'
        />
      </div>
    </section>
  );
}

export default MapPlanStampSection;
