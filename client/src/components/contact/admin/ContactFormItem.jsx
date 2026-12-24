import React, { useEffect, useState } from 'react';
// Utils
import { getSignedViewUrl } from '@/utils/media/getSignedViewUrl';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import { ADMIN_ROW, ADMIN_RULE, ADMIN_SMALL } from '@/utils/layout/adminStyles';
import NewTabHint from '@/components/common/NewTabHint';

// The admin pages' gold labels
const LABEL = 'text-atlas-gold-muted';

// One contact form submission in the admin list (name, email, message, screenshot), then a plain
// Delete (17 Dec 2026, the user's wish: "dont need the fancy site close x in the admin pages")
function ContactFormItem({ form, handleDelete }) {
  const submittedAt = form.createdAt
    ? new Date(form.createdAt).toLocaleString()
    : '';
  const name = form.name || 'Unnamed';

  const [imageUrl, setImageUrl] = useState(null);
  const [imageError, setImageError] = useState(false);

  useEffect(() => {
    if (!form.imageKey) return;

    let cancelled = false;
    setImageError(false);

    getSignedViewUrl({ key: form.imageKey }).then(({ url }) => {
      if (cancelled) return;
      if (url) {
        setImageUrl(url);
      } else {
        setImageError(true);
      }
    });

    return () => {
      cancelled = true;
    };
  }, [form.imageKey]);

  return (
    <article
      className={ADMIN_ROW}
      aria-label={`Contact form submission from ${name}`}
    >
      {/* Content */}
      <section aria-labelledby={`contact-heading-${form.id}`} className='grid min-w-0 gap-y-2'>
        <h2 id={`contact-heading-${form.id}`} className='sr-only'>
          Contact form submission details
        </h2>

        <p>
          <strong className={LABEL}>Name:</strong> {name}
        </p>

        <p>
          <strong className={LABEL}>Email:</strong>{' '}
          {form.email ? (
            <AppAnchor
              href={`mailto:${form.email}`}
              titleAttr={`Email ${name}`}
              ariaLabel={`Email ${name}`}
            >
              {form.email}
            </AppAnchor>
          ) : (
            '—'
          )}
        </p>

        <p className='whitespace-pre-line'>
          <strong className={LABEL}>Message:</strong> {form.message}
        </p>

        {form.imageKey && (
          <div className='grid gap-y-2'>
            <strong className={LABEL}>Screenshot:</strong>
            {imageUrl ? (
              <AppAnchor href={imageUrl} target='_blank'>
                <img
                  src={imageUrl}
                  alt={`Screenshot sent by ${name}`}
                  loading='lazy'
                  className='max-h-48 rounded border border-atlas-gold-muted/60'
                />
                <NewTabHint />
              </AppAnchor>
            ) : imageError ? (
              <span className='text-sm text-status-critical'>
                Unable to load the screenshot.
              </span>
            ) : (
              <span className='text-sm text-atlas-muted'>Loading screenshot…</span>
            )}
          </div>
        )}

        {submittedAt && (
          <p className='text-sm'>
            <strong className={LABEL}>Submitted:</strong> {submittedAt}
          </p>
        )}
      </section>

      {/* Delete */}
      <div className={`grid justify-items-end ${ADMIN_RULE}`}>
        <button
          type='button'
          onClick={() => handleDelete(form.id)}
          className={`btn-danger ${ADMIN_SMALL}`}
          aria-label={`Delete the contact form from ${name}`}
        >
          Delete
        </button>
      </div>
    </article>
  );
}

export default ContactFormItem;
