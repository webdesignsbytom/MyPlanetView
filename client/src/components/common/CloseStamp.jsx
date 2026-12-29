import React from 'react';
// Icons
import { IoClose } from 'react-icons/io5';
// Utils
import { STAMP_INK, STAMP_SHAPE } from '@/utils/layout/stampLook';

// The close button on travel paperwork (map panels, dialogs, the cookie banner): a small
// round rubber stamp in a double red ring, like the MENU stamp. It straightens when
// hovered. `label` is its accessible name, `hint` an optional longer tooltip; `small`
// for the cookie banner; `smallUntilLg` small on phones and tablets and the usual size
// from lg (the country ticket's header, where it shares the kicker's row); `smallSideways`
// small only on a phone on its side (the slideshow's, whose bars are half height there: 29 Dec
// 2026, the user's wish, for more room for the photos). The admin
// lists use it to delete a row (`disabled` while that row can't be changed).
const SIZES = {
  usual: 'h-10 w-10 border-4 text-xl',
  small: 'h-7 w-7 border-[3px] text-sm',
  smallUntilLg: 'h-7 w-7 border-[3px] text-sm lg:h-10 lg:w-10 lg:border-4 lg:text-xl',
  smallSideways: 'h-10 w-10 border-4 text-xl sideways:h-7 sideways:w-7 sideways:border-[3px] sideways:text-sm',
};

function CloseStamp({ label, hint, onClick, small = false, smallUntilLg = false, smallSideways = false, disabled = false }) {
  const size = small ? SIZES.small : smallUntilLg ? SIZES.smallUntilLg : smallSideways ? SIZES.smallSideways : SIZES.usual;
  return (
    <button
      type='button'
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      title={hint || label}
      className={`grid -rotate-12 place-items-center ${STAMP_SHAPE} ${STAMP_INK} hover:rotate-0 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:-rotate-12 disabled:active:scale-100 ${size}`}
    >
      <IoClose aria-hidden='true' />
    </button>
  );
}

export default CloseStamp;
