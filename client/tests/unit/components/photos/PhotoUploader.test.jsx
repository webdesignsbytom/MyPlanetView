import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import PhotoUploader from '@/components/photos/PhotoUploader';
import PhotoUploadItem from '@/components/photos/PhotoUploadItem';
import ProgressBar from '@/components/common/ProgressBar';
import PhotoUploadPanel from '@/components/photos/PhotoUploadPanel';
import { UpgradeDialogContext, UpgradeMapContext } from '@/hooks/useUpgradeDialog';
import { uploadPhoto } from '@/utils/photos/uploadPhoto';
import { uploadVideo } from '@/utils/photos/uploadVideo';

vi.mock('@/utils/photos/uploadPhoto', () => ({ VIDEO_MAX_BYTES: 500 * 1024 * 1024, uploadPhoto: vi.fn() }));
vi.mock('@/utils/photos/uploadVideo', () => ({ VIDEOS_ARE_FIRST_CLASS: 'Videos come with First Class.', uploadVideo: vi.fn() }));
// The photos' dates, as the camera wrote them (the trips' boxes read them before anything is sent)
vi.mock('@/utils/photos/readPhotoMeta', () => ({ readPhotoMeta: vi.fn(async () => ({ takenAt: null, latitude: null, longitude: null })) }));
const { readPhotoMeta } = await import('@/utils/photos/readPhotoMeta');
// The check for photos already on the map (its own tests: duplicatePhotos.test.js): each photo's
// hash from its name, none on the map unless a test says so
vi.mock('@/utils/photos/duplicatePhotos', async (importOriginal) => ({
  ...(await importOriginal()),
  setAsideDuplicates: vi.fn(async ({ files }) => ({ hashOf: new Map(files.map((file) => [file, `hash-${file.name}`])), duplicates: [] })),
}));
const { setAsideDuplicates } = await import('@/utils/photos/duplicatePhotos');
vi.mock('@/components/map/MapPanel', () => ({
  default: ({ title, children }) => (
    <section data-map-panel={title}>
      <h2>{title}</h2>
      {children}
    </section>
  ),
}));

const RULES = { keepsOriginals: true, photosPerCountry: 30, videos: null, locked: false };
const VIDEO_RULES = { ...RULES, videos: { perCountry: 20, maxSeconds: 180, maxBytes: 500 * 1024 * 1024 } };

// The upgrade dialog's host, as App has it: `show` records what it was asked to open (7 Dec 2026)
const show = vi.fn();
const MAP = { mapPlan: 'FREE', tier: 'PLAN', isOwner: false, ownerName: 'Sam' };
function Hosted({ children }) {
  return (
    <MemoryRouter>
      <UpgradeDialogContext.Provider value={show}>
        <UpgradeMapContext.Provider value={MAP}>{children}</UpgradeMapContext.Provider>
      </UpgradeDialogContext.Provider>
    </MemoryRouter>
  );
}
const renderUploader = (props = {}, { hosted = true } = {}) =>
  render(<PhotoUploader mapId='m1' {...props} />, { wrapper: hosted ? Hosted : MemoryRouter });
const fileInput = () => document.querySelector('input[type="file"]');
const jpeg = (name = 'a.jpg') => new File(['x'], name, { type: 'image/jpeg' });

beforeEach(() => vi.clearAllMocks());

