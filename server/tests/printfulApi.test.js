// Printful's API client (services/shop/printfulApi.js) with a fake fetch: what each call sends
// (the key, the store, `confirm` in the query, never the body), how it reads Printful's answers,
// and its retries (a GET past the rate limit waits what it's told; a POST is never sent twice).
// The integration tests replace the whole module, so this is the one test of its requests.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const config = vi.hoisted(() => ({ value: { apiKey: 'pf-key', storeId: 4242, debug: false } }));
vi.mock('../src/services/shop/printfulConfig.js', () => ({ printfulConfig: () => config.value }));

const { PrintfulError, cancelOrder, confirmOrder, createOrder, estimateOrderCosts, findOrder, getPrintFiles, getVariantCosts } = await import(
  '../src/services/shop/printfulApi.js'
);

/** A fetch answer: a status, a JSON (or text) body and headers. */
const answer = (status, body, headers = {}) =>
  new Response(typeof body === 'string' ? body : JSON.stringify(body), { status, headers });

let fetchMock;
beforeEach(() => {
  config.value = { apiKey: 'pf-key', storeId: 4242, debug: false };
  fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

const sent = (n = 0) => {
  const [url, options] = fetchMock.mock.calls[n];
  return { url, ...options, json: options.body ? JSON.parse(options.body) : null };
};

describe('every call', () => {
  it('refuses with a 503 before calling when Printful has no key or store', async () => {
    config.value = { apiKey: '', storeId: 4242 };
    await expect(estimateOrderCosts({})).rejects.toMatchObject({ name: 'PrintfulError', status: 503 });
    config.value = { apiKey: 'pf-key', storeId: null };
    await expect(estimateOrderCosts({})).rejects.toMatchObject({ status: 503 });
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('sends the key and the store, and a JSON type only with a body', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { costs: { total: '12.50' } } }));
    fetchMock.mockResolvedValueOnce(answer(200, { result: { printfiles: [], variant_printfiles: [] } }));
    await estimateOrderCosts({ recipient: { country_code: 'GB' } });
    await getPrintFiles(71);

    const post = sent(0);
    expect(post.method).toBe('POST');
    expect(post.headers).toEqual({ Authorization: 'Bearer pf-key', 'X-PF-Store-Id': '4242', 'Content-Type': 'application/json' });
    expect(post.json).toEqual({ recipient: { country_code: 'GB' } });
    expect(post.signal).toBeInstanceOf(AbortSignal);

    const get = sent(1);
    expect(get.method).toBe('GET');
    expect(get.headers).toEqual({ Authorization: 'Bearer pf-key', 'X-PF-Store-Id': '4242' });
    expect(get.body).toBeUndefined();
  });

  it('puts Printful’s own words for a refusal in the error, with its status and body', async () => {
    fetchMock.mockResolvedValueOnce(answer(400, { error: { message: 'Invalid address' } }));
    await expect(estimateOrderCosts({})).rejects.toMatchObject({ message: 'Invalid address', status: 400, body: { error: { message: 'Invalid address' } } });

    fetchMock.mockResolvedValueOnce(answer(400, { code: 400, result: 'Recipient: country is required' }));
    await expect(estimateOrderCosts({})).rejects.toThrow('Recipient: country is required');

    fetchMock.mockResolvedValueOnce(answer(401, { error: 'Unauthorized' }));
    await expect(estimateOrderCosts({})).rejects.toThrow('Unauthorized');

    fetchMock.mockResolvedValueOnce(answer(502, '<html>Bad gateway</html>'));
    const error = await estimateOrderCosts({}).catch((e) => e);
    expect(error).toBeInstanceOf(PrintfulError);
    expect(error.message).toBe('Printful answered 502');
    expect(error.body).toBe('<html>Bad gateway</html>');
  });
});

