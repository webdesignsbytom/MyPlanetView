import React, { useCallback, useEffect, useState } from 'react';
// Icons
import { FiCode, FiImage, FiKey, FiUsers } from 'react-icons/fi';
// Api
import {
  addMember,
  cancelInvite,
  getSharing,
  removeMember,
  resetShareLink,
  transferMap,
  updateMember,
  updateSharing,
} from '@/api/travelApi';
import { getMapPhotoShows } from '@/api/photoShowsApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import AppLink from '@/components/common/AppLink';
import ShareAddPersonForm from './ShareAddPersonForm';
import ShareMemberRow, { ACCESS_ROW_CLASS } from './ShareMemberRow';
import ShareInviteRow from './ShareInviteRow';
import ShareGeneralAccess from './ShareGeneralAccess';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import ShareEmbedBox from './ShareEmbedBox';
import MakeOwnerDialog from './MakeOwnerDialog';
import RemoveAccessDialog from './RemoveAccessDialog';
import MapShowsSection from '@/components/shows/MapShowsSection';
import ShareLoading from './ShareLoading';
import SharePreview from './SharePreview';
import ShareFoldRow from './ShareFoldRow';
// Utils
import {
  MAP_SHARE_ROLE_OPTIONS,
  ROLE_LABELS,
  ROLE_WITH_ARTICLE,
  SHARE_ROLE_OPTIONS,
  canEditRole,
  canManageRole,
  coOwnerChoices,
} from '@/utils/sharing/shareRoles';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { trackShare } from '@/utils/analytics/siteActions';
import { inFlight, recall, remember } from '@/utils/data/panelCache';
import { sharingKey } from '@/utils/sharing/sharingCache';
import { keepPhotoShows, keptPhotoShows, showsKey } from '@/utils/shows/showsCache';
import { SHARE_ROW_TITLES, accessSummary, keepOpenRow, keptOpenRow, nextOpenRow } from '@/utils/sharing/shareRows';
import { mapShare } from '@/utils/sharing/shareLinks';

