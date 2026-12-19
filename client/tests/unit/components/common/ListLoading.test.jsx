import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { FaCameraRetro } from 'react-icons/fa';
import ListLoading from '@/components/common/ListLoading';
import AlbumLoadingMore from '@/components/photos/album/AlbumLoadingMore';

// 19 Dec 2026, the user's wish: a list's loading is the panels' stamp, never a plain spinner
describe('ListLoading', () => {
  it('is a status with its words, and the icon stamp in a turning ring hidden from screen readers', () => {
    const { container } = render(<ListLoading icon={<FaCameraRetro data-icon='' />} words='Loading photos…' />);
    const box = container.firstElementChild;
    expect(box.getAttribute('role')).toBe('status');
    expect(screen.getByText('Loading photos…')).toBeTruthy();
    const stamp = box.querySelector('[aria-hidden="true"]');
    expect(stamp.querySelector('[data-busy-ring]')).toBeTruthy();
    expect(stamp.querySelector('[data-icon]')).toBeTruthy();
  });

  it('puts a class and data-* on its box', () => {
    const { container } = render(<ListLoading icon={<FaCameraRetro />} words='Loading…' className='col-span-2' data-list-loading='photos' />);
    const box = container.firstElementChild;
    expect(box.className).toContain('col-span-2');
    expect(box.getAttribute('data-list-loading')).toBe('photos');
  });

  it('is the album’s “Loading more photos…” stamp', () => {
    const { container } = render(<AlbumLoadingMore />);
    const box = container.firstElementChild;
    expect(box.hasAttribute('data-album-more-loading')).toBe(true);
    expect(box.getAttribute('role')).toBe('status');
    expect(screen.getByText('Loading more photos…')).toBeTruthy();
    expect(box.querySelector('[data-busy-ring]')).toBeTruthy();
  });
});
