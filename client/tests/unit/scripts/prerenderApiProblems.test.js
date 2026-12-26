// @vitest-environment node
// The pre-render's note when a page's call to the API goes wrong (26 Dec 2026, the user's wish:
// name the failed call and its error)
import { describe, expect, it } from 'vitest';
import { apiCallName, apiFailureProblem, apiProblemsNote, apiStatusProblem } from '../../../scripts/lib/prerenderApiProblems.mjs';

const API = 'https://api.example.com';

describe('the pre-render’s API problems', () => {
  it('names a call by its method and path, never its query or fragment', () => {
    expect(apiCallName('GET', `${API}/api/offers`)).toBe('GET /api/offers');
    expect(apiCallName('POST', `${API}/api/offers/seen?code=ABCD-EFGH-JKLM#x`)).toBe('POST /api/offers/seen');
    expect(apiCallName('GET', '/api/landmarks?day=3')).toBe('GET /api/landmarks');
  });

  it('gives an answer of 400 or more with its status and its words', () => {
    expect(apiStatusProblem('GET', `${API}/api/offers`, 503, 'Service Unavailable')).toBe('GET /api/offers: 503 Service Unavailable');
    expect(apiStatusProblem('GET', `${API}/api/offers?x=1`, 429)).toBe('GET /api/offers: 429');
  });

  it('gives a call with no answer the reason its fetch failed, on one line, else the browser’s error', () => {
    const fetchError = 'apiRequestContext.fetch: getaddrinfo ENOTFOUND api.example.com\nCall log:\n  - → GET https://api.example.com/api/offers';
    expect(apiFailureProblem('GET', `${API}/api/offers`, fetchError)).toBe('GET /api/offers: getaddrinfo ENOTFOUND api.example.com');
    expect(apiFailureProblem('GET', `${API}/api/offers`, 'net::ERR_ABORTED')).toBe('GET /api/offers: net::ERR_ABORTED');
    expect(apiFailureProblem('GET', `${API}/api/offers`, undefined)).toBe('GET /api/offers: no answer');
  });

  it('says how many failed and lists each, or nothing with none', () => {
    expect(apiProblemsNote([])).toBeNull();
    expect(apiProblemsNote(['GET /api/offers: 503'])).toBe('1 API request failed, check the saved page: GET /api/offers: 503');
    expect(apiProblemsNote(['GET /api/offers: 503', 'GET /api/countries: net::ERR_ABORTED'])).toBe(
      '2 API requests failed, check the saved page: GET /api/offers: 503; GET /api/countries: net::ERR_ABORTED',
    );
  });
});
