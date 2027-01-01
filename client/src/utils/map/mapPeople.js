
/** The travellers a moment can be "with": all but the map's own people (`ownsMap`). */
export const othersOnMap = (travellers = []) => travellers.filter((traveller) => !traveller.ownsMap);
