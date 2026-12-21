// A photo's frame, wherever a photo has one: white (`--photo-white`, the landmark cards' and the
// album's), never cream, gold or brown (21 Dec 2026, the user's wish: "The border for all photos
// is white"). `PHOTO_FRAME` is the frame alone, for a tile that sets its own width of edge.
export const PHOTO_FRAME = 'border-photo-white bg-photo-white';

// A chosen photo in a picker: a white ring outside its frame, never gold or yellow (22 Dec 2026,
// the user's wish: "the borders of images should never have this yellow border. its either white
// or none at all")
export const PHOTO_CHOSEN_RING = 'ring-[3px] ring-photo-white';

// A photo tile's look (PhotoThumb, SortablePhotoTile): framed, a print in the white edge; plain
// (a country's ticket; 16 Dec 2026, the user's wish: only its landmarks are prints), the photo
// alone, edge to edge, a faint square behind it while it loads. Plain tiles touch, with no gap
// between them across or down (18 Dec 2026, the user's wish), so a focused one is raised over
// its neighbours, or they'd cover its ring.
export const PHOTO_TILE_FRAMED = `border-4 ${PHOTO_FRAME}`;
export const PHOTO_TILE_PLAIN = 'bg-poster-ink/10 focus-visible:z-10';

export const photoTileLook = (plain) => (plain ? PHOTO_TILE_PLAIN : PHOTO_TILE_FRAMED);

// The room between a grid's tiles: none for plain ones, a little between framed prints
export const photoGridGap = (plain) => (plain ? 'gap-0' : 'gap-2');
