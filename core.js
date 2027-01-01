// PromiseGap engine. Pure functions, no network. Runs in the browser and in Node.

/** The promises an ad can make, the return reasons that show it was broken, and a safer way to say it. */
export const PROMISES = [
  { id: 'speed', name: 'Fast delivery', find: /\b(same|next)[- ]day\b|\b(in|within) \d+ (hours?|hrs?|days?)\b|\bfast(est)? delivery\b|\bdelivered by\b|\bexpress\b/i, reason: /late|delay|slow|took too long|not received/i, fix: 'Show the delivery date for the buyer’s PIN code, not one promise for all of India.' },
  { id: 'quality', name: 'Premium quality', find: /\b(premium|luxury|highest quality|finest|pure|handmade|100% cotton|export quality|heavy gsm)\b/i, reason: /quality|cheap|thin|material|fabric|damaged|torn/i, fix: 'State the fact behind the word, such as the fabric weight, and show a close-up in daylight.' },
  { id: 'looks', name: 'Looks like the photo', find: /\b(exactly as shown|as shown|same as (the )?(photo|picture|video)|true colou?r|what you see)\b/i, reason: /different|colou?r|photo|picture|not as (shown|described)|looked/i, fix: 'Use an unedited customer photo in the ad and name the shade.' },
  { id: 'fit', name: 'Fits everyone', find: /\b(free size|one size|fits (all|everyone|every)|perfect fit|true to size)\b/i, reason: /size|fit|tight|loose|small|large|long|short/i, fix: 'Give the chest and length in inches, and the size the model wears.' },
  { id: 'result', name: 'Guaranteed result', find: /\b(guaranteed?|visible results?|results in|works in|instant(ly)?|clinically|cures?|removes? all)\b/i, reason: /(did ?n.?t|not) work|no (result|effect|change)|useless|claim/i, fix: 'Say what most buyers notice and when, and only if you have the data.' },
  { id: 'deal', name: 'Big discount or free gift', find: /\b(free gift|buy (1|one) get (1|one)|bogo|\d{2}% off|flat \d+|lowest price|today only|last chance)\b/i, reason: /changed mind|no longer|cheaper|price|gift|refus|impulse|not interested/i, fix: 'Put the final price in the ad and drop the countdown.' },
];

/** Small CSV reader that copes with quotes, commas and line breaks inside quotes. */
export function parseCSV(text) {
  const rows = [[]]; let cell = '', q = false;
  text = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',') { rows.at(-1).push(cell); cell = ''; }
    else if (c === '\n') { rows.at(-1).push(cell); cell = ''; rows.push([]); }
    else if (c !== '\r') cell += c;
  }
  rows.at(-1).push(cell);
  const [head, ...body] = rows.filter(r => r.some(c => c.trim()));
  if (!head) return [];
  return body.map(r => Object.fromEntries(head.map((h, i) => [h.trim().toLowerCase(), (r[i] ?? '').trim()])));
}

const pick = (row, names) => { for (const n of names) if (row[n]) return row[n]; return ''; };
const BACK = /rto|return|refus|undeliver|reject/i, DONE = /deliver|complete|fulfil/i;

/** Accepts common column names from Shopify and Indian courier exports. */
export function readOrders(text) {
  const out = [], skipped = [];
  parseCSV(text).forEach((r, i) => {
    const ad = pick(r, ['ad', 'ad name', 'utm_content', 'utm content', 'creative']);
    const s = pick(r, ['status', 'delivery status', 'shipment status', 'current status']);
    const state = BACK.test(s) ? 'back' : DONE.test(s) ? 'kept' : 'open';
    if (!ad || !s) return skipped.push(i + 2);
    out.push({ ad, cod: /cod|cash/i.test(pick(r, ['payment', 'payment method', 'payment mode'])), state, reason: pick(r, ['reason', 'return reason', 'rto reason', 'remarks']) });
  });
  return { orders: out, skipped };
}
export const readAds = text => parseCSV(text).map(r => ({ ad: pick(r, ['ad', 'ad name', 'creative']), copy: pick(r, ['copy', 'ad copy', 'text', 'primary text', 'body']) })).filter(a => a.ad && a.copy);

/** Which promises does this text make? Returns the exact words, so the user can see why. */
export const findPromises = copy => PROMISES.flatMap(p => { const m = copy.match(p.find); return m ? [{ id: p.id, name: p.name, words: m[0] }] : []; });

/**
 * Risk difference, adjusted for payment type (Mantel-Haenszel, Sato variance).
 * Cash on delivery is refused far more often, so without this an ad that happens
 * to attract more COD buyers would look like it has a broken promise.
 */
export function adjustedGap(withP, without) {
  let num = 0, W = 0, v = 0;
  for (const cod of [true, false]) {
    const a = withP.filter(o => o.cod === cod), b = without.filter(o => o.cod === cod);
    if (!a.length || !b.length) continue;
    const pa = a.filter(o => o.state === 'back').length / a.length, pb = b.filter(o => o.state === 'back').length / b.length;
    const w = a.length * b.length / (a.length + b.length);
    num += w * (pa - pb); W += w;
    v += w * w * (pa * (1 - pa) / a.length + pb * (1 - pb) / b.length);
  }
  if (!W) return null;
  const gap = num / W, se = Math.sqrt(v) / W;
  return { gap, se, low: gap - 2.64 * se, high: gap + 2.64 * se }; // 2.64: 95% shared across six promises
}

