import React, { useId } from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
// Utils
import { count, planLine } from '@/utils/scan/scanWords';

// The photo scan, step 3 (job 17): each country's photos to upload, with what the map's plan
// leaves room for: the plan's photos per country (a free map's 30), the ones on the map from an
// earlier scan, and HEIC files, which can't be uploaded. Every country added in Step 2 goes: the
// list says what happens to each, with no ticks (22 Dec 2026, the user's wish: Step 2 is where the
// countries are chosen; anyone not wanting their photos up doesn't press Upload). Over the cap,
// "Make room for more" opens the upgrade dialog (`onMakeRoom`; "How to add more" for someone who
// isn't the owner). Uploading needs a verified email and a map that isn't locked. `children`
// (the scan's trips, ScanTripChoices; 15 Dec 2026) go under the countries.
// An upload's progress and result (`progressPart`, ScanUploadProgress) show in this card, the
// one Step 3 (22 Dec 2026, the user's report: there were two): while it runs, only that; once
// it's done, the countries again only while some photos are left to send.
function ScanPhotosCard({
  plan,
  isOwner,
  keepsPrintCopy,
  mustVerify,
  mapLocked,
  canMakeRoom,
  onMakeRoom,
  onStart,
  progressPart = null,
  uploading = false,
  children = null,
}) {
  const uid = useId();
  const sending = plan.reduce((n, row) => n + row.send.length, 0);
  const overCap = plan.find((row) => row.overCap);
  const showChoices = !uploading && (!progressPart || sending > 0);

  return (
    <PaperCard strip title='Upload their photos' titleId={`${uid}-title`} kicker='Step 3'>
      {progressPart ? (
        <div className='grid gap-4' data-scan-run>
          {progressPart}
        </div>
      ) : null}
      {showChoices ? (
        <div className={`grid gap-4 ${progressPart ? 'border-t border-dashed border-atlas-gold-muted pt-4' : ''}`} data-scan-choices>
          <p>{progressPart ? 'Some photos are still to upload.' : 'Put each country’s photos on the map too, in its gallery.'}</p>
          <ul className='grid max-h-96 divide-y divide-dashed divide-poster-brown/50 overflow-y-auto border-y-2 border-dashed border-poster-brown/50 px-1'>
            {plan.map((row) => (
              <li key={row.code} className='grid py-2' data-scan-upload={row.code} data-scan-sends={row.send.length}>
                <span className='font-medium'>{row.name}</span>
                <span className='text-sm opacity-80'>{planLine(row)}</span>
              </li>
            ))}
          </ul>
          {children}

          <div className='grid gap-1 text-sm'>
            {overCap ? (
              <p data-scan-over-cap>
                This map keeps {count(overCap.cap, 'photo')} of each country on its plan. The oldest go first; the rest stay on your
                device.
              </p>
            ) : null}
            {keepsPrintCopy ? <p>On this map’s plan, each photo keeps a print copy instead of the original.</p> : null}
            <p>Keep this page open while it runs. Run it again any time: nothing is uploaded twice.</p>
          </div>
          {overCap && canMakeRoom ? (
            <Button quiet onClick={() => onMakeRoom(overCap)}>
              {isOwner ? 'Make room for more' : 'How to add more'}
            </Button>
          ) : null}

          {mapLocked ? (
            <p className='text-sm'>This map isn’t paid for, so it can’t take new photos.</p>
          ) : mustVerify ? (
            <p className='text-sm'>Verify your email address to upload photos. The link is in the email we sent you.</p>
          ) : (
            <Button disabled={!sending} onClick={onStart}>
              Upload {count(sending, 'photo')}
            </Button>
          )}
        </div>
      ) : null}
    </PaperCard>
  );
}

export default ScanPhotosCard;
