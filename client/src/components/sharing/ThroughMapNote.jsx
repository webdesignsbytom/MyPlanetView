import React from 'react';

/**
 * The share box's line for someone who sees a trip only through its map, in place of "Remove me
 * from this trip" (1 Jan 2027, the browser test run's finding 39: pressing it answered "That person
 * doesn't have access", as they aren't on the trip itself): leaving is the map's, whose share box
 * has "Remove me from this map". `mapName` is the trip's map's.
 */
function ThroughMapNote({ kind = 'trip', mapName }) {
  return (
    <p className='text-sm' data-share-through-map=''>
      You see this {kind} through its map, “{mapName}”. To leave, press “Share this map” on the map and choose “Remove me from this map”.
    </p>
  );
}

export default ThroughMapNote;
