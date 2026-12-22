import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent } from '@testing-library/react';
import { ScanUploadProgress } from '@/components/scan/ScanUploadCard';
import { renderPage } from '../../pages/renderPage';

const done = { stage: 'done', sent: 2, already: 0, failed: 0, total: 2 };
const running = { stage: 'uploading', sent: 1, already: 0, failed: 0, total: 2 };
const button = (container, name) => [...container.querySelectorAll('button')].find((b) => b.textContent === name);

describe('ScanUploadProgress "Upload more"', () => {
  afterEach(cleanup);

  it('is offered beside "Open the map" once the run is done, and starts over when pressed', () => {
    const onUploadMore = vi.fn();
    const { container } = renderPage(<ScanUploadProgress progress={done} mapId='m1' onUploadMore={onUploadMore} />);
    expect(container.textContent).toContain('Open the map');
    fireEvent.click(button(container, 'Upload more'));
    expect(onUploadMore).toHaveBeenCalledTimes(1);
  });

  it('is not offered while photos are uploading', () => {
    const { container } = renderPage(<ScanUploadProgress progress={running} mapId='m1' onUploadMore={() => {}} onStop={() => {}} />);
    expect(button(container, 'Upload more')).toBeUndefined();
  });
});
