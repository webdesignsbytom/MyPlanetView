// @vitest-environment node
// The trips a batch of photos about to be uploaded was taken on (src/utils/photos/photoTripChoices.js;
// 15 Dec 2026): each photo's date read in the browser, its place only where two trips cover its day
import { describe, expect, it, vi } from 'vitest';
import { photoTripChoices } from '@/utils/photos/photoTripChoices';

const file = (name, type = 'image/jpeg') => new File(['x'], name, { type });
// Noon UTC, so the day is the same in every time zone the tests run in
const noon = (day) => `${day}T12:00:00.000Z`;

describe('photoTripChoices', () => {
  const france = { id: 'france', title: 'France in May', startDate: '2027-05-10', endDate: '2027-05-20', countryCodes: ['FR'] };
  const italy = { id: 'italy', title: 'Italy', startDate: '2027-05-18', endDate: '2027-05-25', countryCodes: ['IT'] };

  it('groups the photos by the trip their day falls in, the rest and videos on none', async () => {
    const files = [file('a.jpg'), file('b.jpg'), file('c.jpg'), file('clip.mp4', 'video/mp4')];
    const days = { 'a.jpg': '2027-05-11', 'b.jpg': '2027-06-02', 'c.jpg': '2027-05-12' };
    const readMeta = vi.fn(async (f) => ({ takenAt: noon(days[f.name]), latitude: null, longitude: null }));
    const place = vi.fn();
    const { groups, none } = await photoTripChoices(files, [france, italy], { readMeta, place });
    expect(groups.map((g) => [g.trip.id, g.items.map((f) => f.name)])).toEqual([['france', ['a.jpg', 'c.jpg']]]);
    expect(none.map((f) => f.name)).toEqual(['b.jpg', 'clip.mp4']);
    // A video's date isn't read, and no place is looked up with one trip a day
    expect(readMeta).toHaveBeenCalledTimes(3);
    expect(place).not.toHaveBeenCalled();
  });

  it('looks a photo’s place up only where two trips cover its day, and picks the one that went there', async () => {
    const files = [file('rome.jpg'), file('paris.jpg'), file('nowhere.jpg')];
    const at = { 'rome.jpg': [41.9, 12.5], 'paris.jpg': [48.86, 2.35], 'nowhere.jpg': [null, null] };
    const readMeta = async (f) => ({ takenAt: noon('2027-05-19'), latitude: at[f.name][0], longitude: at[f.name][1] });
    const place = vi.fn(async (lat) => ({ country: lat > 45 ? 'FR' : 'IT', nation: null }));
    const { groups, none } = await photoTripChoices(files, [france, italy], { readMeta, place });
    // With no place, the shorter trip (Italy's eight days against France's eleven)
    expect(groups.map((g) => [g.trip.id, g.items.map((f) => f.name)])).toEqual([
      ['france', ['paris.jpg']],
      ['italy', ['rome.jpg', 'nowhere.jpg']],
    ]);
    expect(none).toEqual([]);
    expect(place).toHaveBeenCalledTimes(2);
  });

  it('matches a UK nation on a map that splits the UK', async () => {
    const scotland = { id: 'scotland', title: 'Scotland', startDate: '2027-05-10', endDate: '2027-05-20', countryCodes: ['XC'] };
    const wales = { id: 'wales', title: 'Wales', startDate: '2027-05-01', endDate: '2027-05-31', countryCodes: ['XW'] };
    const readMeta = async () => ({ takenAt: noon('2027-05-12'), latitude: 55.95, longitude: -3.19 });
    const place = async () => ({ country: 'GB', nation: 'XC' });
    const { groups } = await photoTripChoices([file('edinburgh.jpg')], [wales, scotland], { readMeta, place });
    expect(groups.map((g) => g.trip.id)).toEqual(['scotland']);
  });
});
