// The photo album's empty page (components/photos/AlbumEmpty.jsx; 17 Dec 2026, the user's wish:
// "make sure all the other container option for the gallery have a similar thing when their are
// no images"). The views that show it have their own tests (tests/unit/components/photos/album/).
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { FaSearch } from 'react-icons/fa';
import AlbumEmpty from '@/components/photos/AlbumEmpty';

describe('AlbumEmpty', () => {
  it('is the album’s empty page, stretched in the room it’s given', () => {
    const { container } = render(
      <AlbumEmpty name='search' icon={<FaSearch />} title='Nothing matches' text='Take one off.' steps={[{ icon: <FaSearch />, text: 'A step' }]}>
        <button type='button'>Go</button>
      </AlbumEmpty>,
    );
    const empty = container.firstElementChild;
    expect(empty.getAttribute('data-album-empty')).toBe('search');
    expect(empty.className).toBe('grid');
    const page = empty.firstElementChild;
    expect(page.tagName).toBe('SECTION');
    expect(page.hasAttribute('data-panel-busy')).toBe(false);
    expect(page.querySelector('h3').textContent).toBe('Nothing matches');
    expect(page.textContent).toContain('Take one off.');
    expect(page.querySelector('ol li').textContent).toBe('A step');
    expect(page.querySelector('button').textContent).toBe('Go');
  });
});
