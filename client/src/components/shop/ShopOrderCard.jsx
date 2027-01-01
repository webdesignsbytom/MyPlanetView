import React, { useEffect, useId, useState } from 'react';
// Api
import { quoteShopOrder, startShopCheckout } from '@/api/shopApi';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import ShopAddressFields from './ShopAddressFields';
// Utils
import { trackCheckoutStarted } from '@/utils/analytics/siteActions';
import { goToUrl } from '@/utils/plans/billing';
import { EMPTY_ADDRESS, FIELD_WORDS, addressProblems } from '@/utils/shop/shopAddressForm';
import { GIFT_NOTE_MAX, SHOP_QUANTITY_MAX, formatPence } from '@/utils/shop/shopRules';
import { itemName } from '@/utils/shop/shopWords';
import { clamp } from '@/utils/functions/numbers';

const STAGE_WORDS = {
  making: 'Making your print file…',
  uploading: 'Sending your photo…',
  pricing: 'Asking the printer for its price…',
  paying: 'Opening the payment page…',
};

const cleanQuantity = (value) => clamp(Math.round(Number(value)) || 1, 1, SHOP_QUANTITY_MAX);

/**
 * Who it goes to, how many, a gift note, then the printer's own price for that order to that
 * address (docs/API.md "The print shop") and Stripe's payment page. `preparePrintFile(onStage,
 * { fresh })` makes and uploads the print file (once for each photo, size and crop, and again
 * when the server says the one sent is too old or gone) and answers its key;
 * `order` is the rest of what's ordered; `printSignature` changes whenever the print does, so a
 * price already asked for is asked again.
 */
