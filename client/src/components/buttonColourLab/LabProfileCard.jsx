import React, { useState } from 'react';
// Icons
import { FaUser } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';

// Dev server only: a copy of the account page's Profile card (components/account/AccountCard.jsx
// and AccountProfileSection.jsx, 21 Dec 2026), for the button colour lab. A sample account and no
// saving: its buttons do nothing.

const PART_NOTE = 'text-sm text-atlas-muted';
const FORM_BUTTONS = 'grid justify-start gap-3 sm:grid-flow-col';
const BUTTON_SIZE =
  'grid-row justify-center gap-2 [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';

const HEADING_ID = 'lab-profile-heading';
const BLURB_ID = 'lab-profile-blurb';

function LabProfileCard() {
  const [name, setName] = useState('Maya Lindqvist');

  return (
    <PaperCard
      aria-labelledby={HEADING_ID}
      aria-describedby={BLURB_ID}
      bodyClassName='gap-6'
      header={
        <header className='grid'>
          <div className='paper-aged grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 px-6 py-4 sm:px-8'>
            <span aria-hidden='true' className='grid size-11 place-items-center rounded-full border-[3px] border-double border-atlas-gold text-lg text-atlas-gold'>
              <FaUser />
            </span>
            <div className='grid min-w-0 gap-1'>
              <p className='text-2xs uppercase tracking-xl text-atlas-gold'>Your</p>
              <h2
                id={HEADING_ID}
                className='break-words text-2xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-[1.75rem]'
              >
                Profile
              </h2>
              <p id={BLURB_ID} className='pt-0.5 text-sm font-medium'>
                Your name and photo, as the people you share maps with see them.
              </p>
            </div>
          </div>
          <span aria-hidden='true' className='atlas-rule mx-6 h-px sm:mx-8' />
        </header>
      }
    >
      <div className='grid gap-6'>
        <div className='grid gap-6 sm:grid-cols-[9rem_minmax(0,1fr)] sm:gap-8'>
          <div className='grid grid-cols-[6.5rem_minmax(0,1fr)] items-center gap-4 sm:grid-cols-1 sm:items-start'>
            <div className='rounded-md border border-atlas-gold bg-atlas-raised p-1 shadow-[0_6px_16px_var(--atlas-shadow)]'>
              <div className='grid aspect-[3/4] place-items-center overflow-hidden rounded-sm bg-atlas-field'>
                <span className='text-5xl font-bold text-atlas-gold' aria-hidden='true'>
                  {name.trim().charAt(0).toUpperCase() || '?'}
                </span>
              </div>
            </div>
            <div className='grid content-start gap-2'>
              <div className='grid justify-items-start gap-2'>
                <button type='button' className={`btn-poster ${BUTTON_SIZE}`}>
                  Upload avatar
                </button>
              </div>
              <p className={PART_NOTE}>PNG, JPEG, WebP or GIF, up to 5 MB.</p>
            </div>
          </div>

          <div className='grid min-w-0 content-start gap-4'>
            <form className='grid content-start gap-4' onSubmit={(e) => e.preventDefault()} noValidate>
              <FormField id='lab-display-name' label='Display name' required align='start'>
                <TextInput name='displayName' value={name} onChange={(e) => setName(e.target.value)} autoComplete='off' maxLength={80} required />
              </FormField>
              <div className={FORM_BUTTONS}>
                <button type='submit' className={`btn-poster ${BUTTON_SIZE}`}>
                  Save name
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </PaperCard>
  );
}

export default LabProfileCard;