describe('PhotoUploader', () => {
  it('counts the chosen country’s photos against the plan’s cap', () => {
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 12 } });
    expect(screen.getByText('12 of 30 photos of France on this map.').getAttribute('role')).toBe('status');
    expect(fileInput().disabled).toBe(false);
  });

  it('shows a photo icon in the drop zone, a photo-and-video one when videos are taken', () => {
    const { unmount } = renderUploader({ uploadRules: RULES });
    const icon = document.querySelector('label [data-upload-icon]');
    expect(icon.getAttribute('data-upload-icon')).toBe('photos');
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.querySelector('svg')).toBeTruthy();
    unmount();
    renderUploader({ uploadRules: VIDEO_RULES });
    expect(document.querySelector('label [data-upload-icon]').getAttribute('data-upload-icon')).toBe('photos-videos');
  });

  it('stops at the cap, and opens the upgrade dialog with its numbers', () => {
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 30 }, isOwner: true });
    expect(screen.getByText('30 of 30 photos of France on this map.')).toBeTruthy();
    expect(screen.getByText(/That’s the most this map’s plan keeps of one country/)).toBeTruthy();
    expect(fileInput().disabled).toBe(true);
    const zone = document.querySelector('label[aria-disabled="true"]');
    expect(zone).toBeTruthy();
    fireEvent.click(screen.getByText('Make room for more'));
    expect(show).toHaveBeenCalledWith({ ...MAP, limit: 'photosPerCountry', used: 30, max: 30, place: 'FR', isOwner: true });
    // Pressing the full drop zone says the same
    fireEvent.click(zone);
    expect(show).toHaveBeenCalledTimes(2);
  });

  it('asks anyone but the owner how to add more, the dialog telling them it’s the owner’s', () => {
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 31 } });
    expect(screen.queryByText('Make room for more')).toBeNull();
    fireEvent.click(screen.getByText('How to add more'));
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'photosPerCountry', used: 30, max: 30, isOwner: false, ownerName: 'Sam' }));
  });

  it('offers no upgrade without the dialog’s host', () => {
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 30 }, isOwner: true }, { hosted: false });
    expect(screen.queryByText('Make room for more')).toBeNull();
    expect(screen.queryByText('Add videos with First Class')).toBeNull();
  });

  it('gives the cap alone when the counts aren’t known, and nothing with no country chosen', () => {
    renderUploader({ uploadRules: RULES });
    expect(screen.getByText('This map keeps up to 30 photos of each country.')).toBeTruthy();
  });

  it('draws the drop box on the lighter paper of a country ticket’s header (19 Dec 2026)', () => {
    renderUploader({ uploadRules: RULES });
    expect(document.querySelector('[data-upload-drop]').className.split(' ')).toContain('paper-aged');
  });

  it('with its country given, has no field to change it, and full says only that', () => {
    renderUploader({ countryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 30 }, isOwner: true });
    expect(screen.queryByLabelText('Country for photos with no location')).toBeNull();
    expect(screen.getByText('That’s the most this map’s plan keeps of one country.')).toBeTruthy();
    expect(screen.queryByText(/Choose another country/)).toBeNull();
  });

  it('follows the country chosen in the dropdown', () => {
    renderUploader({ uploadRules: RULES, photoCounts: { IT: 3 } });
    fireEvent.change(screen.getByLabelText('Country for photos with no location'), { target: { value: 'IT' } });
    expect(screen.getByText('3 of 30 photos of Italy on this map.')).toBeTruthy();
  });

  it('says a locked map takes no photos', () => {
    renderUploader({ uploadRules: { ...RULES, locked: true }, isOwner: true });
    expect(fileInput()).toBeNull();
  });

  it('says Economy keeps a print copy, and every copy loses its location', () => {
    renderUploader({ uploadRules: { ...RULES, keepsOriginals: false } });
    expect(screen.getByText(/Economy keeps a print-quality copy/)).toBeTruthy();
    expect(screen.getByText(/Every copy has the location taken out/)).toBeTruthy();
    fireEvent.click(screen.getByText('Keep your originals'));
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'originals' }));
  });

  it('opens the upgrade dialog for videos on a map without them', () => {
    renderUploader({ uploadRules: RULES, isOwner: true });
    expect(screen.getByText('Videos come with First Class.')).toBeTruthy();
    fireEvent.click(screen.getByText('Add videos with First Class'));
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'videos', isOwner: true }));
    expect(fileInput().getAttribute('accept')).toBe('image/jpeg,image/png,image/webp');
  });

  it('with no upgrade dialog on the page, a video picked there is listed as not added, saying why', async () => {
    // As uploadVideo refuses one on a map without videos
    uploadVideo.mockRejectedValue(new Error('Videos come with First Class.'));
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, photoCounts: { FR: 1 } }, { hosted: false });
    fireEvent.change(fileInput(), { target: { files: [new File(['x'], 'clip.mp4', { type: 'video/mp4' })] } });
    expect(await screen.findByText(/Not added/)).toBeTruthy();
    expect(screen.getByText('Videos come with First Class.', { selector: '.alert-danger' })).toBeTruthy();
  });

  it('a video dropped on a map without videos opens the dialog, and its photos still go', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'x', countryCode: 'FR' }, hadLocation: true });
    renderUploader({ uploadRules: RULES });
    const zone = document.querySelector('label[for]:not([for$="-country"])');
    fireEvent.drop(zone, { dataTransfer: { files: [new File(['x'], 'clip.mp4', { type: 'video/mp4' }), jpeg()] } });
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'videos' }));
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(uploadVideo).not.toHaveBeenCalled();
  });

  it('a refusal at a plan’s limit opens the dialog once the batch is done', async () => {
    const full = Object.assign(new Error('x'), {
      friendlyMessage: '30 of 30 photos of Spain on this map. Upgrade to add more.',
      planLimit: { limit: 'photosPerCountry', used: 30, max: 30 },
    });
    uploadPhoto.mockRejectedValue(full);
    renderUploader({ uploadRules: RULES, isOwner: true });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg'), jpeg('b.jpg')] } });
    await waitFor(() => expect(show).toHaveBeenCalledTimes(1));
    expect(show).toHaveBeenCalledWith(
      expect.objectContaining({ limit: 'photosPerCountry', used: 30, max: 30, message: full.friendlyMessage, isOwner: true }),
    );
    expect(screen.getAllByText(full.friendlyMessage).length).toBe(2);
  });

  it('takes videos on First Class, counted against their own cap', () => {
    renderUploader({ defaultCountryCode: 'FR', uploadRules: VIDEO_RULES, photoCounts: { FR: 1 }, videoCounts: { FR: 20 } });
    expect(screen.getByText('Choose photos or videos')).toBeTruthy();
    expect(screen.getByText(/Videos: MP4 or MOV, up to 3 minutes and 500 MB each/)).toBeTruthy();
    expect(screen.getByText('20 of 20 videos of France on this map.').className).toContain('text-status-critical');
    expect(fileInput().getAttribute('accept')).toContain('video/mp4');
    expect(screen.queryByText('Upgrade to First Class')).toBeNull();
  });

  it('uploads each chosen photo and says where it went', async () => {
    uploadPhoto.mockImplementation(async ({ file, onStage }) => {
      onStage('uploading');
      return { photo: { id: file.name, countryCode: 'IT' }, hadLocation: true };
    });
    const onUploaded = vi.fn();
    const onBatchDone = vi.fn();
    renderUploader({ defaultCountryCode: 'FR', uploadRules: RULES, onUploaded, onBatchDone });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg'), jpeg('b.jpg')] } });
    await waitFor(() => expect(onBatchDone).toHaveBeenCalledTimes(1));
    expect(onUploaded).toHaveBeenCalledTimes(2);
    expect(uploadPhoto.mock.calls[0][0]).toMatchObject({ mapId: 'm1', countryCode: 'FR', uploadRules: RULES });
    expect(screen.getAllByText('Placed in Italy from its location.').length).toBe(2);
    expect(screen.getAllByText('Added').length).toBe(2);
  });

  // 22 Dec 2026, the user's wish: the map celebrates each place the photos made visited, dated by
  // its earliest photo of the batch as the server dates it
  it('ends a batch with each place its photos made visited, once, with its earliest day', async () => {
    const day = (d) => new Date(2019, 4, d, 12).toISOString();
    const replies = {
      'a.jpg': { photo: { id: 'a', countryCode: 'KE', takenAt: day(9) }, hadLocation: true, newPlace: 'KE' },
      'b.jpg': { photo: { id: 'b', countryCode: 'KE', takenAt: day(4) }, hadLocation: true, newPlace: null },
      'c.jpg': { photo: { id: 'c', countryCode: 'FR', takenAt: day(1) }, hadLocation: true, newPlace: null },
      'd.jpg': { photo: { id: 'd', countryCode: 'PE', takenAt: null }, hadLocation: false, newPlace: 'PE' },
    };
    uploadPhoto.mockImplementation(async ({ file }) => replies[file.name]);
    const onBatchDone = vi.fn();
    renderUploader({ defaultCountryCode: 'PE', uploadRules: RULES, onBatchDone });
    fireEvent.change(fileInput(), { target: { files: ['a.jpg', 'b.jpg', 'c.jpg', 'd.jpg'].map((name) => jpeg(name)) } });
    await waitFor(() => expect(onBatchDone).toHaveBeenCalledTimes(1));
    expect(onBatchDone).toHaveBeenCalledWith([
      { code: 'KE', firstVisitedOn: '2019-05-04' },
      { code: 'PE', firstVisitedOn: null },
    ]);
  });

  it('says why a photo wasn’t added, and skips the batch callback when none was', async () => {
    uploadPhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Too big.' }));
    const onBatchDone = vi.fn();
    renderUploader({ uploadRules: RULES, onBatchDone });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    expect(await screen.findByText('Too big.')).toBeTruthy();
    expect(screen.getByText('Not added')).toBeTruthy();
    expect(onBatchDone).not.toHaveBeenCalled();
  });

  // Life's One Shots' tick (18 Dec 2026, the user's wish: "we dont need to add a location to the
  // photo because we already have a location input in the form called 'where'")
  it('in a form that asks where: the drop box alone, its photos going in the form’s country, never a video', async () => {
    uploadPhoto.mockImplementation(async ({ file }) => ({ photo: { id: file.name, countryCode: 'KE' }, hadLocation: false }));
    const { rerender } = renderUploader({ countryCode: 'TZ', dropOnly: true, photosOnly: true, uploadRules: { ...VIDEO_RULES, keepsOriginals: false }, photoCounts: { TZ: 3 }, videoCounts: { TZ: 1 } });
    expect(screen.queryByRole('combobox')).toBeNull();
    expect(screen.queryByText(/photos of Tanzania on this map/)).toBeNull();
    expect(screen.queryByText(/videos of Tanzania/)).toBeNull();
    expect(screen.queryByText(/print-quality copy/)).toBeNull();
    expect(screen.queryByText(/location taken out/)).toBeNull();
    expect(screen.queryByText('Videos come with First Class.')).toBeNull();
    // Photos only, whatever the plan
    expect(screen.getByText('Choose photos')).toBeTruthy();
    expect(fileInput().getAttribute('accept')).not.toContain('video');
    // The form's answer changes, and the next photos go there; a video dropped with them is left out
    rerender(<PhotoUploader mapId='m1' countryCode='KE' dropOnly photosOnly uploadRules={VIDEO_RULES} />);
    fireEvent.drop(document.querySelector('label[for]'), { dataTransfer: { files: [jpeg('a.jpg'), new File(['x'], 'clip.mp4', { type: 'video/mp4' })] } });
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(uploadPhoto.mock.calls[0][0]).toMatchObject({ countryCode: 'KE' });
    expect(uploadVideo).not.toHaveBeenCalled();
    expect(show).not.toHaveBeenCalled();
    expect(await screen.findByText('Added')).toBeTruthy();
  });

  // 18 Dec 2026, the user's wish: "a new container over the top, where you can upload 1 or 5 images
  // at once … and they have a very small preview below"
  it('in its own dialog: takes only as many as fit, each a small preview in the order chosen', async () => {
    // jsdom has no object URLs: stand-ins that say which file each was made for
    const urls = [];
    const had = { create: URL.createObjectURL, revoke: URL.revokeObjectURL };
    URL.createObjectURL = vi.fn((file) => {
      urls.push(file.name);
      return `blob:${file.name}`;
    });
    const freed = vi.fn();
    URL.revokeObjectURL = freed;
    let finish;
    uploadPhoto.mockImplementation(({ file }) =>
      file.name === 'c.jpg' ? new Promise((resolve) => (finish = resolve)) : Promise.resolve({ photo: { id: file.name, countryCode: 'KE' }, hadLocation: false }),
    );
    const { rerender, unmount } = renderUploader({ countryCode: 'KE', dropOnly: true, photosOnly: true, maxFiles: 3, previews: true, uploadRules: RULES });
    expect(fileInput().multiple).toBe(true);
    fireEvent.drop(document.querySelector('label[for]'), { dataTransfer: { files: ['a.jpg', 'b.jpg', 'c.jpg', 'd.jpg', 'e.jpg'].map((n) => jpeg(n)) } });
    expect(screen.getByRole('status').textContent).toBe('Only 3 more fit, so the first 3 were taken.');
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(3));
    expect(uploadPhoto.mock.calls.map((call) => call[0].file.name)).toEqual(['a.jpg', 'b.jpg', 'c.jpg']);
    // Small previews, in the order chosen, no list of names
    const list = screen.getByRole('list', { name: 'Your uploads' });
    expect(list.className).toContain('grid-cols-[repeat(auto-fill,4rem)]');
    await waitFor(() => expect(list.querySelectorAll('[data-upload-preview="done"]')).toHaveLength(2));
    const tiles = [...list.querySelectorAll('li')];
    expect(tiles.map((li) => li.querySelector('img').getAttribute('src'))).toEqual(['blob:a.jpg', 'blob:b.jpg', 'blob:c.jpg']);
    expect(tiles.map((li) => li.textContent)).toEqual(['a.jpg: Added', 'b.jpg: Added', 'c.jpg: Waiting']);
    expect(tiles[2].querySelector('[data-upload-bar]')).toBeTruthy();
    expect(tiles[0].querySelector('[data-upload-bar]')).toBeNull();
    // The form took the two added (maxFiles 1 now); the one still on its way counts, so none fit
    rerender(<PhotoUploader mapId='m1' countryCode='KE' dropOnly photosOnly maxFiles={1} previews uploadRules={RULES} />);
    expect(fileInput().disabled).toBe(true);
    expect(document.querySelector('label[for]').getAttribute('aria-disabled')).toBe('true');
    fireEvent.drop(document.querySelector('label[for]'), { dataTransfer: { files: [jpeg('f.jpg')] } });
    expect(screen.getByRole('status').textContent).toBe('There’s no room for more.');
    // Once it's added, one more fits: one at a time
    finish({ photo: { id: 'c.jpg', countryCode: 'KE' }, hadLocation: false });
    await waitFor(() => expect(fileInput().disabled).toBe(false));
    expect(fileInput().multiple).toBe(false);
    fireEvent.drop(document.querySelector('label[for]'), { dataTransfer: { files: [jpeg('g.jpg'), jpeg('h.jpg')] } });
    expect(screen.getByRole('status').textContent).toBe('Only 1 more fits, so the first one was taken.');
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(4));
    expect(uploadPhoto.mock.calls[3][0].file.name).toBe('g.jpg');
    // The pictures are let go with the uploader
    unmount();
    expect(freed.mock.calls.map((call) => call[0])).toEqual(['blob:a.jpg', 'blob:b.jpg', 'blob:c.jpg', 'blob:g.jpg']);
    expect(urls).toEqual(['a.jpg', 'b.jpg', 'c.jpg', 'g.jpg']);
    URL.createObjectURL = had.create;
    URL.revokeObjectURL = had.revoke;
  });

  it('says under its previews why one wasn’t added', async () => {
    uploadPhoto.mockRejectedValue({ friendlyMessage: 'That file is too big.' });
    renderUploader({ countryCode: '', dropOnly: true, photosOnly: true, maxFiles: 5, previews: true, uploadRules: RULES });
    fireEvent.drop(document.querySelector('label[for]'), { dataTransfer: { files: [jpeg('big.jpg')] } });
    expect(await screen.findByText('big.jpg: That file is too big.')).toBeTruthy();
    const tile = screen.getByRole('list', { name: 'Your uploads' }).querySelector('li');
    expect(tile.getAttribute('data-upload-preview')).toBe('failed');
    expect(tile.textContent).toBe('big.jpg: Not added');
    // In the site's error box (finding 50)
    expect(screen.getByText('big.jpg: That file is too big.').className).toContain('alert-danger');
    expect(document.querySelectorAll('[data-upload-errors] .alert-danger')).toHaveLength(1);
  });

  // 2 Jan 2027, the browser test run's finding 50: a failed video said "Mux POST /video/v1/uploads
  // failed (400)"
  it('says the server’s plain words for a video Mux failed, in the site’s error box', async () => {
    uploadVideo.mockRejectedValue(
      Object.assign(new Error('Request failed with status code 502'), { friendlyMessage: 'That video couldn’t be uploaded. Please try again later.' }),
    );
    renderUploader({ uploadRules: VIDEO_RULES, defaultCountryCode: 'FR' });
    fireEvent.change(fileInput(), { target: { files: [new File(['x'], 'trip.mp4', { type: 'video/mp4' })] } });
    const box = await screen.findByText('That video couldn’t be uploaded. Please try again later.');
    expect(box.className).toContain('alert-danger');
    expect(screen.getByText('Not added')).toBeTruthy();
    expect(document.body.textContent).not.toMatch(/Mux|status code/);
  });

  it('never shows what the browser threw itself, saying plainly that the photo wasn’t uploaded', async () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    uploadPhoto.mockRejectedValue(new TypeError('Cannot read properties of undefined (reading ‘photoId’)'));
    renderUploader({ uploadRules: RULES });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    expect((await screen.findByText('That photo couldn’t be uploaded. Please try again later.')).className).toContain('alert-danger');
    expect(document.body.textContent).not.toMatch(/Cannot read/);
    warn.mockRestore();
  });

  it('takes dropped files too', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'x', countryCode: null }, hadLocation: false });
    renderUploader({ uploadRules: RULES });
    fireEvent.drop(document.querySelector('label[for]:not([for$="-country"])'), { dataTransfer: { files: [jpeg()] } });
    expect(await screen.findByText('No location in the file, so it’s under Unplaced photos until you choose a country.')).toBeTruthy();
  });

  // 2 Jan 2027, the browser test run's finding 16: the note named a place only the statistics led to
  it('makes the note’s "Unplaced photos" the way to them, where the map page gives one', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'x', countryCode: null }, hadLocation: false });
    const onShowUnplaced = vi.fn();
    renderUploader({ uploadRules: RULES, onShowUnplaced });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    const link = await vi.waitFor(() => {
      const found = document.querySelector('[data-upload-unplaced]');
      if (!found) throw new Error('No way to the unplaced photos yet');
      return found;
    });
    expect(link.tagName).toBe('BUTTON');
    expect(link.textContent).toBe('Unplaced photos');
    expect(link.closest('p').textContent).toBe('No location in the file, so it’s under Unplaced photos until you choose a country.');
    fireEvent.click(link);
    expect(onShowUnplaced).toHaveBeenCalledTimes(1);
  });

  it('leaves a placed photo’s note as words alone', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'x', countryCode: 'FR' }, hadLocation: true });
    renderUploader({ uploadRules: RULES, defaultCountryCode: 'FR', onShowUnplaced: vi.fn() });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    expect(await screen.findByText('Placed in France.')).toBeTruthy();
    expect(document.querySelector('[data-upload-unplaced]')).toBeNull();
  });

  it('sends a video to Mux, saying it plays once prepared', async () => {
    uploadVideo.mockResolvedValue({ photo: { id: 'v', countryCode: 'FR', videoState: 'PROCESSING' } });
    renderUploader({ defaultCountryCode: 'FR', uploadRules: VIDEO_RULES, videoCounts: { FR: 2 } });
    fireEvent.change(fileInput(), { target: { files: [new File(['x'], 'clip.mp4', { type: 'video/mp4' })] } });
    expect(await screen.findByText(/Videos keep no location, so it went in France\. It plays once it’s been prepared/)).toBeTruthy();
    expect(uploadVideo.mock.calls[0][0]).toMatchObject({ countryCode: 'FR', videoCount: 2 });
    expect(uploadPhoto).not.toHaveBeenCalled();
  });
});

