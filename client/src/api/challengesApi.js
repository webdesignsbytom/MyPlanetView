// Friends challenges (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23): the challenges
// you're in, one's leaderboard, starting, joining by a link, the map that counts, the proofs you
// add, "seen", finishing an all-time one, leaving, and the starter's changes. Each function
// returns the payload (`res.data.data`); errors keep the client's `friendlyMessage`.
import client from './client';
import { CHALLENGES_API } from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});
const enc = encodeURIComponent;

/** -> `{ challenges: [{ id, title, measure, startsOn, endsOn, allTime, target, aim, status, settled, memberCount, myCount, myRank, reachedTarget, counting, youStartedIt, news, medal, resultSeen }], perUserLimit }` */
export const getMyChallenges = () => data(client.get(CHALLENGES_API));
/** `{ title, measure, startsOn?, endsOn?, allTime?, target?, photosOnly?, oneShotList?, resultName?, items?, mapId }` -> 201 `{ challenge }` (its page's shape) */
export const createChallenge = (body) => data(client.post(CHALLENGES_API, body));
/** -> `{ challenge: { ...fields, joinCode, youStartedIt, myMap, members: [{ name, count, provedCount, rank, medal, reachedTarget, counting, isYou, startedIt, gain }], memberLimit, news, items, proofs, unproved, result } }` */
export const getChallenge = (challengeId) => data(client.get(`${CHALLENGES_API}/${enc(challengeId)}`));
/** The starter: `{ title?, startsOn?, endsOn?, target?, photosOnly?, resultName?, items? }` -> `{ challenge }` */
export const updateChallenge = (challengeId, body) => data(client.patch(`${CHALLENGES_API}/${enc(challengeId)}`, body));
/** The starter -> `{ message }` */
export const deleteChallenge = (challengeId) => data(client.delete(`${CHALLENGES_API}/${enc(challengeId)}`));
/** The starter: a new join link -> `{ challenge }` */
export const resetChallengeLink = (challengeId) => data(client.post(`${CHALLENGES_API}/${enc(challengeId)}/reset-link`));
/** Which of your maps counts -> `{ challenge }` */
export const setMyChallengeMap = (challengeId, mapId) => data(client.patch(`${CHALLENGES_API}/${enc(challengeId)}/me`, { mapId }));
/** Leave (not the starter) -> `{ message }` */
export const leaveChallenge = (challengeId) => data(client.delete(`${CHALLENGES_API}/${enc(challengeId)}/me`));
/** Anyone with the link: `{ challenge: { ...fields, startedBy, memberCount, full, youAreIn } }` */
export const previewChallenge = (code) => data(client.get(`${CHALLENGES_API}/join/${enc(code)}`));
/** Signed in: join counting `mapId` -> `{ challenge }` */
export const joinChallenge = (code, mapId) => data(client.post(`${CHALLENGES_API}/join/${enc(code)}`, { mapId }));
/** A photo from your counting map as proof: `{ photoId, itemId? | amount?, note? }` -> 201 `{ challenge }` */
export const addChallengeProof = (challengeId, body) => data(client.post(`${CHALLENGES_API}/${enc(challengeId)}/proofs`, body));
/** Your own proof, or the starter takes off one that's wrong -> `{ challenge }` */
export const deleteChallengeProof = (challengeId, proofId) => data(client.delete(`${CHALLENGES_API}/${enc(challengeId)}/proofs/${enc(proofId)}`));
/** You've seen the board as it stands (and the result, once settled): "since you last looked" starts again -> 204 */
export const markChallengeSeen = (challengeId) => client.post(`${CHALLENGES_API}/${enc(challengeId)}/seen`).then(() => null);
/** The starter ends an all-time challenge, fixing its results -> `{ challenge }` */
export const finishChallenge = (challengeId) => data(client.post(`${CHALLENGES_API}/${enc(challengeId)}/finish`));
