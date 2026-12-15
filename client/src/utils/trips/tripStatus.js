// A trip's status (Trip.status). Completing a trip marks its stops' countries as visited.
export const TRIP_STATUSES = [
  { value: 'PLANNED', label: 'Planning' },
  { value: 'ACTIVE', label: 'On the trip' },
  { value: 'COMPLETED', label: 'Done' },
];

export const TRIP_STATUS_LABELS = Object.fromEntries(TRIP_STATUSES.map((s) => [s.value, s.label]));

// Who's on it, in the trip's tense (15 Dec 2026, the user's wish: "Who's going" read oddly on a
// trip from the past)
const PEOPLE_LABELS = { PLANNED: 'Who’s going', ACTIVE: 'Who’s travelling', COMPLETED: 'Who went' };
export const tripPeopleLabel = (status) => PEOPLE_LABELS[status] || PEOPLE_LABELS.PLANNED;
