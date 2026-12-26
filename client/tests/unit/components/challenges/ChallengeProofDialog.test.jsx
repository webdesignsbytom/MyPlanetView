// Adding a result or ticking a list's thing off (docs/history/HISTORY.md job 23): a photo from the map that
// counts is needed, only photos taken in the challenge's dates are offered, and what's sent.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import ChallengeProofDialog from '@/components/challenges/ChallengeProofDialog';
import { addChallengeProof } from '@/api/challengesApi';

vi.mock('@/api/challengesApi', () => ({ addChallengeProof: vi.fn() }));
vi.mock('@/hooks/useBucketTickMap', () => ({ default: () => ({ map: { role: 'OWNER', splitUk: true, uploadRules: null } }) }));
vi.mock('@/utils/analytics/siteActions', () => ({ trackChallengeProof: vi.fn() }));
// The picker stands in: it shows where its photos come from, and chooses one
const pickerSources = [];
vi.mock('@/components/moments/MomentPhotoPicker', () => ({
  default: ({ source, onChange }) => {
    pickerSources.push(source);
    return (
      <button type='button' onClick={() => onChange([{ id: 'photo-1', thumbUrl: '/t.jpg' }])}>
        Choose a photo
      </button>
    );
  },
}));

const challenge = (over = {}) => ({ id: 'ch-1', title: 'most dives', measure: 'OWN_RESULTS', resultName: 'dives', startsOn: '2027-01-01', endsOn: '2027-01-31', ...over });

beforeEach(() => {
  vi.clearAllMocks();
  pickerSources.length = 0;
});

describe('ChallengeProofDialog', () => {
  it('offers only photos on the map that counts, taken in the dates; all time, every photo', () => {
    const { unmount } = render(<ChallengeProofDialog challenge={challenge()} mapId='m-1' onSaved={() => {}} onClose={() => {}} />);
    expect(pickerSources.at(-1)).toEqual({ mapId: 'm-1', shotFrom: '2027-01-01', shotTo: '2027-02-01' });
    unmount();
    render(<ChallengeProofDialog challenge={challenge({ startsOn: null, endsOn: null })} mapId='m-1' onSaved={() => {}} onClose={() => {}} />);
    expect(pickerSources.at(-1)).toEqual({ mapId: 'm-1' });
  });

  it('needs a photo before anything is sent', async () => {
    render(<ChallengeProofDialog challenge={challenge()} mapId='m-1' onSaved={() => {}} onClose={() => {}} />);
    fireEvent.submit(document.querySelector('[data-challenge-proof-form]'));
    expect(await screen.findByText('Choose the photo that shows it.')).toBeTruthy();
    expect(addChallengeProof).not.toHaveBeenCalled();
  });

  it('sends a result’s number and words with its photo, and hands back the board', async () => {
    const updated = challenge({ members: [] });
    addChallengeProof.mockResolvedValue({ challenge: updated });
    const onSaved = vi.fn();
    render(<ChallengeProofDialog challenge={challenge()} mapId='m-1' onSaved={onSaved} onClose={() => {}} />);
    fireEvent.click(screen.getByText('Choose a photo'));
    fireEvent.change(screen.getByRole('spinbutton'), { target: { value: '3' } });
    fireEvent.change(screen.getByLabelText('A few words (optional)'), { target: { value: ' Off Dahab ' } });
    fireEvent.submit(document.querySelector('[data-challenge-proof-form]'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(updated));
    expect(addChallengeProof).toHaveBeenCalledWith('ch-1', { photoId: 'photo-1', note: 'Off Dahab', amount: 3 });
  });

  it('ticks a list’s thing with its id, never a number', async () => {
    addChallengeProof.mockResolvedValue({ challenge: challenge() });
    render(<ChallengeProofDialog challenge={challenge({ measure: 'CHECKLIST', resultName: null })} thing={{ id: 'item-1', title: 'A zipline' }} mapId='m-1' onSaved={() => {}} onClose={() => {}} />);
    expect(screen.queryByRole('spinbutton')).toBeNull();
    fireEvent.click(screen.getByText('Choose a photo'));
    fireEvent.submit(document.querySelector('[data-challenge-proof-form]'));
    await waitFor(() => expect(addChallengeProof).toHaveBeenCalledWith('ch-1', { photoId: 'photo-1', note: null, itemId: 'item-1' }));
  });

  it('shows the server’s words when it refuses', async () => {
    addChallengeProof.mockRejectedValue({ friendlyMessage: 'That photo was taken outside the challenge’s dates.' });
    render(<ChallengeProofDialog challenge={challenge()} mapId='m-1' onSaved={() => {}} onClose={() => {}} />);
    fireEvent.click(screen.getByText('Choose a photo'));
    fireEvent.submit(document.querySelector('[data-challenge-proof-form]'));
    expect(await screen.findByText('That photo was taken outside the challenge’s dates.')).toBeTruthy();
  });
});
