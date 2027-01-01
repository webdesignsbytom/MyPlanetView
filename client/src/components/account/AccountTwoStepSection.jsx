import React, { useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Utils
import {
  BACKUP_CODE_COUNT,
  TWO_STEP_CODE_LENGTH,
  backupCodesFileName,
  backupCodesText,
  isStaff,
  setupKeyOf,
} from '@/utils/account/twoStep';
import { saveTextFile } from '@/utils/functions/saveTextFile';
// Components
import FormField from '@/components/ui/FormField';
import PasswordInput from '@/components/ui/PasswordInput';
import TextInput from '@/components/ui/TextInput';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import TwoStepQrCode from './TwoStepQrCode';
import { AccountAlert, AccountPart, AccountRow, BUTTON_SIZE, FORM_BUTTONS, PARTS, StatusStamp } from './accountParts';

// Each thing that asks for the password first: its button, and the line over the field
const PASSWORD_STEPS = {
  start: { button: 'Continue', note: 'Your password first, to start setting it up.' },
  renew: { button: 'Make new codes', note: 'Your password first. The new codes replace your old ones, which stop working.' },
  stop: { button: 'Turn it off', note: 'Your password first. Signing in will then need only your password.' },
};

const CLEAR = { message: '', variant: 'error' };

// The backup codes to keep, with a file to save and a copy for a password manager
function BackupCodeList({ codes }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(codes.join('\n'));
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className='grid gap-3'>
      <ol className='grid grid-cols-2 justify-self-start gap-x-8 gap-y-1 font-mono text-base' data-backup-codes=''>
        {codes.map((code) => (
          <li key={code}>{code}</li>
        ))}
      </ol>
      <div className={FORM_BUTTONS}>
        <button
          type='button'
          className={`btn-paper ${BUTTON_SIZE}`}
          onClick={() => saveTextFile(backupCodesText(codes), backupCodesFileName())}
        >
          Save as a file
        </button>
        <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={copy} aria-live='polite'>
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
    </div>
  );
}

/**
 * Two-step sign-in on the account page (31 Dec 2026, the audit's SEC-3; docs/API.md "Two-step
 * sign-in"): off, a row to set it up; set-up, the password, then the app's QR code and its key,
 * the backup codes to keep (shown only then) and the app's first code, which turns it on; on, new
 * backup codes and, for members only, turning it off (staff keep it on, as the admin pages need it).
 */
