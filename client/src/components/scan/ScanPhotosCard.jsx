import React, { useId } from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import CheckboxInput from '@/components/ui/CheckboxInput';
// Utils
import { count, planLine } from '@/utils/scan/scanWords';

// The photo scan, step 3 (job 17): each country's photos to upload, chosen by country (all to
// start with), with what the map's plan leaves room for: the plan's photos per country (a free
// map's 30), the ones on the map from an earlier scan, and HEIC files, which can't be uploaded.
// Over the cap, "Make room for more" opens the upgrade dialog (`onMakeRoom`; "How to add more"
// for someone who isn't the owner). Uploading needs a verified email and a map that isn't locked.
// `children` (the scan's trips, ScanTripChoices; 15 Dec 2026) go under the countries.
function ScanPhotosCard({ plan, chosen, onToggle, onAll, isOwner, keepsPrintCopy, mustVerify, mapLocked, canMakeRoom, onMakeRoom, onStart, children = null }) {
  const uid = useId();
  const picked = plan.filter((row) => chosen.has(row.code));
  const sending = picked.reduce((n, row) => n + row.send.length, 0);
  const overCap = picked.find((row) => row.overCap);

  return (
    <PaperCard strip title='Upload their photos' titleId={`${uid}-title`} kicker='Step 3'>
      <p>Put each country’s photos on the map too, in its gallery. Choose the countries.</p>
      <fieldset className='grid gap-2'>
        <legend className='pb-2 font-medium'>
          Countries ({picked.length} of {plan.length})
        </legend>
        <div className='grid grid-cols-2 gap-2'>
          <Button small quiet onClick={() => onAll(true)}>
            All of them
          </Button>
          <Button small quiet onClick={() => onAll(false)}>
            None
          </Button>
        </div>
        <ul className='grid max-h-96 divide-y divide-dashed divide-poster-brown/50 overflow-y-auto border-y-2 border-dashed border-poster-brown/50 px-1'>
          {plan.map((row) => (
            <li key={row.code} className='py-2' data-scan-upload={row.code} data-scan-sends={row.send.length}>
              <CheckboxInput
                id={`${uid}-${row.code}`}
                checked={chosen.has(row.code)}
                disabled={!row.send.length}
                onChange={() => onToggle(row.code)}
                label={
                  <span className='grid'>
                    <span className='font-medium'>{row.name}</span>
                    <span className='text-sm opacity-80'>{planLine(row)}</span>
                  </span>
                }
              />
            </li>
          ))}
        </ul>
      </fieldset>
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
    </PaperCard>
  );
}

export default ScanPhotosCard;
