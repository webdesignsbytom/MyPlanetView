import React from 'react';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import ResponsiveImage from '@/components/common/ResponsiveImage';

/**
 * "Try the Christmas theme" (3 Dec 2026, the user's wish: a pop-up from 1 December with a
 * picture of the snowy map): MapExperience opens it for the map's owner or a co-owner, once a
 * season (the viewer's map setting `christmasAsked`, the year), after the cookie pop-up, "Where
 * have you been?" and the tips. "Try it" (`onTry`) puts the map in its Christmas style at once;
 * "No thanks", Escape or the close stamp leave it as it is. Either way it doesn't ask again
 * this season: Settings' map styles offer it until the end of January.
 */
function ChristmasInviteDialog({ onTry, onClose }) {
  const tryIt = () => {
    onTry();
    onClose();
  };
  return (
    <Modal title='Try the Christmas theme' onClose={onClose}>
      <div data-christmas-invite='' className='grid gap-4'>
        <ResponsiveImage
          folder='map-styles'
          name='christmas'
          ratio='949/486'
          alt='The world map in snow on a dark winter sea, with the places been to wrapped in red Christmas paper with gold stripes'
          sizes='(min-width: 640px) 28rem, 90vw'
          className='block overflow-hidden border-2 border-poster-brown'
          imgClassName='block h-auto w-full'
        />
        <p>
          Until the end of January your map can be a snowy one: every country in snow, and the places you’ve been wrapped in Christmas
          paper. Everyone you share it with sees it too.
        </p>
        <p className='text-sm'>
          In February it goes back to how it is now, colours and all. Settings can turn it off sooner, or wrap the places you haven’t been
          instead.
        </p>
        <div className='grid gap-2 sm:grid-cols-2'>
          <Button onClick={tryIt}>Try it</Button>
          <Button quiet onClick={onClose}>
            No thanks
          </Button>
        </div>
      </div>
    </Modal>
  );
}

export default ChristmasInviteDialog;
