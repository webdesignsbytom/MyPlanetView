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

// 2 Jan 2027, the browser test run's finding 33: the photos are checked against the map first
describe('ScanUploadProgress while the photos are checked', () => {
  afterEach(cleanup);
  const checking = { stage: 'checking', checked: 3, total: 4, sent: 0, already: 0, failed: 0, full: 0, failures: [] };

  it('says so, with how far it’s got and Stop, and no upload counts yet', () => {
    const onStop = vi.fn();
    const { container } = renderPage(<ScanUploadProgress progress={checking} mapId='m1' onStop={onStop} />);
    expect(container.querySelector('[role="status"]').textContent).toBe('Checking for photos already on the map…');
    expect(container.querySelector('[data-scan-stage]').getAttribute('data-scan-stage')).toBe('checking');
    expect(container.querySelector('[aria-label="Photos checked"]')).toBeTruthy();
    expect(container.querySelector('[data-scan-sent]')).toBeNull();
    fireEvent.click(button(container, 'Stop'));
    expect(onStop).toHaveBeenCalledTimes(1);
  });

  it('counts the photos skipped as on the map already once it’s done', () => {
    const { container } = renderPage(<ScanUploadProgress progress={{ ...done, sent: 1, already: 1 }} mapId='m1' />);
    expect(container.textContent).toContain('1 photo on the map already');
  });
});
