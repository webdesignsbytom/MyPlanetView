import React from 'react';
// Utils
import { COLUMN_RULE, DASHED_STACK } from './settingsLook';

// Whether a column has anything to show (its parts may each be null: one for the owner only),
// looking inside a fragment of them
const hasContent = (children) =>
  React.Children.toArray(children).some((child) => (child?.type === React.Fragment ? hasContent(child.props.children) : true));

/**
 * A Settings part's two columns (18 Dec 2026, the user's design), a dashed line down between
 * them, each its things one under another with dashed lines between; one under the other, a
 * dashed line across between them, below large screens. A column with nothing in it isn't
 * drawn, so the other has the whole width.
 */
function SettingsColumns({ left, right = null }) {
  const leftShown = hasContent(left);
  const rightShown = hasContent(right);
  if (!leftShown && !rightShown) return null;
  if (!leftShown || !rightShown) {
    return <div className={DASHED_STACK}>{leftShown ? left : right}</div>;
  }
  return (
    <div className='grid gap-5 lg:grid-cols-2 lg:gap-6' data-settings-columns=''>
      <div className={DASHED_STACK} data-settings-column='left'>
        {left}
      </div>
      <div className={`${DASHED_STACK} ${COLUMN_RULE}`} data-settings-column='right'>
        {right}
      </div>
    </div>
  );
}

export default SettingsColumns;