// 15 Dec 2026, the user's wish: "plan a trip ... then any photos uploaded in that time should have
// a checkbox thats auto filled to say add photos to trip xyz"
describe('PhotoUploader: photos taken during a trip', () => {
  const FRANCE = { id: 'trip-fr', title: 'France in May', status: 'PLANNED', startDate: '2027-05-10', endDate: '2027-05-20', countryCodes: ['FR'] };
  const LINKED = { id: 'trip-group', title: 'Stag do', status: 'PLANNED', startDate: '2027-05-01', endDate: '2027-05-31', linked: true };
  // Noon UTC: the same day in every time zone the tests run in
  const datedAs = (days) => readPhotoMeta.mockImplementation(async (f) => ({ takenAt: days[f.name] ? `${days[f.name]}T12:00:00.000Z` : null, latitude: null, longitude: null }));
  const choose = (...files) => fireEvent.change(fileInput(), { target: { files } });
  const dropZone = () => document.querySelector('label [data-upload-icon]').closest('label');

  beforeEach(() => uploadPhoto.mockResolvedValue({ photo: { id: 'x', countryCode: 'FR' }, hadLocation: false }));

  it('ticks the trip the photos were taken on, and sends them on it once Upload is pressed', async () => {
    datedAs({ 'a.jpg': '2027-05-11', 'b.jpg': '2027-05-12', 'c.jpg': '2027-06-02' });
    renderUploader({ uploadRules: RULES, trips: [FRANCE, LINKED] });
    choose(jpeg('a.jpg'), jpeg('b.jpg'), jpeg('c.jpg'));
    const review = await waitFor(() => {
      const found = document.querySelector('[data-upload-trips="ready"]');
      expect(found).toBeTruthy();
      return found;
    });
    // Nothing is sent yet, and the drop zone waits
    expect(uploadPhoto).not.toHaveBeenCalled();
    expect(dropZone().hidden).toBe(true);
    expect(fileInput().disabled).toBe(true);
    const box = review.querySelector('input[type="checkbox"]');
    expect(box.checked).toBe(true);
    expect(review.querySelector('[data-upload-trip="trip-fr"]').textContent).toContain('Add 2 photos to France in May');
    // Never a group trip from another map
    expect(review.querySelector('[data-upload-trip="trip-group"]')).toBeNull();
    expect(screen.getByText('The other photo goes in on no trip.')).toBeTruthy();

    fireEvent.click(screen.getByText('Upload 3 photos'));
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(3));
    const tripOf = Object.fromEntries(uploadPhoto.mock.calls.map(([args]) => [args.file.name, args.tripId]));
    expect(tripOf).toEqual({ 'a.jpg': 'trip-fr', 'b.jpg': 'trip-fr', 'c.jpg': null });
    expect(await screen.findAllByText('No location in the file, so it went in France. Added to France in May.')).toHaveLength(2);
  });

  it('sends them on no trip when the box is unticked, and Cancel sends nothing', async () => {
    datedAs({ 'a.jpg': '2027-05-11' });
    renderUploader({ uploadRules: RULES, trips: [FRANCE] });
    choose(jpeg('a.jpg'));
    await screen.findByText('Upload 1 photo');
    fireEvent.click(screen.getByText('Cancel'));
    expect(document.querySelector('[data-upload-trips]')).toBeNull();
    expect(dropZone().hidden).toBe(false);
    expect(uploadPhoto).not.toHaveBeenCalled();

    choose(jpeg('a.jpg'));
    await screen.findByText('Upload 1 photo');
    fireEvent.click(document.querySelector('[data-upload-trips] input[type="checkbox"]'));
    fireEvent.click(screen.getByText('Upload 1 photo'));
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(uploadPhoto.mock.calls[0][0].tripId).toBeNull();
  });

  it('sends at once when no trip covers the photos’ days', async () => {
    datedAs({ 'a.jpg': '2026-01-03' });
    renderUploader({ uploadRules: RULES, trips: [FRANCE] });
    choose(jpeg('a.jpg'));
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(uploadPhoto.mock.calls[0][0].tripId).toBeNull();
    expect(document.querySelector('[data-upload-trips]')).toBeNull();
  });

  it('on a trip’s own page, sends every photo on that trip without asking', async () => {
    datedAs({ 'a.jpg': '2027-05-11' });
    renderUploader({ uploadRules: RULES, tripId: 'trip-other', trips: [FRANCE] });
    choose(jpeg('a.jpg'));
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(uploadPhoto.mock.calls[0][0].tripId).toBe('trip-other');
    expect(readPhotoMeta).not.toHaveBeenCalled();
  });
});

