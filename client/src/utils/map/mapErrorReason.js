// Why a map couldn't be opened, from the failed request (the API client's error), so the map
// page's "can't be opened" screen can look and say something different for each (MapCantOpen;
// 9 Dec 2026, the user's wish):
// - 'session': the server says there's no session (401). The sign-in guard sends anyone the
//   page knows is signed out to log in first, so this is a session that ended while the tab
//   stayed open (the database reseeded, signed out in another tab, 7 days unused);
// - 'notFound': no such map, or not one you can open (404; the server answers the same for
//   both, so ids can't be probed): not shared with you, deleted, or an old link;
// - 'offline': no answer at all (the server down, or no connection);
// - null: anything else (a server error, a refusal), which keeps the plain card.
export const MAP_ERROR_REASON_KEYS = ['session', 'notFound', 'offline'];

export function mapErrorReason(error) {
  if (!error) return null;
  const status = error.response?.status;
  if (status === 401) return 'session';
  if (status === 404) return 'notFound';
  if (!error.response && error.request) return 'offline';
  return null;
}
