import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import useMapPageDocument from '@/hooks/useMapPageDocument';

// 18 Dec 2026, the user's wish: no scrollbars on the map page on a touch screen. The stylesheet
// reaches the whole page, portalled dialogs too, through this mark on <html>.
const Marker = () => {
  useMapPageDocument();
  return null;
};

describe('useMapPageDocument', () => {
  it('marks <html> while the map page is open, and takes it off when it goes', () => {
    expect(document.documentElement.dataset.mapOpen).toBeUndefined();
    const { unmount } = render(<Marker />);
    expect(document.documentElement.dataset.mapOpen).toBe('');
    unmount();
    expect(document.documentElement.dataset.mapOpen).toBeUndefined();
  });

  it('keeps the mark until the last one using it goes', () => {
    const first = render(<Marker />);
    const second = render(<Marker />);
    first.unmount();
    expect(document.documentElement.dataset.mapOpen).toBe('');
    second.unmount();
    expect(document.documentElement.dataset.mapOpen).toBeUndefined();
  });
});