function ShopOrderCard({ order, printSignature, preparePrintFile, problem }) {
  const uid = useId();
  const [address, setAddress] = useState(EMPTY_ADDRESS);
  const [quantity, setQuantity] = useState(1);
  const [isGift, setIsGift] = useState(false);
  const [giftNote, setGiftNote] = useState('');
  const [stage, setStage] = useState(null);
  const [quote, setQuote] = useState(null);
  const [error, setError] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});

  // Anything changed: the price is asked again
  const addressKey = JSON.stringify(address);
  useEffect(() => {
    setQuote(null);
  }, [printSignature, addressKey, quantity]);

  const body = (printFileKey) => ({
    productKey: order.productKey,
    variantId: order.variantId,
    layout: order.layout ?? undefined,
    quantity,
    printFileKey,
    recipient: {
      name: address.name,
      address1: address.address1,
      address2: address.address2 || undefined,
      city: address.city,
      countryCode: address.countryCode,
      stateCode: address.stateCode || undefined,
      zip: address.zip || undefined,
      phone: address.phone || undefined,
    },
  });

  // The server's word that the print file must be made again (a page left open for hours)
  const makeAgain = (err) => err?.response?.data?.field === 'printFileKey';

  // `send(key)` with the print file, made and uploaded again once if the server asks
  const withPrintFile = async (key, send) => {
    try {
      return { key, answer: await send(key) };
    } catch (err) {
      if (!makeAgain(err)) throw err;
      const fresh = await preparePrintFile(setStage, { fresh: true });
      return { key: fresh, answer: await send(fresh) };
    }
  };

  const refused = (err) => {
    const field = err.response?.data?.field;
    if (field && FIELD_WORDS[field]) setFieldErrors({ [field]: FIELD_WORDS[field] });
    else setError(err.friendlyMessage || err.message || 'Something went wrong. Please try again.');
  };

  const askPrice = async (e) => {
    e.preventDefault();
    setError('');
    const problems = addressProblems(address);
    setFieldErrors(problems);
    if (Object.keys(problems).length) return;
    try {
      const made = await preparePrintFile(setStage);
      const { key, answer } = await withPrintFile(made, (printFileKey) => {
        setStage('pricing');
        return quoteShopOrder(body(printFileKey));
      });
      setQuote({ ...answer.quote, printFileKey: key });
    } catch (err) {
      refused(err);
    } finally {
      setStage(null);
    }
  };

  const pay = async () => {
    if (!quote) return;
    setError('');
    setStage('paying');
    try {
      const { answer } = await withPrintFile(quote.printFileKey, (printFileKey) => {
        setStage('paying');
        return startShopCheckout({ ...body(printFileKey), giftNote: isGift && giftNote.trim() ? giftNote : undefined });
      });
      trackCheckoutStarted({ item: 'print', pence: answer.quote?.totalPence ?? quote.totalPence, currency: answer.quote?.currency ?? quote.currency });
      goToUrl(answer.url);
    } catch (err) {
      refused(err);
      setStage(null);
    }
  };

  const busy = Boolean(stage);
  const name = itemName(order);

  return (
    <PaperCard strip title='Where it goes' titleId={`${uid}-title`} data-shop-order=''>
      <form className='grid gap-5' onSubmit={askPrice} noValidate>
        <ShopAddressFields idPrefix={`${uid}-to`} address={address} onChange={setAddress} errors={fieldErrors} disabled={busy} />
        <FormField id={`${uid}-quantity`} label='How many' align='start' hint={`Up to ${SHOP_QUANTITY_MAX}, all to this address.`}>
          <TextInput
            type='number'
            inputMode='numeric'
            min={1}
            max={SHOP_QUANTITY_MAX}
            value={quantity}
            onChange={(e) => setQuantity(cleanQuantity(e.target.value))}
            disabled={busy}
          />
        </FormField>
        <div className='grid gap-3'>
          <CheckboxInput id={`${uid}-gift`} label='It’s a present' checked={isGift} onChange={(e) => setIsGift(e.target.checked)} disabled={busy} />
          {isGift ? (
            <FormField id={`${uid}-note`} label='A note to go with it (optional)' align='start' hint={`Printed on the packing slip, up to ${GIFT_NOTE_MAX} characters. The slip shows no prices.`}>
              <TextAreaInput value={giftNote} onChange={(e) => setGiftNote(e.target.value)} maxLength={GIFT_NOTE_MAX} rows={3} disabled={busy} />
            </FormField>
          ) : null}
        </div>

        <InlineAlert>{error}</InlineAlert>
        {stage ? (
          <p role='status' data-shop-stage={stage} className='text-sm'>
            {STAGE_WORDS[stage]}
          </p>
        ) : null}

        {quote ? (
          <div className='grid gap-3' data-shop-quote=''>
            <dl className='grid grid-cols-[minmax(0,1fr)_auto] gap-x-4 gap-y-1'>
              <dt>
                {quantity} × {name}
              </dt>
              <dd data-shop-items={quote.itemsPence}>{formatPence(quote.itemsPence, quote.currency)}</dd>
              <dt>Postage</dt>
              <dd data-shop-postage={quote.postagePence}>{quote.postagePence ? formatPence(quote.postagePence, quote.currency) : 'Free'}</dd>
              <dt className='font-semibold'>Total</dt>
              <dd className='font-semibold' data-shop-total={quote.totalPence}>
                {formatPence(quote.totalPence, quote.currency)}
              </dd>
            </dl>
            <p className='text-xs opacity-85'>
              The printer’s price for this order to this address, with any VAT or tax it charges. Printed for you, so it can’t be
              sent back for a change of mind; if it arrives damaged or misprinted, we’ll put it right.
            </p>
            <Button onClick={pay} busy={stage === 'paying'} disabled={busy || Boolean(problem)}>
              Pay {formatPence(quote.totalPence, quote.currency)}
            </Button>
          </div>
        ) : (
          <Button type='submit' busy={busy} disabled={Boolean(problem)}>
            See the price
          </Button>
        )}
        {problem ? <p className='text-sm'>{problem}</p> : null}
      </form>
    </PaperCard>
  );
}

export default ShopOrderCard;
