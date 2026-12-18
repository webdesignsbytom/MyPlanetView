// A photo tile's look (PhotoThumb, SortablePhotoTile): framed, a print in a cream edge; plain
// (a country's ticket; 16 Dec 2026, the user's wish: only its landmarks are prints), the photo
// alone, edge to edge, a faint square behind it while it loads. Plain tiles touch, with no gap
// between them across or down (18 Dec 2026, the user's wish), so a focused one is raised over
// its neighbours, or they'd cover its ring.
export const PHOTO_TILE_FRAMED = 'border-4 border-poster-cream bg-poster-cream';
export const PHOTO_TILE_PLAIN = 'bg-poster-ink/10 focus-visible:z-10';

export const photoTileLook = (plain) => (plain ? PHOTO_TILE_PLAIN : PHOTO_TILE_FRAMED);

// The room between a grid's tiles: none for plain ones, a little between framed prints
export const photoGridGap = (plain) => (plain ? 'gap-0' : 'gap-2');
