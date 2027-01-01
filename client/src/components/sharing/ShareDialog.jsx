import React, { useCallback, useEffect, useRef, useState } from 'react';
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
import ShareMemberRow, { ACCESS_ROW_CLASS, ROW_LINE, ROW_NAME } from './ShareMemberRow';
import ShareInviteRow from './ShareInviteRow';
import ShareGeneralAccess from './ShareGeneralAccess';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import ShareEmbedBox from './ShareEmbedBox';
import MakeOwnerDialog from './MakeOwnerDialog';
import RemoveAccessDialog from './RemoveAccessDialog';
import MapShowsSection from '@/components/shows/MapShowsSection';
import ShareLoading from './ShareLoading';
import SharePass from './SharePass';
import ShareFoldRow from './ShareFoldRow';
import PersonDisc from './PersonDisc';
// Utils
import {
  ROLE_LABELS,
  ROLE_WITH_ARTICLE,
  WHO_MANAGES_WORDS,
  canCancelInviteOf,
  canChangeMemberOf,
  canEditRole,
  canManageRole,
  coOwnerChoices,
  managesSharing,
  shareRoleOptionsFor,
} from '@/utils/sharing/shareRoles';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { trackShare } from '@/utils/analytics/siteActions';
import { inFlight, recall, remember } from '@/utils/data/panelCache';
import { sharingKey } from '@/utils/sharing/sharingCache';
import { keepPhotoShows, keptPhotoShows, showsKey } from '@/utils/shows/showsCache';
import { SHARE_ROW_ICONS, SHARE_ROW_TITLES, keepOpenRow, keptOpenRow, nextOpenRow, rowSummary } from '@/utils/sharing/shareRows';
import { mapShare } from '@/utils/sharing/shareLinks';
import ThroughMapNote from './ThroughMapNote';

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
// Laid out as the design lab's boarding pass since 21 Dec 2026 (the user's pick: "easy use option 2
// anywhere we have the share modal like that"; the user's design of 17 Dec 2026 before it): the name
// said once, in the title strip; the top a ticket (SharePass): who can open it and what that means,
// then your role, the people it's shared with and the places shown as a boarding pass's facts, the
// picture of what's shared (`picture`: `{ codes, pins }`, the places in gold and a map's pins) on its
// stub; then the link with its copy icon and the burgundy "Share", "Make a new link" under it; then
// the parts as slim tickets (ShareFoldRow), each with a line saying what's in it, folding open under
// their row (the user's choice), one at a time (opening one closes the others; the one left open
// kept for the visit): Invite people, People with access (who has it, the share code), Put it on
// your website (a map) and Slideshows (a map's editors).
// `canLeave`: whether the person is on it themselves (a trip's `canLeave`; always on a map they
// don't own). A trip they see only through its map (1 Jan 2027, the browser test run's finding 39:
// "Remove me from this trip" answered "That person doesn't have access") offers no leaving, only a
// line on leaving the map (`throughMap`, its name), where "Remove me from this map" is.
// Since 2 Jan 2027 (the user: "editors and owners should have pretty much the same powers … give
// editors sharing too") a map's editors manage its sharing too, and its trips', within their own
// role: they add viewers and editors (never a co-owner), change and remove them and cancel their
// invites, and set the link; a co-owner's row shows them its role in words and no bin, and a
// co-owner's invite no bin. Like a co-owner, an editor leaves from their own row. A trip's
// `manages` (its reply's `canManageSharing`) says whether the person manages it, as someone on the
// trip alone can be its editor too (managesSharing).
function ShareDialog({ resource, id, name, role, manages = null, travellers = null, picture = null, currentUserId, canLeave = true, throughMap = null, onLeft, onTransferred, onClose }) {
  const { user } = useAuth();
  const isOwner = role === 'OWNER';
  const canManage = managesSharing(resource, role, manages);
  // Co-owners are given, changed and removed by the owner and co-owners alone, never an editor
  const givesCoOwner = canManageRole(role);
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
  // A bin pressed: { member } or { invite }, asked about first (RemoveAccessDialog), with `row`, its
  // place in "People with access" (the owner's row first)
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
  // How many, for the Slideshows row's line: the kept list's, then MapShowsSection's as it changes
  const [showCount, setShowCount] = useState(() => keptPhotoShows(id)?.shows?.length ?? null);
  useEffect(() => {
    if (showsIn) return undefined;
    let alive = true;
    (inFlight(showsKey(id)) || getMapPhotoShows(id))
      .then(
        (reply) => {
          keepPhotoShows(id, reply);
          if (alive) setShowCount(reply?.shows?.length ?? null);
        },
        () => {},
      )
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

  // Where focus goes once a change to someone's access is saved and the list drawn again (2 Jan
  // 2027, the browser test run's finding 37): `{ person }`, back to that person's role dropdown
  // (locked while saving, which dropped the focus to the top of the page); `{ row }`, after someone
  // was removed, the row now in their place (the next person), else the last one, else the list
  const accessListRef = useRef(null);
  const focusAfterRef = useRef(null);
  useEffect(() => {
    const after = focusAfterRef.current;
    const list = accessListRef.current;
    if (!after || busy || removing) return;
    focusAfterRef.current = null;
    if (!list) return;
    const rows = [...list.children];
    const row = after.person ? rows.find((li) => li.getAttribute('data-access-person') === after.person) : rows[Math.min(after.row, rows.length - 1)];
    (row?.querySelector('select:not(:disabled)') || row?.querySelector('button:not(:disabled)') || list).focus();
  }, [busy, removing, sharing]);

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
  if ((canManage && !sharing && !error) || !showsIn)
    return (
      <ShareLoading id={id} name={name} role={role} manages={manages} resource={resource} picture={Boolean(picture)} canLeave={canLeave} throughMap={throughMap} onClose={onClose} />
    );

  // The boarding pass's facts: your role; the people it's shared with (a manager's, who sees them);
  // the places in its picture
  const people = sharing ? (sharing.members?.length || 0) + (sharing.invites?.length || 0) : 0;
  const places = picture?.codes?.length || 0;
  const facts = [
    { key: 'role', label: 'Role', value: ROLE_LABELS[role] || 'Viewer' },
    ...(canManage && sharing ? [{ key: 'people', label: 'People', value: people }] : []),
    ...(places ? [{ key: 'places', label: 'Places', value: places }] : []),
  ];
  // One part, by its row's id (not the map's or trip's `id`)
  const row = (rowId, children, extra = {}) => {
    const Icon = SHARE_ROW_ICONS[rowId];
    return (
      <ShareFoldRow {...rowProps(rowId)} icon={<Icon />} title={SHARE_ROW_TITLES[rowId]} summary={rowSummary(rowId, { resource, role, ...extra })}>
        {children}
      </ShareFoldRow>
    );
  };
  const owner = isOwner ? { name: user?.name, email: user?.email } : sharing?.owner || {};

  return (
    // The name without quote marks round it (9 Dec 2026, the user's wish)
    // The whole dialog scrolls under its title strip, which stays put (21 Dec 2026, the user's wish:
    // "i dont like the section at the bottom having a scroll bar"; from 17 Dec the rows scrolled on
    // their own under the top)
    <Modal title={`Share ${name}`} onClose={onClose} roomy plainTitle>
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

        <SharePass picture={picture} facts={facts}>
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
            <p className='text-sm' data-share-role=''>
              You’re {ROLE_WITH_ARTICLE[role] || 'a viewer'} on this {kind}. {WHO_MANAGES_WORDS[kind]}
            </p>
          )}
        </SharePass>

        {canManage && sharing ? (
          // The link is on the site this page came from (17 Nov 2026, the user's wish: the server's
          // was the domain the site isn't on yet), so it opens wherever the site runs
          // Its name over it with "Make a new link" at the right of that row (21 Dec 2026, the user's wish)
          <div className='grid' data-share-link-part=''>
            <ShareLinkBox
              feature
              title='Share link'
              {...mapShare({ link: sharing.shareCode ? `${window.location.origin}/shared/${sharing.shareCode}` : sharing.shareUrl, kind, name })}
              reset={
                mustVerifyEmail
                  ? null
                  : {
                      label: 'Make a new link',
                      question: 'Make a new link? Anyone using the old one loses access, unless they were added by email.',
                      busy,
                      onConfirm: () => run(() => resetShareLink(resource, id), 'A new link is ready. The old one no longer works.').catch(() => {}),
                    }
              }
            />
          </div>
        ) : null}

        {!canManage && currentUserId && onLeft ? (
          !canLeave ? (
            throughMap ? <ThroughMapNote kind={kind} mapName={throughMap} /> : null
          ) : mustVerifyEmail ? (
            <InlineAlert tone='info'>Leaving it needs a verified email address. The link is in the email we sent you.</InlineAlert>
          ) : (
            <div className='grid justify-start'>
              <Button quiet busy={busy} onClick={leave}>
                Remove me from this {kind}
              </Button>
            </div>
          )
        ) : null}
      </div>

      {hasRows ? (
        <div className='grid gap-3' data-share-rows=''>
          {canManage && sharing ? (
            <>
              {row(
                'invite',
                mustVerifyEmail ? (
                  <p className='text-sm'>Inviting people needs a verified email address.</p>
                ) : (
                  <ShareAddPersonForm
                    roleOptions={shareRoleOptionsFor(resource, role)}
                    coOwner={isMap && givesCoOwner ? coOwnerChoices(travellers || [], sharing) : null}
                    onAdd={(body) =>
                      run(async () => {
                        const result = await addMember(resource, id, body);
                        trackShare({ method: 'invite', contentType: kind });
                        return result;
                      }, `Shared with ${body.email}. They’ve been emailed.`)
                    }
                  />
                ),
              )}

              {row(
                'access',
                <>
                  <ul
                    ref={accessListRef}
                    tabIndex={-1}
                    className='grid divide-y divide-dashed divide-atlas-gold-muted/50 focus:outline-none'
                    aria-label='People with access'
                  >
                    {/* "Owner" sits in the role column, where the members' dropdowns are */}
                    <li className={ACCESS_ROW_CLASS} data-access-owner=''>
                      <PersonDisc person={owner} />
                      <span className='grid min-w-0'>
                        <span className={ROW_NAME}>{isOwner ? 'You' : owner.name || owner.email || 'The owner'}</span>
                        {isOwner ? (
                          owner.email ? <span className={ROW_LINE}>{owner.email}</span> : null
                        ) : owner.name && owner.email ? (
                          <span className={ROW_LINE}>{owner.email}</span>
                        ) : null}
                      </span>
                      <span className='px-3 text-sm text-atlas-muted sm:col-span-2'>Owner</span>
                    </li>
                    {sharing.members.map((member, index) => (
                      <ShareMemberRow
                        key={member.userId}
                        member={member}
                        busy={busy || mustVerifyEmail}
                        isYou={member.userId === currentUserId}
                        locked={member.userId !== currentUserId && !canChangeMemberOf(role, member.role)}
                        // A co-owner's role in words to an editor, who can't change co-owners (2 Jan 2027)
                        roleAsWords={!givesCoOwner && member.role === 'CO_OWNER'}
                        // Said, as adding someone is (2 Jan 2027, the browser test run's finding 37:
                        // a role changed with no word on screen or read out)
                        onChangeRole={(next) => {
                          focusAfterRef.current = { person: member.userId };
                          run(
                            () => updateMember(resource, id, member.userId, next),
                            `${member.name || member.email} is now ${ROLE_WITH_ARTICLE[next] || 'a viewer'}.`,
                          ).catch(() => {});
                        }}
                        onRemove={() => setRemoving({ member, row: index + 1 })}
                        onMakeOwner={canTransfer ? () => setNewOwner(member) : undefined}
                      />
                    ))}
                    {sharing.invites.map((invite, index) => (
                      <ShareInviteRow
                        key={invite.id}
                        invite={invite}
                        busy={busy || mustVerifyEmail}
                        locked={!canCancelInviteOf(role, invite.role)}
                        onCancel={() => setRemoving({ invite, row: sharing.members.length + index + 1 })}
                      />
                    ))}
                  </ul>
                  {sharing.shareCode ? (
                    <p className='text-xs text-atlas-muted'>
                      Share code <span className='font-mono font-semibold'>{sharing.shareCode}</span>
                    </p>
                  ) : null}
                </>,
                { people },
              )}

              {/* A map on a blog or website, framed, with a link back to us (23 Nov 2026) */}
              {isMap
                ? row('embed', <ShareEmbedBox shareCode={sharing.shareCode} name={name} linkOn={sharing.linkAccess === 'ANYONE_WITH_LINK'} />, {
                    linkOn: sharing.linkAccess === 'ANYONE_WITH_LINK',
                  })
                : null}
            </>
          ) : null}

          {/* A map's slideshows of chosen photos, each with its own link (25 Nov 2026): its editors'.
              No "Done" under it (14 Dec 2026, the user's wish): the close stamp, Escape or a press outside */}
          {listsShows ? row('slideshows', <MapShowsSection mapId={id} locked={mustVerifyEmail} onCount={setShowCount} />, { shows: showCount }) : null}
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
            // Said, as adding someone is, and the focus on the next person, not lost (2 Jan 2027, the
            // browser test run's finding 37: the count dropped and the box closed, with no word)
            await run(
              () => (removing.member ? removeMember(resource, id, removing.member.userId) : cancelInvite(resource, id, removing.invite.id)),
              removing.member
                ? `${removing.member.name || removing.member.email} no longer has access to this ${kind}.`
                : `The invite to ${removing.invite.email} is cancelled.`,
            );
            focusAfterRef.current = { row: removing.row };
            setRemoving(null);
          }}
          onClose={() => setRemoving(null)}
        />
      ) : null}
    </Modal>
  );
}

export default ShareDialog;
