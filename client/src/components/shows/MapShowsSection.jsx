import React, { Suspense, useEffect, useId, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaExternalLinkAlt, FaFilm, FaPlay } from 'react-icons/fa';
import { FiEdit2, FiRefreshCw, FiTrash2 } from 'react-icons/fi';
import { IoShareSocial } from 'react-icons/io5';
// Api
import { deletePhotoShow, getMapPhotoShows, resetPhotoShowLink, updatePhotoShow } from '@/api/photoShowsApi';
// Components
import Button from '@/components/common/Button';
import CopyFieldButton from '@/components/common/CopyFieldButton';
import InlineAlert from '@/components/common/InlineAlert';
import ShareLinkButton from '@/components/common/ShareLinkButton';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import MapIconButton from '@/components/map/MapIconButton';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import { Slideshow } from '@/components/map/lazyMapPanels';
// Utils
import { SHOW_TITLE_MAX, photoCountWords, showLink, showsSavedWords } from '@/utils/shows/showRules';
import { showShare } from '@/utils/sharing/shareLinks';
import { trackShare } from '@/utils/analytics/siteActions';
import { formatDay } from '@/utils/functions/dates';
import { inFlight, prefetch } from '@/utils/data/panelCache';
import { keepPhotoShows, keptPhotoShows, showsKey } from '@/utils/shows/showsCache';

const COPIED_MS = 2500;

/**
 * One show (21 Dec 2026, the user's pick from the design lab's boarding pass: a card with a film
 * stamp): its title and size, Play, then its link with the copy icon inside its field and small
 * round buttons, Share, Open it, Rename, New link and Delete (each of the last two asked first).
 */
function ShowRow({ show, locked, onChanged, onDeleted }) {
  const uid = useId();
  const [renaming, setRenaming] = useState(false);
  const [title, setTitle] = useState(show.title);
  const [asking, setAsking] = useState(null); // 'reset' | 'delete'
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [note, setNote] = useState('');
  const [playing, setPlaying] = useState(false);
  const [copied, setCopied] = useState(false);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const share = showShare({ link: showLink(window.location.origin, show.code), title: show.title });

  const run = async (work, done) => {
    setBusy(true);
    setError('');
    setNote('');
    try {
      await work();
      done?.();
    } catch (err) {
      setError(err?.friendlyMessage || 'That didn’t work. Please try again.');
    } finally {
      setBusy(false);
    }
  };
  const rename = (e) => {
    e.preventDefault();
    run(async () => onChanged((await updatePhotoShow(show.id, { title })).show), () => setRenaming(false));
  };
  const relink = () =>
    run(
      async () => onChanged((await resetPhotoShowLink(show.id)).show),
      () => {
        setAsking(null);
        setNote('A new link is ready. The old one no longer works.');
      },
    );
  const remove = () => run(async () => {
    await deletePhotoShow(show.id);
    onDeleted(show.id);
  });
  const copy = async () => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(share.link);
      setCopied(true);
      setNote(share.copiedNote);
      trackShare({ method: 'copy', contentType: share.contentType });
      timer.current = setTimeout(() => setCopied(false), COPIED_MS);
    } catch {
      setCopied(false);
      setNote('It couldn’t be copied here: select the link and copy it yourself.');
    }
  };

  return (
    <li className='grid gap-3 rounded-xl border border-atlas-gold-muted/60 bg-atlas-deep/50 p-3' data-photo-show={show.id}>
      <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
        <span aria-hidden='true' className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold'>
          <FaFilm />
        </span>
        <p className='grid min-w-0'>
          <span className='truncate font-semibold'>{show.title}</span>
          <span className='text-xs text-atlas-muted'>
            {photoCountWords(show.photoCount)} · made {formatDay(show.createdAt)}
          </span>
        </p>
        {/* As whoever has the link watches it: its photos in its order, at its speed */}
        <Button small onClick={() => setPlaying(true)} ariaLabel={`Play ${show.title}`}>
          <FaPlay aria-hidden='true' className='self-center text-xs' />
          <span>Play</span>
        </Button>
      </div>
      <div className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center'>
        <span className='relative grid'>
          <TextInput readOnly value={share.link} aria-label={share.label} onFocus={(e) => e.target.select()} className='truncate pr-12! text-sm' />
          <CopyFieldButton copied={copied} onCopy={copy} label={`Copy the link to ${show.title}`} title='Copy link' />
        </span>
        {renaming || asking ? null : (
          <span className='grid grid-flow-col justify-start gap-1.5' data-show-actions=''>
            <ShareLinkButton round icon={<IoShareSocial aria-hidden='true' />} link={share.link} message={share.message} subject={share.subject} contentType={share.contentType} name={show.title} />
            <MapIconButton quiet small href={share.link} label={`Open ${show.title} (opens in a new tab)`}>
              <FaExternalLinkAlt aria-hidden='true' className='text-xs' />
            </MapIconButton>
            <MapIconButton quiet small disabled={locked} label={`Rename ${show.title}`} onClick={() => setRenaming(true)}>
              <FiEdit2 aria-hidden='true' />
            </MapIconButton>
            <MapIconButton quiet small disabled={locked} label={`New link for ${show.title}`} onClick={() => setAsking('reset')}>
              <FiRefreshCw aria-hidden='true' />
            </MapIconButton>
            <MapIconButton danger small disabled={locked} label={`Delete ${show.title}`} onClick={() => setAsking('delete')}>
              <FiTrash2 aria-hidden='true' />
            </MapIconButton>
          </span>
        )}
      </div>
      {renaming ? (
        <form onSubmit={rename} className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto_auto] sm:items-end' noValidate>
          <FormField id={`${uid}-title`} label='New title' align='start'>
            <TextInput value={title} onChange={(e) => setTitle(e.target.value)} maxLength={SHOW_TITLE_MAX} />
          </FormField>
          <Button type='submit' busy={busy} disabled={!title.trim()}>
            Save
          </Button>
          <Button
            quiet
            onClick={() => {
              setRenaming(false);
              setTitle(show.title);
            }}
          >
            Cancel
          </Button>
        </form>
      ) : asking ? (
        <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm tone-warn' role='group' aria-label={asking === 'reset' ? 'Make a new link?' : 'Delete this slideshow?'}>
          <p>
            {asking === 'reset'
              ? 'Make a new link? Anyone using the old one won’t be able to watch it any more.'
              : `Delete “${show.title}”? Its link stops working. Your photos stay on the map.`}
          </p>
          <div className='grid grid-row gap-2'>
            <Button danger busy={busy} onClick={asking === 'reset' ? relink : remove}>
              {asking === 'reset' ? 'Make a new link' : 'Delete it'}
            </Button>
            <Button quiet onClick={() => setAsking(null)}>
              Keep it as it is
            </Button>
          </div>
        </div>
      ) : null}
      <InlineAlert>{error}</InlineAlert>
      {note ? (
        <p role='status' className='text-sm'>
          {note}
        </p>
      ) : null}
      {/* Over the whole page, the dialog it's listed in too */}
      {playing
        ? createPortal(
            <Suspense fallback={null}>
              <Slideshow
                source={{ showCode: show.code }}
                title={show.title}
                intro={show.title}
                photoCount={show.photoCount}
                startSpeed={show.seconds}
                onClose={() => setPlaying(false)}
              />
            </Suspense>,
            document.body,
          )
        : null}
    </li>
  );
}

