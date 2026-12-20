import React from 'react';
import { createPortal } from 'react-dom';
import { FaThumbtack } from 'react-icons/fa';
// Components
import Modal from '@/components/common/Modal';
import LandmarkAbout from './LandmarkAbout';
import LandmarkPhotoPrint from '@/components/map/celebration/LandmarkPhotoPrint';
// Utils
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { formatMomentDate } from '@/utils/moments/momentDates';

/**
 * A landmark of the country ticket's list, opened (15 Dec 2026, the user's wish: "it looks uneven
 * having one landmark with a checkbox and not the other 2 ... we should be able to click on the
 * landmark and open a container that lets us edit it and read about it"): a dialog over the
 * ticket, named by the landmark, with its card as a country's own map has it (LandmarkAbout):
 * its little 3D model, else its photo from Wikimedia Commons with its credit; a few sentences
 * from its own Wikipedia article and its facts (`words='landmark'`: every landmark has its own,
 * with a model or not); the "Been here" tick for an editor (a photo's stamp ticked, not to be taken
 * off); then the map's moments there, every one. In the page's <body>, so it's in the middle of
 * the screen over the ticket; Escape and its close stamp shut it alone, focus back on the card
 * that opened it. `countryName` is the ticket's place.
 */
function LandmarkDialog({ landmark, countryName, moments = [], onClose }) {
  const model = modelForLandmark(landmark);
  return createPortal(
    <Modal title={landmark.name} onClose={onClose} wide>
      <div className='grid' data-landmark-dialog={landmark.id}>
        <LandmarkAbout
          name={landmark.name}
          model={model}
          landmark={landmark}
          countryName={countryName}
          words='landmark'
          pictureProps={{ 'data-landmark-picture': model ? 'model' : 'photo' }}
          picture={
            model ? (
              // By width, its height following, as the country map's model card (20 Dec 2026)
              <img
                src={model.images[320]}
                alt=''
                width={Math.round(320 * model.aspect)}
                height={320}
                decoding='async'
                draggable='false'
                className='h-auto w-full max-w-60 select-none object-contain lg:max-w-80'
                data-landmark-model={model.id}
              />
            ) : (
              <LandmarkPhotoPrint slug={landmark.slug} pop={false} white />
            )
          }
        >
          {moments.length ? (
            <div className='grid gap-2' data-landmark-moments=''>
              <h4 className='font-travel text-sm uppercase tracking-wide text-colour9'>Moments here</h4>
              <ul className='grid gap-1 text-sm leading-snug' aria-label={`Moments at ${landmark.name}`}>
                {moments.map((moment) => {
                  const when = formatMomentDate(moment);
                  return (
                    <li key={moment.id} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-1.5'>
                      <FaThumbtack aria-hidden='true' className='h-3 w-3 translate-y-1 text-poster-red' />
                      <span>
                        <span className='font-semibold'>{moment.title}</span>
                        {when ? `, ${when}` : ''}
                      </span>
                    </li>
                  );
                })}
              </ul>
            </div>
          ) : null}
        </LandmarkAbout>
      </div>
    </Modal>,
    document.body,
  );
}

export default LandmarkDialog;
