import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FiArrowRight } from 'react-icons/fi';

/**
 * A link drawn as the site's main button with an arrow after its words (19 Dec 2026, the user's
 * wishes: About's banner to the plans, after their "Start your map today" example, and "a proper
 * button" to open Vs mode): the atlas look's burgundy pill (btn-atlas, the same in light and dark
 * mode), a little smaller than a form's. Its name is its words; the arrow is decoration.
 */
function ButtonLink({ to, children, className = '', ...rest }) {
  return (
    <Link to={to} className={`btn-atlas grid-flow-col gap-2 [--btn-size:1rem] ${className}`} {...rest}>
      <span>{children}</span>
      <FiArrowRight aria-hidden='true' />
    </Link>
  );
}

export default ButtonLink;