/**
 * A map's saved slideshows of chosen photos, each with its own link (25 Nov 2026; saved, 2, 25
 * or 100 by the map's plan, since 27 Nov 2026, the user's wish; docs/API.md "Photo slideshows"),
 * for its editors, in the photo album's "Saved slideshows" (SavedShowsDialog) and the map's
 * share dialog: how many are saved of what the map keeps, then each one's Play (the slideshow
 * over the page, as its link plays it), its link to copy, share or open, and Rename, New link
 * (the old one stops working) and Delete. They're made from the photo album, a country's ticket
 * or a trip's photos ("Make a slideshow"). `locked`: an unverified email address, so the changes
 * wait (the server refuses them). Its heading is whoever shows it: the share dialog's Slideshows
 * row, which folds it away (17 Dec 2026, the user's wishes), or the "Saved slideshows" dialog.
 * `onCount(n)` hears how many there are whenever that changes (the share dialog's row says it).
 */
function MapShowsSection({ mapId, locked = false, onCount }) {
  // The map page's copy, fetched behind its loading screen, or the one last seen here, shows at
  // once (14 Dec 2026, the user's wish: no spinner; utils/shows/showsCache.js)
  const [list, setList] = useState(() => keptPhotoShows(mapId));
  const [error, setError] = useState('');

  useEffect(() => {
    let alive = true;
    const key = showsKey(mapId);
    if (keptPhotoShows(mapId)) {
      // Asked again, quietly, only once it's no longer fresh (a change made here keeps it current)
      prefetch(key, () => getMapPhotoShows(mapId)).then(() => {
        const now = keptPhotoShows(mapId);
        if (alive && now) setList(now);
      });
    } else {
      // The map page's fetch on its way, else one of its own
      (inFlight(key) || getMapPhotoShows(mapId)).then(
        (reply) => {
          keepPhotoShows(mapId, reply);
          if (alive) setList(reply);
        },
        (err) => {
          if (alive) setError(err?.friendlyMessage || 'The slideshows couldn’t be loaded.');
        },
      );
    }
    return () => {
      alive = false;
    };
  }, [mapId]);

  const shows = list ? list.shows || [] : null;
  const limit = list && Number.isInteger(list.limit) ? list.limit : null;
  const count = shows ? shows.length : null;
  useEffect(() => {
    if (count !== null) onCount?.(count);
  }, [count, onCount]);
  // Each change kept for the visit too, so the dialog opened again shows it
  const change = (edit) =>
    setList((was) => {
      const next = { ...was, shows: edit(was.shows || []) };
      keepPhotoShows(mapId, next);
      return next;
    });
  const changed = (show) => change((all) => all.map((s) => (s.id === show.id ? show : s)));
  const deleted = (id) => change((all) => all.filter((s) => s.id !== id));

  return (
    <section className='grid gap-3' aria-label='Saved slideshows' data-map-shows>
      {shows && limit !== null ? (
        <p className='text-sm' data-shows-count=''>
          {showsSavedWords(shows.length, limit)}
        </p>
      ) : null}
      {error ? (
        <InlineAlert>{error}</InlineAlert>
      ) : !shows ? (
        <PanelEmptyState busy shape='card' icon={<FaFilm />} title='Loading the slideshows…' />
      ) : shows.length ? (
        <ul className='grid gap-4'>
          {shows.map((show) => (
            <ShowRow key={show.id} show={show} locked={locked} onChanged={changed} onDeleted={deleted} />
          ))}
        </ul>
      ) : (
        <p className='text-sm'>
          No slideshows saved yet. To make one of some of your photos, choose “Make a slideshow” in the photo album, a country’s photos or a
          trip’s.
        </p>
      )}
    </section>
  );
}

export default MapShowsSection;
