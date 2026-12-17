import React, { useEffect, useId, useState } from 'react';
// Api
import { getEmailPreferences, saveEmailPreferences } from '@/api/emailsApi';
// Components
import CheckboxInput from '@/components/ui/CheckboxInput';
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

// What the server says, read as each email starts: on unless false, or on only when true
const isOn = (email, value) => (email.onUnless ? value !== false : value === true);
const prefsFrom = (saved) => Object.fromEntries(EMAILS.map((email) => [email.key, isOn(email, saved?.[email.key])]));

// The account page's emails (docs/API.md "Emails"): "On this day", "Welcome home" and special
// offers on or off (saved as each is changed). Emails about the account itself always come.
function AccountEmailsSection() {
  const uid = useId();
  const [prefs, setPrefs] = useState(null);
  const [status, setStatus] = useState({ text: '', error: false });

  useEffect(() => {
    let alive = true;
    getEmailPreferences()
      .then((saved) => alive && setPrefs(prefsFrom(saved)))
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
    <div className='grid gap-3'>
      {EMAILS.map((email) => (
        <CheckboxInput
          key={email.key}
          id={`${uid}-${email.key}`}
          checked={Boolean(prefs?.[email.key])}
          disabled={prefs === null}
          onChange={(e) => change(email.key, e.target.checked)}
          label={
            <span className='grid'>
              <span className='font-medium'>{email.title}</span>
              <span className='text-sm opacity-80'>{email.blurb}</span>
            </span>
          }
        />
      ))}
      <p className='text-sm opacity-80'>Emails about your account (verifying, passwords, invites, payments and gifts) always come.</p>
      <p aria-live='polite' className={`text-sm ${status.error ? 'font-medium text-status-critical' : ''}`}>
        {status.text}
      </p>
    </div>
  );
}

export default AccountEmailsSection;
