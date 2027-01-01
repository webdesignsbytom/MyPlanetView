import React, { useState } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import GroupTypePicker from '@/components/onboarding/GroupTypePicker';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { splitFullName } from '@/utils/map/travellerNames';

// Another map, e.g. a couple's shared one beside each person's own. Travellers can be
// added in its settings afterwards; `firstTraveller` (you) starts it off. `price`: what the map
// costs when every map slot is used ("£29.00 a year", newMapPriceText), said on the button so
// it's known before it's pressed; pressing still opens the extra-map dialog to pay (2 Jan 2027,
// the browser test run's finding 35, the user's wish: "create new map for £xxx").
function NewMapForm({ firstTraveller, price = null, onCreate, onCancel }) {
  const [name, setName] = useState('');
  const [groupType, setGroupType] = useState('COUPLE');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return setError('Give the map a name.');
    setBusy(true);
    setError(null);
    try {
      // The account's name as a first and a last name, as the welcome page's (2 Jan 2027, the
      // browser test run's finding 5)
      const { firstName, lastName } = splitFullName(firstTraveller);
      await onCreate({ name: name.trim(), groupType, travellers: [{ name: firstName || 'Me', ...(lastName ? { lastName } : {}) }] });
    } catch (err) {
      setError(err.friendlyMessage || 'The map could not be created.');
    } finally {
      // Still here: refused, or waiting on a payment (the switcher's extra-map dialog)
      setBusy(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className='paper-aged grid gap-3 border-2 border-dashed border-poster-brown/60 p-3' noValidate>
      <GroupTypePicker name='new-map-group' value={groupType} onChange={setGroupType} />
      <FormField id='new-map-name' label='Map name' required>
        <TextInput value={name} onChange={(e) => setName(e.target.value)} maxLength={80} required />
      </FormField>
      <InlineAlert>{error}</InlineAlert>
      <div className='grid grid-row justify-end gap-2'>
        <Button quiet onClick={onCancel}>
          Cancel
        </Button>
        <Button type='submit' busy={busy}>
          {price ? `Create new map for ${price}` : 'Create map'}
        </Button>
      </div>
    </form>
  );
}

export default NewMapForm;
