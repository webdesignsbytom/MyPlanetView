import React, { useState } from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import PanelTabs from '@/components/common/PanelTabs';
import { TAB_LAYERS } from '@/utils/layout/panelTabs';

// The site's rows of tabs (17 Dec 2026, the user's pick from the design lab: "use option 6 with
// burgandy selected tabs"): Settings', the Strings panel's and Life's One Shots'

const LISTS = [
  { id: 'WILDLIFE', label: 'Wildlife', count: '28 of 80', countProps: { 'data-progress': 'WILDLIFE' } },
  { id: 'WONDERS', label: 'Nature’s wonders', count: '16 of 32', countProps: { 'data-progress': 'WONDERS' } },
  { id: 'JOURNEYS', label: 'Journeys and feats', count: '17 of 43', countProps: { 'data-progress': 'JOURNEYS' } },
];

function Row({ tabs = LISTS, look }) {
  const [value, setValue] = useState(tabs[0].id);
  return (
    <>
      <PanelTabs label='The lists' tabs={tabs} value={value} onChange={setValue} tabId={(id) => `tab-${id}`} panelId={(id) => `panel-${id}`} look={look} />
      <p data-value=''>{value}</p>
    </>
  );
}

const tabsOf = (container) => [...container.querySelectorAll('[role="tab"]')];
const layers = (tab) => [tab.querySelector('[data-tab-edge]'), tab.querySelector('[data-tab-paper]')];

describe('PanelTabs', () => {
  it('is a named row of tabs, each its own id and the part it shows, the chosen one alone in the Tab order', () => {
    const { container, getByRole } = render(<Row />);
    expect(getByRole('tablist').getAttribute('aria-label')).toBe('The lists');
    const tabs = tabsOf(container);
    expect(tabs.map((t) => t.id)).toEqual(['tab-WILDLIFE', 'tab-WONDERS', 'tab-JOURNEYS']);
    expect(tabs.map((t) => t.getAttribute('aria-controls'))).toEqual(['panel-WILDLIFE', 'panel-WONDERS', 'panel-JOURNEYS']);
    expect(tabs.map((t) => t.getAttribute('aria-selected'))).toEqual(['true', 'false', 'false']);
    expect(tabs.map((t) => t.tabIndex)).toEqual([0, -1, -1]);
    // Each its name, then its count with the attributes it was given
    expect(tabs[1].textContent).toBe('Nature’s wonders16 of 32');
    expect(container.querySelector('[data-progress="JOURNEYS"]').textContent).toBe('17 of 43');
  });

  it('cuts every tab from the menu tab’s two layers, one height, sharing the width on the rule', () => {
    const { container } = render(<Row />);
    const tabs = tabsOf(container);
    // A name and its count: 48 high, and the rule under
    for (const tab of tabs) {
      expect(tab.style.height).toBe('49.5px');
      const [edge, paper] = layers(tab);
      expect(edge.style.clipPath).toMatch(/^shape\(/);
      expect(paper.style.clipPath).toMatch(/^shape\(/);
    }
    expect(container.querySelector('[role="tablist"]').style.gridTemplateColumns).toBe('repeat(3, minmax(max-content, 1fr))');
    expect(container.querySelector('[data-tab-rule]').className).toContain('bg-poster-brown');
    // The chosen one burgundy with cream words, its layers down over the rule
    const [edge, paper] = layers(tabs[0]);
    expect(paper.className).toContain(TAB_LAYERS.burgundy.paper);
    expect(edge.className).toContain(TAB_LAYERS.burgundy.edge);
    expect(edge.className).toContain('bottom-0');
    expect(tabs[0].className).toContain('text-atlas-cream');
    expect(tabs[0].getAttribute('data-panel-tab')).toBe('chosen');
    // The others the menu tab itself, standing on the rule
    for (const tab of tabs.slice(1)) {
      const [otherEdge, otherPaper] = layers(tab);
      expect(otherEdge.className).toContain(TAB_LAYERS.menu.edge);
      expect(otherPaper.className).toContain(TAB_LAYERS.menu.paper);
      expect(otherEdge.className).toContain('bottom-[1.5px]');
      expect(tab.className).toContain('text-atlas-muted');
    }
  });

  it('is lower with one line of words', () => {
    const { container } = render(
      <Row
        tabs={[
          { id: 'view', label: 'How it looks' },
          { id: 'map', label: 'This map' },
        ]}
      />,
    );
    for (const tab of tabsOf(container)) expect(tab.style.height).toBe('35.5px');
    expect(container.querySelectorAll('.text-2xs')).toHaveLength(0);
  });

  it('chooses with a press, the arrow keys round the ends, Home and End, the focus following', () => {
    const { container } = render(<Row />);
    const tabs = tabsOf(container);
    const value = () => container.querySelector('[data-value]').textContent;
    fireEvent.click(tabs[1]);
    expect(value()).toBe('WONDERS');
    expect(tabs[1].getAttribute('aria-selected')).toBe('true');
    expect(layers(tabs[1])[0].className).toContain('bottom-0');
    expect(layers(tabs[0])[0].className).toContain('bottom-[1.5px]');
    fireEvent.keyDown(tabs[1], { key: 'ArrowRight' });
    expect(value()).toBe('JOURNEYS');
    expect(document.activeElement).toBe(tabs[2]);
    fireEvent.keyDown(tabs[2], { key: 'ArrowRight' });
    expect(value()).toBe('WILDLIFE');
    fireEvent.keyDown(tabs[0], { key: 'End' });
    expect(value()).toBe('JOURNEYS');
    fireEvent.keyDown(tabs[2], { key: 'Home' });
    expect(value()).toBe('WILDLIFE');
    expect(document.activeElement).toBe(tabs[0]);
    // Any other key does nothing
    fireEvent.keyDown(tabs[0], { key: 'a' });
    expect(value()).toBe('WILDLIFE');
  });

  it('takes the design lab’s other looks: as wide as their words, the rule running on after them', () => {
    const look = { on: TAB_LAYERS.gold, onInk: 'text-atlas-deep', offInk: 'text-atlas-cream', join: false };
    const { container } = render(<Row look={look} />);
    expect(container.querySelector('[role="tablist"]').style.gridTemplateColumns).toBe('repeat(3, max-content) 1fr');
    const [edge, paper] = layers(tabsOf(container)[0]);
    expect(paper.className).toContain(TAB_LAYERS.gold.paper);
    expect(edge.className).toContain('bottom-[1.5px]');
  });

  it('scrolls only itself, never the panel, when it’s too wide for its room', () => {
    const { container } = render(<Row />);
    const scroller = container.querySelector('[role="tablist"]').parentElement;
    expect(scroller.className).toContain('overflow-x-auto');
    // In a plain box, so a panel's scrolling grid gives it its whole height
    expect(scroller.parentElement.className).toBe('grid min-w-0');
  });
});
