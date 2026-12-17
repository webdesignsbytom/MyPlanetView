import React, { useId, useState } from 'react';
// Icons
import { FaMap, FaMountain, FaPalette, FaPaw, FaRoute } from 'react-icons/fa';
// Components
import PanelTabs from '@/components/common/PanelTabs';
// Utils
import { TAB_SAMPLE_SETS } from '@/utils/designLab/tabOptions';
import { PANEL_TAB_LOOK, TAB_LAYERS } from '@/utils/layout/panelTabs';

const ICONS = { palette: FaPalette, map: FaMap, paw: FaPaw, mountain: FaMountain, route: FaRoute };

// Each design: the chosen tab's layers and words, the others' words, whether the chosen one joins
// what it shows (its layers over the rule), whether the tabs share the width, and icons. The last
// is the site's (PANEL_TAB_LOOK): the sixth with the fourth's burgundy
const LOOKS = {
  joined: { on: TAB_LAYERS.menu, onInk: 'text-atlas-gold-bright', offInk: 'text-atlas-muted', join: true },
  lit: { on: TAB_LAYERS.lit, onInk: 'text-atlas-gold-bright', offInk: 'text-atlas-muted', join: false },
  gold: { on: TAB_LAYERS.gold, onInk: 'text-atlas-deep', offInk: 'text-atlas-cream', join: false },
  burgundy: { on: TAB_LAYERS.burgundy, onInk: 'text-atlas-cream', offInk: 'text-atlas-cream', join: false },
  icons: { on: TAB_LAYERS.menu, onInk: 'text-atlas-gold-bright', offInk: 'text-atlas-muted', join: true, icons: true },
  wide: { on: TAB_LAYERS.menu, onInk: 'text-atlas-gold-bright', offInk: 'text-atlas-muted', join: true, wide: true },
  site: PANEL_TAB_LOOK,
};

/**
 * One of the design lab's new tabs (17 Dec 2026, the user's wishes: "the same tab design we
 * have on the close windows button of the menu on the map page", "tabs at the top all equal
 * height", nothing round what they show), drawn with one of TAB_SAMPLE_SETS (`set`: Settings'
 * two tabs or Life's One Shots' three) by the site's own PanelTabs in that design's colours: each
 * tab MenusTab stood upright, all one height, a little apart, on a rule in the edge's colour; under
 * them, straight on the panel, what the chosen one shows. `design` is one of SIDE_TAB_DESIGNS' ids.
 */
function SideTabsSample({ design, set }) {
  const { name, tabs } = TAB_SAMPLE_SETS[set];
  const look = LOOKS[design];
  const uid = useId();
  const [at, setAt] = useState(0);
  const items = tabs.map((tab, i) => ({ id: String(i), label: tab.label, count: tab.count, icon: look.icons ? ICONS[tab.icon] : null }));

  return (
    <div className='grid gap-2' data-side-set={set}>
      <p className='text-xs font-semibold uppercase tracking-wide text-atlas-muted'>{name}</p>
      <PanelTabs
        label={name}
        tabs={items}
        value={String(at)}
        onChange={(id) => setAt(Number(id))}
        tabId={(id) => `${uid}-tab-${id}`}
        panelId={() => `${uid}-panel`}
        look={look}
      />
      <p id={`${uid}-panel`} role='tabpanel' aria-labelledby={`${uid}-tab-${at}`} className='text-sm' data-lab-showing=''>
        Here: what “{tabs[at].label}” shows.
      </p>
    </div>
  );
}

export default SideTabsSample;
