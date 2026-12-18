import React, { useEffect, useMemo, useRef } from 'react';
// Utils
import { PANEL_TAB_LOOK, TAB_LAYERS, menuTabShapes, nextTabIndex, tabHeight } from '@/utils/layout/panelTabs';

/**
 * A row of tabs along the top of a panel (17 Dec 2026, the user's pick from the design lab: "use
 * option 6 with burgandy selected tabs"): the Strings panel's "Visited" and "Planned" (Settings'
 * "How it looks" and "This map" too until its redesign, 18 Dec 2026, a list down its side; Life's
 * One Shots' three lists until its redesign the same day: a dropdown and chapters). Each tab is the map's "Hide the menus" tab stood upright
 * (utils/layout/panelTabs.js), all one height, a little apart, sharing the width, on a rule in the
 * tab's edge colour; the chosen one burgundy, its layers reaching down over the rule. Nothing
 * round what they show: the panel's parts go straight under them.
 *
 * A real row of tabs: a press or the arrow keys (Home, End) choose one, and only the chosen one is
 * in the Tab order. Too wide for its room, the row scrolls sideways, every tab staying whole and
 * the chosen one kept in view.
 *
 * `tabs`: `{ id, label, count?, countProps?, icon? }` (`count` a line under the name, `countProps`
 * its attributes, `icon` a component before the name). `tabId(id)` and `panelId(id)` give each tab's
 * id and the id of the part it shows. `look` is the design lab's other choices (PANEL_TAB_LOOK's
 * shape); the site always uses its own.
 */
function PanelTabs({ label, tabs, value, onChange, tabId, panelId, look = PANEL_TAB_LOOK }) {
  const rowRef = useRef(null);
  const height = tabHeight(tabs.some((tab) => tab.count != null));
  const shape = useMemo(() => menuTabShapes(height), [height]);
  const at = Math.max(0, tabs.findIndex((tab) => tab.id === value));

  // Scrolled sideways, the chosen tab brought into view (only the row moves, never the panel)
  useEffect(() => {
    const scroller = rowRef.current?.parentElement;
    const tab = rowRef.current?.querySelector('[aria-selected="true"]');
    if (!scroller || !tab || scroller.scrollWidth <= scroller.clientWidth) return;
    const box = tab.getBoundingClientRect();
    const view = scroller.getBoundingClientRect();
    if (box.left < view.left) scroller.scrollLeft -= view.left - box.left;
    else if (box.right > view.right) scroller.scrollLeft += box.right - view.right;
  }, [value]);

  const onKeyDown = (e) => {
    const next = nextTabIndex(e.key, at, tabs.length);
    if (next === undefined) return;
    e.preventDefault();
    onChange(tabs[next].id);
    rowRef.current?.querySelectorAll('[role="tab"]')[next]?.focus();
  };

  // Each tab its own column: sharing the width (never narrower than its words), or as wide as its
  // words with the rest of the rule after them
  const columns = look.wide ? `repeat(${tabs.length}, minmax(max-content, 1fr))` : `repeat(${tabs.length}, max-content) 1fr`;

  return (
    // A plain box round the sideways scroll: in a panel's scrolling grid the scroll alone counted as
    // no height, and what came next slid under the tabs. min-w-0: never wider than its room
    <div className='grid min-w-0'>
      {/* Room above and below for the keyboard's focus ring, which the scroll would cut off */}
      <div className='overflow-x-auto py-1'>
        <div
          ref={rowRef}
          role='tablist'
          aria-label={label}
          onKeyDown={onKeyDown}
          className='grid gap-x-1'
          style={{ gridTemplateColumns: columns }}
          data-panel-tabs=''
        >
          {/* The rule they stand on, in the menu tab's edge colour, under every column */}
          <span aria-hidden='true' className='col-span-full row-start-1 h-[1.5px] self-end bg-poster-brown' data-tab-rule='' />
          {tabs.map((tab, i) => {
            const on = i === at;
            const layers = on ? look.on : TAB_LAYERS.menu;
            // Joined, the chosen tab's layers reach down over the rule; the others stop on it
            const reach = on && look.join ? 'bottom-0' : 'bottom-[1.5px]';
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                id={tabId(tab.id)}
                type='button'
                role='tab'
                aria-selected={on}
                aria-controls={panelId(tab.id)}
                tabIndex={on ? 0 : -1}
                onClick={() => onChange(tab.id)}
                style={{ gridColumn: i + 1, height: `${height + 1.5}px`, paddingInline: `${shape.pad}px` }}
                className={`group relative z-10 row-start-1 grid place-items-center whitespace-nowrap pb-[1.5px] text-center ${on ? look.onInk : look.offInk}`}
                data-panel-tab={on ? 'chosen' : ''}
              >
                <span aria-hidden='true' className={`absolute inset-x-0 top-0 ${reach} ${layers.edge}`} style={{ clipPath: shape.edge }} data-tab-edge='' />
                <span
                  aria-hidden='true'
                  className={`absolute inset-x-0 top-0 ${reach} ${layers.paper} transition group-hover:brightness-105`}
                  style={{ clipPath: shape.paper }}
                  data-tab-paper=''
                />
                <span className='relative grid justify-items-center gap-0.5'>
                  <span className='grid grid-flow-col items-center gap-1.5 font-travel text-sm uppercase leading-tight tracking-wide'>
                    {Icon ? <Icon aria-hidden='true' /> : null}
                    <span>{tab.label}</span>
                  </span>
                  {tab.count != null ? (
                    <span className='text-2xs' {...tab.countProps}>
                      {tab.count}
                    </span>
                  ) : null}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default PanelTabs;
