// Sending a trip to someone who was there (docs/API.md "Sending a trip").
import client from './client';
import { TRIPS_API, TRIP_OFFERS_API } from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});
const enc = encodeURIComponent;
const onTrip = (tripId, path = '') => `${TRIPS_API}/${enc(tripId)}/offers${path}`;

// The sender's side, for the trip's map's owner and co-owners

/** Who it's been sent to, and what a copy takes. -> `{ offers, photos, moments }` */
export const getTripOffers = (tripId) => data(client.get(onTrip(tripId)));
/** Send it to `{ email, name? }`. -> `{ offer }` */
export const sendTripOffer = (tripId, body) => data(client.post(onTrip(tripId), body));
/** Take one back, or clear it from the list. */
export const deleteTripOffer = (tripId, offerId) => client.delete(onTrip(tripId, `/${enc(offerId)}`)).then((res) => res.data);

// The receiving side

/** The trips waiting for your address. -> `{ offers }` */
export const getMyTripOffers = () => data(client.get(TRIP_OFFERS_API));
/** One, by its emailed token (signed out too) or its id. -> `{ offer }` */
export const getTripOffer = (key) => data(client.get(`${TRIP_OFFERS_API}/${enc(key)}`));
/** Save it to one of your maps (`{ token | id, mapId }`). -> `{ copy }`: carry on with continueTravelCopy */
export const acceptTripOffer = (body) => data(client.post(`${TRIP_OFFERS_API}/accept`, body));
/** Say no (`{ token | id }`). */
export const declineTripOffer = (body) => client.post(`${TRIP_OFFERS_API}/decline`, body).then((res) => res.data);