describe('PhotoUploadItem', () => {
  const item = (patch) => render(<ul><PhotoUploadItem item={{ name: 'a.jpg', stage: 'waiting', ...patch }} /></ul>);

  it('says each stage in words, with a percentage while uploading', () => {
    item({ stage: 'uploading', progress: 0.42 });
    expect(screen.getByText('Uploading 42%')).toBeTruthy();
  });

  // 16 Dec 2026, the user's wish: the same colour as the video maker's bar
  it('fills its bar in the site’s progress bar’s colour', () => {
    const { container } = item({ stage: 'uploading', progress: 0.42 });
    const fill = container.querySelector('[data-upload-bar] > div');
    expect(fill.style.width).toBe('42%');
    const videoFill = render(<ProgressBar value={42} label='Making the video' />).container.querySelector('[role="progressbar"] > div');
    const fillColour = (el) => el.className.split(' ').find((c) => c.startsWith('bg-'));
    expect(fillColour(fill)).toBe('bg-poster-red-deep');
    expect(fillColour(fill)).toBe(fillColour(videoFill));
  });

  it('adds megabytes for a big upload, and asks to keep the page open for a video', () => {
    item({ stage: 'uploading', progress: 0.5, sent: 50 * 1024 * 1024, total: 100 * 1024 * 1024, video: true });
    expect(screen.getByText('Uploading 50% (50 of 100 MB)')).toBeTruthy();
    expect(screen.getByText('Keep this page open until it’s added.')).toBeTruthy();
  });

  it('uses a video’s own words for its steps', () => {
    item({ stage: 'cleaning', video: true });
    expect(screen.getByText('Taking out the location')).toBeTruthy();
  });

  it('shows the note once done, and the error once failed', () => {
    const { unmount } = item({ stage: 'done', note: 'Placed in France.' });
    expect(screen.getByText('Placed in France.')).toBeTruthy();
    unmount();
    item({ stage: 'failed', error: 'Nope.' });
    expect(screen.getByText('Not added').className).toContain('text-status-critical');
    expect(screen.getByText('Nope.')).toBeTruthy();
  });

  // 2 Jan 2027, the browser test run's finding 50: "a custom error container and message"
  it('puts why it failed in the site’s error box, announced, and no box while it’s fine', () => {
    const { container, unmount } = item({ stage: 'uploading', progress: 0.1 });
    expect(container.querySelector('.alert-danger')).toBeNull();
    unmount();
    item({ stage: 'failed', video: true, error: 'That video couldn’t be uploaded. Please try again later.' });
    const box = screen.getByText('That video couldn’t be uploaded. Please try again later.');
    expect(box.className).toContain('alert-danger');
    expect(box.className).toContain('rounded-lg');
    expect(box.getAttribute('role')).toBe('alert');
  });
});

