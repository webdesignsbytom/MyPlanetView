import React, { useEffect, useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { CompanyName } from '@/utils/constants/constants';
import { TWO_STEP_CODE_LENGTH } from '@/utils/account/twoStep';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import FormAlert from '@/components/forms/FormAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';

// A sign-in's second step, once the password was right on an account with two-step sign-in on
// (31 Dec 2026, the audit's SEC-3; docs/API.md "Two-step sign-in"): the code the authenticator app
// shows, or one of the backup codes, each good once. `onDone` once a session is open; `onBack`
// goes back to the password (the server forgets a half-done sign-in after 10 minutes).
function TwoStepCodeForm({ onDone, onBack }) {
  const { verifyTwoStep } = useAuth();
  const [backup, setBackup] = useState(false);
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const codeRef = useRef(null);
  const alertRef = useRef(null);

  // The field takes focus when the step opens, and when switching between the two kinds of code
  useEffect(() => {
    codeRef.current?.focus();
  }, [backup]);

  const submit = async (event) => {
    event.preventDefault();
    const typed = code.replace(/\s/g, '');
    if (!typed) {
      setError(backup ? 'Enter one of your backup codes.' : `Enter the ${TWO_STEP_CODE_LENGTH}-digit code your app shows.`);
      codeRef.current?.focus();
      return;
    }
    setBusy(true);
    setError(null);
    const result = await verifyTwoStep(typed, { backup });
    setBusy(false);
    if (!result.ok) {
      setError(result.error);
      codeRef.current?.focus();
      return;
    }
    onDone();
  };

  const switchKind = () => {
    setBackup((was) => !was);
    setCode('');
    setError(null);
  };

  return (
    <form
      className='grid gap-y-4'
      onSubmit={submit}
      aria-labelledby='two-step-heading'
      aria-describedby='two-step-help'
      aria-busy={busy ? 'true' : 'false'}
      noValidate
      data-two-step-form=''
    >
      <div className='grid gap-1 text-center'>
        <h2 id='two-step-heading' className='font-atlas text-lg font-semibold'>
          Two-step sign-in
        </h2>
        <p id='two-step-help' className='text-sm'>
          {backup
            ? 'Enter one of the backup codes you kept when you set it up. Each one works once.'
            : `Enter the ${TWO_STEP_CODE_LENGTH}-digit code your authenticator app shows for ${CompanyName}.`}
        </p>
      </div>

      <FormField id='two-step-code' label={backup ? 'Backup code' : 'Code from your app'} error={Boolean(error)}>
        <TextInput
          refProp={codeRef}
          id='two-step-code'
          name='code'
          value={code}
          onChange={(event) => {
            setError(null);
            setCode(event.target.value);
          }}
          inputMode={backup ? 'text' : 'numeric'}
          autoComplete='one-time-code'
          autoCapitalize='none'
          spellCheck='false'
          maxLength={backup ? 24 : TWO_STEP_CODE_LENGTH}
          required
        />
      </FormField>

      <div className='grid h-fit w-full'>
        <button type='submit' className='btn-atlas' disabled={busy}>
          {busy ? (
            <span className='grid grid-flow-col items-center justify-center gap-2' aria-live='polite'>
              <LoadingSpinner xs={true} />
              <span className='sr-only'>Checking the code…</span>
            </span>
          ) : (
            <span>Verify</span>
          )}
        </button>
      </div>

      <FormAlert innerRef={alertRef} message={error} />

      <div className='grid justify-center gap-2 text-center'>
        <button type='button' className='text-sm font-medium text-colour6 hover:underline' onClick={switchKind}>
          {backup ? 'Use the code from your app' : 'Use a backup code instead'}
        </button>
        <button type='button' className='text-sm font-medium text-colour6 hover:underline' onClick={onBack}>
          Start again with your password
        </button>
      </div>
    </form>
  );
}

export default TwoStepCodeForm;
