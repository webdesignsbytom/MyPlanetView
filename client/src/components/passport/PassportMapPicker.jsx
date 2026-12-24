import React, { useId } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';

// A map shared with you says whose it is, as the map switcher does
const optionFor = (map) => ({ value: map.id, label: map.role !== 'OWNER' && map.ownerName ? `${map.name} (${map.ownerName}’s)` : map.name });

/**
 * Which map's passport (14 Dec 2026, the user's wish: "i have a solo account and a couples
 * account and need to be able to switch between them"): every map you can open, yours first,
 * then those shared with you, as the map switcher groups them. Nothing with one map or none.
 * `onChoose(mapId)` when another is chosen. In the page's top, under its words, lined up with
 * them (19 Dec 2026, the user's wish: "with the drop down menu in the hero"). The scrapbook's
 * cover has it too (24 Dec 2026, the user's wish), its `label` "Switch scrapbook".
 */
function PassportMapPicker({ maps, mapId, onChoose, label = 'Switch passport' }) {
  const id = useId();
  if (!maps || maps.length < 2) return null;
  const own = maps.filter((map) => map.role === 'OWNER').map(optionFor);
  const shared = maps.filter((map) => map.role !== 'OWNER').map(optionFor);
  const groups = [
    { label: 'Your maps', options: own },
    { label: 'Shared with you', options: shared },
  ].filter((group) => group.options.length);
  // Until the passport's map is in the list (a moment as it loads), nothing is shown chosen
  const value = maps.some((map) => map.id === mapId) ? mapId : '';
  return (
    <div className='grid w-full max-w-xs justify-self-start' data-passport-map-picker=''>
      <FormField id={id} label={label} align='start'>
        <GroupedOptionSelect value={value} placeholder='Choose a map' onChange={(e) => e.target.value && onChoose(e.target.value)} groups={groups} />
      </FormField>
    </div>
  );
}

export default PassportMapPicker;
