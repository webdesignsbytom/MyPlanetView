import React, { useId, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
// Components
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import { AccountRow, BUTTON_SIZE, PARTS } from './accountParts';
// Constants
import { GIFTS_PAGE_URL, giftPath } from '@/utils/constants/routes';

// The account page's gifts (docs/API.md "Gifts"): a gift code to redeem (it opens the gift's
// page, which redeems it), and the way to give one, under a dashed line as a row with its button
// on the right (20 Dec 2026, the account page in the site's style).
function AccountGiftsSection() {
  const uid = useId();
  const navigate = useNavigate();
  const [code, setCode] = useState('');
  const open = (e) => {
    e.preventDefault();
    const clean = code.toUpperCase().replace(/[^0-9A-Z]/g, '');
    if (clean) navigate(giftPath(clean));
  };
  return (
    <div className={PARTS}>
      <form className='grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end' onSubmit={open} data-gift-open=''>
        <FormField id={`${uid}-code`} label='Have a gift code?' align='start'>
          <TextInput value={code} onChange={(e) => setCode(e.target.value)} placeholder='XXXX-XXXX-XXXX' autoComplete='off' autoCapitalize='characters' spellCheck={false} />
        </FormField>
        <div className='grid justify-items-start sm:pb-1.5'>
          <Button type='submit' small quiet disabled={!code.trim()}>
            Open it
          </Button>
        </div>
      </form>
      <AccountRow
        id='give'
        title='Give a year of travel'
        action={
          <Link to={GIFTS_PAGE_URL} className={`btn-poster ${BUTTON_SIZE}`} data-give-gift=''>
            Give a gift
          </Link>
        }
      >
        <p>A year of Business or First Class as a present: we email you a code to give them.</p>
      </AccountRow>
    </div>
  );
}

export default AccountGiftsSection;
