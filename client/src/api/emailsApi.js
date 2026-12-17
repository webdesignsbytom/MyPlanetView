// Emails people can stop (docs/API.md "Emails"). Each returns the payload; errors keep the
// client's `friendlyMessage`.
import client from './client';

const data = (promise) => promise.then((res) => res.data?.data ?? {});

/** -> `{ onThisDay, tripShare, offers }` ("Welcome home", the day after a trip ends; special offers, off unless they said yes) */
export const getEmailPreferences = () => data(client.get('/api/users/email-preferences'));
/** `{ onThisDay?, tripShare?, offers? }` (any of them) -> `{ onThisDay, tripShare, offers }` */
export const saveEmailPreferences = (body) => data(client.put('/api/users/email-preferences', body));
/** An email's unsubscribe link (no sign-in): `{ u, t, l? }` -> `{ onThisDay: false }`, or `{ tripShare: false }` for `l: 'trips'` */
export const unsubscribeFromEmails = (body) => data(client.post('/api/emails/unsubscribe', body));
