import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { MAP_PAGE_URL } from '@/utils/constants/routes';
// Components
import MapStatusScreen from './MapStatusScreen';
import ExpiredPass from './cantOpen/ExpiredPass';
import LostLuggage from './cantOpen/LostLuggage';
import FlightDelayed from './cantOpen/FlightDelayed';

// A look for each reason a map can't be opened (utils/map/mapErrorReason.js; 9 Dec 2026, the
// user's wish: "try a different style on each")
const LOOKS = { session: ExpiredPass, notFound: LostLuggage, offline: FlightDelayed };

// The map page when its map can't be opened (MapPage): the server's reason as `message`, why as
// `reason` (null for anything else: the plain card with the message), and "Go to your own map"
// when the page was another map's (`ownMapLink`). Its own component so the dev server's copies
// (/dev/map-error/session, /not-found, /offline, one per reason it shows; 9 Dec 2026, the
// user's wish: to try a better look) draw exactly the same screen, and a change here shows on
// all of them.
function MapCantOpen({ styleId, message, reason = null, ownMapLink = false }) {
  const Look = LOOKS[reason];
  if (Look) return <MapStatusScreen styleId={styleId} card={<Look message={message} ownMapLink={ownMapLink} />} />;
  return (
    <MapStatusScreen styleId={styleId} title='This map can’t be opened' message={message}>
      {ownMapLink ? (
        <Link to={MAP_PAGE_URL} className='btn-poster'>
          Go to your own map
        </Link>
      ) : null}
    </MapStatusScreen>
  );
}

export default MapCantOpen;