function AccountTwoStepSection() {
  const { user, startTwoStep, confirmTwoStep, renewBackupCodes, stopTwoStep } = useAuth();
  const on = user?.twoFactorEnabled === true;
  const staff = isStaff(user);

  // 'idle'; 'password', asking for it before `step`; 'setup', the app's link and the backup codes,
  // then its first code; 'codes', new backup codes to keep
  const [stage, setStage] = useState('idle');
  const [step, setStep] = useState(null);
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [setup, setSetup] = useState(null);
  const [codes, setCodes] = useState([]);
  const [busy, setBusy] = useState(false);
  const [fieldError, setFieldError] = useState('');
  const [alert, setAlert] = useState(CLEAR);
  const alertRef = useRef(null);
  const passwordRef = useRef(null);
  const codeRef = useRef(null);

  const say = (message, variant = 'error') => {
    setAlert({ message, variant });
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  const askPassword = (next) => {
    setStep(next);
    setStage('password');
    setPassword('');
    setFieldError('');
    setAlert(CLEAR);
    requestAnimationFrame(() => passwordRef.current?.focus());
  };

  const backToStart = () => {
    setStage('idle');
    setStep(null);
    setPassword('');
    setCode('');
    setSetup(null);
    setCodes([]);
    setFieldError('');
  };

  const cancel = () => {
    backToStart();
    setAlert(CLEAR);
  };

  const onPassword = async (event) => {
    event.preventDefault();
    if (!password) {
      // A field's error, or an edit, clears what the last try came to (2 Jan 2027, the browser
      // test run's finding 43: an old message stayed beside a new error)
      setAlert(CLEAR);
      setFieldError('Enter your password.');
      passwordRef.current?.focus();
      return;
    }
    setBusy(true);
    setAlert(CLEAR);

    if (step === 'start') {
      const result = await startTwoStep(password);
      setBusy(false);
      if (!result.ok) {
        say(result.error);
        return;
      }
      setPassword('');
      setSetup({ totpURI: result.totpURI, backupCodes: result.backupCodes });
      setStage('setup');
      return;
    }

    if (step === 'renew') {
      const result = await renewBackupCodes(password);
      setBusy(false);
      if (!result.ok) {
        say(result.error);
        return;
      }
      setPassword('');
      setCodes(result.backupCodes);
      setStage('codes');
      return;
    }

    const result = await stopTwoStep(password);
    setBusy(false);
    if (!result.ok) {
      say(result.error);
      return;
    }
    backToStart();
    say('Two-step sign-in is off. Signing in needs only your password now.', 'success');
  };

  const onConfirm = async (event) => {
    event.preventDefault();
    const typed = code.replace(/\s/g, '');
    if (!typed) {
      setAlert(CLEAR);
      setFieldError(`Enter the ${TWO_STEP_CODE_LENGTH}-digit code your app shows.`);
      codeRef.current?.focus();
      return;
    }
    setBusy(true);
    setAlert(CLEAR);
    const result = await confirmTwoStep(typed);
    setBusy(false);
    if (!result.ok) {
      say(result.error);
      return;
    }
    backToStart();
    say('Two-step sign-in is on. Any other devices were signed out: sign in there again with your password and a code.', 'success');
  };

  const idle = stage === 'idle';
  const passwordStep = PASSWORD_STEPS[step];

  return (
    <div className='grid gap-4' data-two-step={on ? 'on' : 'off'}>
      <div className={PARTS}>
        <AccountRow
          id='two-step'
          title={on ? 'Two-step sign-in is on' : 'Two-step sign-in is off'}
          action={
            !on && idle ? (
              <button type='button' className={`btn-poster ${BUTTON_SIZE}`} onClick={() => askPassword('start')}>
                Set it up
              </button>
            ) : null
          }
        >
          <StatusStamp good={on}>{on ? 'On' : 'Off'}</StatusStamp>
          {on ? (
            <p>Signing in asks for your password, then a code from your authenticator app or a backup code.</p>
          ) : (
            <p>Sign in with your password and a code from an authenticator app on your phone, so your password alone can’t open your account.</p>
          )}
          {staff ? (
            <p>
              {on
                ? 'Staff accounts keep it on, as the admin pages need it. Lost your app? A developer can reset it.'
                : 'Staff accounts need it for the admin pages.'}
            </p>
          ) : null}
        </AccountRow>

        {on ? (
          <AccountRow
            id='backup-codes'
            title='Backup codes'
            action={
              idle ? (
                <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={() => askPassword('renew')}>
                  New backup codes
                </button>
              ) : null
            }
          >
            <p>Lost your phone? Each of your {BACKUP_CODE_COUNT} backup codes signs you in once. New codes replace the old ones.</p>
          </AccountRow>
        ) : null}

        {on && !staff ? (
          <AccountRow
            id='two-step-off'
            title='Turn it off'
            action={
              idle ? (
                <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={() => askPassword('stop')}>
                  Turn off
                </button>
              ) : null
            }
          >
            <p>Signing in will need only your password.</p>
          </AccountRow>
        ) : null}

        {stage === 'password' && passwordStep ? (
          <form className='grid gap-4' onSubmit={onPassword} noValidate data-two-step-password=''>
            <p className='text-sm'>{passwordStep.note}</p>
            <FormField id='twoStepPassword' label='Your password' error={fieldError} required align='start' className='grid gap-y-2 sm:max-w-md'>
              <PasswordInput
                refProp={passwordRef}
                id='twoStepPassword'
                name='twoStepPassword'
                value={password}
                onChange={(event) => {
                  setPassword(event.target.value);
                  setFieldError('');
                  setAlert(CLEAR);
                }}
                autoComplete='current-password'
                required
              />
            </FormField>
            <div className={FORM_BUTTONS}>
              <button type='submit' className={`btn-poster ${BUTTON_SIZE}`} disabled={busy}>
                {busy ? <LoadingSpinner xs /> : passwordStep.button}
              </button>
              <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={cancel} disabled={busy}>
                Cancel
              </button>
            </div>
          </form>
        ) : null}

        {stage === 'setup' && setup ? (
          <>
            <AccountPart
              title='1. Add it to your app'
              note='Scan this with an authenticator app on your phone (most password managers have one too), or type the key in.'
            >
              <TwoStepQrCode uri={setup.totpURI} />
              <p className='text-sm'>
                Key: <span className='select-all font-mono text-base' data-two-step-key=''>{setupKeyOf(setup.totpURI)}</span>
              </p>
              <p className='text-sm'>
                On this phone?{' '}
                <a href={setup.totpURI} className='font-medium text-colour6 underline underline-offset-2'>
                  Open it in your authenticator app
                </a>
              </p>
            </AccountPart>

            <AccountPart
              title='2. Keep your backup codes'
              note='If you lose your phone, each code signs you in once. Save or copy them now: they aren’t shown again.'
            >
              <BackupCodeList codes={setup.backupCodes} />
            </AccountPart>

            <AccountPart title='3. Enter a code from your app' note='It turns two-step sign-in on.'>
              <form className='grid gap-4' onSubmit={onConfirm} noValidate data-two-step-confirm=''>
                <FormField id='twoStepCode' label='Code from your app' error={fieldError} required align='start' className='grid gap-y-2 sm:max-w-xs'>
                  <TextInput
                    refProp={codeRef}
                    id='twoStepCode'
                    name='twoStepCode'
                    value={code}
                    onChange={(event) => {
                      setCode(event.target.value);
                      setFieldError('');
                      setAlert(CLEAR);
                    }}
                    inputMode='numeric'
                    autoComplete='one-time-code'
                    maxLength={TWO_STEP_CODE_LENGTH}
                    required
                  />
                </FormField>
                <div className={FORM_BUTTONS}>
                  <button type='submit' className={`btn-poster ${BUTTON_SIZE}`} disabled={busy}>
                    {busy ? <LoadingSpinner xs /> : 'Turn it on'}
                  </button>
                  <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={cancel} disabled={busy}>
                    Cancel
                  </button>
                </div>
              </form>
            </AccountPart>
          </>
        ) : null}

        {stage === 'codes' ? (
          <AccountPart title='Your new backup codes' note='Your old codes no longer work. Save or copy these now: they aren’t shown again.'>
            <BackupCodeList codes={codes} />
            <div className={FORM_BUTTONS}>
              <button type='button' className={`btn-poster ${BUTTON_SIZE}`} onClick={cancel}>
                Done
              </button>
            </div>
          </AccountPart>
        ) : null}
      </div>
      <AccountAlert innerRef={alertRef} message={alert.message} variant={alert.variant} />
    </div>
  );
}

export default AccountTwoStepSection;
