import React, { useState } from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ADMIN_ROW, ADMIN_RULE, ADMIN_SMALL, ADMIN_TAG, ADMIN_TAG_TONES, ADMIN_TAGS } from '@/utils/layout/adminStyles';

const LEVEL_BADGES = {
  DEBUG: ADMIN_TAG_TONES.muted,
  INFO: ADMIN_TAG_TONES.info,
  WARNING: ADMIN_TAG_TONES.warn,
  ERROR: ADMIN_TAG_TONES.bad,
  CRITICAL: 'solid-danger',
};

const STATUS_BADGES = {
  OPEN: ADMIN_TAG_TONES.warn,
  ACKNOWLEDGED: ADMIN_TAG_TONES.info,
  RESOLVED: ADMIN_TAG_TONES.good,
  IGNORED: ADMIN_TAG_TONES.muted,
};

// Where it happened and the answer's code: plain
const PLAIN_TAG = 'bg-atlas-field text-atlas-cream';

const personLabel = (person, fallbackId) => {
  if (person) return `${person.name || '—'} <${person.email}>`;
  return fallbackId ? `${fallbackId} (deleted)` : '—';
};

function DetailRow({ label, children }) {
  return (
    <div className='grid gap-x-2 sm:grid-cols-[9rem_1fr]'>
      <dt className='font-semibold text-atlas-gold-muted'>{label}</dt>
      <dd className='break-all'>{children ?? '—'}</dd>
    </div>
  );
}

// One event in the audit log: its level, status, domain and code as small tags that wrap, when,
// its action and message, then its status, its details and a plain Delete (17 Dec 2026, the
// user's report from a phone: the tags ran into each other, the time hid under a fancy close
// stamp, "dont need the fancy site close x in the admin pages")
function EventAdminItem({ event, statusOptions, busy, onStatusChange, onDelete }) {
  const [isOpen, setIsOpen] = useState(false);

  const detailsId = `event-details-${event.id}`;
  const statusId = `event-status-${event.id}`;
  const createdAt = event.createdAt ? new Date(event.createdAt).toLocaleString() : '';
  const hasMetadata = event.metadata != null;

  return (
    <article className={ADMIN_ROW} aria-labelledby={`event-heading-${event.id}`} aria-busy={busy ? 'true' : 'false'}>
      {/* Summary */}
      <div className='grid min-w-0 gap-1'>
        <p className={ADMIN_TAGS}>
          <span className={`${ADMIN_TAG} ${LEVEL_BADGES[event.level] || LEVEL_BADGES.INFO}`}>{event.level}</span>
          <span className={`${ADMIN_TAG} ${STATUS_BADGES[event.status] || STATUS_BADGES.OPEN}`}>{event.status}</span>
          <span className={`${ADMIN_TAG} ${PLAIN_TAG}`}>{event.domain}</span>
          {event.statusCode != null && <span className={`${ADMIN_TAG} ${PLAIN_TAG}`}>{event.statusCode}</span>}
        </p>
        <time className='text-xs text-atlas-muted' dateTime={event.createdAt}>
          {createdAt}
        </time>
        <h3 id={`event-heading-${event.id}`} className='break-words font-semibold text-atlas-title'>
          {event.action}
        </h3>
        <p className={`break-words ${isOpen ? '' : 'line-clamp-2'}`}>{event.message}</p>
      </div>

      {/* Triage, details and delete: the status on its own line on a phone, the two buttons
          under it; in one row from sm */}
      <div
        className={`grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-2 sm:grid-cols-[auto_minmax(0,14rem)_minmax(0,1fr)] ${ADMIN_RULE}`}
      >
        <label htmlFor={statusId} className='text-sm font-medium'>
          Status
        </label>
        <PlainOptionSelect
          id={statusId}
          name='status'
          value={event.status}
          onChange={(e) => onStatusChange(event, e.target.value)}
          options={statusOptions}
          disabled={busy}
        />
        <div className='col-span-2 grid grid-cols-2 gap-2 sm:col-span-1 sm:grid-cols-[repeat(2,max-content)] sm:justify-self-end'>
          <button
            type='button'
            onClick={() => setIsOpen((open) => !open)}
            aria-expanded={isOpen ? 'true' : 'false'}
            aria-controls={detailsId}
            className={`btn-paper ${ADMIN_SMALL}`}
          >
            {isOpen ? 'Hide details' : 'Show details'}
          </button>
          <button type='button' onClick={() => onDelete(event)} disabled={busy} className={`btn-danger ${ADMIN_SMALL}`} aria-label={`Delete event ${event.action}`}>
            Delete
          </button>
        </div>
      </div>

      {/* Details */}
      {isOpen && (
        <dl id={detailsId} className={`grid gap-y-1 text-sm ${ADMIN_RULE}`}>
          <DetailRow label='Message'>{event.message}</DetailRow>
          <DetailRow label='Action'>{event.action}</DetailRow>
          <DetailRow label='Status code'>{event.statusCode}</DetailRow>
          <DetailRow label='Request'>
            {event.method || event.path ? `${event.method || ''} ${event.path || ''}`.trim() : null}
          </DetailRow>
          <DetailRow label='Request ID'>{event.requestId}</DetailRow>
          <DetailRow label='Actor'>{personLabel(event.actor, event.actorId)}</DetailRow>
          <DetailRow label='Target'>{personLabel(event.target, event.targetId)}</DetailRow>
          <DetailRow label='Event ID'>{event.id}</DetailRow>
          {hasMetadata && (
            <DetailRow label='Metadata'>
              <pre className='whitespace-pre-wrap break-all rounded bg-atlas-deep p-2 text-xs'>{JSON.stringify(event.metadata, null, 2)}</pre>
            </DetailRow>
          )}
          {event.stack && (
            <DetailRow label='Stack'>
              <pre className='max-h-72 overflow-x-auto whitespace-pre rounded bg-atlas-deep p-2 text-xs'>{event.stack}</pre>
            </DetailRow>
          )}
        </dl>
      )}
    </article>
  );
}

export default EventAdminItem;