describe('past the rate limit (429)', () => {
  it('asks again for a GET after the wait Printful gives, twice at most', async () => {
    fetchMock
      .mockResolvedValueOnce(answer(429, {}, { 'retry-after': '0' }))
      .mockResolvedValueOnce(answer(429, {}, { 'retry-after': '0' }))
      .mockResolvedValueOnce(answer(200, { result: { id: 9, status: 'pending' } }));
    expect(await findOrder('order-1')).toEqual({ id: '9', status: 'pending' });
    expect(fetchMock).toHaveBeenCalledTimes(3);

    fetchMock.mockReset();
    fetchMock.mockResolvedValue(answer(429, { error: { message: 'Too many requests' } }, { 'retry-after': '0' }));
    await expect(findOrder('order-1')).rejects.toMatchObject({ status: 429 });
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it('waits one second when Printful names no wait', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout'] });
    fetchMock.mockResolvedValueOnce(answer(429, {})).mockResolvedValueOnce(answer(200, { result: { id: 3, status: 'draft' } }));
    const found = findOrder('order-2');
    await vi.advanceTimersByTimeAsync(999);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);
    expect(await found).toEqual({ id: '3', status: 'draft' });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('gives up at once on a wait over 5 seconds', async () => {
    fetchMock.mockResolvedValueOnce(answer(429, { error: { message: 'Slow down' } }, { 'retry-after': '6' }));
    await expect(findOrder('order-3')).rejects.toMatchObject({ status: 429, message: 'Slow down' });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it('never sends a POST twice, so an order is never made twice', async () => {
    fetchMock.mockResolvedValue(answer(429, { error: { message: 'Too many requests' } }, { 'retry-after': '0' }));
    await expect(createOrder({ external_id: 'o1' })).rejects.toMatchObject({ status: 429 });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});

describe('the catalogue', () => {
  it('reads each variant’s cost in pence, the discounted price first, in the currency asked for', async () => {
    fetchMock.mockResolvedValueOnce(
      answer(200, {
        data: {
          variants: [
            { id: 101, techniques: [{ price: '20.00', discounted_price: '18.25' }] },
            { id: 102, techniques: [{ price: '21.10' }] },
            { id: 103, price: '9.99' },
            { id: 104, techniques: [{ price: '0' }] },
            { id: 'x', price: '5.00' },
            { id: 105 },
          ],
        },
      }),
    );
    const costs = await getVariantCosts('71/a b', 'gbp');
    expect([...costs]).toEqual([
      [101, 1825],
      [102, 2110],
      [103, 999],
    ]);
    expect(sent().url).toBe('https://api.printful.com/v2/catalog-products/71%2Fa%20b/prices?currency=GBP');
  });

  it('gives no costs when the answer has no variants', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { data: {} }));
    expect((await getVariantCosts(71, 'GBP')).size).toBe(0);
  });

  it('reads each variant’s default print file, 300 dpi when Printful names none', async () => {
    fetchMock.mockResolvedValueOnce(
      answer(200, {
        result: {
          printfiles: [
            { printfile_id: 1, width: 3600, height: 4800, dpi: 150 },
            { printfile_id: 2, width: 1800, height: 2400 },
            { printfile_id: 3, width: 'wide', height: 10 },
          ],
          variant_printfiles: [
            { variant_id: 501, placements: { default: 1 } },
            { variant_id: 502, placements: { default: 2 } },
            { variant_id: 503, placements: { default: 3 } },
            { variant_id: 504, placements: { back: 1 } },
          ],
        },
      }),
    );
    const files = await getPrintFiles(71);
    expect([...files]).toEqual([
      [501, { width: 3600, height: 4800, dpi: 150 }],
      [502, { width: 1800, height: 2400, dpi: 300 }],
    ]);
    expect(sent().url).toBe('https://api.printful.com/mockup-generator/printfiles/71');
  });
});

describe('orders', () => {
  it('gets a quote’s costs, or null when Printful sends none', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { costs: { total: '14.20', currency: 'GBP' } } }));
    expect(await estimateOrderCosts({ items: [] })).toEqual({ total: '14.20', currency: 'GBP' });
    expect(sent().url).toBe('https://api.printful.com/orders/estimate-costs');
    fetchMock.mockResolvedValueOnce(answer(200, { result: {} }));
    expect(await estimateOrderCosts({ items: [] })).toBeNull();
  });

  it('finds an order by our id, and null when Printful has none', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 77, status: 'fulfilled' } }));
    expect(await findOrder('a/b')).toEqual({ id: '77', status: 'fulfilled' });
    expect(sent().url).toBe('https://api.printful.com/orders/@a%2Fb');

    fetchMock.mockResolvedValueOnce(answer(404, { error: { message: 'Not found' } }));
    expect(await findOrder('nothing')).toBeNull();

    fetchMock.mockResolvedValueOnce(answer(500, { error: { message: 'Broken' } }));
    await expect(findOrder('x')).rejects.toMatchObject({ status: 500 });
  });

  it('makes an order confirmed for printing, `confirm` in the address and never in the body', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 900, status: 'pending' } }));
    expect(await createOrder({ external_id: 'o1', items: [] })).toEqual({ id: '900', status: 'pending' });
    const call = sent();
    expect(call.url).toBe('https://api.printful.com/orders?confirm=1');
    expect(call.method).toBe('POST');
    expect(call.json).toEqual({ external_id: 'o1', items: [] });
  });

  it('counts a draft back as a failure (Printful couldn’t charge the store), unless asked for one', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 901, status: 'draft' } }));
    await expect(createOrder({ external_id: 'o2' })).rejects.toMatchObject({ status: 402, message: expect.stringContaining('901') });

    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 902, status: 'draft' } }));
    expect(await createOrder({ external_id: 'o3' }, { confirm: false })).toEqual({ id: '902', status: 'draft' });
    expect(sent(1).url).toBe('https://api.printful.com/orders');
  });

  it('counts an answer with no order as a failure', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: null }));
    await expect(createOrder({ external_id: 'o4' })).rejects.toMatchObject({ status: 502, message: 'Printful made no order' });
  });

  it('confirms a draft, and fails when it stays one', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 903, status: 'pending' } }));
    expect(await confirmOrder('903')).toEqual({ id: '903', status: 'pending' });
    expect(sent()).toMatchObject({ url: 'https://api.printful.com/orders/903/confirm', method: 'POST', body: undefined });

    fetchMock.mockResolvedValueOnce(answer(200, { result: { id: 904, status: 'draft' } }));
    await expect(confirmOrder('904')).rejects.toMatchObject({ status: 402 });

    fetchMock.mockResolvedValueOnce(answer(200, {}));
    expect(await confirmOrder('905')).toEqual({ id: '905', status: null });
  });

  it('cancels an order with a DELETE, "canceled" when Printful names no status', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { result: { status: 'canceled' } }));
    expect(await cancelOrder(906)).toEqual({ id: '906', status: 'canceled' });
    expect(sent()).toMatchObject({ url: 'https://api.printful.com/orders/906', method: 'DELETE' });

    fetchMock.mockResolvedValueOnce(answer(200, {}));
    expect(await cancelOrder('907')).toEqual({ id: '907', status: 'canceled' });

    fetchMock.mockResolvedValueOnce(answer(400, { error: { message: 'Order already in production' } }));
    await expect(cancelOrder('908')).rejects.toThrow('Order already in production');
  });
});
