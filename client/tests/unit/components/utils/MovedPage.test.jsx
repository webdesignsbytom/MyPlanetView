// A moved page's old address in the app: on to the new one, a link's tags and hash kept.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import MovedPage from '@/components/utils/MovedPage';

function Where() {
  const { pathname, search, hash } = useLocation();
  return <p data-where=''>{`${pathname}${search}${hash}`}</p>;
}

describe('MovedPage', () => {
  it('goes on to the new address, keeping the query and the hash', () => {
    render(
      <MemoryRouter initialEntries={['/daily?utm_source=chat#how']}>
        <Routes>
          <Route path='/daily' element={<MovedPage to='/daily-landmark-game' />} />
          <Route path='/daily-landmark-game' element={<Where />} />
        </Routes>
      </MemoryRouter>,
    );
    expect(document.querySelector('[data-where]').textContent).toBe('/daily-landmark-game?utm_source=chat#how');
  });

  // 19 Dec 2026: Vs mode moved from /vs, a join link sent before included
  it('without `to`, goes on to the same page under a moved page’s new address', () => {
    render(
      <MemoryRouter initialEntries={['/vs/join/VS22-FRND-8MAX?utm_source=chat']}>
        <Routes>
          <Route path='/vs/*' element={<MovedPage />} />
          <Route path='/travel-showdown/*' element={<Where />} />
        </Routes>
      </MemoryRouter>,
    );
    expect(document.querySelector('[data-where]').textContent).toBe('/travel-showdown/join/VS22-FRND-8MAX?utm_source=chat');
  });
});
