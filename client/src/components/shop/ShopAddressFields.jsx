import React from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { SHOP_ADDRESS_LIMITS, SHOP_STATES } from '@/utils/shop/shopAddresses';
import { SHOP_COUNTRY_OPTIONS, STATE_WORDS } from '@/utils/shop/shopAddressForm';

/**
 * Where an order goes (docs/API.md "The print shop"): anyone's address, the buyer's or a
 * present's (the user's wish: "send little travel gifts to their parents"), with a state only
 * where Printful asks for one. `errors` names a field's problem.
 */
function ShopAddressFields({ idPrefix, address, onChange, errors = {}, disabled = false }) {
  const set = (field) => (e) => onChange({ ...address, [field]: e.target.value });
  const states = SHOP_STATES[address.countryCode] ?? null;
  const field = (name, label, input, extra = {}) => (
    <FormField id={`${idPrefix}-${name}`} label={label} error={errors[name]} align='start' {...extra}>
      {input}
    </FormField>
  );

  return (
    <div className='grid gap-4 sm:grid-cols-2'>
      <div className='sm:col-span-2'>
        {field('name', 'Their name', <TextInput value={address.name} onChange={set('name')} maxLength={SHOP_ADDRESS_LIMITS.name} autoComplete='shipping name' disabled={disabled} required />, { required: true })}
      </div>
      <div className='sm:col-span-2'>
        {field('address1', 'Address', <TextInput value={address.address1} onChange={set('address1')} maxLength={SHOP_ADDRESS_LIMITS.address} autoComplete='shipping address-line1' disabled={disabled} required />, { required: true })}
      </div>
      <div className='sm:col-span-2'>
        {field('address2', 'Address, second line (optional)', <TextInput value={address.address2} onChange={set('address2')} maxLength={SHOP_ADDRESS_LIMITS.address} autoComplete='shipping address-line2' disabled={disabled} />)}
      </div>
      {field('city', 'Town or city', <TextInput value={address.city} onChange={set('city')} maxLength={SHOP_ADDRESS_LIMITS.city} autoComplete='shipping address-level2' disabled={disabled} required />, { required: true })}
      {field('zip', 'Postcode', <TextInput value={address.zip} onChange={set('zip')} maxLength={SHOP_ADDRESS_LIMITS.zip} autoComplete='shipping postal-code' disabled={disabled} />)}
      <div className={states ? '' : 'sm:col-span-2'}>
        {field(
          'countryCode',
          'Country',
          <PlainOptionSelect
            value={address.countryCode}
            onChange={(e) => onChange({ ...address, countryCode: e.target.value, stateCode: '' })}
            options={SHOP_COUNTRY_OPTIONS}
            placeholder='Choose a country'
            disabled={disabled}
            required
          />,
          { required: true },
        )}
      </div>
      {states
        ? field(
            'stateCode',
            STATE_WORDS[address.countryCode],
            <PlainOptionSelect
              value={address.stateCode}
              onChange={set('stateCode')}
              options={states.map(([code, name]) => ({ value: code, label: name }))}
              placeholder='Choose one'
              disabled={disabled}
              required
            />,
            { required: true },
          )
        : null}
      <div className='sm:col-span-2'>
        {field(
          'phone',
          'Their phone number (optional)',
          <TextInput type='tel' value={address.phone} onChange={set('phone')} maxLength={SHOP_ADDRESS_LIMITS.phone} autoComplete='shipping tel' disabled={disabled} />,
          { hint: 'Only for the courier, should they need to ask.' },
        )}
      </div>
    </div>
  );
}

export default ShopAddressFields;
