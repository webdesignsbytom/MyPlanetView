// A map's trips for the map's trips page, where the trip page's "All trips" goes (15 Dec 2026, the
// user's report: "on this page i have no way to see my other trips or planned trips. im stuck on
// this one page"; a dialog until 21 Dec 2026). Pure.

// Days as text compare as days ('2027-06-01'); an undated trip goes last in either group
const byDay = (day) => day || '';

/**
 * The trips in two groups, each left out when empty: "Coming up", the trips on the go first,
 * then the planned ones soonest first; "Past trips", the completed ones newest first.
 */
export function tripListGroups(trips) {
  const coming = (trips || [])
    .filter((trip) => trip.status !== 'COMPLETED')
    .sort((a, b) => {
      if ((a.status === 'ACTIVE') !== (b.status === 'ACTIVE')) return a.status === 'ACTIVE' ? -1 : 1;
      const [x, y] = [byDay(a.startDate || a.endDate), byDay(b.startDate || b.endDate)];
      if (!x !== !y) return x ? -1 : 1;
      return x.localeCompare(y);
    });
  const past = (trips || [])
    .filter((trip) => trip.status === 'COMPLETED')
    .sort((a, b) => {
      const [x, y] = [byDay(a.endDate || a.startDate), byDay(b.endDate || b.startDate)];
      if (!x !== !y) return x ? -1 : 1;
      return y.localeCompare(x);
    });
  return [
    { key: 'coming', title: 'Coming up', trips: coming },
    { key: 'past', title: 'Past trips', trips: past },
  ].filter((group) => group.trips.length);
}
