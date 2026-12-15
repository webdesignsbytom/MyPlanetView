import React from 'react';

// The photos under their headings: a new section wherever `heading(photo)` changes
function PhotoHeadedGrid({ photos, tiles, heading, columnsClass }) {
  const sections = [];
  photos.forEach((photo, index) => {
    const title = heading(photo);
    const last = sections[sections.length - 1];
    if (last && last.title === title) last.tiles.push(tiles[index]);
    else sections.push({ title, key: `${title}-${index}`, tiles: [tiles[index]] });
  });
  return (
    <div className='grid gap-4'>
      {sections.map((section) => (
        <section key={section.key} className='grid gap-2' data-photo-heading={section.title}>
          <h3 className='text-sm font-semibold uppercase tracking-wide'>{section.title}</h3>
          <ul className={`grid gap-2 ${columnsClass}`}>{section.tiles}</ul>
        </section>
      ))}
    </div>
  );
}

export default PhotoHeadedGrid;
