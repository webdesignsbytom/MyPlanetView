import { createContext, useContext } from 'react';

/**
 * The photo album opened to choose photos (AlbumPickerDialog; 18 Dec 2026): `{ isChosen(id),
 * toggle(photo) }`, shared by every gallery in it, so a photo chosen in one view stays chosen in
 * the others. Inside it a gallery is always choosing: a press chooses or unchooses, and nothing
 * opens, plays, makes a slideshow or tags. Outside it (null) the album is as ever.
 */
export const AlbumPickContext = createContext(null);

export const useAlbumPick = () => useContext(AlbumPickContext);
