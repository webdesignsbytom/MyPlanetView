import React from 'react';

/** A picture's author and licence, each linked: what its licence asks to be shown with it. */
export default function HomeCreditLinks({ credit }) {
  return (
    <>
      <a href={credit.source}>{credit.author}</a>, <a href={credit.licenceUrl}>{credit.licence}</a>
    </>
  );
}
