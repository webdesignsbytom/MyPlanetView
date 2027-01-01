import React, { useEffect, useId, useState } from 'react';
// Api
import { getEmailPreferences, saveEmailPreferences } from '@/api/emailsApi';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import { PART_NOTE } from './accountParts';
// Utils
import { OFFER_EMAILS_BLURB, OFFER_EMAILS_TITLE } from '@/utils/account/offerEmails';

// The emails someone can change, each saved as it's changed. `onUnless` is how the server
// starts it: "On this day" and "Welcome home" come unless switched off, special offers only
// once someone says yes
const EMAILS = [
  { key: 'onThisDay', title: 'On this day', blurb: 'A photo of yours from this day in an earlier year, at most once a week.', onUnless: true },
  { key: 'tripShare', title: 'Welcome home', blurb: 'The day after a trip ends, a reminder to share it with your friends.', onUnless: true },
  { key: 'offers', title: OFFER_EMAILS_TITLE, blurb: OFFER_EMAILS_BLURB, onUnless: false },
];

// Resend said the address bounces for good (docs/API.md "Bounces")
const ADDRESS_BOUNCED_NOTE =
  'Our emails to your address keep coming back undelivered, so none of these are being sent. Check your address under Email, or change it to one that works, and they’ll start again.';

// What the server says, read as each email starts: on unless false, or on only when true
const isOn = (email, value) => (email.onUnless ? value !== false : value === true);
const prefsFrom = (saved) => Object.fromEntries(EMAILS.map((email) => [email.key, isOn(email, saved?.[email.key])]));

// The account page's emails (docs/API.md "Emails"): "On this day", "Welcome home" and special
// offers on or off (saved as each is changed), each a row with its switch on the right as
// Settings' (20 Dec 2026, the account page in the site's style). Emails about the account itself
// always come. When Resend has said the address bounces for good (docs/API.md "Bounces"), a line
// above them says none are going and how to start them again.
function AccountEmailsSection() {
  const uid = useId();
  const [prefs, setPrefs] = useState(null);
  const [bounced, setBounced] = useState(false);
  const [status, setStatus] = useState({ text: '', error: false });

  useEffect(() => {
    let alive = true;
    getEmailPreferences()
      .then((saved) => {
        if (!alive) return;
        setPrefs(prefsFrom(saved));
        setBounced(saved?.addressBounced === true);
      })
      .catch(() => alive && setStatus({ text: 'Your email settings couldn’t be loaded.', error: true }));
    return () => {
      alive = false;
    };
  }, []);

  const change = async (key, next) => {
    const before = prefs[key];
    setPrefs((prev) => ({ ...prev, [key]: next }));
    setStatus({ text: 'Saving…', error: false });
    try {
      const saved = await saveEmailPreferences({ [key]: next });
      setPrefs((prev) => ({ ...prev, [key]: prefsFrom(saved)[key] }));
      setStatus({ text: 'Saved.', error: false });
    } catch (err) {
      setPrefs((prev) => ({ ...prev, [key]: before }));
      setStatus({ text: err?.friendlyMessage || 'That couldn’t be saved. Please try again.', error: true });
    }
  };

  return (
    <div className='grid gap-4'>
      {bounced && (
        <p className='text-sm font-medium text-status-critical' data-address-bounced=''>
          {ADDRESS_BOUNCED_NOTE}
        </p>
      )}
      {/* A row each, its words on the left and its switch on the right, a dashed line between, as
          Settings' switches */}
      <div className='grid [&>*+*]:border-t [&>*+*]:border-dashed [&>*+*]:border-atlas-gold-muted/60' data-email-rows=''>
        {EMAILS.map((email) => {
          const id = `${uid}-${email.key}`;
          return (
            <div key={email.key} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4 py-3' data-email-row={email.key}>
              <div className='grid gap-0.5'>
                <label htmlFor={id} className={`font-semibold ${prefs === null ? 'cursor-not-allowed' : 'cursor-pointer'}`}>
                  {email.title}
                </label>
                <p id={`${id}-blurb`} className={PART_NOTE}>
                  {email.blurb}
                </p>
              </div>
              <SwitchInput
                id={id}
                name={email.key}
                checked={Boolean(prefs?.[email.key])}
                disabled={prefs === null}
                onChange={(e) => change(email.key, e.target.checked)}
                ariaDescribedBy={`${id}-blurb`}
              />
            </div>
          );
        })}
      </div>
      <p className={PART_NOTE}>Emails about your account (verifying, passwords, invites, payments and gifts) always come.</p>
      <p aria-live='polite' className={`text-sm ${status.error ? 'font-medium text-status-critical' : ''}`}>
        {status.text}
      </p>
    </div>
  );
}

export default AccountEmailsSection;