describe('PhotoUploadPanel', () => {
  it('is titled with its country and holds the uploader', () => {
    render(<PhotoUploadPanel mapId='m1' countryCode='FR' uploadRules={RULES} onClose={() => {}} />, { wrapper: MemoryRouter });
    expect(document.querySelector('[data-map-panel]').getAttribute('data-map-panel')).toBe('Add photos: France');
    expect(fileInput()).toBeTruthy();
  });

  it('from a country, sends its photos there with no country field; from the album, asks (19 Dec 2026)', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'p1', countryCode: 'FR' }, hadLocation: false });
    const { unmount } = render(<PhotoUploadPanel mapId='m1' countryCode='FR' uploadRules={RULES} onClose={() => {}} />, {
      wrapper: MemoryRouter,
    });
    expect(screen.queryByLabelText('Country for photos with no location')).toBeNull();
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledWith(expect.objectContaining({ countryCode: 'FR' })));
    unmount();
    render(<PhotoUploadPanel mapId='m1' uploadRules={RULES} onClose={() => {}} />, { wrapper: MemoryRouter });
    expect(screen.getByLabelText('Country for photos with no location')).toBeTruthy();
  });

  // 2 Jan 2027, the browser test run's finding 16
  it('hands the map page’s way to the unplaced photos to its uploader', async () => {
    uploadPhoto.mockResolvedValue({ photo: { id: 'p1', countryCode: null }, hadLocation: false });
    const onShowUnplaced = vi.fn();
    render(<PhotoUploadPanel mapId='m1' uploadRules={RULES} onShowUnplaced={onShowUnplaced} onClose={() => {}} />, { wrapper: MemoryRouter });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    await waitFor(() => expect(document.querySelector('[data-upload-unplaced]')).not.toBeNull());
    fireEvent.click(document.querySelector('[data-upload-unplaced]'));
    expect(onShowUnplaced).toHaveBeenCalledTimes(1);
  });

  it('asks an unverified person to verify first instead', () => {
    render(<PhotoUploadPanel mapId='m1' locked onClose={() => {}} />, { wrapper: MemoryRouter });
    expect(document.querySelector('[data-map-panel]').getAttribute('data-map-panel')).toBe('Add photos');
    expect(screen.getByText(/Verify your email address to add photos/)).toBeTruthy();
    expect(fileInput()).toBeNull();
  });
});