// Sharing a map or a trip, Google Docs style. The owner, or a map's co-owner (19 Nov 2026),
// adds people by email as viewer or editor (or, on a map, co-owner: one of `travellers`, the
// map's), changes or removes them, cancels invites, and sets general access; only the owner
// changes or removes a co-owner, or makes someone the owner. Anyone else sees their own role
// and can leave. `resource` is 'maps' or 'trips'. Every change here
// (adding, changing or removing people, link access, a new link, leaving) needs a verified
// email address: the server refuses otherwise (403, shown as the error), so until then
// those controls are locked and the dialog says why; the link can still be copied. A map's
// editors also see its slideshows of chosen photos (MapShowsSection; 25 Nov 2026).
// The plan's caps on people (5 editors a map, co-owners by travellers, 20 people a trip) come back as 409s,
// shown as the error. A map's owner can make a member the owner (`onTransferred` gets
// `{ stayed, map }` once it's done; the map lists are forgotten first). A bin (removing a
// member, cancelling an invite) asks first (RemoveAccessDialog). Until what it shows is here
// (the sharing settings, and a map's slideshows for its editors), it's ShareLoading's stamp, never
// the dialog half filled (17 Dec 2026, the user's wish); kept copies show at once, as before.
// Laid out as the user's design (17 Dec 2026): a card with a picture of what's shared (`picture`:
// `{ codes, pins }`, the places in gold and a map's pins; SharePreview) beside its name and who can
// open it, the link with "Copy link" and Share, then rows that each fold open under their row
// (the user's choice), one at a time (opening one closes the others; the one left open kept for
// the visit): Invite people, Manage access (who has it, the share code), Embed on your website (a
// map) and Slideshows (a map's editors).
function ShareDialog({ resource, id, name, role, travellers = null, picture = null, currentUserId, onLeft, onTransferred, onClose }) {
  const { user } = useAuth();
  const isOwner = role === 'OWNER';
  const canManage = canManageRole(role);
  const mustVerifyEmail = user?.emailVerified === false;
  // The settings the map page fetched once the map drew, or this dialog last saw, show at
  // once (17 Nov 2026); a fresh copy replaces them as soon as it arrives
  const cacheKey = sharingKey(resource, id);
  const [sharing, setSharing] = useState(() => (canManage ? recall(cacheKey) : null));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  // The member being made the owner (the confirmation is open)
  const [newOwner, setNewOwner] = useState(null);
  // A bin pressed: { member } or { invite }, asked about first (RemoveAccessDialog)
  const [removing, setRemoving] = useState(null);
  // The one row open (ShareFoldRow), or null
  const [openRow, setOpenRow] = useState(keptOpenRow);
  const toggleRow = (row) => {
    const next = nextOpenRow(openRow, row);
    keepOpenRow(next);
    setOpenRow(next);
  };
  const rowProps = (row) => ({ id: row, open: openRow === row, onToggle: toggleRow });
  const kind = resource === 'trips' ? 'trip' : 'map';
  const canTransfer = isOwner && resource === 'maps' && !mustVerifyEmail && Boolean(onTransferred);
  const isMap = resource === 'maps';

  const transfer = async (stayAsEditor) => {
    const { map } = await transferMap(id, { userId: newOwner.userId, stayAsEditor });
    forgetMapLists();
    setNewOwner(null);
    onTransferred({ stayed: stayAsEditor, map });
  };

  // `quiet`: a refresh behind settings already on screen, whose failure changes nothing
  const load = useCallback(
    async (quiet = false) => {
      try {
        const fresh = await (inFlight(cacheKey) || getSharing(resource, id));
        remember(cacheKey, fresh);
        setSharing(fresh);
      } catch (err) {
        if (!quiet) setError(err.friendlyMessage || 'Sharing settings could not be loaded.');
      }
    },
    [resource, id, cacheKey],
  );

  useEffect(() => {
    if (canManage) load(Boolean(recall(cacheKey)));
  }, [canManage, load, cacheKey]);

  // A map's slideshows (its editors'), kept for MapShowsSection, which then shows them at once:
  // the map page's copy, its fetch on its way, else one of this dialog's. A failure opens the
  // dialog anyway, and the section asks again and says why
  const listsShows = isMap && canEditRole(role);
  const [showsIn, setShowsIn] = useState(() => !listsShows || Boolean(keptPhotoShows(id)));
  useEffect(() => {
    if (showsIn) return undefined;
    let alive = true;
    (inFlight(showsKey(id)) || getMapPhotoShows(id))
      .then((reply) => keepPhotoShows(id, reply), () => {})
      .then(() => {
        if (alive) setShowsIn(true);
      });
    return () => {
      alive = false;
    };
  }, [showsIn, id]);

  const run = async (action, doneMessage) => {
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await action();
      await load();
      if (doneMessage) setNotice(doneMessage);
    } catch (err) {
      setError(err.friendlyMessage || 'That change could not be saved.');
      throw err;
    } finally {
      setBusy(false);
    }
  };

  const leave = async () => {
    setBusy(true);
    setError(null);
    try {
      await removeMember(resource, id, currentUserId);
      onLeft?.();
    } catch (err) {
      setError(err.friendlyMessage || 'That didn’t work.');
      setBusy(false);
    }
  };

  // The settings (or why they couldn't be loaded) and the slideshows, before the dialog shows
  // The rows that fold open: the managers' four (a trip's two), an editor's Slideshows; a viewer's none
  const hasRows = Boolean((canManage && sharing) || listsShows);
  if ((canManage && !sharing && !error) || !showsIn) return <ShareLoading id={id} name={name} role={role} resource={resource} picture={Boolean(picture)} onClose={onClose} />;

  return (
    // The name without quote marks round it (9 Dec 2026, the user's wish)
    // Its picture, name and link stay put while the rows scroll under them (17 Dec 2026, the user's
    // wish: opening Slideshows scrolled them away); on a phone the whole dialog scrolls
    <Modal title={`Share ${name}`} onClose={onClose} roomy plainTitle split={hasRows}>
      <div className='grid gap-4' data-share-top=''>
        <InlineAlert>{error}</InlineAlert>
        {notice ? <InlineAlert tone='good'>{notice}</InlineAlert> : null}
        {canManage && sharing && mustVerifyEmail ? (
          <InlineAlert tone='info'>
            Adding people, changing who has access and making a new link need a verified email address. Lost the
            link? Send a new one from{' '}
            <AppLink to={ACCOUNT_PAGE_URL} label='your account page' description='your account page' className='font-semibold underline' />.
            Until then, you can copy the link below.
          </InlineAlert>
        ) : null}

        <SharePreview name={name} picture={picture}>
          {canManage && sharing ? (
            <ShareGeneralAccess
              value={sharing.linkAccess}
              busy={busy || mustVerifyEmail}
              onChange={(linkAccess) =>
                run(async () => {
                  const result = await updateSharing(resource, id, linkAccess);
                  if (linkAccess === 'ANYONE_WITH_LINK') trackShare({ method: 'link', contentType: kind });
                  return result;
                }).catch(() => {})
              }
            />
          ) : (
            <p className='text-sm text-atlas-muted' data-share-role=''>
              Your role: {ROLE_LABELS[role] || 'Viewer'}
            </p>
          )}
        </SharePreview>

        {canManage && sharing ? (
          // The link is on the site this page came from (17 Nov 2026, the user's wish: the server's
          // was the domain the site isn't on yet), so it opens wherever the site runs
          <ShareLinkBox
            feature
            {...mapShare({ link: sharing.shareCode ? `${window.location.origin}/shared/${sharing.shareCode}` : sharing.shareUrl, kind, name })}
            reset={
              mustVerifyEmail
                ? null
                : {
                    label: 'Reset link',
                    question: 'Make a new link? Anyone using the old one loses access, unless they were added by email.',
                    busy,
                    onConfirm: () => run(() => resetShareLink(resource, id), 'A new link is ready. The old one no longer works.').catch(() => {}),
                  }
            }
          />
        ) : null}

        {!canManage ? (
          <div className='grid gap-3 text-sm'>
            <p>
              You’re {ROLE_WITH_ARTICLE[role] || 'a viewer'} on this {kind}. Only its owner{isMap ? ' and co-owners' : ''} can
              change who has access.
            </p>
            {currentUserId && onLeft && mustVerifyEmail ? (
              <InlineAlert tone='info'>Leaving it needs a verified email address. The link is in the email we sent you.</InlineAlert>
            ) : currentUserId && onLeft ? (
              <Button quiet busy={busy} onClick={leave}>
                Remove me from this {kind}
              </Button>
            ) : null}
          </div>
        ) : null}
      </div>

      {hasRows ? (
        // Scrolls on its own beyond a phone (Modal `split`); a little wider than its rows, so their
        // focus rings aren't cut off
        // (beyond a phone only: on one, squeezed into the dialog's foot, they ran over its padding
        // instead of the dialog scrolling)
        <div className='-mx-2 grid content-start px-2 [overflow-anchor:none] nophone:min-h-0 nophone:overflow-y-auto nophone:overscroll-contain' data-share-scroll=''>
          <div className='grid border-t border-atlas-gold-muted/60' data-share-rows=''>
            {canManage && sharing ? (
              <>
                <ShareFoldRow {...rowProps('invite')} icon={<FiUsers />} title={SHARE_ROW_TITLES.invite}>
                  {mustVerifyEmail ? (
                    <p className='text-sm'>Inviting people needs a verified email address.</p>
                  ) : (
                    <ShareAddPersonForm
                      roleOptions={isMap ? MAP_SHARE_ROLE_OPTIONS : SHARE_ROLE_OPTIONS}
                      coOwner={isMap ? coOwnerChoices(travellers || [], sharing) : null}
                      onAdd={(body) =>
                        run(async () => {
                          const result = await addMember(resource, id, body);
                          trackShare({ method: 'invite', contentType: kind });
                          return result;
                        }, `Shared with ${body.email}. They’ve been emailed.`)
                      }
                    />
                  )}
                </ShareFoldRow>

                <ShareFoldRow
                  {...rowProps('access')}
                  icon={<FiKey />}
                  title={SHARE_ROW_TITLES.access}
                  summary={accessSummary(role, sharing.linkAccess)}
                >
                  <section className='grid gap-2' aria-labelledby='people-with-access'>
                    <h4 id='people-with-access' className='text-sm uppercase tracking-wide text-atlas-title'>
                      People with access
                    </h4>
                    <ul className='grid divide-y divide-dashed divide-poster-brown/40'>
                      {/* "Owner" sits in the role column, where the members' dropdowns are */}
                      <li className={ACCESS_ROW_CLASS}>
                        <span className='grid min-w-0'>
                          <span className='truncate font-medium'>{isOwner ? 'You' : sharing.owner?.name || sharing.owner?.email || 'The owner'}</span>
                          {!isOwner && sharing.owner?.name ? <span className='truncate text-xs opacity-80'>{sharing.owner.email}</span> : null}
                        </span>
                        <span className='px-3.5 opacity-80'>Owner</span>
                      </li>
                      {sharing.members.map((member) => (
                        <ShareMemberRow
                          key={member.userId}
                          member={member}
                          busy={busy || mustVerifyEmail}
                          isYou={member.userId === currentUserId}
                          locked={!isOwner && member.role === 'CO_OWNER' && member.userId !== currentUserId}
                          onChangeRole={(next) => run(() => updateMember(resource, id, member.userId, next)).catch(() => {})}
                          onRemove={() => setRemoving({ member })}
                          onMakeOwner={canTransfer ? () => setNewOwner(member) : undefined}
                        />
                      ))}
                      {sharing.invites.map((invite) => (
                        <ShareInviteRow
                          key={invite.id}
                          invite={invite}
                          busy={busy || mustVerifyEmail}
                          onCancel={() => setRemoving({ invite })}
                        />
                      ))}
                    </ul>
                  </section>
                  {sharing.shareCode ? (
                    <p className='text-xs opacity-80'>
                      Share code <span className='font-mono font-semibold'>{sharing.shareCode}</span>
                    </p>
                  ) : null}
                </ShareFoldRow>

                {/* A map on a blog or website, framed, with a link back to us (23 Nov 2026) */}
                {isMap ? (
                  <ShareFoldRow {...rowProps('embed')} icon={<FiCode />} title={SHARE_ROW_TITLES.embed}>
                    <ShareEmbedBox shareCode={sharing.shareCode} name={name} linkOn={sharing.linkAccess === 'ANYONE_WITH_LINK'} />
                  </ShareFoldRow>
                ) : null}
              </>
            ) : null}

            {/* A map's slideshows of chosen photos, each with its own link (25 Nov 2026): its editors'.
                No "Done" under it (14 Dec 2026, the user's wish): the close stamp, Escape or a press outside */}
            {listsShows ? (
              <ShareFoldRow {...rowProps('slideshows')} icon={<FiImage />} title={SHARE_ROW_TITLES.slideshows}>
                <MapShowsSection mapId={id} locked={mustVerifyEmail} />
              </ShareFoldRow>
            ) : null}
          </div>
        </div>
      ) : null}

      {newOwner ? (
        <MakeOwnerDialog member={newOwner} mapName={name} onConfirm={transfer} onClose={() => setNewOwner(null)} />
      ) : null}
      {removing ? (
        <RemoveAccessDialog
          member={removing.member}
          invite={removing.invite}
          kind={kind}
          name={name}
          leaving={removing.member?.userId === currentUserId}
          onConfirm={async () => {
            if (removing.member?.userId === currentUserId) {
              await removeMember(resource, id, currentUserId);
              onLeft?.();
              return;
            }
            await run(() =>
              removing.member ? removeMember(resource, id, removing.member.userId) : cancelInvite(resource, id, removing.invite.id),
            );
            setRemoving(null);
          }}
          onClose={() => setRemoving(null)}
        />
      ) : null}
    </Modal>
  );
}

export default ShareDialog;