export const MIN = 40; // finished orders needed on each side before we say anything

export function analyse(orders, ads, lossPerReturn = 180) {
  const copy = new Map(ads.map(a => [a.ad.toLowerCase(), a]));
  const done = orders.filter(o => o.state !== 'open' && copy.has(o.ad.toLowerCase()));
  const base = done.length ? done.filter(o => o.state === 'back').length / done.length : 0;
  const has = new Map(ads.map(a => [a.ad.toLowerCase(), findPromises(a.copy)]));
  const promises = PROMISES.flatMap(p => {
    const inn = [], out = [];
    for (const o of done) (has.get(o.ad.toLowerCase()).some(x => x.id === p.id) ? inn : out).push(o);
    if (!inn.length) return [];
    const back = inn.filter(o => o.state === 'back'), why = back.filter(o => o.reason);
    const match = why.length ? why.filter(o => p.reason.test(o.reason)).length / why.length : null;
    const g = inn.length >= MIN && out.length >= MIN ? adjustedGap(inn, out) : null;
    const verdict = !g ? 'wait' : g.low > 0 ? 'broken' : g.high < 0 ? 'kept' : 'unclear';
    const extra = g && verdict === 'broken' ? g.gap * inn.length : 0;
    return [{ ...p, n: inn.length, back: back.length, rate: back.length / inn.length, match, ...(g || {}), verdict, extra, cost: extra * lossPerReturn, ads: ads.filter(a => has.get(a.ad.toLowerCase()).some(x => x.id === p.id)).map(a => a.ad) }];
  }).sort((a, b) => b.cost - a.cost || b.rate - a.rate);
  const perAd = ads.map(a => {
    const o = done.filter(x => x.ad.toLowerCase() === a.ad.toLowerCase()), b = o.filter(x => x.state === 'back').length;
    return { ...a, n: o.length, back: b, rate: o.length ? b / o.length : null, settled: (b + base * 20) / (o.length + 20), promises: has.get(a.ad.toLowerCase()) };
  }).sort((x, y) => y.settled - x.settled);
  return { base, done: done.length, open: orders.filter(o => o.state === 'open').length, unmatched: orders.filter(o => !copy.has(o.ad.toLowerCase())).length, promises, ads: perAd, cost: promises.reduce((t, p) => t + p.cost, 0) };
}

/** Check new ad copy against what this brand's own orders have shown. */
export function preflight(copy, result) {
  return findPromises(copy).map(f => {
    const p = result.promises.find(x => x.id === f.id), d = PROMISES.find(x => x.id === f.id);
    return { ...f, fix: d.fix, verdict: p?.verdict ?? 'new', gap: p?.gap ?? null, n: p?.n ?? 0 };
  });
}

/** Repeatable random numbers, for the sample data and the evaluation. */
export function rng(seed) { return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export const SAMPLE_ADS = [
  { ad: 'Winter drop video', copy: 'Premium heavyweight hoodie. Delivered in 2 days. Shop the winter drop.' },
  { ad: 'Creator try-on', copy: 'Free size hoodie that fits everyone. See how five friends style it.' },
  { ad: 'Street photo set', copy: 'Oversized hoodie in six colours. Chest 46 inches, length 28 inches.' },
  { ad: 'Countdown sale', copy: '40% OFF today only. Free gift with every hoodie.' },
  { ad: 'Fabric close-up', copy: 'Premium 380 GSM cotton. Watch us stretch, wash and wear it.' },
  { ad: 'Founder story', copy: 'We started with one hoodie and a sewing machine in Delhi.' },
];
/** Sample orders with known causes. `bad` maps a promise to the extra return rate it adds. */
export function simulate(seed, bad = { fit: 0.16, speed: 0.1 }, per = 220, ads = SAMPLE_ADS) {
  const r = rng(seed), words = { speed: 'Arrived late', quality: 'Cheap material', looks: 'Looked different from photo', fit: 'Wrong size', result: 'Did not work', deal: 'Changed mind' }, any = ['Customer not home', 'Changed mind', 'Wrong size', 'Quality not good', 'Wrong address'];
  return ads.flatMap(a => Array.from({ length: per }, () => {
    const has = findPromises(a.copy).filter(p => bad[p.id]), cod = r() < (/off|sale/i.test(a.copy) ? 0.8 : 0.5);
    const base = cod ? 0.24 : 0.06, extra = has.reduce((t, p) => t + bad[p.id], 0), u = r();
    const open = r() < 0.06, back = u < base + extra, caused = back && u >= base;
    return { ad: a.ad, cod, state: open ? 'open' : back ? 'back' : 'kept', reason: back ? (caused ? words[has[Math.floor(r() * has.length)].id] : any[Math.floor(r() * any.length)]) : '' };
  }));
}
