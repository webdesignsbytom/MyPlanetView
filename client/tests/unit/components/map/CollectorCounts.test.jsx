import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CollectorCounts from '@/components/map/CollectorCounts';
import { UN_MEMBER_CODES } from '@/utils/map/unMembers';
import { CAPITAL_TOTAL } from '@/utils/map/capitalRules';
import { SplitUkProvider } from '@/hooks/useSplitUk';

// Collector's counts (24 Nov 2026, the user's wish): the UN's 193, a counter beside the map's own
const visit = (countryCode, status = 'VISITED') => ({ countryCode, status });

describe('CollectorCounts', () => {
  it('counts the UN member states been to, out of 193, and says how', () => {
    const { container } = render(<CollectorCounts count={3} visits={[visit('FR'), visit('XE'), visit('IC'), visit('GL')]} />);
    const section = container.querySelector('[data-collector-counts]');
    expect(screen.getByRole('heading', { level: 3, name: 'Collector’s counts' })).toBeTruthy();
    expect(section.querySelector('[data-un-count]').getAttribute('data-un-count')).toBe('3');
    expect(section.textContent).toContain('UN member states');
    expect(section.textContent).toContain('3 of 193');
    expect(section.textContent).toMatch(/territories such as Greenland/);
  });

  it('works the count out from the visits when the reply has none', () => {
    const { container } = render(<CollectorCounts visits={[visit('FR'), visit('DE', 'LIVED'), visit('JP', 'WANT_TO_GO')]} />);
    expect(container.querySelector('[data-un-count]').getAttribute('data-un-count')).toBe('2');
  });

  it('folds the ones to go away, A–Z, each opening its country', () => {
    const onOpenCountry = vi.fn();
    const { container } = render(<CollectorCounts count={1} visits={[visit('FR')]} onOpenCountry={onOpenCountry} />);
    const toggle = screen.getByText('Show the 192 to go');
    const list = container.querySelector('ul');
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    expect(toggle.getAttribute('aria-controls')).toBe(list.id);
    expect(list.hidden).toBe(true);
    fireEvent.click(toggle);
    expect(list.hidden).toBe(false);
    expect(toggle.textContent).toBe('Hide the ones to go');
    const rows = list.querySelectorAll('[data-un-to-go]');
    expect(rows).toHaveLength(192);
    expect(rows[0].textContent).toBe('Afghanistan');
    expect(list.querySelector('[data-un-to-go="FR"]')).toBeNull();
    fireEvent.click(list.querySelector('[data-un-to-go="JP"] button'));
    expect(onOpenCountry).toHaveBeenCalledWith('JP');
  });

  it('lists plain names where nothing can be opened', () => {
    const { container } = render(<CollectorCounts visits={[]} />);
    expect(container.querySelector('[data-un-to-go="JP"] button')).toBeNull();
    expect(container.querySelector('[data-un-to-go="JP"]').textContent).toBe('Japan');
  });

  it('says so once every one is visited', () => {
    render(<CollectorCounts visits={UN_MEMBER_CODES.map((code) => visit(code))} />);
    expect(screen.getByText('Every one of them!')).toBeTruthy();
    expect(screen.queryByText(/to go/)).toBeNull();
  });

  // The capital cities checklist (10 Dec 2026, job 19)
  describe('capital cities', () => {
    it('shows no capitals line without the map’s ticks', () => {
      const { container } = render(<CollectorCounts visits={[]} />);
      expect(container.querySelector('[data-capital-count]')).toBeNull();
    });

    // 26 Dec 2026, the user's rule: each place once, the UK's four nations apart, of 229
    it('counts each place once, the UK’s nations apart, of 229', () => {
      // Paris, London (England), Edinburgh (Scotland), Cape Town and Pretoria (South Africa, once)
      const { container } = render(<CollectorCounts visits={[]} capitalKeys={['Q90', 'Q84', 'Q23436', 'Q5465', 'Q3926']} />);
      const line = container.querySelector('[data-capital-count]');
      expect(line.getAttribute('data-capital-count')).toBe('4');
      expect(line.textContent).toContain('Capital cities');
      expect(line.textContent).toContain('4 of 229');
      expect(line.textContent).toContain('A country with several counts once.');
    });

    it('opens the checklist', () => {
      const onOpenCapitals = vi.fn();
      const { container } = render(<CollectorCounts visits={[]} capitalKeys={[]} onOpenCapitals={onOpenCapitals} />);
      fireEvent.click(container.querySelector('[data-open-capitals]'));
      expect(onOpenCapitals).toHaveBeenCalledTimes(1);
    });

    it('folds the capitals to go away, each opening its place', () => {
      const onOpenCountry = vi.fn();
      const { container } = render(<CollectorCounts visits={[]} capitalKeys={['Q90']} onOpenCountry={onOpenCountry} />);
      const toggle = screen.getByText(`Show the ${CAPITAL_TOTAL - 1} capitals to go`);
      const list = container.querySelector('ul[aria-label="Capitals to go"]');
      expect(list.hidden).toBe(true);
      fireEvent.click(toggle);
      expect(list.hidden).toBe(false);
      expect(list.querySelector('[data-capital-to-go="Q90"]')).toBeNull();
      fireEvent.click(list.querySelector('[data-capital-to-go="Q220"] button'));
      expect(onOpenCountry).toHaveBeenCalledWith('IT');
    });

    it('opens London’s nation on a map that splits the UK', () => {
      const onOpenCountry = vi.fn();
      const { container } = render(
        <SplitUkProvider value={true}>
          <CollectorCounts visits={[]} capitalKeys={[]} onOpenCountry={onOpenCountry} />
        </SplitUkProvider>,
      );
      const london = container.querySelector('[data-capital-to-go="Q84"] button');
      expect(london.textContent).toBe('London, England');
      fireEvent.click(london);
      expect(onOpenCountry).toHaveBeenCalledWith('XE');
    });
  });
});