// 2 Jan 2027, the browser test run's finding 33 (the user: "segregate them on upload and say are
// you sure you want to add these duplicates?")
describe('PhotoUploader: photos already on the map', () => {
  const uploaded = () => uploadPhoto.mock.calls.map(([args]) => args.file.name);
  const onMap = (...names) =>
    setAsideDuplicates.mockImplementationOnce(async ({ files }) => ({
      hashOf: new Map(files.map((file) => [file, `hash-${file.name}`])),
      duplicates: files.filter((file) => names.includes(file.name)),
    }));
  const dialog = () => document.querySelector('[role="dialog"]');

  beforeEach(() => {
    uploadPhoto.mockImplementation(async ({ file }) => ({ photo: { id: file.name, countryCode: 'FR' }, hadLocation: true }));
    readPhotoMeta.mockImplementation(async () => ({ takenAt: null, latitude: null, longitude: null }));
  });

  it('checks the chosen photos against the map first, and sends each one’s hash with it', async () => {
    const onBatchDone = vi.fn();
    renderUploader({ uploadRules: RULES, onBatchDone });
    const files = [jpeg('a.jpg'), jpeg('b.jpg')];
    fireEvent.change(fileInput(), { target: { files } });
    await waitFor(() => expect(onBatchDone).toHaveBeenCalledTimes(1));
    expect(setAsideDuplicates).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'm1', files }));
    expect(uploadPhoto.mock.calls.map(([args]) => args.contentHash)).toEqual(['hash-a.jpg', 'hash-b.jpg']);
    expect(dialog()).toBeNull();
  });

  it('on a trip’s page, checks with its trip', async () => {
    renderUploader({ uploadRules: RULES, tripId: 't1' });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(setAsideDuplicates.mock.calls[0][0].tripId).toBe('t1');
  });

  it('shows the stamp loader once the check takes a moment, the drop zone waiting', async () => {
    let finish;
    setAsideDuplicates.mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          finish = () => resolve({ hashOf: new Map(), duplicates: [] });
        }),
    );
    renderUploader({ uploadRules: RULES });
    fireEvent.change(fileInput(), { target: { files: [jpeg()] } });
    await waitFor(() => expect(document.querySelector('[data-upload-checking]')).toBeTruthy());
    expect(screen.getByText('Checking for photos already on this map…')).toBeTruthy();
    expect(document.querySelector('[data-upload-drop]').hidden).toBe(true);
    expect(fileInput().disabled).toBe(true);
    expect(uploadPhoto).not.toHaveBeenCalled();
    finish();
    await waitFor(() => expect(uploadPhoto).toHaveBeenCalledTimes(1));
    expect(document.querySelector('[data-upload-checking]')).toBeNull();
    expect(document.querySelector('[data-upload-drop]').hidden).toBe(false);
  });

  it('sets those on the map aside and asks once; "Skip them" sends only the others', async () => {
    onMap('a.jpg', 'c.jpg');
    renderUploader({ uploadRules: RULES });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg'), jpeg('b.jpg'), jpeg('c.jpg')] } });
    expect(await screen.findByText('2 of these 3 photos are already on this map. Add them again?')).toBeTruthy();
    expect(screen.getByText('The other one uploads either way.')).toBeTruthy();
    expect(uploadPhoto).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Skip them'));
    await waitFor(() => expect(uploaded()).toEqual(['b.jpg']));
    expect(dialog()).toBeNull();
  });

  it('"Add them anyway" sends them all', async () => {
    onMap('a.jpg', 'b.jpg');
    renderUploader({ uploadRules: RULES });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg'), jpeg('b.jpg')] } });
    fireEvent.click(await screen.findByText('Add them anyway'));
    await waitFor(() => expect(uploaded().sort()).toEqual(['a.jpg', 'b.jpg']));
    expect(uploadPhoto.mock.calls.map(([args]) => args.contentHash).sort()).toEqual(['hash-a.jpg', 'hash-b.jpg']);
  });

  it('sends nothing when the only photo is skipped, and the drop zone is back', async () => {
    onMap('a.jpg');
    renderUploader({ uploadRules: RULES });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg')] } });
    expect(await screen.findByText('This photo is already on this map. Add it again?')).toBeTruthy();
    fireEvent.click(screen.getByText('Skip it'));
    await waitFor(() => expect(dialog()).toBeNull());
    expect(uploadPhoto).not.toHaveBeenCalled();
    expect(document.querySelector('[data-upload-drop]').hidden).toBe(false);
    expect(document.querySelector('[aria-busy]')).toBeNull();
  });

  it('asks before the trips’ boxes, which then list only what goes', async () => {
    readPhotoMeta.mockImplementation(async () => ({ takenAt: '2019-05-02T12:00:00.000Z', latitude: null, longitude: null }));
    onMap('a.jpg');
    const trips = [{ id: 't1', title: 'Paris in May', startDate: '2019-05-01', endDate: '2019-05-05' }];
    renderUploader({ uploadRules: RULES, trips });
    fireEvent.change(fileInput(), { target: { files: [jpeg('a.jpg'), jpeg('b.jpg')] } });
    fireEvent.click(await screen.findByText('Skip it'));
    expect(await screen.findByText('Add 1 photo to Paris in May')).toBeTruthy();
  });
});
