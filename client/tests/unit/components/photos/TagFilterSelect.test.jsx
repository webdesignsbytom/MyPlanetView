// "Tagged" (components/photos/TagFilterSelect.jsx): a photo picker narrowed to one of the map's
// tags (docs/API.md "Photo tags and search")
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import TagFilterSelect from '@/components/photos/TagFilterSelect';
import usePhotoTags from '@/hooks/usePhotoTags';

vi.mock('@/hooks/usePhotoTags', () => ({ default: vi.fn() }));

beforeEach(() => {
  vi.clearAllMocks();
  usePhotoTags.mockReturnValue({ tags: [{ tag: 'sunset', count: 2 }], loading: false, error: null, setTags: () => {} });
});

const select = () => document.querySelector('[data-tag-filter] select');

describe('TagFilterSelect', () => {
  it('offers the map’s tags, any to start with', () => {
    const onChange = vi.fn();
    render(<TagFilterSelect source={{ shareCode: 'ABC', display: true }} value='' onChange={onChange} />);
    expect(usePhotoTags).toHaveBeenCalledWith({ mapId: null, shareCode: 'ABC' });
    expect([...select().options].map((o) => [o.value, o.textContent])).toEqual([
      ['', 'Any tag'],
      ['sunset', 'sunset (2 photos)'],
    ]);
    fireEvent.change(select(), { target: { value: 'sunset' } });
    expect(onChange).toHaveBeenCalledWith('sunset');
  });

  it('keeps a chosen tag that has gone, and shows nothing with no tags', () => {
    const { unmount } = render(<TagFilterSelect source={{ mapId: 'm1' }} value='Food' onChange={() => {}} />);
    expect(select().value).toBe('Food');
    unmount();
    usePhotoTags.mockReturnValue({ tags: [], loading: false, error: null, setTags: () => {} });
    render(<TagFilterSelect source={{ mapId: 'm1' }} value='' onChange={() => {}} />);
    expect(document.querySelector('[data-tag-filter]')).toBeNull();
  });
});
