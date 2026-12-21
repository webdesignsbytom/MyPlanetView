import React, { useState } from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';

// Dev server only: a copy of the contact page's postcard (components/auth/BoardingPass.jsx,
// BoardingPassStub.jsx and components/forms/ContactForm.jsx, 21 Dec 2026), for the button colour
// lab. Nothing is sent.

const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';
const HEADING_ID = 'lab-contact-heading';
const STUB_LINES = ['Air mail', 'Priority', 'Reply by email'];
const STAMP = ['Air', 'mail'];

function PlaneIcon() {
  return (
    <svg viewBox='0 0 30 28' className='size-6 rotate-45' fill='none' stroke='currentColor' strokeWidth='1.4' strokeLinecap='round' strokeLinejoin='round'>
      <path d='M3 23l6-7-6-5 2-1 8 3L23 4q3-2 4 0 0 1-2 4l-8 8 2 9-2 1-4-8-7 6z' />
    </svg>
  );
}

function RouteEnd({ term, place }) {
  return (
    <dl className='grid justify-items-center gap-0.5'>
      <dt className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>{term}</dt>
      <dd className='text-base'>{place}</dd>
    </dl>
  );
}

function LabContactCard() {
  const [form, setForm] = useState({ name: '', email: '', message: '' });
  const change = (e) => setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  return (
    <article aria-labelledby={HEADING_ID} className='atlas-card grid w-full overflow-hidden sm:grid-cols-[minmax(0,1fr)_9.5rem]'>
      <div className='grid min-w-0'>
        <header className='grid justify-items-center gap-3 px-7 pb-6 pt-8 text-center'>
          <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
            <span>{CompanyName} · Postcard</span>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
          </p>
          <h2 id={HEADING_ID} className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-5xl'>
            Contact us
          </h2>
          <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
          <p className='max-w-md text-balance italic leading-snug'>
            A question about your map, something that is not working, or an idea for a feature? Send us a message and we will reply by email.
          </p>
          <div className='grid w-full max-w-md grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-start gap-3 pt-1'>
            <RouteEnd term='From' place='You' />
            <span aria-hidden='true' className='grid grid-cols-[1.5rem_auto_1.5rem] items-center gap-1.5 self-center text-atlas-gold'>
              <span className='border-t border-dashed border-atlas-gold-muted' />
              <PlaneIcon />
              <span className='border-t border-dashed border-atlas-gold-muted' />
            </span>
            <RouteEnd term='To' place={CompanyName} />
          </div>
        </header>
        <span aria-hidden='true' className='atlas-rule mx-7 h-px' />
        <div className='atlas-fields grid px-7 pb-8 pt-6'>
          <form onSubmit={(e) => e.preventDefault()} className='grid gap-y-4 md:gap-y-6' noValidate>
            <section className='grid gap-4 lg:grid-cols-2'>
              <FormField id='lab-contact-name' label='Your name' required>
                <TextInput name='name' autoComplete='off' value={form.name} onChange={change} required />
              </FormField>
              <FormField id='lab-contact-email' label='Email' required>
                <TextInput type='email' name='email' autoComplete='off' value={form.email} onChange={change} required />
              </FormField>
            </section>
            <FormField id='lab-contact-message' label='Your message' required>
              <TextAreaInput name='message' value={form.message} onChange={change} rows={6} required />
            </FormField>
            <div className='grid items-center'>
              <button type='submit' className='btn-poster'>
                Send message
              </button>
            </div>
          </form>
        </div>
      </div>
      <aside
        aria-hidden='true'
        className='relative grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 border-t border-dashed border-atlas-gold-muted px-7 py-5 uppercase sm:grid-cols-1 sm:content-center sm:justify-items-center sm:gap-6 sm:border-l sm:border-t-0 sm:px-3 sm:text-center'
      >
        <span className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span className={`${NOTCH} -right-2.5 -top-2.5 sm:-bottom-2.5 sm:-left-2.5 sm:right-auto sm:top-auto`} />
        <span className='grid size-20 -rotate-12 place-content-center rounded-full border-4 border-double border-atlas-gold text-center text-2xs font-bold leading-tight tracking-wider text-atlas-gold'>
          {STAMP.map((word) => (
            <span key={word}>{word}</span>
          ))}
        </span>
        <ul className='grid gap-1.5 text-2xs tracking-xl text-atlas-gold-muted'>
          {STUB_LINES.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
        <span className='atlas-barcode h-10 w-16 sm:h-12 sm:w-24' />
      </aside>
    </article>
  );
}

export default LabContactCard;
