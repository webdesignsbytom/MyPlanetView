import React, { useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Components
import FormField from '@/components/ui/FormField';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import TextInput from '@/components/ui/TextInput';
import { AccountAlert, BUTTON_SIZE, FORM_BUTTONS } from '@/components/account/accountParts';
// Utils
import { EMAIL_MAX_LENGTH, isValidEmail } from '@/utils/regex/regex';
import { tidyEmail } from '@/utils/functions/email';

const NO_ALERT = { message: '', variant: 'error' };

// The account page's new address (its Email card, which shows the current one above it): the
// field and its note from the start of the row, the button under them at its own size (20 Dec
// 2026, the account page in the site's style).
// The card's other part, the verification email, has its own message, and neither stays beside
// something newer in the other (2 Jan 2027, the browser test run's finding 43): `onNewTry` is
// called on each edit and each try here, so the card clears its own, and a change of
// `clearMessageOn` (the card's count of verification emails asked for) clears this form's.
function ChangeEmailForm({ onNewTry, clearMessageOn = 0 }) {
  const { user, changeEmail } = useAuth();
  // better-auth emails a verified account's current address before the new one
  const confirmsFromCurrent = Boolean(user?.emailVerified);

  const [newEmail, setNewEmail] = useState('');
  const [fieldError, setFieldError] = useState('');
  const [inProgress, setInProgress] = useState(false);
  const [alert, setAlert] = useState(NO_ALERT);
  // Cleared while rendering when the count moves, as React's docs adjust state to a prop (no effect)
  const [clearedFor, setClearedFor] = useState(clearMessageOn);
  if (clearedFor !== clearMessageOn) {
    setClearedFor(clearMessageOn);
    setAlert(NO_ALERT);
  }

  const emailRef = useRef(null);
  const alertRef = useRef(null);

  const validate = (email) => {
    if (!email) return 'Enter your new email address.';
    if (!isValidEmail(email)) return 'Enter a valid email address.';
    if (email === String(user?.email || '').toLowerCase()) {
      return 'That is already your email address.';
    }
    return '';
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setAlert(NO_ALERT);
    onNewTry?.();

    const email = tidyEmail(newEmail);
    const error = validate(email);
    setFieldError(error);
    if (error) {
      emailRef.current?.focus();
      return;
    }

    setInProgress(true);
    const result = await changeEmail({ newEmail: email });
    setInProgress(false);

    if (result.ok) {
      setNewEmail('');
      // A verified address confirms the change first (the server emails it), then the new
      // one. An unverified one changes at once, and its link verifies the new address (auth.js
      // changeEmail). When another account already uses the new address, the server answers
      // the same and changes and sends nothing (so the answer doesn't tell), so this can't promise an email.
      setAlert({
        message: confirmsFromCurrent
          ? `If no other account uses ${email}, we've sent a link to ${user.email} to confirm the change. After that, we'll email a link to ${email}; your email changes once you click it.`
          : `If no other account uses ${email}, your email is now ${email} and we've sent a link to it. Click it to verify your address.`,
        variant: 'success',
      });
    } else {
      setAlert({ message: result.error, variant: 'error' });
    }
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  return (
    <form
      className='grid gap-y-4'
      onSubmit={onSubmit}
      aria-busy={inProgress ? 'true' : 'false'}
      noValidate
    >
      <FormField
        id='newEmail'
        align='start'
        label='New email address'
        hint={
          confirmsFromCurrent
            ? "We'll ask you to confirm from your current address first, then from the new one."
            : "We'll send a link to the new address to confirm it."
        }
        error={fieldError}
        required
      >
        <TextInput
          refProp={emailRef}
          type='email'
          name='newEmail'
          value={newEmail}
          onChange={(e) => {
            setNewEmail(e.target.value);
            setFieldError('');
            setAlert(NO_ALERT);
            onNewTry?.();
          }}
          required
          maxLength={EMAIL_MAX_LENGTH}
          autoComplete='email'
          inputMode='email'
          autoCapitalize='none'
          spellCheck={false}
        />
      </FormField>

      <div className={FORM_BUTTONS}>
        <button type='submit' className={`btn-poster ${BUTTON_SIZE}`} disabled={inProgress}>
          {inProgress ? (
            <span className='grid grid-row place-content-center items-center gap-2' aria-live='polite'>
              <LoadingSpinner xs />
              <span className='sr-only'>Sending confirmation…</span>
            </span>
          ) : (
            'Change email'
          )}
        </button>
      </div>

      <AccountAlert innerRef={alertRef} message={alert.message} variant={alert.variant} />
    </form>
  );
}

export default ChangeEmailForm;
